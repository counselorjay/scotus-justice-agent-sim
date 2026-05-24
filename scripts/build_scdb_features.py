#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import re
import urllib.request
import zipfile
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, write_jsonl


SCDB_2025_01_CASE_CENTERED_DOCKET_CSV_ZIP = (
    "https://scdb.la.psu.edu/?jet_download=c29d10b22077fe9fbb5a80a624a4ab1bd50ab536"
)

STRICT_PREDECISION_FIELDS = [
    "term",
    "naturalCourt",
    "chief",
    "petitioner",
    "petitionerState",
    "respondent",
    "respondentState",
    "jurisdiction",
    "adminAction",
    "adminActionState",
    "threeJudgeFdc",
    "caseOrigin",
    "caseOriginState",
    "caseSource",
    "caseSourceState",
    "lcDisagreement",
    "certReason",
    "lcDisposition",
    "lcDispositionDirection",
]

ISSUE_FIELDS = [
    "issue",
    "issueArea",
    "lawType",
    "lawSupp",
    "lawMinor",
]

POST_DECISION_FIELDS = {
    "caseDisposition",
    "caseDispositionUnusual",
    "partyWinning",
    "precedentAlteration",
    "voteUnclear",
    "decisionDirection",
    "decisionDirectionDissent",
    "authorityDecision1",
    "authorityDecision2",
    "majOpinWriter",
    "majOpinAssigner",
    "splitVote",
    "majVotes",
    "minVotes",
}


def normalize_docket(value: object) -> str:
    text = str(value or "").strip().lower()
    text = re.sub(r"\s+", "", text)
    text = text.replace("no.", "")
    return text


def download_scdb_zip(url: str, output_zip: Path) -> None:
    output_zip.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as response:
        output_zip.write_bytes(response.read())


def extract_first_csv(zip_path: Path, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        csv_names = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if not csv_names:
            raise ValueError(f"No CSV found in {zip_path}")
        archive.extract(csv_names[0], output_dir)
        return output_dir / csv_names[0]


def read_scdb_by_docket(path: Path) -> dict[str, dict]:
    by_docket = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            docket = normalize_docket(row.get("docket"))
            if docket and docket not in by_docket:
                by_docket[docket] = row
    return by_docket


def clean_value(value: object) -> str:
    text = str(value or "").strip()
    return text if text else "none"


def features_from_scdb(row: dict, include_issue_fields: bool) -> dict[str, str]:
    fields = list(STRICT_PREDECISION_FIELDS)
    if include_issue_fields:
        fields.extend(ISSUE_FIELDS)
    features = {f"scdb_{field}": clean_value(row.get(field)) for field in fields if field not in POST_DECISION_FIELDS}
    return features


def read_cases(paths: list[Path]) -> list[dict]:
    seen = set()
    cases = []
    for path in paths:
        for case in read_jsonl(path):
            if case["case_id"] in seen:
                continue
            seen.add(case["case_id"])
            cases.append(case)
    return cases


def build_feature_rows(cases: list[dict], scdb_by_docket: dict[str, dict], include_issue_fields: bool) -> tuple[list[dict], dict]:
    rows = []
    unmatched = []
    for case in cases:
        docket = normalize_docket(case.get("docket_number"))
        scdb_row = scdb_by_docket.get(docket)
        if scdb_row:
            features = features_from_scdb(scdb_row, include_issue_fields=include_issue_fields)
            source = {
                "caseId": scdb_row.get("caseId"),
                "caseName": scdb_row.get("caseName"),
                "docket": scdb_row.get("docket"),
                "release": "SCDB_2025_01",
            }
        else:
            features = {}
            source = {"docket": case.get("docket_number", ""), "release": "SCDB_2025_01"}
            unmatched.append({"case_id": case["case_id"], "case_name": case.get("case_name", ""), "docket_number": case.get("docket_number", "")})
        rows.append(
            {
                "case_id": case["case_id"],
                "case_name": case.get("case_name", ""),
                "feature_schema": "scdb_features_v1_with_issue" if include_issue_fields else "scdb_features_v1_strict",
                "features": features,
                "notes": {"source": source},
            }
        )
    audit = {
        "feature_schema": "scdb_features_v1_with_issue" if include_issue_fields else "scdb_features_v1_strict",
        "matched_count": len(rows) - len(unmatched),
        "row_count": len(rows),
        "unmatched_count": len(unmatched),
        "unmatched": unmatched,
    }
    return rows, audit


def main() -> None:
    parser = argparse.ArgumentParser(description="Build SCDB-style structured case features for held-out SCOTUS cases.")
    parser.add_argument("--cases", type=Path, action="append", required=True)
    parser.add_argument("--scdb-csv", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--download-url", default=SCDB_2025_01_CASE_CENTERED_DOCKET_CSV_ZIP)
    parser.add_argument("--download-zip", type=Path, default=Path("data/scdb/raw/SCDB_2025_01_caseCentered_Docket.csv.zip"))
    parser.add_argument("--extract-dir", type=Path, default=Path("data/scdb/raw"))
    parser.add_argument("--include-issue-fields", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audit-output", type=Path, required=True)
    args = parser.parse_args()

    scdb_csv = args.scdb_csv
    if args.download:
        download_scdb_zip(args.download_url, args.download_zip)
        scdb_csv = extract_first_csv(args.download_zip, args.extract_dir)
    if scdb_csv is None:
        raise ValueError("--scdb-csv is required unless --download is used.")

    rows, audit = build_feature_rows(
        read_cases(args.cases),
        read_scdb_by_docket(scdb_csv),
        include_issue_fields=args.include_issue_fields,
    )
    write_jsonl(args.output, rows)
    args.audit_output.parent.mkdir(parents=True, exist_ok=True)
    args.audit_output.write_text(json.dumps(audit, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"audit": str(args.audit_output), "output": str(args.output), **audit}, indent=2))


if __name__ == "__main__":
    main()
