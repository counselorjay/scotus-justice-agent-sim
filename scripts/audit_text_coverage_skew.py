#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from scotus_sim.evaluation import read_jsonl


def normalize_docket(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value or "").lower().replace("no.", ""))


def parse_date(value: object):
    text = str(value or "").strip()
    if not text:
        return None
    for fmt in ("%Y-%m-%d", "%b %d %Y", "%B %d, %Y", "%B %d %Y"):
        try:
            return datetime.strptime(text[:10] if fmt == "%Y-%m-%d" else text, fmt).date()
        except ValueError:
            continue
    return None


def before_decision(text_row: dict, case: dict) -> bool:
    decision_date = parse_date(case.get("decision_date"))
    event_date = parse_date(text_row.get("event_date"))
    if decision_date is None:
        return True
    return event_date is not None and event_date < decision_date


def read_unique_cases(path: Path) -> list[dict]:
    seen = set()
    cases = []
    for row in read_jsonl(path):
        case_id = row["case_id"]
        if case_id in seen:
            continue
        seen.add(case_id)
        cases.append(row)
    return sorted(cases, key=lambda row: (str(row.get("decision_date", "")), row["case_id"]))


def index_text_manifest(rows: list[dict]) -> dict[str, list[dict]]:
    by_docket: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        if row.get("extract_status") != "ok":
            continue
        docket = normalize_docket(row.get("docket_number"))
        if docket:
            by_docket[docket].append(row)
    return dict(by_docket)


def scdb_value(case: dict, name: str) -> str:
    value = case.get("scdb", {}).get(name)
    return str(value if value not in (None, "") else "unknown")


def case_term(case: dict) -> str:
    return scdb_value(case, "term")


def summarize_case(case: dict, text_by_docket: dict[str, list[dict]]) -> dict:
    docket = normalize_docket(case.get("docket_number"))
    text_rows = [row for row in text_by_docket.get(docket, []) if before_decision(row, case)]
    role_counts = Counter(row.get("role") for row in text_rows)
    has_petitioner = role_counts["merits_brief_petitioner"] > 0
    has_respondent = role_counts["merits_brief_respondent"] > 0
    return {
        "case_id": case["case_id"],
        "case_name": case.get("case_name", ""),
        "decision_date": case.get("decision_date", ""),
        "docket_number": case.get("docket_number", ""),
        "issue_area": scdb_value(case, "issueArea"),
        "term": case_term(case),
        "matched": bool(text_rows),
        "has_amicus": role_counts["amicus_brief"] > 0,
        "has_any_merits": has_petitioner or has_respondent,
        "has_merits_pair": has_petitioner and has_respondent,
        "has_petitioner_merits": has_petitioner,
        "has_respondent_merits": has_respondent,
        "participating_justices": list(case.get("participating_justices", [])),
        "role_counts": dict(sorted(role_counts.items())),
        "text_char_count": sum(int(row.get("text_char_count") or 0) for row in text_rows),
    }


def empty_group(name: str) -> dict:
    return {
        "group": name,
        "case_count": 0,
        "matched_case_count": 0,
        "merits_pair_count": 0,
        "any_merits_count": 0,
        "amicus_count": 0,
        "text_char_count": 0,
    }


def add_case_to_group(group: dict, case_summary: dict) -> None:
    group["case_count"] += 1
    group["matched_case_count"] += int(case_summary["matched"])
    group["merits_pair_count"] += int(case_summary["has_merits_pair"])
    group["any_merits_count"] += int(case_summary["has_any_merits"])
    group["amicus_count"] += int(case_summary["has_amicus"])
    group["text_char_count"] += int(case_summary["text_char_count"])


def finalize_group(group: dict) -> dict:
    total = group["case_count"]
    group["matched_rate"] = group["matched_case_count"] / total if total else None
    group["merits_pair_rate"] = group["merits_pair_count"] / total if total else None
    group["any_merits_rate"] = group["any_merits_count"] / total if total else None
    group["amicus_rate"] = group["amicus_count"] / total if total else None
    return group


def group_by(case_summaries: list[dict], key_fn) -> list[dict]:
    groups: dict[str, dict] = {}
    for case_summary in case_summaries:
        key = str(key_fn(case_summary))
        groups.setdefault(key, empty_group(key))
        add_case_to_group(groups[key], case_summary)
    return [finalize_group(groups[key]) for key in sorted(groups)]


def summarize_justice_coverage(case_summaries: list[dict]) -> list[dict]:
    groups: dict[str, dict] = {}
    for case_summary in case_summaries:
        for justice in case_summary["participating_justices"]:
            groups.setdefault(justice, empty_group(justice))
            add_case_to_group(groups[justice], case_summary)
    return [finalize_group(groups[key]) for key in sorted(groups)]


def low_coverage_groups(groups: list[dict], *, min_cases: int, min_merits_pair_rate: float) -> list[dict]:
    flagged = []
    for group in groups:
        if group["case_count"] < min_cases:
            continue
        rate = group.get("merits_pair_rate")
        if rate is not None and rate < min_merits_pair_rate:
            flagged.append(
                {
                    "group": group["group"],
                    "case_count": group["case_count"],
                    "merits_pair_count": group["merits_pair_count"],
                    "merits_pair_rate": rate,
                }
            )
    return flagged


