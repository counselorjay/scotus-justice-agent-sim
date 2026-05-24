from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from scotus_sim.evaluation import read_jsonl

VALID_VOTES = {"first_party", "second_party"}


def _valid_votes(case: dict) -> list[str]:
    votes = case.get("actual_votes", {})
    if not isinstance(votes, dict):
        return []
    return [vote for vote in votes.values() if vote in VALID_VOTES]


def _rate(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def summarize_split(cases: list[dict], skew_warning_threshold: float = 0.65) -> dict:
    outcome_counts: Counter[str] = Counter()
    vote_counts: Counter[str] = Counter()
    issue_tag_counts: Counter[str] = Counter()
    lower_court_counts: Counter[str] = Counter()
    decision_year_counts: Counter[str] = Counter()
    unanimity_counts: Counter[str] = Counter()
    case_vote_margins = []

    for case in cases:
        outcome = case.get("actual_outcome")
        if outcome in VALID_VOTES:
            outcome_counts[outcome] += 1
        for tag in case.get("issue_tags", []):
            issue_tag_counts[str(tag)] += 1
        lower_court = str(case.get("lower_court_history") or "unknown").strip() or "unknown"
        lower_court_counts[lower_court] += 1
        decision_date = str(case.get("decision_date") or "")
        decision_year_counts[decision_date[:4] if len(decision_date) >= 4 else "unknown"] += 1

        votes = _valid_votes(case)
        vote_counts.update(votes)
        first_votes = votes.count("first_party")
        second_votes = votes.count("second_party")
        total_votes = first_votes + second_votes
        if total_votes:
            if first_votes == total_votes or second_votes == total_votes:
                unanimity_counts["unanimous"] += 1
            elif min(first_votes, second_votes) <= 2:
                unanimity_counts["lopsided"] += 1
            else:
                unanimity_counts["contested"] += 1
            case_vote_margins.append(
                {
                    "case_id": case.get("case_id", ""),
                    "first_party_votes": first_votes,
                    "second_party_votes": second_votes,
                    "first_party_vote_rate": _rate(first_votes, total_votes),
                }
            )

    vote_total = sum(vote_counts.values())
    first_vote_rate = _rate(vote_counts["first_party"], vote_total)
    second_vote_rate = _rate(vote_counts["second_party"], vote_total)
    case_total = len(cases)
    first_case_rate = _rate(outcome_counts["first_party"], case_total)
    second_case_rate = _rate(outcome_counts["second_party"], case_total)
    warnings = []
    if max(first_vote_rate, second_vote_rate) >= skew_warning_threshold:
        warnings.append(
            "vote_side_skew: one side exceeds "
            f"{skew_warning_threshold:.0%} of justice-vote rows"
        )
    if max(first_case_rate, second_case_rate) >= skew_warning_threshold:
        warnings.append(
            "case_outcome_skew: one side exceeds "
            f"{skew_warning_threshold:.0%} of case outcomes"
        )

    return {
        "case_count": case_total,
        "case_vote_margins": case_vote_margins,
        "decision_year_counts": dict(sorted(decision_year_counts.items())),
        "issue_tag_counts": dict(issue_tag_counts.most_common()),
        "lower_court_counts": dict(lower_court_counts.most_common()),
        "null_baselines": {
            "always_first_party": {
                "accuracy": first_vote_rate,
                "correct": vote_counts["first_party"],
                "total": vote_total,
            },
            "always_second_party": {
                "accuracy": second_vote_rate,
                "correct": vote_counts["second_party"],
                "total": vote_total,
            },
        },
        "outcome_counts": dict(outcome_counts),
        "outcome_rates": {
            "first_party": first_case_rate,
            "second_party": second_case_rate,
        },
        "unanimity_counts": dict(unanimity_counts),
        "vote_counts": dict(vote_counts),
        "vote_rates": {
            "first_party": first_vote_rate,
            "second_party": second_vote_rate,
        },
        "vote_row_count": vote_total,
        "warnings": warnings,
    }


def render_markdown(summary: dict, source: Path) -> str:
    nulls = summary["null_baselines"]
    lines = [
        f"# Split Report: {source}",
        "",
        f"- Cases: {summary['case_count']}",
        f"- Justice-vote rows: {summary['vote_row_count']}",
        (
            "- Always-first-party null: "
            f"{nulls['always_first_party']['correct']}/{nulls['always_first_party']['total']} "
            f"({nulls['always_first_party']['accuracy']:.2%})"
        ),
        (
            "- Always-second-party null: "
            f"{nulls['always_second_party']['correct']}/{nulls['always_second_party']['total']} "
            f"({nulls['always_second_party']['accuracy']:.2%})"
        ),
        f"- Warnings: {', '.join(summary['warnings']) if summary['warnings'] else 'none'}",
        "",
        "## Case Outcomes",
        "",
    ]
    for side, count in summary["outcome_counts"].items():
        lines.append(f"- {side}: {count} ({summary['outcome_rates'].get(side, 0):.2%})")
    lines.extend(["", "## Vote Sides", ""])
    for side, count in summary["vote_counts"].items():
        lines.append(f"- {side}: {count} ({summary['vote_rates'].get(side, 0):.2%})")
    lines.extend(["", "## Unanimity", ""])
    for label, count in summary["unanimity_counts"].items():
        lines.append(f"- {label}: {count}")
    lines.extend(["", "## Top Issue Tags", ""])
    for tag, count in list(summary["issue_tag_counts"].items())[:20]:
        lines.append(f"- {tag}: {count}")
    lines.extend(["", "## Case Vote Margins", ""])
    for row in summary["case_vote_margins"]:
        lines.append(
            f"- {row['case_id']}: {row['first_party_votes']}-"
            f"{row['second_party_votes']} first/second"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize held-out SCOTUS split skew and null baselines.")
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path)
    parser.add_argument("--skew-warning-threshold", type=float, default=0.65)
    args = parser.parse_args()

    cases = read_jsonl(args.cases)
    summary = summarize_split(cases, skew_warning_threshold=args.skew_warning_threshold)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    if args.markdown_output:
        args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_output.write_text(render_markdown(summary, args.cases), encoding="utf-8")
    print(
        json.dumps(
            {
                "cases": str(args.cases),
                "output": str(args.output),
                "warnings": summary["warnings"],
                **summary["null_baselines"]["always_first_party"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
