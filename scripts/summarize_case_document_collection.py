#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def markdown_table(headers: list[str], rows: list[list[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(item) for item in row) + " |")
    return "\n".join(lines)


def summarize(documents: list[dict], text_rows: list[dict]) -> dict:
    role_counts = Counter(row.get("role", "unknown") for row in documents)
    case_counts = Counter(row.get("case_id", "unknown") for row in documents)
    text_status_counts = Counter(row.get("extract_status", "unknown") for row in text_rows)
    text_role_counts = Counter(row.get("role", "unknown") for row in text_rows)
    chars_by_role: dict[str, int] = defaultdict(int)
    for row in text_rows:
        chars_by_role[row.get("role", "unknown")] += int(row.get("text_char_count") or 0)
    return {
        "document_count": len(documents),
        "document_roles": dict(role_counts.most_common()),
        "documents_by_case": dict(case_counts.most_common()),
        "text_characters_by_role": dict(sorted(chars_by_role.items())),
        "text_count": len(text_rows),
        "text_roles": dict(text_role_counts.most_common()),
        "text_status": dict(text_status_counts.most_common()),
        "unique_cases": len(case_counts),
    }


def render_markdown(summary: dict) -> str:
    role_rows = [
        [role, count, summary["text_roles"].get(role, 0), summary["text_characters_by_role"].get(role, 0)]
        for role, count in summary["document_roles"].items()
    ]
    case_rows = [[case_id, count] for case_id, count in list(summary["documents_by_case"].items())[:25]]
    return "\n\n".join(
        [
            "# SCOTUS Case Document Collection Summary",
            f"- Documents: {summary['document_count']}",
            f"- Unique cases: {summary['unique_cases']}",
            f"- Extracted text rows: {summary['text_count']}",
            "## Roles",
            markdown_table(["Role", "Documents", "Text rows", "Text characters"], role_rows),
            "## Text Extraction Status",
            markdown_table(["Status", "Count"], [[key, value] for key, value in summary["text_status"].items()]),
            "## Top Cases By Document Count",
            markdown_table(["Case", "Documents"], case_rows),
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize collected SCOTUS case documents and extracted text.")
    parser.add_argument("--documents", type=Path, required=True)
    parser.add_argument("--text-manifest", type=Path, default=None)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-md", type=Path, required=True)
    args = parser.parse_args()

    documents = read_jsonl(args.documents)
    text_rows = read_jsonl(args.text_manifest) if args.text_manifest and args.text_manifest.exists() else []
    summary = summarize(documents, text_rows)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps({"output_json": str(args.output_json), "output_md": str(args.output_md), **summary}, indent=2))


if __name__ == "__main__":
    main()
