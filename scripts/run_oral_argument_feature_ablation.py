#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from scotus_sim.evaluation import read_jsonl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_oral_argument_feature_probe import render_markdown, run_probe


FAMILIES = {
    "availability_volume": {
        "oral_argument_available",
        "oral_argument_count_bucket",
        "oral_argument_text_volume_bucket",
        "uses_official_oral_argument_transcript",
        "uses_predecision_oral_argument_filter",
    },
    "advocate_turns": {
        "oral_argument_advocate_turn_bucket",
    },
    "justice_questions": {
        "oral_argument_total_question_bucket",
    },
    "bloc_questions": {
        "oral_argument_conservative_question_count_bucket",
        "oral_argument_liberal_question_count_bucket",
    },
    "skepticism": {
        "oral_argument_skepticism_term_bucket",
    },
}


def feature_family(key: str) -> str | None:
    for family, exact_keys in FAMILIES.items():
        if key in exact_keys:
            return family
    if key.endswith("_question_bucket") and key.startswith("oral_argument_"):
        return "justice_questions"
    if key.endswith("_turn_bucket") and key.startswith("oral_argument_"):
        return "justice_turns"
    return None


def filter_features(row: dict, families: set[str]) -> dict:
    features = row.get("features", {})
    filtered = {
        key: value
        for key, value in features.items()
        if feature_family(key) in families
    }
    out = dict(row)
    out["features"] = filtered
    out["feature_schema"] = "oral_argument_features_v1_ablation_" + "__".join(sorted(families))
    return out


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def build_ablation_maps(feature_map: Path, output_dir: Path) -> dict[str, Path]:
    rows = read_jsonl(feature_map)
    candidates = {
        "availability_volume": {"availability_volume"},
        "questions_only": {"justice_questions", "bloc_questions"},
        "turns_only": {"justice_turns", "advocate_turns"},
        "skepticism_only": {"skepticism"},
        "questions_plus_skepticism": {"justice_questions", "bloc_questions", "skepticism"},
        "volume_plus_questions": {"availability_volume", "justice_questions", "bloc_questions"},
        "all_without_skepticism": {
            "availability_volume",
            "advocate_turns",
            "justice_questions",
            "bloc_questions",
            "justice_turns",
        },
    }
    outputs = {}
    for name, families in candidates.items():
        path = output_dir / "feature_maps" / f"{name}.jsonl"
        write_jsonl(path, [filter_features(row, families) for row in rows])
        outputs[name] = path
    return outputs


def summarize_ablation(results: dict[str, dict]) -> dict:
    ranked = sorted(
        results.items(),
        key=lambda item: (-item[1]["aggregate_delta_with_oral_vs_no_oral"], item[0]),
    )
    return {
        "candidates": results,
        "top_results": [
            {
                "candidate": name,
                "delta": summary["aggregate_delta_with_oral_vs_no_oral"],
                "guard_passed": summary["promotion_guard"]["passed"],
                "fold_deltas": summary["fold_deltas_with_oral_vs_no_oral"],
            }
            for name, summary in ranked
        ],
    }


def render_summary(summary: dict, title: str) -> str:
    lines = [f"# {title}", "", "## Top Results", ""]
    for row in summary["top_results"]:
        lines.append(
            f"- `{row['candidate']}`: delta {row['delta']:+d}, "
            f"guard {str(row['guard_passed']).lower()}, folds {row['fold_deltas']}"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run oral argument feature-family ablations.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--case-features", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--title", default="Oral Argument Feature Ablation")
    args = parser.parse_args()

    feature_maps = build_ablation_maps(args.case_features, args.output_dir)
    results = {}
    for candidate, feature_map in feature_maps.items():
        probe_dir = args.output_dir / "probes" / candidate
        summary = run_probe(args.fold_dir, feature_map, probe_dir)
        results[candidate] = summary
        (probe_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
        (probe_dir / "summary.md").write_text(render_markdown(summary, f"{args.title}: {candidate}"), encoding="utf-8")
    summary = summarize_ablation(results)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.write_text(render_summary(summary, args.title), encoding="utf-8")
    print(json.dumps({"summary": str(args.summary_output), "markdown": str(args.markdown_output)}, indent=2))


if __name__ == "__main__":
    main()
