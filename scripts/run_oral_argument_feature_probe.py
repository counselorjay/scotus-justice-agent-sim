#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl
from scotus_sim.statistical_baselines import (
    apply_case_features,
    behavioral_probability,
    prediction_row,
    read_feature_map,
)


def fold_id_from_path(path: Path) -> str:
    return path.name.removesuffix("_test.jsonl")


def predict_rows(
    train_cases: list[dict],
    test_cases: list[dict],
    *,
    model_name: str,
) -> list[dict]:
    rows = []
    for case in test_cases:
        participating = set(case.get("participating_justices") or [])
        for justice_slug in sorted(participating):
            probability, evidence = behavioral_probability(case, justice_slug, train_cases)
            rows.append(prediction_row(case, justice_slug, probability, model_name, evidence))
    return rows


def run_probe(fold_dir: Path, feature_map_path: Path, output_dir: Path) -> dict:
    feature_map = read_feature_map(feature_map_path)
    results = []
    output_dir.mkdir(parents=True, exist_ok=True)
    for test_path in sorted(fold_dir.glob("rolling_year_*_test.jsonl")):
        fold_id = fold_id_from_path(test_path)
        train_path = fold_dir / f"{fold_id}_train.jsonl"
        if not train_path.exists():
            continue
        train_cases_raw = read_jsonl(train_path)
        test_cases_raw = read_jsonl(test_path)
        candidates = {
            "behavioral_no_oral": (train_cases_raw, test_cases_raw),
            "behavioral_with_oral_v1": (
                apply_case_features(train_cases_raw, feature_map),
                apply_case_features(test_cases_raw, feature_map),
            ),
        }
        for candidate, (train_cases, test_cases) in candidates.items():
            rows = predict_rows(train_cases, test_cases, model_name=candidate)
            prediction_path = output_dir / "predictions" / f"{fold_id}_{candidate}.jsonl"
            score_path = output_dir / "scores" / f"{fold_id}_{candidate}.json"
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
    return summarize(results)


def summarize(results: list[dict]) -> dict:
    aggregate: dict[str, dict[str, int | float]] = {}
    by_fold: dict[str, dict[str, dict]] = {}
    for row in results:
        aggregate.setdefault(row["candidate"], {"correct": 0, "total": 0})
        aggregate[row["candidate"]]["correct"] += row["correct"]
        aggregate[row["candidate"]]["total"] += row["total"]
        by_fold.setdefault(row["fold_id"], {})[row["candidate"]] = row
    for score in aggregate.values():
        score["accuracy"] = score["correct"] / score["total"] if score["total"] else None
    deltas = {}
    for fold_id, fold_scores in sorted(by_fold.items()):
        if "behavioral_no_oral" not in fold_scores or "behavioral_with_oral_v1" not in fold_scores:
            continue
        deltas[fold_id] = (
            fold_scores["behavioral_with_oral_v1"]["correct"]
            - fold_scores["behavioral_no_oral"]["correct"]
        )
    aggregate_delta = (
        int(aggregate.get("behavioral_with_oral_v1", {}).get("correct", 0))
        - int(aggregate.get("behavioral_no_oral", {}).get("correct", 0))
    )
    return {
        "aggregate": dict(sorted(aggregate.items())),
        "aggregate_delta_with_oral_vs_no_oral": aggregate_delta,
        "fold_deltas_with_oral_vs_no_oral": deltas,
        "folds": by_fold,
        "promotion_guard": {
            "rule": "oral features must improve aggregate and avoid negative transfer on every fold before promotion",
            "passed": aggregate_delta > 0 and all(delta >= 0 for delta in deltas.values()),
        },
    }


def render_markdown(summary: dict, title: str) -> str:
    lines = [f"# {title}", "", "## Aggregate", ""]
    for candidate, score in summary["aggregate"].items():
        lines.append(f"- `{candidate}`: {score['correct']}/{score['total']} ({score['accuracy']:.2%})")
    lines.extend(
        [
            "",
            f"- Aggregate delta with oral features: {summary['aggregate_delta_with_oral_vs_no_oral']:+d}",
            f"- Promotion guard passed: {str(summary['promotion_guard']['passed']).lower()}",
            "",
            "## Fold Deltas",
            "",
        ]
    )
    for fold_id, delta in summary["fold_deltas_with_oral_vs_no_oral"].items():
        lines.append(f"- `{fold_id}`: {delta:+d}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run fold-level oral argument feature probe.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--case-features", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--title", default="Oral Argument Feature Probe")
    args = parser.parse_args()

    summary = run_probe(args.fold_dir, args.case_features, args.output_dir)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary, args.title), encoding="utf-8")
    print(json.dumps({"summary": str(args.summary_output), "markdown": str(args.markdown_output)}, indent=2))


if __name__ == "__main__":
    main()
