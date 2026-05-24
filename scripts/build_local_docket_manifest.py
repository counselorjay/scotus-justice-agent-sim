#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from scotus_sim.collect_case_documents import docket_url, parse_docket, safe_name
from scotus_sim.evaluation import read_jsonl, write_jsonl


def expected_pdf_path(output_root: Path, row: dict) -> Path:
    digest = hashlib.sha1(row["document_url"].encode("utf-8")).hexdigest()[:10]
    filename = (
        f"{safe_name(row.get('event_date', ''))}_"
        f"{safe_name(row.get('role', ''))}_"
        f"{safe_name(row.get('document_label', ''))}_"
        f"{digest}.pdf"
    )
    return output_root / row["case_id"] / "pdfs" / filename


def build_local_manifest(cases: list[dict], output_root: Path, skip_roles: set[str]) -> tuple[list[dict], list[dict], dict]:
    documents = []
    summaries = []
    missing_html = []
    missing_pdf_count = 0
    for case in cases:
        html_path = output_root / case["case_id"] / "docket.html"
        if not html_path.exists():
            missing_html.append(case["case_id"])
            continue
        summary, docs = parse_docket(case, html_path.read_text(encoding="utf-8", errors="ignore"), docket_url(case["docket_number"]))
        summary["docket_html_path"] = str(html_path)
        summary["document_count"] = len(docs)
        summaries.append(summary)
        for doc in docs:
            row = doc.as_dict()
            if row["role"] in skip_roles:
                continue
            pdf_path = expected_pdf_path(output_root, row)
            if pdf_path.exists():
                row["local_path"] = str(pdf_path)
            else:
                row["notes"] = "local_pdf_missing"
                missing_pdf_count += 1
            documents.append(row)
    audit = {
        "case_count": len(cases),
        "document_count": len(documents),
        "missing_html": missing_html,
        "missing_html_count": len(missing_html),
        "missing_pdf_count": missing_pdf_count,
        "summary_count": len(summaries),
    }
    return documents, summaries, audit


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a docket document manifest from cached local SCOTUS docket HTML/PDF files.")
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--audit-output", type=Path, required=True)
    parser.add_argument("--skip-role", action="append", default=["filing_metadata"])
    args = parser.parse_args()

    documents, summaries, audit = build_local_manifest(read_jsonl(args.cases), args.output_root, set(args.skip_role or []))
    write_jsonl(args.output, documents)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summaries, indent=2, sort_keys=True), encoding="utf-8")
    args.audit_output.parent.mkdir(parents=True, exist_ok=True)
    args.audit_output.write_text(json.dumps(audit, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"audit": str(args.audit_output), "output": str(args.output), **audit}, indent=2))


if __name__ == "__main__":
    main()
