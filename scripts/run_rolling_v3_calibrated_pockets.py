#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_rolling_v3_second_party_pockets import (
    actual_votes,
    choose_second_party_rule,
    fold_year,
    prediction_row,
    rule_keys,
    summarize,
)


def decision_year(case: dict) -> str:
    value = str(case.get("decision_date") or "")
    return value[:4] if len(value) >= 4 else "unknown"


def build_rule_stats_by_year(cases: list[dict]) -> dict[str, dict[str, dict[str, int]]]:
    stats: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(lambda: {"second_party": 0, "total": 0}))
    for case in cases:
        year = decision_year(case)
        if year == "unknown":
            continue
        for justice_slug, vote in actual_votes(case).items():
            if vote not in {"first_party", "second_party"}:
                continue
            for key in rule_keys(case, justice_slug):
                stats[key][year]["total"] += 1
                if vote == "second_party":
                    stats[key][year]["second_party"] += 1
    return {key: dict(value) for key, value in stats.items()}


def year_calibration(
    rule_year_stats: dict[str, dict[str, int]],
    *,
    min_year_support: int,
) -> dict:
    positive_years = 0
    negative_years = 0
    eligible_years = 0
    yearly_net = {}
    for year, stats in sorted(rule_year_stats.items()):
        total = int(stats["total"])
        if total < min_year_support:
            continue
        second_party = int(stats["second_party"])
        net = second_party - (total - second_party)
        eligible_years += 1
        yearly_net[year] = net
        if net > 0:
            positive_years += 1
        elif net < 0:
            negative_years += 1
    return {
        "eligible_years": eligible_years,
        "negative_years": negative_years,
        "positive_years": positive_years,
        "yearly_net": yearly_net,
    }


def eligible_calibrated_rules(
    cases: list[dict],
    *,
    min_support: int,
    min_second_party_rate: float,
    min_net_gain: int,
    min_positive_years: int,
    max_negative_years: int,
    min_year_support: int,
) -> dict[str, dict]:
    total_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"second_party": 0, "total": 0})
    for case in cases:
        for justice_slug, vote in actual_votes(case).items():
            if vote not in {"first_party", "second_party"}:
                continue
            for key in rule_keys(case, justice_slug):
                total_stats[key]["total"] += 1
                if vote == "second_party":
                    total_stats[key]["second_party"] += 1

    by_year = build_rule_stats_by_year(cases)
    eligible = {}
    for key, stats in total_stats.items():
        total = int(stats["total"])
        second_party = int(stats["second_party"])
        first_party = total - second_party
        net_gain = second_party - first_party
        rate = second_party / total if total else 0.0
        if total < min_support or rate < min_second_party_rate or net_gain < min_net_gain:
            continue
        calibration = year_calibration(by_year.get(key, {}), min_year_support=min_year_support)
        if calibration["positive_years"] < min_positive_years:
            continue
        if calibration["negative_years"] > max_negative_years:
            continue
        eligible[key] = {
            "first_party": first_party,
            "net_gain_vs_always_first": net_gain,
            "second_party": second_party,
            "second_party_rate": rate,
            "support": total,
            "year_calibration": calibration,
        }
    return eligible


