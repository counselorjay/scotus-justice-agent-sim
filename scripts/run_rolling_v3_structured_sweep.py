#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl
from scotus_sim.statistical_baselines import apply_case_features, read_feature_map
from scotus_sim.structured_model import (
    FEATURE_FAMILY_PRESETS,
    build_examples,
    feature_names,
    predict_probability,
    prediction_row,
    prune_examples,
    train_logistic,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_rolling_v3_baselines import build_case_feature_rows, fold_id_from_path


DEFAULT_CANDIDATES = [
    "full",
    "no_case_features",
    "justice_only",
    "issue_only",
    "justice_issue_only",
    "lower_only",
    "justice_lower_only",
    "case_global_only",
    "case_interaction_only",
    "case_both_only",
]


def predict_fold_rows(
    train_cases: list[dict],
    test_cases: list[dict],
    *,
    candidate_name: str,
    epochs: int,
    l2: float,
    learning_rate: float,
    min_feature_support: int,
) -> list[dict]:
    families, no_case_features = FEATURE_FAMILY_PRESETS[candidate_name]
    active_families = set(families)
    if no_case_features:
        active_families.discard("case_feature")
        active_families.discard("justice_case_feature")
    examples = build_examples(
        train_cases,
        include_case_features=not no_case_features,
        feature_families=active_families,
    )
    examples, allowed_features = prune_examples(examples, min_support=min_feature_support)
    weights = train_logistic(examples, epochs=epochs, learning_rate=learning_rate, l2=l2)
    rows = []
    for case in test_cases:
        for justice_slug in case.get("participating_justices", []):
            features = feature_names(
                case,
                justice_slug,
                include_case_features=not no_case_features,
                feature_families=active_families,
            )
            probability = predict_probability(features, weights, allowed_features)
            row = prediction_row(
                case,
                justice_slug,
                probability,
                f"rolling_v3_structured_{candidate_name}",
                [feature for feature in features if feature in allowed_features],
                len(examples),
            )
            row["structured_model"].update(
                {
                    "feature_families": sorted(active_families),
                    "fold_training_rule": "train once on the rolling fold train years, then predict the next decision year",
                    "min_feature_support": min_feature_support,
                    "no_case_features": no_case_features,
                }
            )
            rows.append(row)
    return rows


def summarize_results(results: list[dict], always_first_summary: dict) -> dict:
    aggregate = {}
    by_fold: dict[str, dict[str, dict]] = {}
    for row in results:
        aggregate.setdefault(row["candidate"], {"correct": 0, "total": 0})
        aggregate[row["candidate"]]["correct"] += row["correct"]
        aggregate[row["candidate"]]["total"] += row["total"]
        by_fold.setdefault(row["fold_id"], {})[row["candidate"]] = row
    for score in aggregate.values():
        score["accuracy"] = score["correct"] / score["total"] if score["total"] else None

    always_first_by_fold = {
        fold_id: fold_scores["always_first_party"]["correct"]
        for fold_id, fold_scores in always_first_summary["folds"].items()
    }
    fold_deltas = {}
    robust_null_beaters = []
    for candidate in sorted(aggregate):
        deltas = {}
        beats_all = True
        for fold_id, fold_scores in sorted(by_fold.items()):
            delta = fold_scores[candidate]["correct"] - always_first_by_fold[fold_id]
            deltas[fold_id] = delta
            if delta <= 0:
                beats_all = False
        fold_deltas[candidate] = deltas
        if beats_all:
            robust_null_beaters.append(candidate)

    return {
        "aggregate": dict(sorted(aggregate.items())),
        "fold_deltas_vs_always_first": fold_deltas,
        "folds": by_fold,
        "promotion_guard": {
            "null_model": "always_first_party",
            "rule": "candidate must beat always_first_party by at least one vote on every V3 rolling fold",
            "robust_null_beaters": robust_null_beaters,
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# Rolling Benchmark V3 Structured Sweep Results",
        "",
        "Fold-level regularized structured-feature sweep over the SCDB current-justice vote-side benchmark.",
        "Each candidate trains on prior rolling years only and predicts the next decision year.",
        "",
        "## Aggregate Scores",
        "",
    ]
    for candidate, score in summary["aggregate"].items():
        lines.append(f"- `{candidate}`: {score['correct']}/{score['total']} ({score['accuracy']:.2%})")
    lines.extend(["", "## Fold Deltas Vs Always First", ""])
    for candidate, deltas in summary["fold_deltas_vs_always_first"].items():
        delta_text = ", ".join(f"{fold}: {delta:+d}" for fold, delta in sorted(deltas.items()))
        lines.append(f"- `{candidate}`: {delta_text}")
    guard = summary["promotion_guard"]
    beaters = ", ".join(f"`{name}`" for name in guard["robust_null_beaters"]) or "none"
    lines.extend(
        [
            "",
            "## Promotion Guard",
            "",
            f"- Rule: {guard['rule']}.",
            f"- Robust null beaters: {beaters}.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a fold-level structured sweep on Rolling Benchmark V3.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--baseline-summary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--candidate", action="append", choices=sorted(FEATURE_FAMILY_PRESETS), default=[])
    parser.add_argument("--epochs", type=int, default=120)
    parser.add_argument("--learning-rate", type=float, default=0.08)
    parser.add_argument("--l2", type=float, default=0.08)
    parser.add_argument("--min-feature-support", type=int, default=3)
    args = parser.parse_args()

    candidates = args.candidate or DEFAULT_CANDIDATES
    test_paths = sorted(args.fold_dir.glob("rolling_year_*_test.jsonl"))
    if not test_paths:
        raise ValueError(f"No V3 test folds found in {args.fold_dir}")

    all_cases = []
    for path in sorted(args.fold_dir.glob("rolling_year_*.jsonl")):
        all_cases.extend(read_jsonl(path))
    feature_path = args.output_dir / "features" / "scdb_strict_v3_case_features.jsonl"
    write_jsonl(feature_path, build_case_feature_rows(all_cases))
    feature_map = read_feature_map(feature_path)

    results = []
    for test_path in test_paths:
        fold_id = fold_id_from_path(test_path)
        train_path = args.fold_dir / f"{fold_id}_train.jsonl"
        train_cases = apply_case_features(read_jsonl(train_path), feature_map)
        test_cases = apply_case_features(read_jsonl(test_path), feature_map)
        for candidate in candidates:
            rows = predict_fold_rows(
                train_cases,
                test_cases,
                candidate_name=candidate,
                epochs=args.epochs,
                l2=args.l2,
                learning_rate=args.learning_rate,
                min_feature_support=args.min_feature_support,
            )
            prediction_path = args.output_dir / "predictions" / f"{fold_id}_{candidate}.jsonl"
            score_path = args.output_dir / "scores" / f"{fold_id}_{candidate}.json"
            write_jsonl(prediction_path, rows)
            score = score_predictions(rows)
            score_path.parent.mkdir(parents=True, exist_ok=True)
            score_path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
            overall = score["overall"]
            results.append(
                {
                    "accuracy": overall["accuracy"],
                    "candidate": candidate,
                    "correct": overall["correct"],
                    "fold_id": fold_id,
                    "predictions": str(prediction_path),
                    "score": str(score_path),
                    "total": overall["total"],
                }
            )

    baseline_summary = json.loads(args.baseline_summary.read_text(encoding="utf-8"))
    summary = summarize_results(results, baseline_summary)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps({"markdown": str(args.markdown_output), "summary": str(args.summary_output)}, indent=2))


if __name__ == "__main__":
    main()
