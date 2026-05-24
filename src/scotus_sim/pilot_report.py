from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from scotus_sim.io_utils import read_jsonl
from scotus_sim.models import repo_path


def report_for_justice(justice_slug: str, metadata_dir: Path, processed_root: Path, index_root: Path) -> dict:
    rows = read_jsonl(metadata_dir / f"{justice_slug}.jsonl")
    chunks = read_jsonl(processed_root / justice_slug / "chunks.jsonl")
    vectors = read_jsonl(index_root / justice_slug / "vectors.jsonl")
    statuses = Counter(row.get("download_status", "unknown") for row in rows)
    roles = Counter(row.get("role", "unknown") for row in rows)
    reliability = Counter(row.get("reliability_level", "unknown") for row in rows)
    source_types = Counter(row.get("source_type", "unknown") for row in rows)
    duplicates = sum(1 for row in rows if row.get("duplicate_of"))
    extracted = sum(1 for row in rows if row.get("text_path"))
    return {
        "justice_slug": justice_slug,
        "metadata_records": len(rows),
        "download_statuses": dict(statuses),
        "roles": dict(roles),
        "reliability_levels": dict(reliability),
        "source_types": dict(source_types),
        "duplicates": duplicates,
        "extracted_texts": extracted,
        "chunks": len(chunks),
        "indexed_vectors": len(vectors),
        "metadata_path": str((metadata_dir / f"{justice_slug}.jsonl").relative_to(repo_path())),
        "chunk_path": str((processed_root / justice_slug / "chunks.jsonl").relative_to(repo_path())),
        "index_path": str((index_root / justice_slug / "vectors.jsonl").relative_to(repo_path())),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Write a Roberts/Kagan pilot dataset report.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    parser.add_argument("--processed-root", type=Path, default=repo_path("data", "processed"))
    parser.add_argument("--index-root", type=Path, default=repo_path("data", "indexes"))
    parser.add_argument("--justice", action="append")
    parser.add_argument("--output", type=Path, default=repo_path("output", "pilot_dataset_report.json"))
    args = parser.parse_args()
    justices = args.justice or ["john_roberts", "elena_kagan"]
    payload = {
        "generated_for": justices,
        "reports": [
            report_for_justice(justice, args.metadata_dir, args.processed_root, args.index_root)
            for justice in justices
        ],
        "notes": [
            "Counts reflect locally harvested and downloadable public materials.",
            "CourtListener Revisions records are skipped by default to reduce duplicate slip opinions.",
            "duplicate_of marks exact raw/text duplicates only, not near-duplicate revised opinions.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(payload, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