def predict_fold(
    train_cases: list[dict],
    test_cases: list[dict],
    *,
    fold_id: str,
    args: argparse.Namespace,
) -> tuple[list[dict], dict]:
    eligible = eligible_calibrated_rules(
        train_cases,
        min_support=args.min_support,
        min_second_party_rate=args.min_second_party_rate,
        min_net_gain=args.min_net_gain,
        min_positive_years=args.min_positive_years,
        max_negative_years=args.max_negative_years,
        min_year_support=args.min_year_support,
    )
    rows = []
    switch_count = 0
    rule_counts: dict[str, int] = defaultdict(int)
    for case in test_cases:
        for justice_slug in case.get("participating_justices", []):
            rule = choose_second_party_rule(
                case,
                justice_slug,
                {key: {"second_party": value["second_party"], "total": value["support"]} for key, value in eligible.items()},
                min_support=args.min_support,
                min_second_party_rate=args.min_second_party_rate,
                min_net_gain=args.min_net_gain,
            )
            if rule is not None and rule["rule_key"] in eligible:
                rule = dict(eligible[rule["rule_key"]], rule_key=rule["rule_key"])
            predicted_vote = "second_party" if rule else "first_party"
            if rule:
                switch_count += 1
                rule_counts[rule["rule_key"]] += 1
            rows.append(prediction_row(case, justice_slug, predicted_vote, rule, fold_id))
    return rows, {
        "eligible_rule_count": len(eligible),
        "rule_counts": dict(sorted(rule_counts.items())),
        "switch_count": switch_count,
    }


def render_markdown(summary: dict) -> str:
    aggregate = summary["aggregate"]
    lines = [
        "# Rolling Benchmark V3 Calibrated Pocket Results",
        "",
        "Null-default second-party pocket model with prior-year stability calibration.",
        "A pocket must clear aggregate support/rate/net gates and show positive net performance across prior decision years before switching.",
        "",
        "## Aggregate Score",
        "",
        f"- `calibrated_pockets`: {aggregate['correct']}/{aggregate['total']} ({aggregate['accuracy']:.2%})",
        "",
        "## Fold Results",
        "",
    ]
    for fold in summary["folds"]:
        score = fold["score"]
        delta = summary["fold_deltas_vs_always_first"][fold["fold_id"]]
        lines.append(
            f"- `{fold['fold_id']}`: {score['correct']}/{score['total']} ({score['accuracy']:.2%}), "
            f"delta {delta:+d}, switches {fold['switch_count']}, eligible rules {fold['eligible_rule_count']}"
        )
    guard = summary["promotion_guard"]
    lines.extend(
        [
            "",
            "## Promotion Guard",
            "",
            f"- Rule: {guard['rule']}.",
            f"- Passed: {str(guard['passed']).lower()}.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run V3 calibrated second-party pocket baseline.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--baseline-summary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--min-support", type=int, default=20)
    parser.add_argument("--min-second-party-rate", type=float, default=0.62)
    parser.add_argument("--min-net-gain", type=int, default=5)
    parser.add_argument("--min-positive-years", type=int, default=2)
    parser.add_argument("--max-negative-years", type=int, default=0)
    parser.add_argument("--min-year-support", type=int, default=4)
    args = parser.parse_args()

    baseline_summary = json.loads(args.baseline_summary.read_text(encoding="utf-8"))
    fold_summaries = []
    test_paths = sorted(
        args.fold_dir.glob("rolling_year_*_test.jsonl"),
        key=lambda path: fold_year(path.name.removesuffix("_test.jsonl")),
    )
    for test_path in test_paths:
        fold_id = test_path.name.removesuffix("_test.jsonl")
        train_path = args.fold_dir / f"{fold_id}_train.jsonl"
        rows, fold_info = predict_fold(read_jsonl(train_path), read_jsonl(test_path), fold_id=fold_id, args=args)
        prediction_path = args.output_dir / "predictions" / f"{fold_id}_calibrated_pockets.jsonl"
        score_path = args.output_dir / "scores" / f"{fold_id}_calibrated_pockets.json"
        write_jsonl(prediction_path, rows)
        score = score_predictions(rows)
        score_path.parent.mkdir(parents=True, exist_ok=True)
        score_path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
        fold_summaries.append(
            {
                "fold_id": fold_id,
                "predictions": str(prediction_path),
                "score": score["overall"],
                "score_path": str(score_path),
                **fold_info,
            }
        )
    summary = summarize(fold_summaries, baseline_summary)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps({"markdown": str(args.markdown_output), "summary": str(args.summary_output)}, indent=2))


if __name__ == "__main__":
    main()
