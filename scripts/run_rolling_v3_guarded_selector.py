#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl


BASELINE_CANDIDATES = ["behavioral_interactions", "behavioral_scdb_strict"]
STRUCTURED_CANDIDATES = [
    "case_both_only",
    "case_global_only",
    "case_interaction_only",
    "full",
    "issue_only",
    "justice_issue_only",
    "justice_lower_only",
    "justice_only",
    "lower_only",
    "no_case_features",
]


def fold_year(fold_id: str) -> int:
    return int(fold_id.rsplit("_", 1)[-1])


def row_key(row: dict) -> tuple[str, str]:
    return (row["case_id"], row["justice_slug"])


def candidate_prediction_path(args: argparse.Namespace, fold_id: str, candidate: str) -> Path:
    if candidate in BASELINE_CANDIDATES:
        return args.baseline_prediction_dir / f"{fold_id}_{candidate}.jsonl"
    return args.structured_prediction_dir / f"{fold_id}_{candidate}.jsonl"


def load_rows_by_key(path: Path) -> dict[tuple[str, str], dict]:
    return {row_key(row): row for row in read_jsonl(path)}


def opportunity_rule_keys(candidate: str, row: dict) -> list[str]:
    keys = [f"candidate={candidate}"]
    justice = str(row.get("justice_slug") or "").strip()
    if justice:
        keys.append(f"candidate={candidate}|justice={justice}")
    confidence = float(row.get("confidence") or 0.5)
    if confidence >= 0.65:
        keys.append(f"candidate={candidate}|confidence>=0.65")
    if confidence >= 0.75:
        keys.append(f"candidate={candidate}|confidence>=0.75")
    for issue in row.get("issue_tags", []):
        issue_text = str(issue).strip().lower()
        if not issue_text:
            continue
        keys.append(f"candidate={candidate}|issue={issue_text}")
        if justice:
            keys.append(f"candidate={candidate}|justice={justice}|issue={issue_text}")
    return keys


def collect_history(
    fold_ids: list[str],
    *,
    target_fold_id: str,
    args: argparse.Namespace,
    candidates: list[str],
) -> dict[str, dict[str, float]]:
    target_year = fold_year(target_fold_id)
    stats: dict[str, dict[str, float]] = defaultdict(lambda: {"benefit": 0.0, "harm": 0.0, "support": 0.0})
    for fold_id in fold_ids:
        if fold_year(fold_id) >= target_year:
            continue
        null_rows = load_rows_by_key(args.baseline_prediction_dir / f"{fold_id}_always_first_party.jsonl")
        for candidate in candidates:
            candidate_path = candidate_prediction_path(args, fold_id, candidate)
            if not candidate_path.exists():
                continue
            candidate_rows = load_rows_by_key(candidate_path)
            for key in sorted(set(null_rows) & set(candidate_rows)):
                null = null_rows[key]
                row = candidate_rows[key]
                if row.get("predicted_vote") == null.get("predicted_vote"):
                    continue
                candidate_correct = row.get("predicted_vote") == row.get("actual_vote")
                null_correct = null.get("predicted_vote") == null.get("actual_vote")
                if candidate_correct == null_correct:
                    continue
                for rule_key in opportunity_rule_keys(candidate, row):
                    stats[rule_key]["support"] += 1
                    if candidate_correct and not null_correct:
                        stats[rule_key]["benefit"] += 1
                    elif null_correct and not candidate_correct:
                        stats[rule_key]["harm"] += 1
    return dict(stats)


def eligible_rule_score(rule_stats: dict[str, float], *, min_support: int, min_precision: float, min_net_gain: int) -> dict | None:
    support = int(rule_stats["support"])
    benefit = int(rule_stats["benefit"])
    harm = int(rule_stats["harm"])
    net_gain = benefit - harm
    precision = benefit / support if support else 0.0
    if support < min_support or precision < min_precision or net_gain < min_net_gain:
        return None
    return {
        "benefit": benefit,
        "harm": harm,
        "net_gain": net_gain,
        "precision": precision,
        "support": support,
    }


def choose_switch(
    candidate_rows_by_name: dict[str, dict[tuple[str, str], dict]],
    key: tuple[str, str],
    null_row: dict,
    history: dict[str, dict[str, float]],
    *,
    min_support: int,
    min_precision: float,
    min_net_gain: int,
) -> tuple[str | None, dict | None, dict | None]:
    choices = []
    for candidate, rows_by_key in candidate_rows_by_name.items():
        row = rows_by_key.get(key)
        if not row or row.get("predicted_vote") == null_row.get("predicted_vote"):
            continue
        for rule_key in opportunity_rule_keys(candidate, row):
            score = eligible_rule_score(
                history.get(rule_key, {"benefit": 0.0, "harm": 0.0, "support": 0.0}),
                min_support=min_support,
                min_precision=min_precision,
                min_net_gain=min_net_gain,
            )
            if score is None:
                continue
            choices.append((score["net_gain"], score["precision"], score["support"], candidate, rule_key, row, score))
    if not choices:
        return None, None, None
    choices.sort(reverse=True, key=lambda item: (item[0], item[1], item[2], item[3], item[4]))
    _net, _precision, _support, candidate, rule_key, row, score = choices[0]
    return candidate, row, {"rule_key": rule_key, **score}


