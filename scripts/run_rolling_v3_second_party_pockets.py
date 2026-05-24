#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl
from scotus_sim.justice_dates import cohort_label, parse_date, years_on_court
from scotus_sim.profiles import get_profiles


SCDB_FEATURES = [
    "certReason",
    "issue",
    "issueArea",
    "jurisdiction",
    "caseOrigin",
    "caseSource",
    "lcDisposition",
    "lcDispositionDirection",
    "petitioner",
    "respondent",
]


def fold_year(fold_id: str) -> int:
    return int(fold_id.rsplit("_", 1)[-1])


def actual_votes(case: dict) -> dict[str, str]:
    votes = case.get("actual_votes", {})
    return votes if isinstance(votes, dict) else {}


def clean(value: object) -> str:
    return str(value or "").strip().lower().replace(" ", "_")


def rule_keys(case: dict, justice_slug: str) -> list[str]:
    scdb = case.get("scdb", {})
    if not isinstance(scdb, dict):
        scdb = {}
    keys = [f"justice={justice_slug}"]
    for field in SCDB_FEATURES:
        value = clean(scdb.get(field))
        if value:
            keys.append(f"scdb_{field}={value}")
            keys.append(f"justice={justice_slug}|scdb_{field}={value}")
    issue = clean(scdb.get("issue"))
    issue_area = clean(scdb.get("issueArea"))
    case_source = clean(scdb.get("caseSource"))
    lc_direction = clean(scdb.get("lcDispositionDirection"))
    if issue and case_source:
        keys.append(f"scdb_issue={issue}|caseSource={case_source}")
    if issue_area and lc_direction:
        keys.append(f"scdb_issueArea={issue_area}|lcDispositionDirection={lc_direction}")
        keys.append(f"justice={justice_slug}|scdb_issueArea={issue_area}|lcDispositionDirection={lc_direction}")
    return keys


def build_rule_stats(cases: list[dict]) -> dict[str, dict[str, int]]:
    stats: dict[str, dict[str, int]] = defaultdict(lambda: {"second_party": 0, "total": 0})
    for case in cases:
        for justice_slug, vote in actual_votes(case).items():
            if vote not in {"first_party", "second_party"}:
                continue
            for key in rule_keys(case, justice_slug):
                stats[key]["total"] += 1
                if vote == "second_party":
                    stats[key]["second_party"] += 1
    return dict(stats)


def eligible_rule(
    stats: dict[str, int],
    *,
    min_support: int,
    min_second_party_rate: float,
    min_net_gain: int,
) -> dict | None:
    total = int(stats["total"])
    second_party = int(stats["second_party"])
    first_party = total - second_party
    net_gain_vs_always_first = second_party - first_party
    second_party_rate = second_party / total if total else 0.0
    if total < min_support or second_party_rate < min_second_party_rate or net_gain_vs_always_first < min_net_gain:
        return None
    return {
        "first_party": first_party,
        "net_gain_vs_always_first": net_gain_vs_always_first,
        "second_party": second_party,
        "second_party_rate": second_party_rate,
        "support": total,
    }


def choose_second_party_rule(
    case: dict,
    justice_slug: str,
    stats: dict[str, dict[str, int]],
    *,
    min_support: int,
    min_second_party_rate: float,
    min_net_gain: int,
) -> dict | None:
    choices = []
    for key in rule_keys(case, justice_slug):
        rule = eligible_rule(
            stats.get(key, {"second_party": 0, "total": 0}),
            min_support=min_support,
            min_second_party_rate=min_second_party_rate,
            min_net_gain=min_net_gain,
        )
        if rule is None:
            continue
        choices.append((rule["net_gain_vs_always_first"], rule["second_party_rate"], rule["support"], key, rule))
    if not choices:
        return None
    choices.sort(reverse=True)
    _net, _rate, _support, key, rule = choices[0]
    return {"rule_key": key, **rule}


def prediction_row(case: dict, justice_slug: str, predicted_vote: str, rule: dict | None, fold_id: str) -> dict:
    as_of = parse_date(case.get("decision_date", ""))
    actual_vote = actual_votes(case).get(justice_slug, "unknown")
    probability = 0.0 if predicted_vote == "second_party" else 1.0
    return {
        "actual_vote": actual_vote,
        "case_id": case["case_id"],
        "case_name": case.get("case_name", ""),
        "cohort": cohort_label(justice_slug, as_of) if as_of is not None else "unknown",
        "confidence": 1.0 if rule is None else max(rule["second_party_rate"], 1.0 - rule["second_party_rate"]),
        "correct": predicted_vote == actual_vote,
        "decision_date": case.get("decision_date", ""),
        "issue_tags": case.get("issue_tags", []),
        "justice": get_profiles({justice_slug})[0].name,
        "justice_slug": justice_slug,
        "model": "rolling_v3_second_party_pockets",
        "predicted_vote": predicted_vote,
        "probability_first_party": probability,
        "response": "SIMULATED EDUCATIONAL OUTPUT: predecision SCDB pocket baseline.",
        "retrieved_count": 0,
        "retrieved_sources": [],
        "second_party_pocket": {
            "fold_id": fold_id,
            "null_default": "always_first_party",
            "rule": rule,
        },
        "years_on_court": years_on_court(justice_slug, as_of) if as_of is not None else None,
    }