def build_summary(
    *,
    benchmark_name: str,
    cases: list[dict],
    text_by_docket: dict[str, list[dict]],
    min_group_cases: int,
    min_merits_pair_rate: float,
) -> dict:
    case_summaries = [summarize_case(case, text_by_docket) for case in cases]
    overall = finalize_group(empty_group("overall"))
    for case_summary in case_summaries:
        add_case_to_group(overall, case_summary)
    overall = finalize_group(overall)

    by_term = group_by(case_summaries, lambda row: row["term"])
    by_issue_area = group_by(case_summaries, lambda row: row["issue_area"])
    by_justice = summarize_justice_coverage(case_summaries)
    side_balance = {
        "petitioner_merits_count": sum(int(row["has_petitioner_merits"]) for row in case_summaries),
        "respondent_merits_count": sum(int(row["has_respondent_merits"]) for row in case_summaries),
        "petitioner_without_respondent_count": sum(
            int(row["has_petitioner_merits"] and not row["has_respondent_merits"]) for row in case_summaries
        ),
        "respondent_without_petitioner_count": sum(
            int(row["has_respondent_merits"] and not row["has_petitioner_merits"]) for row in case_summaries
        ),
    }
    warnings = {
        "low_term_merits_pair_coverage": low_coverage_groups(
            by_term,
            min_cases=min_group_cases,
            min_merits_pair_rate=min_merits_pair_rate,
        ),
        "low_issue_area_merits_pair_coverage": low_coverage_groups(
            by_issue_area,
            min_cases=min_group_cases,
            min_merits_pair_rate=min_merits_pair_rate,
        ),
        "low_justice_merits_pair_coverage": low_coverage_groups(
            by_justice,
            min_cases=min_group_cases,
            min_merits_pair_rate=min_merits_pair_rate,
        ),
    }
    return {
        "benchmark": benchmark_name,
        "case_count": len(cases),
        "overall": overall,
        "by_term": by_term,
        "by_issue_area": by_issue_area,
        "by_justice": by_justice,
        "side_balance": side_balance,
        "warnings": warnings,
        "case_samples": {
            "matched": [row for row in case_summaries if row["matched"]][:10],
            "unmatched": [row for row in case_summaries if not row["matched"]][:10],
            "missing_merits_pair": [row for row in case_summaries if row["matched"] and not row["has_merits_pair"]][:10],
        },
    }


def render_group_table(title: str, groups: list[dict]) -> list[str]:
    lines = [f"## {title}", ""]
    for group in groups:
        lines.append(
            "- "
            f"`{group['group']}`: "
            f"{group['matched_case_count']}/{group['case_count']} matched "
            f"({group['matched_rate']:.2%}), "
            f"{group['merits_pair_count']} merits-pair "
            f"({group['merits_pair_rate']:.2%})"
        )
    lines.append("")
    return lines


def render_markdown(summary: dict) -> str:
    overall = summary["overall"]
    lines = [
        "# Rolling Benchmark Text Coverage Skew Audit",
        "",
        "Leakage-safe coverage skew audit for official predecision docket text.",
        "This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.",
        "",
        "## Overall",
        "",
        f"- Cases: {overall['case_count']}",
        f"- Matched cases: {overall['matched_case_count']} ({overall['matched_rate']:.2%})",
        f"- Cases with both merits sides: {overall['merits_pair_count']} ({overall['merits_pair_rate']:.2%})",
        f"- Cases with any merits side: {overall['any_merits_count']} ({overall['any_merits_rate']:.2%})",
        f"- Cases with amicus text: {overall['amicus_count']} ({overall['amicus_rate']:.2%})",
        f"- Total predecision text chars: {overall['text_char_count']}",
        "",
    ]
    lines.extend(render_group_table("By Term", summary["by_term"]))
    lines.extend(render_group_table("By Issue Area", summary["by_issue_area"]))
    lines.extend(render_group_table("By Justice", summary["by_justice"]))
    lines.extend(
        [
            "## Side Balance",
            "",
            f"- Petitioner merits count: {summary['side_balance']['petitioner_merits_count']}",
            f"- Respondent merits count: {summary['side_balance']['respondent_merits_count']}",
            f"- Petitioner-only merits count: {summary['side_balance']['petitioner_without_respondent_count']}",
            f"- Respondent-only merits count: {summary['side_balance']['respondent_without_petitioner_count']}",
            "",
            "## Warnings",
            "",
        ]
    )
    warnings = summary["warnings"]
    for name, rows in warnings.items():
        if not rows:
            lines.append(f"- `{name}`: none")
            continue
        formatted = ", ".join(f"{row['group']} ({row['merits_pair_rate']:.2%})" for row in rows)
        lines.append(f"- `{name}`: {formatted}")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.",
            "- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit text coverage skew across rolling benchmark dimensions.")
    parser.add_argument("--benchmark-name", required=True)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--text-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--min-group-cases", type=int, default=12)
    parser.add_argument("--min-merits-pair-rate", type=float, default=0.25)
    args = parser.parse_args()

    text_by_docket = index_text_manifest(read_jsonl(args.text_manifest))
    summary = build_summary(
        benchmark_name=args.benchmark_name,
        cases=read_unique_cases(args.cases),
        text_by_docket=text_by_docket,
        min_group_cases=args.min_group_cases,
        min_merits_pair_rate=args.min_merits_pair_rate,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps({"markdown": str(args.markdown_output), "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
