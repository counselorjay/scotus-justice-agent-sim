from __future__ import annotations

import argparse
from pathlib import Path

from scotus_sim.io_utils import read_jsonl, write_jsonl
from scotus_sim.models import repo_path


def mark_duplicates(metadata_path: Path) -> int:
    rows = read_jsonl(metadata_path)
    seen_raw: dict[str, str] = {}
    seen_text: dict[str, str] = {}
    changed = 0
    for row in rows:
        row["duplicate_of"] = ""
        raw_sha = row.get("raw_sha256")
        text_sha = row.get("text_sha256")
        duplicate_of = ""
        if text_sha and text_sha in seen_text:
            duplicate_of = seen_text[text_sha]
        elif raw_sha and raw_sha in seen_raw:
            duplicate_of = seen_raw[raw_sha]

        if duplicate_of:
            row["duplicate_of"] = duplicate_of
            changed += 1
        else:
            if raw_sha:
                seen_raw[raw_sha] = row["document_id"]
            if text_sha:
                seen_text[text_sha] = row["document_id"]

    write_jsonl(metadata_path, rows)
    return changed


def main() -> None:
    parser = argparse.ArgumentParser(description="Mark duplicate documents by raw or extracted text hash.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    parser.add_argument("--justice", action="append")
    args = parser.parse_args()
    paths = (
        [args.metadata_dir / f"{justice}.jsonl" for justice in args.justice]
        if args.justice
        else sorted(args.metadata_dir.glob("*.jsonl"))
    )
    for path in paths:
        count = mark_duplicates(path)
        print(f"{path.name}: marked {count} duplicates")


if __name__ == "__main__":
    main()

