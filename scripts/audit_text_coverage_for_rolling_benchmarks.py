#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from scotus_sim.evaluation import read_jsonl


TEXT_ROLES = [
    "amicus_brief",
    "cert_petition",
    "case_document",
    "joint_appendix",
    "merits_brief_petitioner",
    "merits_brief_respondent",
    "reply_brief",
]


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


def read_unique_cases(paths: list[Path]) -> list[dict]:
    seen = set()
    cases = []
    for path in paths:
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


def summarize_benchmark(name: str, cases: list[dict], text_by_docket: dict[str, list[dict]]) -> dict:
    matched_cases = []
    unmatched_cases = []
    needs_merits_pair = []
    role_counts: Counter[str] = Counter()
    total_chars = 0
    cases_with_merits_pair = 0
    cases_with_any_merits = 0
    cases_with_amicus = 0
    for case in cases:
        docket = normalize_docket(case.get("docket_number"))
        text_rows = [row for row in text_by_docket.get(docket, []) if before_decision(row, case)]
        if not text_rows:
            unmatched_cases.append(
                {
                    "case_id": case["case_id"],
                    "case_name": case.get("case_name", ""),
                    "decision_date": case.get("decision_date", ""),
                    "docket_number": case.get("docket_number", ""),
                }
            )
            continue
        roles = Counter(row.get("role") for row in text_rows)
        role_counts.update(roles)
        total_chars += sum(int(row.get("text_char_count") or 0) for row in text_rows)
        has_petitioner = roles["merits_brief_petitioner"] > 0
        has_respondent = roles["merits_brief_respondent"] > 0
        cases_with_merits_pair += int(has_petitioner and has_respondent)
        cases_with_any_merits += int(has_petitioner or has_respondent)
        cases_with_amicus += int(roles["amicus_brief"] > 0)
        if not (has_petitioner and has_respondent):
            needs_merits_pair.append(
                {
                    "case_id": case["case_id"],
                    "case_name": case.get("case_name", ""),
                    "decision_date": case.get("decision_date", ""),
                    "docket_number": case.get("docket_number", ""),
                    "has_merits_petitioner": has_petitioner,
                    "has_merits_respondent": has_respondent,
                }
            )
        matched_cases.append(
            {
                "case_id": case["case_id"],
                "case_name": case.get("case_name", ""),
                "decision_date": case.get("decision_date", ""),
                "docket_number": case.get("docket_number", ""),
                "role_counts": dict(sorted(roles.items())),
                "text_char_count": sum(int(row.get("text_char_count") or 0) for row in text_rows),
            }
        )
    case_count = len(cases)
    matched_count = len(matched_cases)
    return {
        "benchmark": name,
        "case_count": case_count,
        "cases_with_amicus": cases_with_amicus,
        "cases_with_any_merits": cases_with_any_merits,
        "cases_with_merits_pair": cases_with_merits_pair,
        "matched_case_count": matched_count,
        "matched_cases_sample": matched_cases[:20],
        "matched_rate": matched_count / case_count if case_count else None,
        "needs_text_collection": unmatched_cases,
        "needs_text_collection_count": len(unmatched_cases),
        "needs_merits_pair_collection": needs_merits_pair,
        "needs_merits_pair_collection_count": len(needs_merits_pair),
        "role_counts": {role: role_counts[role] for role in TEXT_ROLES if role_counts[role]},
        "total_text_char_count": total_chars,
        "unmatched_case_count": len(unmatched_cases),
        "unmatched_cases_sample": unmatched_cases[:20],
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# Rolling Benchmark Text Coverage Audit",
        "",
        "Coverage audit for local official SCOTUS docket and brief text against rolling evaluation benchmarks.",
        "Matching uses normalized docket number and excludes text rows dated on or after each case decision date.",
        "",
    ]
    for benchmark in summary["benchmarks"]:
        lines.extend(
            [
                f"## {benchmark['benchmark']}",
                "",
                f"- Cases: {benchmark['case_count']}",
                f"- Matched cases: {benchmark['matched_case_count']} ({benchmark['matched_rate']:.2%})",
                f"- Cases with any merits brief: {benchmark['cases_with_any_merits']}",
                f"- Cases with both merits briefs: {benchmark['cases_with_merits_pair']}",
                f"- Cases with amicus text: {benchmark['cases_with_amicus']}",
                f"- Cases needing text collection: {benchmark['needs_text_collection_count']}",
                f"- Matched cases still needing both merits sides: {benchmark['needs_merits_pair_collection_count']}",
                f"- Total predecision text chars: {benchmark['total_text_char_count']}",
                f"- Role counts: {json.dumps(benchmark['role_counts'], sort_keys=True)}",
                "",
            ]
        )
    lines.extend(
        [
            "## Interpretation",
            "",
            "- Use this as a data-readiness audit, not a prediction result.",
            "- Benchmarks with low text coverage need collection before LLM or rule-based brief labels can be evaluated fairly.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit local official SCOTUS text coverage for rolling benchmarks.")
    parser.add_argument("--text-manifest", type=Path, required=True)
    parser.add_argument("--benchmark", action="append", nargs=2, metavar=("NAME", "CASES"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    args = parser.parse_args()

    text_by_docket = index_text_manifest(read_jsonl(args.text_manifest))
    benchmarks = [
        summarize_benchmark(name, read_unique_cases([Path(cases_path)]), text_by_docket)
        for name, cases_path in args.benchmark
    ]
    summary = {
        "benchmarks": benchmarks,
        "text_manifest": str(args.text_manifest),
        "text_manifest_row_count": sum(len(rows) for rows in text_by_docket.values()),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps({"benchmarks": len(benchmarks), "markdown": str(args.markdown_output), "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