def run_selector_for_fold(
    fold_id: str,
    fold_ids: list[str],
    *,
    args: argparse.Namespace,
    candidates: list[str],
) -> tuple[list[dict], dict]:
    null_rows = load_rows_by_key(args.baseline_prediction_dir / f"{fold_id}_always_first_party.jsonl")
    candidate_rows_by_name = {
        candidate: load_rows_by_key(candidate_prediction_path(args, fold_id, candidate))
        for candidate in candidates
        if candidate_prediction_path(args, fold_id, candidate).exists()
    }
    history = collect_history(fold_ids, target_fold_id=fold_id, args=args, candidates=candidates)
    rows = []
    switch_count = 0
    source_counts: dict[str, int] = defaultdict(int)
    for key, null_row in sorted(null_rows.items()):
        candidate, candidate_row, rule = choose_switch(
            candidate_rows_by_name,
            key,
            null_row,
            history,
            min_support=args.min_support,
            min_precision=args.min_precision,
            min_net_gain=args.min_net_gain,
        )
        if candidate_row is None:
            row = dict(null_row)
            row["selector_source_model"] = null_row.get("model")
            row["selector_rule"] = None
            source_counts["always_first_party"] += 1
        else:
            row = dict(candidate_row)
            row["selector_source_model"] = candidate
            row["selector_rule"] = rule
            row["model"] = "rolling_v3_null_default_guarded_selector"
            switch_count += 1
            source_counts[candidate] += 1
        row["correct"] = row.get("predicted_vote") == row.get("actual_vote")
        row["guarded_selector"] = {
            "fold_id": fold_id,
            "history_folds": [past_fold for past_fold in fold_ids if fold_year(past_fold) < fold_year(fold_id)],
            "min_net_gain": args.min_net_gain,
            "min_precision": args.min_precision,
            "min_support": args.min_support,
            "null_default": "always_first_party",
        }
        rows.append(row)
    score = score_predictions(rows)["overall"]
    return rows, {
        "fold_id": fold_id,
        "score": score,
        "source_counts": dict(sorted(source_counts.items())),
        "switch_count": switch_count,
    }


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
    robust = bool(fold_deltas) and all(delta > 0 for delta in fold_deltas.values())
    return {
        "aggregate": aggregate,
        "fold_deltas_vs_always_first": fold_deltas,
        "folds": fold_summaries,
        "promotion_guard": {
            "null_model": "always_first_party",
            "passed": robust,
            "rule": "selector must beat always_first_party by at least one vote on every V3 rolling fold",
        },
    }


def render_markdown(summary: dict) -> str:
    aggregate = summary["aggregate"]
    lines = [
        "# Rolling Benchmark V3 Guarded Selector Results",
        "",
        "Null-default guarded selector over earlier-fold switch opportunities.",
        "The selector starts from always-first and switches only when an earlier-fold rule passes support, precision, and net-gain gates.",
        "",
        "## Aggregate Score",
        "",
        f"- `guarded_selector`: {aggregate['correct']}/{aggregate['total']} ({aggregate['accuracy']:.2%})",
        "",
        "## Fold Results",
        "",
    ]
    for fold in summary["folds"]:
        score = fold["score"]
        delta = summary["fold_deltas_vs_always_first"][fold["fold_id"]]
        source_text = ", ".join(f"{name}: {count}" for name, count in fold["source_counts"].items())
        lines.append(
            f"- `{fold['fold_id']}`: {score['correct']}/{score['total']} ({score['accuracy']:.2%}), "
            f"delta {delta:+d}, switches {fold['switch_count']}, sources {source_text}"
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
    parser = argparse.ArgumentParser(description="Run a null-default guarded selector on Rolling Benchmark V3.")
    parser.add_argument("--baseline-prediction-dir", type=Path, required=True)
    parser.add_argument("--structured-prediction-dir", type=Path, required=True)
    parser.add_argument("--baseline-summary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--candidate", action="append", default=[])
    parser.add_argument("--min-support", type=int, default=12)
    parser.add_argument("--min-precision", type=float, default=0.68)
    parser.add_argument("--min-net-gain", type=int, default=3)
    args = parser.parse_args()

    candidates = args.candidate or [*BASELINE_CANDIDATES, *STRUCTURED_CANDIDATES]
    fold_ids = sorted(
        {
            path.name.removesuffix("_always_first_party.jsonl")
            for path in args.baseline_prediction_dir.glob("rolling_year_*_always_first_party.jsonl")
        },
        key=fold_year,
    )
    baseline_summary = json.loads(args.baseline_summary.read_text(encoding="utf-8"))
    fold_summaries = []
    for fold_id in fold_ids:
        rows, fold_summary = run_selector_for_fold(fold_id, fold_ids, args=args, candidates=candidates)
        prediction_path = args.output_dir / "predictions" / f"{fold_id}_guarded_selector.jsonl"
        score_path = args.output_dir / "scores" / f"{fold_id}_guarded_selector.json"
        write_jsonl(prediction_path, rows)
        score_path.parent.mkdir(parents=True, exist_ok=True)
        score_path.write_text(json.dumps(score_predictions(rows), indent=2, sort_keys=True), encoding="utf-8")
        fold_summary.update({"predictions": str(prediction_path), "score_path": str(score_path)})
        fold_summaries.append(fold_summary)
    summary = summarize(fold_summaries, baseline_summary)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps({"markdown": str(args.markdown_output), "summary": str(args.summary_output)}, indent=2))


if __name__ == "__main__":
    main()
