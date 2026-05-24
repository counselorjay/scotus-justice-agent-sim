from __future__ import annotations

import argparse
from pathlib import Path

from scotus_sim.io_utils import read_jsonl
from scotus_sim.models import repo_path
from scotus_sim.profiles import JUSTICE_PROFILES


def coverage_rows(metadata_dir: Path, processed_root: Path, index_root: Path) -> list[dict]:
    rows = []
    for profile in JUSTICE_PROFILES:
        metadata = read_jsonl(metadata_dir / f"{profile.slug}.jsonl")
        text_count = sum(1 for row in metadata if row.get("text_path"))
        downloaded = sum(1 for row in metadata if row.get("download_status") == "downloaded")
        chunks = read_jsonl(processed_root / profile.slug / "chunks.jsonl")
        vectors = read_jsonl(index_root / profile.slug / "vectors.jsonl")
        strength = "weak"
        if len(vectors) >= 200:
            strength = "strong"
        elif len(vectors) >= 50:
            strength = "moderate"
        rows.append(
            {
                "justice": profile.name,
                "metadata_records": len(metadata),
                "downloaded_documents": downloaded,
                "extracted_texts": text_count,
                "chunks": len(chunks),
                "indexed_vectors": len(vectors),
                "coverage": strength,
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Report dataset coverage by justice.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    parser.add_argument("--processed-root", type=Path, default=repo_path("data", "processed"))
    parser.add_argument("--index-root", type=Path, default=repo_path("data", "indexes"))
    args = parser.parse_args()
    rows = coverage_rows(args.metadata_dir, args.processed_root, args.index_root)
    print("| Justice | Metadata | Downloaded | Texts | Chunks | Vectors | Coverage |")
    print("|---|---:|---:|---:|---:|---:|---|")
    for row in rows:
        print(
            f"| {row['justice']} | {row['metadata_records']} | {row['downloaded_documents']} | "
            f"{row['extracted_texts']} | {row['chunks']} | {row['indexed_vectors']} | "
            f"{row['coverage']} |"
        )


if __name__ == "__main__":
    main()

