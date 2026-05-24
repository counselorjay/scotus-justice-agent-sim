from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import date
from pathlib import Path

from scotus_sim.io_utils import read_jsonl
from scotus_sim.models import repo_path
from scotus_sim.profiles import JUSTICE_PROFILES


def justice_summary(metadata_dir: Path, processed_root: Path, index_root: Path) -> list[dict]:
    summaries = []
    for profile in JUSTICE_PROFILES:
        metadata = read_jsonl(metadata_dir / f"{profile.slug}.jsonl")
        chunks = read_jsonl(processed_root / profile.slug / "chunks.jsonl")
        vectors = read_jsonl(index_root / profile.slug / "vectors.jsonl")
        deep_rows = [row for row in metadata if "deep" in row.get("topic_tags", [])]
        role_counts = Counter(row.get("role", "other") for row in metadata)
        deep_role_counts = Counter(row.get("role", "other") for row in deep_rows)
        summaries.append(
            {
                "justice": profile.name,
                "justice_slug": profile.slug,
                "metadata_records": len(metadata),
                "deep_metadata_records": len(deep_rows),
                "deep_downloaded_records": sum(
                    1 for row in deep_rows if row.get("download_status") == "downloaded"
                ),
                "deep_metadata_only_records": sum(
                    1 for row in deep_rows if row.get("download_status") == "metadata_only"
                ),
                "downloaded_documents": sum(
                    1 for row in metadata if row.get("download_status") == "downloaded"
                ),
                "extracted_texts": sum(1 for row in metadata if row.get("text_path")),
                "chunks": len(chunks),
                "indexed_vectors": len(vectors),
                "role_counts": dict(sorted(role_counts.items())),
                "deep_role_counts": dict(sorted(deep_role_counts.items())),
            }
        )
    return summaries


def write_markdown(path: Path, report: dict) -> None:
    lines = [
        "# Deep Dataset Report",
        "",
        f"Generated: {report['generated']}",
        "",
        "## Summary",
        "",
        "The DEEP pass adds higher-value institutional and metadata-only sources on top of the existing full-court corpus.",
        "Downloaded public sources were processed into text/chunks/indexes where allowed; copyrighted books and some scholarship are metadata-only until licensed or clearly reusable text is available.",
        "",
        "| Justice | Metadata | Deep Records | Deep Downloaded | Deep Metadata-Only | Texts | Chunks | Vectors |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in report["justices"]:
        lines.append(
            f"| {row['justice']} | {row['metadata_records']} | {row['deep_metadata_records']} | "
            f"{row['deep_downloaded_records']} | {row['deep_metadata_only_records']} | "
            f"{row['extracted_texts']} | {row['chunks']} | {row['indexed_vectors']} |"
        )
    lines.extend(
        [
            "",
            "## Added Source Channels",
            "",
            "- GovInfo Supreme Court nomination hearing landing pages for all nine current justices.",
            "- Official Supreme Court public-information speeches for current justices listed on the Court's speeches page.",
            "- Metadata-only book, memoir, and scholarly article records for selected justices, preserving links and citations without storing copyrighted full text.",
            "",
            "## Next Deepening Pass",
            "",
            "- Resolve GovInfo package granules into direct PDF/TXT hearing parts where available.",
            "- Add law-review/institutional repository metadata for each justice with license status.",
            "- Add solicitor-general briefs, government service writings, and White House/DOJ archive records where public and relevant.",
            "- Re-run retrieval QA against hard residual benchmark cases after each corpus expansion.",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Write a DEEP dataset coverage report.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    parser.add_argument("--processed-root", type=Path, default=repo_path("data", "processed"))
    parser.add_argument("--index-root", type=Path, default=repo_path("data", "indexes"))
    parser.add_argument("--json-output", type=Path, default=repo_path("output", "deep_dataset_report.json"))
    parser.add_argument("--md-output", type=Path, default=repo_path("docs", "deep_dataset_report.md"))
    args = parser.parse_args()

    report = {
        "generated": date.today().isoformat(),
        "justices": justice_summary(args.metadata_dir, args.processed_root, args.index_root),
    }
    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(args.md_output, report)
    print(f"Wrote {args.json_output}")
    print(f"Wrote {args.md_output}")


if __name__ == "__main__":
    main()
