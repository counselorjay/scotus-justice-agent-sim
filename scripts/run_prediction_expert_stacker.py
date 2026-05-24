#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_prediction_expert_selector import candidate_path, load_candidates


VALID_VOTES = {"first_party", "second_party"}


def sigmoid(value: float) -> float:
    if value < -35:
        return 0.0
    if value > 35:
        return 1.0
    return 1.0 / (1.0 + math.exp(-value))


def logit(probability: float) -> float:
    clipped = min(max(probability, 0.001), 0.999)
    return math.log(clipped / (1.0 - clipped))


def row_probability(row: dict) -> float:
    if row.get("probability_first_party") is not None:
        try:
            return float(row["probability_first_party"])
        except (TypeError, ValueError):
            pass
    return 1.0 if row.get("predicted_vote") == "first_party" else 0.0


def keyed_rows(path: Path) -> dict[tuple[str, str], dict]:
    return {(row["case_id"], row["justice_slug"]): row for row in read_jsonl(path)}


def load_expert_rows(candidates: dict[str, str], split: str) -> dict[str, dict[tuple[str, str], dict]]:
    rows = {}
    for name, template in candidates.items():
        path = candidate_path(template, split)
        if path.exists():
            rows[name] = keyed_rows(path)
    return rows


def common_keys(expert_rows: dict[str, dict[tuple[str, str], dict]]) -> set[tuple[str, str]]:
    keys: set[tuple[str, str]] | None = None
    for rows in expert_rows.values():
        keys = set(rows) if keys is None else keys & set(rows)
    return keys or set()


def example_features(
    expert_rows: dict[str, dict[tuple[str, str], dict]],
    key: tuple[str, str],
    expert_names: list[str],
) -> list[float]:
    return [1.0] + [logit(row_probability(expert_rows[name][key])) for name in expert_names]


def build_examples(
    candidates: dict[str, str],
    splits: list[str],
    expert_names: list[str],
) -> list[tuple[list[float], int, dict]]:
    examples = []
    for split in splits:
        expert_rows = load_expert_rows({name: candidates[name] for name in expert_names}, split)
        if set(expert_rows) != set(expert_names):
            continue
        for key in sorted(common_keys(expert_rows)):
            source = expert_rows[expert_names[0]][key]
            actual = source.get("actual_vote")
            if actual not in VALID_VOTES:
                continue
            examples.append(
                (
                    example_features(expert_rows, key, expert_names),
                    1 if actual == "first_party" else 0,
                    {"split": split, "key": key, "source": source},
                )
            )
    return examples


def train_logistic(
    examples: list[tuple[list[float], int, dict]],
    epochs: int,
    learning_rate: float,
    l2: float,
) -> list[float]:
    if not examples:
        return []
    weights = [0.0] * len(examples[0][0])
    for _epoch in range(epochs):
        for features, label, _meta in examples:
            error = sigmoid(sum(weight * feature for weight, feature in zip(weights, features, strict=True))) - label
            for index, feature in enumerate(features):
                penalty = 0.0 if index == 0 else l2 * weights[index]
                weights[index] -= learning_rate * ((error * feature) + penalty)
    return weights


def predict_probability(features: list[float], weights: list[float]) -> float:
    if not weights:
        return 0.5
    return sigmoid(sum(weight * feature for weight, feature in zip(weights, features, strict=True)))


def null_rows_for_split(candidates: dict[str, str], split: str, null_candidate: str) -> list[dict]:
    return read_jsonl(candidate_path(candidates[null_candidate], split))


def score_stack_on_split(
    candidates: dict[str, str],
    train_splits: list[str],
    eval_split: str,
    expert_names: list[str],
    model_name: str,
    epochs: int,
    learning_rate: float,
    l2: float,
) -> list[dict]:
    examples = build_examples(candidates, train_splits, expert_names)
    weights = train_logistic(examples, epochs=epochs, learning_rate=learning_rate, l2=l2)
    expert_rows = load_expert_rows({name: candidates[name] for name in expert_names}, eval_split)
    rows = []
    for key in sorted(common_keys(expert_rows)):
        source = expert_rows[expert_names[0]][key]
        probability = predict_probability(example_features(expert_rows, key, expert_names), weights)
        predicted_vote = "first_party" if probability >= 0.5 else "second_party"
        row = dict(source)
        row.update(
            {
                "confidence": max(probability, 1 - probability),
                "correct": predicted_vote == source.get("actual_vote"),
                "model": model_name,
                "predicted_vote": predicted_vote,
                "probability_first_party": probability,
                "stacker_experts": expert_names,
                "stacker_training_splits": train_splits,
            }
        )
        rows.append(row)
    return rows


