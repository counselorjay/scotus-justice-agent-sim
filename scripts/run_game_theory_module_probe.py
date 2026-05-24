#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl
from scotus_sim.statistical_baselines import behavioral_probability, prediction_row


PIVOTAL_JUSTICES = {
    "john_roberts",
    "brett_kavanaugh",
    "amy_coney_barrett",
    "elena_kagan",
    "neil_gorsuch",
}


def fold_id_from_path(path: Path) -> str:
    return path.name.removesuffix("_test.jsonl")


def clamp(value: float) -> float:
    return min(0.99, max(0.01, value))


def base_probabilities(train_cases: list[dict], case: dict) -> dict[str, tuple[float, list]]:
    probs = {}
    for justice in sorted(case.get("participating_justices", [])):
        probs[justice] = behavioral_probability(case, justice, train_cases)
    return probs


def majority_direction(probabilities: dict[str, tuple[float, list]]) -> tuple[str, float]:
    average = sum(prob for prob, _ in probabilities.values()) / len(probabilities)
    direction = "first_party" if average >= 0.5 else "second_party"
    return direction, average


def transform_probability(
    justice: str,
    probability: float,
    case_average: float,
    candidate: str,
) -> float:
    direction = 1.0 if case_average >= 0.5 else 0.0
    distance = abs(probability - 0.5)
    case_margin = abs(case_average - 0.5)
    if candidate == "behavioral_baseline":
        return probability
    if candidate == "coordination_equilibrium":
        if case_margin >= 0.08:
            return clamp((probability * 0.65) + (direction * 0.35))
        return probability
    if candidate == "pivotal_median_game":
        weight = 0.45 if justice in PIVOTAL_JUSTICES else 0.20
        if case_margin < 0.18:
            return clamp((probability * (1 - weight)) + (direction * weight))
        return probability
    if candidate == "minimum_winning_coalition":
        expected_first_votes = sum(1 for prob, _ in [(probability, [])] if prob >= 0.5)
        del expected_first_votes
        if case_margin >= 0.12:
            return clamp((probability * 0.50) + (direction * 0.50))
        return probability
    if candidate == "minimax_regret":
        if distance < 0.08:
            return clamp((probability * 0.40) + (direction * 0.60))
        if case_margin >= 0.20 and distance < 0.15:
            return clamp((probability * 0.55) + (direction * 0.45))
        return probability
    if candidate == "unanimity_pressure":
        if case_margin >= 0.25:
            return clamp((probability * 0.45) + (direction * 0.55))
        return probability
    raise ValueError(f"Unknown candidate: {candidate}")


def transform_case(
    train_cases: list[dict],
    case: dict,
    candidate: str,
) -> list[dict]:
    probabilities = base_probabilities(train_cases, case)
    _direction, average = majority_direction(probabilities)
    rows = []
    for justice, (probability, evidence) in probabilities.items():
        transformed = transform_probability(justice, probability, average, candidate)
        row = prediction_row(case, justice, transformed, f"game_theory_{candidate}", evidence)
        row["game_theory_module"] = {
            "base_probability_first_party": probability,
            "case_average_probability_first_party": average,
            "candidate": candidate,
            "posture": "posture-free behavioral game transform",
        }
        rows.append(row)
    return rows


def run_fold(train_cases: list[dict], test_cases: list[dict], candidates: list[str]) -> dict[str, list[dict]]:
    rows_by_candidate = {candidate: [] for candidate in candidates}
    for case in test_cases:
        for candidate in candidates:
            rows_by_candidate[candidate].extend(transform_case(train_cases, case, candidate))
    return rows_by_candidate


