#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def read_jsonl(path):
    rows = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def compact(text):
    return " ".join(str(text or "").split())


def safe_name(value, max_len=120):
    import re

    text = re.sub(r"[^a-zA-Z0-9._-]+", "_", str(value or "")).strip("_").lower()
    return text[:max_len] or "document"


def extract_with_pypdf(path):
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    return "\n\n".join((page.extract_text() or "") for page in reader.pages)


def extract_with_pypdf2(path):
    from PyPDF2 import PdfReader

    reader = PdfReader(str(path))
    return "\n\n".join((page.extract_text() or "") for page in reader.pages)


def extract_pdf(path):
    try:
        return extract_with_pypdf(path)
    except ModuleNotFoundError:
        return extract_with_pypdf2(path)


def text_path_for(row, output_root):
    digest = hashlib.sha1(row["document_url"].encode("utf-8")).hexdigest()[:10]
    name = "%s_%s_%s.txt" % (
        safe_name(row.get("event_date")),
        safe_name(row.get("role")),
        digest,
    )
    return Path(output_root) / row["case_id"] / name


def main():
    parser = argparse.ArgumentParser(description="Extract text from collected SCOTUS docket PDFs.")
    parser.add_argument("--documents", required=True)
    parser.add_argument("--output", default="output/case_documents/scotus_docket_text_manifest_v1.jsonl")
    parser.add_argument("--text-root", default="data/case_documents/scotus_docket_texts")
    parser.add_argument("--role", action="append", default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--min-chars", type=int, default=200)
    args = parser.parse_args()

    allowed_roles = set(args.role or [])
    rows = []
    written = 0
    for row in read_jsonl(args.documents):
        if allowed_roles and row.get("role") not in allowed_roles:
            continue
        local_path = row.get("local_path")
        if not local_path:
            continue
        pdf_path = Path(local_path)
        if not pdf_path.exists():
            continue
        if args.limit is not None and written >= args.limit:
            break
        out_path = text_path_for(row, args.text_root)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        status = "ok"
        error = ""
        char_count = 0
        if out_path.exists():
            text = out_path.read_text(encoding="utf-8", errors="ignore")
            char_count = len(text)
        else:
            try:
                text = extract_pdf(pdf_path)
                text = compact(text)
                char_count = len(text)
                if char_count < args.min_chars:
                    status = "short_text"
                out_path.write_text(text + "\n", encoding="utf-8")
            except Exception as exc:
                status = "failed"
                error = str(exc)
        manifest = dict(row)
        manifest.update(
            {
                "extract_error": error,
                "extract_status": status,
                "text_char_count": char_count,
                "text_path": str(out_path) if status != "failed" else "",
            }
        )
        rows.append(manifest)
        written += 1
        if written % 25 == 0:
            print(json.dumps({"processed": written, "last_status": status}), flush=True)
    write_jsonl(args.output, rows)
    print(json.dumps({"output": args.output, "processed": written}, indent=2))


if __name__ == "__main__":
    main()
