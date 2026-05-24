#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

from scotus_sim.evaluation import write_jsonl


VALID_WINNING_PARTY_CODES = {"0": "second_party", "1": "first_party"}


def slugify(value: str) -> str:
    text = value.lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")[:120]


def parse_scdb_date(value: str) -> str:
    text = str(value or "").strip()
    match = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text)
    if not match:
        return ""
    month, day, year = (int(part) for part in match.groups())
    return f"{year:04d}-{month:02d}-{day:02d}"


def read_scdb_cases(path: Path, start_term: int, end_term: int) -> list[dict]:
    rows = []
    seen_dockets = set()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            term_text = str(row.get("term") or "")
            if not term_text.isdigit():
                continue
            term = int(term_text)
            if term < start_term or term > end_term:
                continue
            party_winning = str(row.get("partyWinning") or "").strip()
            actual_outcome = VALID_WINNING_PARTY_CODES.get(party_winning)
            if actual_outcome is None:
                continue
            docket = str(row.get("docket") or "").strip()
            docket_key = (term_text, docket)
            if docket_key in seen_dockets:
                continue
            seen_dockets.add(docket_key)
            case_name = str(row.get("caseName") or "").strip()
            case_id = f"scdb_{term_text}_{slugify(docket or case_name)}"
            rows.append(
                {
                    "actual_outcome": actual_outcome,
                    "actual_votes": {"case_outcome": actual_outcome},
                    "case_id": case_id,
                    "case_name": case_name,
                    "decision_date": parse_scdb_date(row.get("dateDecision", "")),
                    "docket_number": docket,
                    "facts": "",
                    "issue_tags": [
                        f"scdb_issue={row.get('issue') or 'none'}",
                        f"scdb_issue_area={row.get('issueArea') or 'none'}",
                    ],
                    "legal_text": "",
                    "lower_court_history": f"scdb_caseSource={row.get('caseSource') or 'none'}",
                    "notes": (
                        "SCDB-derived case-outcome rolling benchmark row. "
                        "Outcome labels are post-decision and should be used only for evaluation."
                    ),
                    "question": "",
                    "scdb": {
                        "adminAction": row.get("adminAction", ""),
                        "caseId": row.get("caseId", ""),
                        "caseOrigin": row.get("caseOrigin", ""),
                        "caseSource": row.get("caseSource", ""),
                        "certReason": row.get("certReason", ""),
                        "issue": row.get("issue", ""),
                        "issueArea": row.get("issueArea", ""),
                        "jurisdiction": row.get("jurisdiction", ""),
                        "lcDisposition": row.get("lcDisposition", ""),
                        "lcDispositionDirection": row.get("lcDispositionDirection", ""),
                        "partyWinning": party_winning,
                        "petitioner": row.get("petitioner", ""),
                        "respondent": row.get("respondent", ""),
                        "term": term_text,
                    },
                    "side_labels": {
                        "first_party": "petitioner",
                        "second_party": "respondent",
                    },
                }
            )
    rows.sort(key=lambda item: (item["decision_date"], item["case_id"]))
    return rows


def build_audit(rows: list[dict], start_term: int, end_term: int) -> dict:
    term_counts: dict[str, int] = {}
    outcome_counts: dict[str, int] = {}
    for row in rows:
        term = row["scdb"]["term"]
        term_counts[term] = term_counts.get(term, 0) + 1
        outcome = row["actual_outcome"]
        outcome_counts[outcome] = outcome_counts.get(outcome, 0) + 1
    return {
        "benchmark_scope": "case_outcome_only",
        "end_term": end_term,
        "outcome_counts": outcome_counts,
        "row_count": len(rows),
        "source": "SCDB_2025_01_caseCentered_Docket.csv",
        "stage_warning": "SCDB outcome labels are post-decision; use generated rows for evaluation folds, not as pre-decision features.",
        "start_term": start_term,
        "term_counts": dict(sorted(term_counts.items())),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert SCDB case-centered docket CSV into case-outcome rolling benchmark rows.")
    parser.add_argument("--scdb-csv", type=Path, required=True)
    parser.add_argument("--start-term", type=int, default=2018)
    parser.add_argument("--end-term", type=int, default=2024)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audit-output", type=Path, required=True)
    args = parser.parse_args()

    rows = read_scdb_cases(args.scdb_csv, args.start_term, args.end_term)
    write_jsonl(args.output, rows)
    audit = build_audit(rows, args.start_term, args.end_term)
    args.audit_output.parent.mkdir(parents=True, exist_ok=True)
    args.audit_output.write_text(json.dumps(audit, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"audit": str(args.audit_output), "output": str(args.output), **audit}, indent=2))


if __name__ == "__main__":
    main()
