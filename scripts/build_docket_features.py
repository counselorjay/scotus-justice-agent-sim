#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def clean(value: object) -> str:
    text = re.sub(r"[^a-z0-9]+", "_", str(value or "").lower()).strip("_")
    return text or "unclear"


def bucket(value: int, cuts: tuple[int, int, int], labels: tuple[str, str, str, str]) -> str:
    if value <= cuts[0]:
        return labels[0]
    if value <= cuts[1]:
        return labels[1]
    if value <= cuts[2]:
        return labels[2]
    return labels[3]


def court_family(lower_court: str) -> str:
    text = lower_court.lower()
    if "court of appeals" in text:
        return "federal_circuit"
    if "supreme court" in text:
        return "state_supreme_court"
    if "district court" in text:
        return "federal_district"
    return "other" if text else "unclear"


def circuit_name(lower_court: str) -> str:
    text = lower_court.lower()
    match = re.search(r"for the (.+?) circuit", text)
    if match:
        return clean(match.group(1))
    return "none"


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


def read_decision_dates(case_paths: list[Path] | None) -> dict[str, object]:
    dates: dict[str, object] = {}
    for path in case_paths or []:
        for row in read_jsonl(path):
            decision_date = parse_date(row.get("decision_date"))
            if row.get("case_id") and decision_date is not None:
                dates[row["case_id"]] = decision_date
    return dates


def before_decision(row: dict, decision_dates: dict[str, object]) -> bool:
    decision_date = decision_dates.get(row.get("case_id"))
    if decision_date is None:
        return True
    event_date = parse_date(row.get("event_date"))
    if event_date is None:
        return False
    return event_date < decision_date


def build_features(
    documents: list[dict],
    summaries: list[dict],
    text_rows: list[dict],
    decision_dates: dict[str, object] | None = None,
    feature_schema: str = "docket_features_v1",
) -> list[dict]:
    decision_dates = decision_dates or {}
    docs_by_case: dict[str, list[dict]] = defaultdict(list)
    text_by_case: dict[str, list[dict]] = defaultdict(list)
    summaries_by_case = {row["case_id"]: row for row in summaries if row.get("case_id")}
    for row in documents:
        if not before_decision(row, decision_dates):
            continue
        docs_by_case[row["case_id"]].append(row)
    for row in text_rows:
        if not before_decision(row, decision_dates):
            continue
        text_by_case[row["case_id"]].append(row)
    rows = []
    for case_id in sorted(set(docs_by_case) | set(summaries_by_case)):
        docs = docs_by_case.get(case_id, [])
        texts = text_by_case.get(case_id, [])
        summary = summaries_by_case.get(case_id, {})
        roles = Counter(row.get("role") for row in docs)
        text_roles = Counter(row.get("role") for row in texts)
        total_chars = sum(int(row.get("text_char_count") or 0) for row in texts)
        lower = str(summary.get("lower_court") or "")
        features = {
            "amicus_volume_bucket": bucket(roles["amicus_brief"], (0, 5, 20), ("none", "low", "medium", "high")),
            "brief_text_volume_bucket": bucket(total_chars, (0, 100_000, 1_000_000), ("none", "low", "medium", "high")),
            "cert_petition_available": "true" if roles["cert_petition"] else "false",
            "docket_document_volume_bucket": bucket(len(docs), (25, 60, 120), ("low", "medium", "high", "very_high")),
            "joint_appendix_available": "true" if roles["joint_appendix"] else "false",
            "lower_court_case_number_available": "true" if summary.get("lower_court_case_numbers") else "false",
            "lower_court_decision_date_available": "true" if summary.get("lower_court_decision_date") else "false",
            "lower_court_family_docket": court_family(lower),
            "lower_court_circuit_docket": circuit_name(lower),
            "merits_petitioner_brief_available": "true" if roles["merits_brief_petitioner"] else "false",
            "merits_respondent_brief_available": "true" if roles["merits_brief_respondent"] else "false",
            "reply_brief_available": "true" if roles["reply_brief"] else "false",
            "text_extraction_coverage_bucket": bucket(len(texts), (0, 10, 40), ("none", "low", "medium", "high")),
            "uses_predecision_docket_filter": "true" if case_id in decision_dates else "false",
        }
        for role in [
            "amicus_brief",
            "cert_petition",
            "joint_appendix",
            "merits_brief_petitioner",
            "merits_brief_respondent",
            "reply_brief",
        ]:
            features[f"{role}_count_bucket"] = bucket(roles[role], (0, 1, 5), ("none", "one", "some", "many"))
            features[f"{role}_text_count_bucket"] = bucket(text_roles[role], (0, 1, 5), ("none", "one", "some", "many"))
        rows.append(
            {
                "case_id": case_id,
                "case_name": summary.get("case_name", ""),
                "decision_date": summary.get("decision_date", ""),
                "feature_schema": feature_schema,
                "model": "official_scotus_docket_metadata",
                "features": features,
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Build structured features from official SCOTUS docket collection.")
    parser.add_argument("--documents", type=Path, required=True)
    parser.add_argument("--summaries", type=Path, required=True)
    parser.add_argument("--text-manifest", type=Path, required=True)
    parser.add_argument(
        "--cases",
        type=Path,
        action="append",
        help="Optional evaluation case file used to exclude docket/text rows dated on or after the decision date.",
    )
    parser.add_argument("--feature-schema", default="docket_features_v1")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    rows = build_features(
        read_jsonl(args.documents),
        json.loads(args.summaries.read_text(encoding="utf-8")),
        read_jsonl(args.text_manifest),
        read_decision_dates(args.cases),
        args.feature_schema,
    )
    write_jsonl(args.output, rows)
    print(json.dumps({"output": str(args.output), "rows": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