def summarize(results: list[dict], null_model: str = "always_first_party") -> dict:
    aggregate: dict[str, dict[str, int | float]] = {}
    folds: dict[str, dict[str, dict]] = {}
    for row in results:
        aggregate.setdefault(row["candidate"], {"correct": 0, "total": 0})
        aggregate[row["candidate"]]["correct"] += row["correct"]
        aggregate[row["candidate"]]["total"] += row["total"]
        folds.setdefault(row["fold_id"], {})[row["candidate"]] = row
    for score in aggregate.values():
        score["accuracy"] = score["correct"] / score["total"] if score["total"] else None
    fold_deltas = {}
    baseline = "behavioral_baseline"
    for candidate in sorted(aggregate):
        if candidate == baseline:
            continue
        fold_deltas[candidate] = {}
        for fold_id, fold_scores in sorted(folds.items()):
            fold_deltas[candidate][fold_id] = (
                fold_scores[candidate]["correct"] - fold_scores[baseline]["correct"]
            )
    robust = [
        candidate
        for candidate, deltas in fold_deltas.items()
        if aggregate[candidate]["correct"] > aggregate[baseline]["correct"]
        and all(delta >= 0 for delta in deltas.values())
    ]
    ranked = sorted(aggregate.items(), key=lambda item: (-int(item[1]["correct"]), item[0]))
    return {
        "aggregate": dict(sorted(aggregate.items())),
        "fold_deltas_vs_behavioral": fold_deltas,
        "folds": folds,
        "promotion_guard": {
            "baseline_model": baseline,
            "null_model": null_model,
            "robust_behavioral_beaters": robust,
            "rule": "candidate must improve aggregate behavioral accuracy and avoid negative fold transfer",
        },
        "top_results": [{"candidate": candidate, **score} for candidate, score in ranked],
    }


def render_markdown(summary: dict, title: str) -> str:
    lines = [f"# {title}", "", "## Aggregate", ""]
    behavioral = summary["aggregate"]["behavioral_baseline"]["correct"]
    for result in summary["top_results"]:
        delta = result["correct"] - behavioral
        lines.append(
            f"- `{result['candidate']}`: {result['correct']}/{result['total']} "
            f"({result['accuracy']:.2%}), delta vs behavioral {delta:+d}"
        )
    lines.extend(["", "## Fold Deltas Vs Behavioral", ""])
    for candidate, deltas in summary["fold_deltas_vs_behavioral"].items():
        delta_text = ", ".join(f"{fold}: {delta:+d}" for fold, delta in sorted(deltas.items()))
        lines.append(f"- `{candidate}`: {delta_text}")
    guard = summary["promotion_guard"]
    beaters = ", ".join(f"`{name}`" for name in guard["robust_behavioral_beaters"]) or "none"
    lines.extend(["", "## Promotion Guard", "", f"- Robust behavioral beaters: {beaters}."])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run game-theory-inspired prediction transforms on rolling folds.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--title", default="Game Theory Module Probe")
    parser.add_argument(
        "--candidate",
        action="append",
        default=[],
        choices=[
            "behavioral_baseline",
            "coordination_equilibrium",
            "pivotal_median_game",
            "minimum_winning_coalition",
            "minimax_regret",
            "unanimity_pressure",
        ],
    )
    args = parser.parse_args()
    candidates = args.candidate or [
        "behavioral_baseline",
        "coordination_equilibrium",
        "pivotal_median_game",
        "minimum_winning_coalition",
        "minimax_regret",
        "unanimity_pressure",
    ]

    results = []
    for test_path in sorted(args.fold_dir.glob("rolling_year_*_test.jsonl")):
        fold_id = fold_id_from_path(test_path)
        train_path = args.fold_dir / f"{fold_id}_train.jsonl"
        rows_by_candidate = run_fold(read_jsonl(train_path), read_jsonl(test_path), candidates)
        for candidate, rows in rows_by_candidate.items():
            prediction_path = args.output_dir / "predictions" / f"{fold_id}_{candidate}.jsonl"
            score_path = args.output_dir / "scores" / f"{fold_id}_{candidate}.json"
            write_jsonl(prediction_path, rows)
            score = score_predictions(rows)
            score_path.parent.mkdir(parents=True, exist_ok=True)
            score_path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
            results.append(
                {
                    "accuracy": score["overall"]["accuracy"],
                    "candidate": candidate,
                    "correct": score["overall"]["correct"],
                    "fold_id": fold_id,
                    "predictions": str(prediction_path),
                    "score": str(score_path),
                    "total": score["overall"]["total"],
                }
            )
    summary = summarize(results)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary, args.title), encoding="utf-8")
    print(json.dumps({"summary": str(args.summary_output), "markdown": str(args.markdown_output)}, indent=2))


if __name__ == "__main__":
    main()