def cross_validate_stack(
    candidates: dict[str, str],
    validation_splits: list[str],
    expert_names: list[str],
    null_candidate: str,
    min_margin_each_split: int,
    epochs: int,
    learning_rate: float,
    l2: float,
) -> tuple[bool, list[dict]]:
    reports = []
    for split in validation_splits:
        train_splits = [candidate for candidate in validation_splits if candidate != split]
        if not train_splits:
            train_splits = validation_splits
        rows = score_stack_on_split(
            candidates,
            train_splits=train_splits,
            eval_split=split,
            expert_names=expert_names,
            model_name="prediction_expert_stacker_v1_cv",
            epochs=epochs,
            learning_rate=learning_rate,
            l2=l2,
        )
        stack_score = score_predictions(rows)["overall"]
        null_score = score_predictions(null_rows_for_split(candidates, split, null_candidate))["overall"]
        margin = int(stack_score["correct"]) - int(null_score["correct"])
        reports.append(
            {
                "eligible": margin >= min_margin_each_split,
                "eval_split": split,
                "margin_over_null": margin,
                "null_score": null_score,
                "stack_score": stack_score,
                "training_splits": train_splits,
            }
        )
    return all(report["eligible"] for report in reports), reports


def run_stack(args: argparse.Namespace) -> tuple[list[dict], dict]:
    candidates = load_candidates(args.candidates_json)
    for required in [args.null_candidate, *args.expert]:
        if required not in candidates:
            raise ValueError(f"Unknown candidate expert: {required}")
    eligible, cv_reports = cross_validate_stack(
        candidates,
        validation_splits=args.validation_split,
        expert_names=args.expert,
        null_candidate=args.null_candidate,
        min_margin_each_split=args.min_margin_each_split,
        epochs=args.epochs,
        learning_rate=args.learning_rate,
        l2=args.l2,
    )
    if eligible:
        rows = score_stack_on_split(
            candidates,
            train_splits=args.validation_split,
            eval_split=args.target_split,
            expert_names=args.expert,
            model_name=args.model_name,
            epochs=args.epochs,
            learning_rate=args.learning_rate,
            l2=args.l2,
        )
        selected = "stacker"
    else:
        rows = []
        for row in null_rows_for_split(candidates, args.target_split, args.null_candidate):
            new_row = dict(row)
            new_row["model"] = args.model_name
            new_row["stacker_selected_candidate"] = args.null_candidate
            new_row["stacker_selection_reason"] = "null_guard_fallback"
            rows.append(new_row)
        selected = args.null_candidate
    score = score_predictions(rows)
    manifest = {
        "cross_validation_reports": cv_reports,
        "experts": args.expert,
        "min_margin_each_split": args.min_margin_each_split,
        "null_candidate": args.null_candidate,
        "score": score,
        "selected_candidate": selected,
        "selection_rule": "stacker must beat null by min_margin_each_split on each validation split using leave-one-validation-split training; otherwise emit null",
        "target_split": args.target_split,
        "validation_splits": args.validation_split,
    }
    return rows, manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a guarded logistic stacker over precomputed SCOTUS prediction experts.")
    parser.add_argument("--target-split", required=True, choices=["v6", "v7", "v8"])
    parser.add_argument("--validation-split", action="append", required=True, choices=["v6", "v7", "v8"])
    parser.add_argument(
        "--expert",
        action="append",
        required=True,
        help="Candidate expert name. Defaults are documented in run_prediction_expert_selector.py; custom names may be supplied with --candidates-json.",
    )
    parser.add_argument("--candidates-json", type=Path)
    parser.add_argument("--null-candidate", default="always_first")
    parser.add_argument("--min-margin-each-split", type=int, default=1)
    parser.add_argument("--epochs", type=int, default=180)
    parser.add_argument("--learning-rate", type=float, default=0.02)
    parser.add_argument("--l2", type=float, default=0.08)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--score-output", type=Path, required=True)
    parser.add_argument("--manifest-output", type=Path, required=True)
    parser.add_argument("--model-name", default="prediction_expert_stacker_v1")
    args = parser.parse_args()

    rows, manifest = run_stack(args)
    write_jsonl(args.output, rows)
    args.score_output.parent.mkdir(parents=True, exist_ok=True)
    args.score_output.write_text(json.dumps(manifest["score"], indent=2, sort_keys=True), encoding="utf-8")
    args.manifest_output.parent.mkdir(parents=True, exist_ok=True)
    args.manifest_output.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    print(
        json.dumps(
            {
                "correct": manifest["score"]["overall"]["correct"],
                "manifest": str(args.manifest_output),
                "output": str(args.output),
                "selected_candidate": manifest["selected_candidate"],
                "total": manifest["score"]["overall"]["total"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