def predict_fold(
    train_cases: list[dict],
    test_cases: list[dict],
    *,
    fold_id: str,
    min_support: int,
    min_second_party_rate: float,
    min_net_gain: int,
) -> tuple[list[dict], dict]:
    stats = build_rule_stats(train_cases)
    rows = []
    switch_count = 0
    rule_counts: dict[str, int] = defaultdict(int)
    for case in test_cases:
        for justice_slug in case.get("participating_justices", []):
            rule = choose_second_party_rule(
                case,
                justice_slug,
                stats,
                min_support=min_support,
                min_second_party_rate=min_second_party_rate,
                min_net_gain=min_net_gain,
            )
            predicted_vote = "second_party" if rule else "first_party"
            if rule:
                switch_count += 1
                rule_counts[rule["rule_key"]] += 1
            rows.append(prediction_row(case, justice_slug, predicted_vote, rule, fold_id))
    return rows, {"rule_counts": dict(sorted(rule_counts.items())), "switch_count": switch_count}


def summarize(fold_summaries: list[dict], baseline_summary: dict) -> dict:
    aggregate = {"correct": 0, "total": 0}
    fold_deltas = {}
    for fold in fold_summaries:
        score = fold["score"]
        aggregate["correct"] += score["correct"]
        aggregate["total"] += score["total"]
        null_correct = baseline_summary["folds"][fold["fold_id"]]["always_first_party"]["correct"]
        fold_deltas[fold["fold_id"]] = score["correct"] - null_correct
    aggregate["accuracy"] = aggregate["correct"] / aggregate["total"] if aggregate["total"] else None
    return {
        "aggregate": aggregate,
        "fold_deltas_vs_always_first": fold_deltas,
        "folds": fold_summaries,
        "promotion_guard": {
            "null_model": "always_first_party",
            "passed": bool(fold_deltas) and all(delta > 0 for delta in fold_deltas.values()),
            "rule": "candidate must beat always_first_party by at least one vote on every V3 rolling fold",
        },
    }


def render_markdown(summary: dict) -> str:
    aggregate = summary["aggregate"]
    lines = [
        "# Rolling Benchmark V3 Second-Party Pocket Results",
        "",
        "Null-default pocket model using only prior-year SCDB predecision feature labels.",
        "The model predicts second-party only when a historical feature pocket clears support, rate, and net-gain gates.",
        "",
        "## Aggregate Score",
        "",
        f"- `second_party_pockets`: {aggregate['correct']}/{aggregate['total']} ({aggregate['accuracy']:.2%})",
        "",
        "## Fold Results",
        "",
    ]
    for fold in summary["folds"]:
        score = fold["score"]
        delta = summary["fold_deltas_vs_always_first"][fold["fold_id"]]
        lines.append(
            f"- `{fold['fold_id']}`: {score['correct']}/{score['total']} ({score['accuracy']:.2%}), "
            f"delta {delta:+d}, switches {fold['switch_count']}"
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
    parser = argparse.ArgumentParser(description="Run V3 second-party pocket baseline.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--baseline-summary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--min-support", type=int, default=20)
    parser.add_argument("--min-second-party-rate", type=float, default=0.62)
    parser.add_argument("--min-net-gain", type=int, default=5)
    args = parser.parse_args()

    baseline_summary = json.loads(args.baseline_summary.read_text(encoding="utf-8"))
    fold_summaries = []
    test_paths = sorted(args.fold_dir.glob("rolling_year_*_test.jsonl"), key=lambda path: fold_year(path.name.removesuffix("_test.jsonl")))
    for test_path in test_paths:
        fold_id = test_path.name.removesuffix("_test.jsonl")
        train_path = args.fold_dir / f"{fold_id}_train.jsonl"
        rows, fold_info = predict_fold(
            read_jsonl(train_path),
            read_jsonl(test_path),
            fold_id=fold_id,
            min_support=args.min_support,
            min_second_party_rate=args.min_second_party_rate,
            min_net_gain=args.min_net_gain,
        )
        prediction_path = args.output_dir / "predictions" / f"{fold_id}_second_party_pockets.jsonl"
        score_path = args.output_dir / "scores" / f"{fold_id}_second_party_pockets.json"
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
