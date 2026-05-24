#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from itertools import product
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_rolling_v3_calibrated_pockets import predict_fold
from run_rolling_v3_second_party_pockets import fold_year, summarize


GRID = {
    "max_negative_years": [0, 1],
    "min_net_gain": [5, 8],
    "min_positive_years": [2, 3],
    "min_second_party_rate": [0.62, 0.68],
    "min_support": [20, 30],
    "min_year_support": [4],
}


def grid_configs() -> list[dict]:
    keys = sorted(GRID)
    return [dict(zip(keys, values, strict=True)) for values in product(*(GRID[key] for key in keys))]


def config_id(config: dict) -> str:
    parts = []
    for key in sorted(config):
        value = config[key]
        if isinstance(value, float):
            text = str(value).replace(".", "p")
        else:
            text = str(value)
        parts.append(f"{key}-{text}")
    return "__".join(parts)


def namespace_for_config(config: dict) -> argparse.Namespace:
    return argparse.Namespace(**config)


def score_config(
    config: dict,
    *,
    fold_dir: Path,
    baseline_summary: dict,
    output_dir: Path,
    write_predictions: bool,
) -> dict:
    fold_summaries = []
    config_name = config_id(config)
    test_paths = sorted(
        fold_dir.glob("rolling_year_*_test.jsonl"),
        key=lambda path: fold_year(path.name.removesuffix("_test.jsonl")),
    )
    args = namespace_for_config(config)
    for test_path in test_paths:
        fold_id = test_path.name.removesuffix("_test.jsonl")
        train_path = fold_dir / f"{fold_id}_train.jsonl"
        rows, fold_info = predict_fold(read_jsonl(train_path), read_jsonl(test_path), fold_id=fold_id, args=args)
        score = score_predictions(rows)
        fold_record = {
            "fold_id": fold_id,
            "score": score["overall"],
            **fold_info,
        }
        if write_predictions:
            prediction_path = output_dir / "predictions" / config_name / f"{fold_id}_calibrated_grid.jsonl"
            score_path = output_dir / "scores" / config_name / f"{fold_id}_calibrated_grid.json"
            write_jsonl(prediction_path, rows)
            score_path.parent.mkdir(parents=True, exist_ok=True)
            score_path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
            fold_record.update({"predictions": str(prediction_path), "score_path": str(score_path)})
        fold_summaries.append(fold_record)
    summary = summarize(fold_summaries, baseline_summary)
    return {
        "aggregate": summary["aggregate"],
        "config": config,
        "config_id": config_name,
        "fold_deltas_vs_always_first": summary["fold_deltas_vs_always_first"],
        "folds": summary["folds"],
        "promotion_guard": summary["promotion_guard"],
        "switch_count_total": sum(fold["switch_count"] for fold in summary["folds"]),
    }


def summarize_grid(results: list[dict], baseline_summary: dict) -> dict:
    always_first = baseline_summary["aggregate"]["always_first_party"]
    for result in results:
        result["delta_vs_always_first"] = int(result["aggregate"]["correct"]) - int(always_first["correct"])
        result["min_fold_delta_vs_always_first"] = min(result["fold_deltas_vs_always_first"].values())
    ranked = sorted(
        results,
        key=lambda row: (
            -int(row["aggregate"]["correct"]),
            -int(row["min_fold_delta_vs_always_first"]),
            int(row["switch_count_total"]),
            row["config_id"],
        ),
    )
    robust = [row for row in ranked if row["promotion_guard"]["passed"]]
    return {
        "always_first": always_first,
        "grid_size": len(results),
        "promotion_note": "Grid audit only. Do not promote a V3-selected threshold set without fresh validation.",
        "robust_guard_passers": robust,
        "top_results": ranked[:10],
    }


def render_markdown(summary: dict) -> str:
    null = summary["always_first"]
    lines = [
        "# Rolling Benchmark V3 Calibration Grid Results",
        "",
        "Predeclared grid audit for calibrated second-party pockets.",
        "This is an exploration of the model family, not a promotion decision.",
        "",
        f"- Grid size: {summary['grid_size']}",
        f"- Always-first reference: {null['correct']}/{null['total']} ({null['accuracy']:.2%})",
        f"- Robust guard passers: {len(summary['robust_guard_passers'])}",
        "",
        "## Top Results",
        "",
    ]
    for result in summary["top_results"]:
        aggregate = result["aggregate"]
        lines.append(
            f"- `{result['config_id']}`: {aggregate['correct']}/{aggregate['total']} "
            f"({aggregate['accuracy']:.2%}), delta {result['delta_vs_always_first']:+d}, "
            f"min fold delta {result['min_fold_delta_vs_always_first']:+d}, switches {result['switch_count_total']}"
        )
    lines.extend(
        [
            "",
            "## Guard",
            "",
            f"- {summary['promotion_note']}",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a predeclared calibration grid over V3 calibrated pockets.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--baseline-summary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--write-predictions", action="store_true")
    args = parser.parse_args()

    baseline_summary = json.loads(args.baseline_summary.read_text(encoding="utf-8"))
    results = [
        score_config(
            config,
            fold_dir=args.fold_dir,
            baseline_summary=baseline_summary,
            output_dir=args.output_dir,
            write_predictions=args.write_predictions,
        )
        for config in grid_configs()
    ]
    summary = summarize_grid(results, baseline_summary)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps({"grid_size": summary["grid_size"], "markdown": str(args.markdown_output), "summary": str(args.summary_output)}, indent=2))


if __name__ == "__main__":
    main()
