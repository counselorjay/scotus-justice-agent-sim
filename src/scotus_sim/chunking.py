from __future__ import annotations

import argparse
from pathlib import Path

from scotus_sim.io_utils import read_jsonl, write_jsonl
from scotus_sim.models import Chunk, repo_path


def chunk_text(text: str, size: int = 1800, overlap: int = 250) -> list[tuple[int, int, str]]:
    if size <= overlap:
        raise ValueError("chunk size must be greater than overlap")
    chunks = []
    start = 0
    text_len = len(text)
    while start < text_len:
        end = min(start + size, text_len)
        if end < text_len:
            boundary = max(text.rfind("\n\n", start, end), text.rfind(". ", start, end))
            if boundary > start + int(size * 0.6):
                end = boundary + 1
        chunk = text[start:end].strip()
        if chunk:
            chunks.append((start, end, chunk))
        start = max(end - overlap, end) if end == text_len else max(start + 1, end - overlap)
    return chunks


def chunks_for_metadata(metadata_path: Path, out_path: Path, size: int, overlap: int) -> int:
    rows = read_jsonl(metadata_path)
    chunks = []
    for row in rows:
        text_path = row.get("text_path")
        if not text_path:
            continue
        path = repo_path(text_path)
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for idx, (start, end, chunk) in enumerate(chunk_text(text, size=size, overlap=overlap)):
            chunks.append(
                Chunk(
                    chunk_id=f"{row['document_id']}:{idx:04d}",
                    document_id=row["document_id"],
                    justice=row["justice"],
                    justice_slug=row["justice_slug"],
                    text=chunk,
                    citation=row.get("citation") or row["title"],
                    url=row["url"],
                    title=row["title"],
                    role=row.get("role", "other"),
                    start_char=start,
                    end_char=end,
                ).to_dict()
            )
    write_jsonl(out_path, chunks)
    return len(chunks)


def main() -> None:
    parser = argparse.ArgumentParser(description="Chunk cleaned justice documents for retrieval.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    parser.add_argument("--processed-root", type=Path, default=repo_path("data", "processed"))
    parser.add_argument("--justice", help="Optional justice slug.")
    parser.add_argument("--size", type=int, default=1800)
    parser.add_argument("--overlap", type=int, default=250)
    args = parser.parse_args()

    paths = [args.metadata_dir / f"{args.justice}.jsonl"] if args.justice else sorted(args.metadata_dir.glob("*.jsonl"))
    for path in paths:
        slug = path.stem
        out_path = args.processed_root / slug / "chunks.jsonl"
        count = chunks_for_metadata(path, out_path, args.size, args.overlap)
        print(f"{slug}: wrote {count} chunks")


if __name__ == "__main__":
    main()

