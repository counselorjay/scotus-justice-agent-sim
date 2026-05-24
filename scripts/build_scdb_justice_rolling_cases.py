#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from scotus_sim.evaluation import write_jsonl
from scotus_sim.profiles import get_profiles

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_scdb_rolling_cases import VALID_WINNING_PARTY_CODES, parse_scdb_date, slugify


SCDB_JUSTICE_NAME_TO_SLUG = {
    "JGRoberts": "john_roberts",
    "CThomas": "clarence_thomas",
    "SAAlito": "samuel_alito",
    "SSotomayor": "sonia_sotomayor",
    "EKagan": "elena_kagan",
    "NMGorsuch": "neil_gorsuch",
    "BMKavanaugh": "brett_kavanaugh",
    "ACBarrett": "amy_coney_barrett",
    "KBJackson": "ketanji_brown_jackson",
}


def vote_side_from_majority(party_winning: str, majority: str) -> str | None:
    winner = VALID_WINNING_PARTY_CODES.get(str(party_winning or "").strip())
    if winner is None:
        return None
    majority_code = str(majority or "").strip()
    if majority_code == "2":
        return winner
    if majority_code == "1":
        return "second_party" if winner == "first_party" else "first_party"
    return None


def read_scdb_justice_cases(path: Path, start_term: int, end_term: int) -> list[dict]:
    current_slugs = {profile.slug for profile in get_profiles()}
    by_case: dict[tuple[str, str], dict] = {}
    seen_votes: set[tuple[str, str, str]] = set()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            term_text = str(row.get("term") or "")
            if not term_text.isdigit():
                continue
            term = int(term_text)
            if term < start_term or term > end_term:
                continue
            docket = str(row.get("docket") or "").strip()
            case_key = (term_text, docket)
            justice_slug = SCDB_JUSTICE_NAME_TO_SLUG.get(str(row.get("justiceName") or "").strip())
            if justice_slug not in current_slugs:
                continue
            vote_side = vote_side_from_majority(row.get("partyWinning", ""), row.get("majority", ""))
            if vote_side is None:
                continue
            vote_key = (term_text, docket, justice_slug)
            if vote_key in seen_votes:
                continue
            seen_votes.add(vote_key)
            if case_key not in by_case:
                case_name = str(row.get("caseName") or "").strip()
                by_case[case_key] = {
                    "actual_outcome": VALID_WINNING_PARTY_CODES[str(row.get("partyWinning") or "").strip()],
                    "actual_votes": {},
                    "case_id": f"scdbj_{term_text}_{slugify(docket or case_name)}",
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
                        "SCDB-derived justice-vote rolling benchmark row for currently serving justices. "
                        "Vote labels are post-decision and should be used only for evaluation."
                    ),
                    "participating_justices": [],
                    "question": "",
                    "scdb": {
                        "caseId": row.get("caseId", ""),
                        "caseOrigin": row.get("caseOrigin", ""),
                        "caseSource": row.get("caseSource", ""),
                        "certReason": row.get("certReason", ""),
                        "issue": row.get("issue", ""),
                        "issueArea": row.get("issueArea", ""),
                        "jurisdiction": row.get("jurisdiction", ""),
                        "lcDisposition": row.get("lcDisposition", ""),
                        "lcDispositionDirection": row.get("lcDispositionDirection", ""),
                        "partyWinning": row.get("partyWinning", ""),
                        "petitioner": row.get("petitioner", ""),
                        "respondent": row.get("respondent", ""),
                        "term": term_text,
                    },
                    "side_labels": {
                        "first_party": "petitioner",
                        "second_party": "respondent",
                    },
                }
            by_case[case_key]["actual_votes"][justice_slug] = vote_side

    rows = []
    for case in by_case.values():
        case["participating_justices"] = sorted(case["actual_votes"])
        if case["actual_votes"]:
            rows.append(case)
    rows.sort(key=lambda item: (item["decision_date"], item["case_id"]))
    return rows


def build_audit(rows: list[dict], start_term: int, end_term: int) -> dict:
    term_counts: dict[str, int] = {}
    vote_counts: dict[str, int] = {}
    justice_counts: dict[str, int] = {}
    for row in rows:
        term = row["scdb"]["term"]
        term_counts[term] = term_counts.get(term, 0) + 1
        for justice_slug, vote in row["actual_votes"].items():
            vote_counts[vote] = vote_counts.get(vote, 0) + 1
            justice_counts[justice_slug] = justice_counts.get(justice_slug, 0) + 1
    return {
        "benchmark_scope": "current_justice_vote_side",
        "end_term": end_term,
        "justice_vote_counts": dict(sorted(justice_counts.items())),
        "row_count": len(rows),
        "source": "SCDB_2025_01_justiceCentered_Citation.csv",
        "stage_warning": "SCDB justice vote labels are post-decision; use generated rows for evaluation folds, not as pre-decision features.",
        "start_term": start_term,
        "term_counts": dict(sorted(term_counts.items())),
        "vote_counts": vote_counts,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert SCDB justice-centered CSV into current-justice vote-side rolling benchmark rows.")
    parser.add_argument("--scdb-csv", type=Path, required=True)
    parser.add_argument("--start-term", type=int, default=2018)
    parser.add_argument("--end-term", type=int, default=2024)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audit-output", type=Path, required=True)
    args = parser.parse_args()

    rows = read_scdb_justice_cases(args.scdb_csv, args.start_term, args.end_term)
    write_jsonl(args.output, rows)
    audit = build_audit(rows, args.start_term, args.end_term)
    args.audit_output.parent.mkdir(parents=True, exist_ok=True)
    args.audit_output.write_text(json.dumps(audit, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"audit": str(args.audit_output), "output": str(args.output), **audit}, indent=2))


if __name__ == "__main__":
    main()
