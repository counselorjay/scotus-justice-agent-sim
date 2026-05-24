from __future__ import annotations

import argparse
from pathlib import Path

from scotus_sim.io_utils import read_json, read_jsonl, slugify, write_jsonl
from scotus_sim.models import DocumentMetadata, repo_path


def build_document_id(seed: dict) -> str:
    date = seed.get("date", "")
    title = slugify(seed["title"])[:80]
    slug = seed.get("justice_slug") or slugify(seed["justice"])
    return "-".join(part for part in [slug, date[:4], title] if part)


def normalize_seed(seed: dict) -> DocumentMetadata:
    seed = dict(seed)
    seed.setdefault("justice_slug", slugify(seed["justice"]))
    seed.setdefault("document_id", build_document_id(seed))
    seed.setdefault("role", "other")
    seed.setdefault("topic_tags", [])
    seed.setdefault("reliability_level", "unknown")
    seed.setdefault("download_status", "pending")
    return DocumentMetadata.from_dict(seed)


def collect(seed_path: Path, metadata_dir: Path) -> dict[str, int]:
    seeds = read_json(seed_path)
    grouped: dict[str, list[dict]] = {}
    for seed in seeds:
        metadata = normalize_seed(seed)
        grouped.setdefault(metadata.justice_slug, []).append(metadata.to_dict())

    counts = {}
    for justice_slug, rows in grouped.items():
        path = metadata_dir / f"{justice_slug}.jsonl"
        existing = {row["document_id"]: row for row in read_jsonl(path)}
        for row in rows:
            existing[row["document_id"]] = row
        merged = sorted(existing.values(), key=lambda row: (row.get("date", ""), row["title"]))
        write_jsonl(path, merged)
        counts[justice_slug] = len(merged)
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect seed source URLs into metadata JSONL files.")
    parser.add_argument("--seeds", type=Path, default=repo_path("config", "source_seeds.json"))
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    args = parser.parse_args()
    counts = collect(args.seeds, args.metadata_dir)
    for justice_slug, count in sorted(counts.items()):
        print(f"{justice_slug}: {count} metadata records")


if __name__ == "__main__":
    main()

