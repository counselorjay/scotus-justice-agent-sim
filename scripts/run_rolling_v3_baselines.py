#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from argparse import Namespace
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, write_jsonl
from scotus_sim.statistical_baselines import run_temporal_baseline, score_predictions

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_scdb_features import STRICT_PREDECISION_FIELDS, features_from_scdb


BASELINE_STRATEGIES = [
    "always_first_party",
    "always_second_party",
    "global_prior",
    "justice_prior",
    "behavioral_interactions",
]

SCDB_STRICT_MODEL = "behavioral_scdb_strict"


def fold_id_from_path(path: Path) -> str:
    name = path.name
    if not name.endswith("_test.jsonl"):
        raise ValueError(f"Expected a *_test.jsonl fold file: {path}")
    return name.removesuffix("_test.jsonl")


def build_case_feature_rows(cases: list[dict]) -> list[dict]:
    rows = []
    for case in cases:
        scdb_row = case.get("scdb", {})
        features = features_from_scdb(scdb_row, include_issue_fields=False) if isinstance(scdb_row, dict) else {}
        rows.append(
            {
                "case_id": case["case_id"],
                "case_name": case.get("case_name", ""),
                "feature_schema": "scdb_features_v1_strict_from_v3_rows",
                "features": features,
                "notes": {
                    "source": "SCDB fields carried on Rolling Benchmark V3 rows",
                    "warning": "Use only as predeclared pre-decision features; vote/outcome labels remain evaluation-only.",
                },
            }
        )
    return rows


def run_model(
    *,
    fold_id: str,
    model_name: str,
    train_path: Path,
    test_path: Path,
    output_dir: Path,
    feature_path: Path | None = None,
) -> dict:
    predictions_path = output_dir / "predictions" / f"{fold_id}_{model_name}.jsonl"
    score_path = output_dir / "scores" / f"{fold_id}_{model_name}.json"
    strategy = "behavioral_interactions" if model_name == SCDB_STRICT_MODEL else model_name
    args = Namespace(
        case_feature_key=list(STRICT_PREDECISION_FIELDS) if model_name == SCDB_STRICT_MODEL else [],
        case_feature_weight=0.7,
        case_features=feature_path,
        cases=test_path,
        justice_case_feature_weight=1.2,
        output=predictions_path,
        score_output=score_path,
        strategy=strategy,
        training_cases=[train_path],
    )
    rows = run_temporal_baseline(args)
    score = score_predictions(rows)
    score_path.parent.mkdir(parents=True, exist_ok=True)
    score_path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
    overall = score["overall"]
    return {
        "accuracy": overall["accuracy"],
        "correct": overall["correct"],
        "fold_id": fold_id,
        "model": model_name,
        "predictions": str(predictions_path),
        "score": str(score_path),
        "total": overall["total"],
    }


def summarize_results(results: list[dict], null_model: str = "always_first_party") -> dict:
    by_fold: dict[str, dict[str, dict]] = {}
    model_totals: dict[str, dict[str, float]] = {}
    for row in results:
        by_fold.setdefault(row["fold_id"], {})[row["model"]] = row
        total = model_totals.setdefault(row["model"], {"correct": 0.0, "total": 0.0})
        total["correct"] += row["correct"]
        total["total"] += row["total"]

    aggregate = {}
    for model, totals in sorted(model_totals.items()):
        total = int(totals["total"])
        correct = int(totals["correct"])
        aggregate[model] = {
            "accuracy": correct / total if total else None,
            "correct": correct,
            "total": total,
        }

    fold_deltas = {}
    robust_null_beaters = []
    for model in sorted(model_totals):
        if model == null_model:
            continue
        deltas = {}
        beats_all = True
        for fold_id, fold_rows in sorted(by_fold.items()):
            null_correct = fold_rows[null_model]["correct"]
            model_correct = fold_rows[model]["correct"]
            delta = model_correct - null_correct
            deltas[fold_id] = delta
            if delta <= 0:
                beats_all = False
        fold_deltas[model] = deltas
        if beats_all:
            robust_null_beaters.append(model)

    return {
        "aggregate": aggregate,
        "fold_deltas_vs_always_first": fold_deltas,
        "folds": by_fold,
        "promotion_guard": {
            "null_model": null_model,
            "rule": "candidate must beat always_first_party by at least one vote on every V3 rolling fold",
            "robust_null_beaters": robust_null_beaters,
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# Rolling Benchmark V3 Baseline Results",
        "",
        "Predeclared V3 baseline pass over the SCDB current-justice vote-side rolling benchmark.",
        "All training rows precede the test fold decision year. SCDB vote and outcome labels are evaluation-only.",
        "",
        "## Aggregate Scores",
        "",
    ]
    for model, score in summary["aggregate"].items():
        lines.append(f"- `{model}`: {score['correct']}/{score['total']} ({score['accuracy']:.2%})")
    lines.extend(["", "## Fold Deltas Vs Always First", ""])
    for model, deltas in summary["fold_deltas_vs_always_first"].items():
        delta_text = ", ".join(f"{fold}: {delta:+d}" for fold, delta in sorted(deltas.items()))
        lines.append(f"- `{model}`: {delta_text}")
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
    parser = argparse.ArgumentParser(description="Run leakage-safe baselines on Rolling Benchmark V3 folds.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    args = parser.parse_args()

    test_paths = sorted(args.fold_dir.glob("rolling_year_*_test.jsonl"))
    if not test_paths:
        raise ValueError(f"No V3 test folds found in {args.fold_dir}")

    all_cases = []
    for path in sorted(args.fold_dir.glob("rolling_year_*.jsonl")):
        all_cases.extend(read_jsonl(path))
    feature_path = args.output_dir / "features" / "scdb_strict_v3_case_features.jsonl"
    write_jsonl(feature_path, build_case_feature_rows(all_cases))

    results = []
    for test_path in test_paths:
        fold_id = fold_id_from_path(test_path)
        train_path = args.fold_dir / f"{fold_id}_train.jsonl"
        if not train_path.exists():
            raise FileNotFoundError(f"Missing train fold for {fold_id}: {train_path}")
        for model_name in [*BASELINE_STRATEGIES, SCDB_STRICT_MODEL]:
            results.append(
                run_model(
                    fold_id=fold_id,
                    model_name=model_name,
                    train_path=train_path,
                    test_path=test_path,
                    output_dir=args.output_dir,
                    feature_path=feature_path if model_name == SCDB_STRICT_MODEL else None,
                )
            )

    summary = summarize_results(results)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps({"markdown": str(args.markdown_output), "summary": str(args.summary_output)}, indent=2))


if __name__ == "__main__":
    main()
