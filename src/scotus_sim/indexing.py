from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from scotus_sim.io_utils import ensure_dir, read_jsonl, write_jsonl
from scotus_sim.models import repo_path
from scotus_sim.ollama_client import DEFAULT_EMBED_MODEL, DEFAULT_OLLAMA_URL, OllamaClient


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def build_index(
    chunks_path: Path,
    index_dir: Path,
    ollama_url: str = DEFAULT_OLLAMA_URL,
    model: str = DEFAULT_EMBED_MODEL,
    limit: int | None = None,
    checkpoint_every: int = 100,
) -> int:
    chunks = read_jsonl(chunks_path)
    client = OllamaClient(ollama_url)
    ensure_dir(index_dir)
    vectors_path = index_dir / "vectors.jsonl"
    active_chunks = chunks[:limit] if limit is not None else chunks
    current_chunk_ids = {chunk["chunk_id"] for chunk in active_chunks}
    indexed_by_id = {row["chunk_id"]: row for row in read_jsonl(vectors_path)}
    indexed_by_id = {
        chunk_id: row for chunk_id, row in indexed_by_id.items() if chunk_id in current_chunk_ids
    }
    total = len(chunks) if limit is None else min(limit, len(chunks))
    processed_since_checkpoint = 0
    for idx, chunk in enumerate(chunks):
        if limit is not None and idx >= limit:
            break
        if chunk["chunk_id"] in indexed_by_id and indexed_by_id[chunk["chunk_id"]].get("embedding"):
            continue
        if not chunk.get("embedding"):
            chunk["embedding"] = client.embed(chunk["text"], model=model)
        indexed_by_id[chunk["chunk_id"]] = chunk
        processed_since_checkpoint += 1
        if processed_since_checkpoint >= checkpoint_every:
            write_jsonl(vectors_path, indexed_by_id.values())
            print(f"{chunks_path.parent.name}: indexed {len(indexed_by_id)}/{total}", flush=True)
            processed_since_checkpoint = 0

    write_jsonl(vectors_path, indexed_by_id.values())
    (index_dir / "manifest.json").write_text(
        json.dumps(
            {
                "backend": "jsonl",
                "embedding_model": model,
                "ollama_url": ollama_url,
                "chunk_count": len(indexed_by_id),
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return len(indexed_by_id)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create per-justice vector indexes.")
    parser.add_argument("--processed-root", type=Path, default=repo_path("data", "processed"))
    parser.add_argument("--index-root", type=Path, default=repo_path("data", "indexes"))
    parser.add_argument("--justice", help="Optional justice slug.")
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL)
    parser.add_argument("--model", default=DEFAULT_EMBED_MODEL)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--checkpoint-every", type=int, default=100)
    args = parser.parse_args()

    if args.justice:
        chunk_paths = [args.processed_root / args.justice / "chunks.jsonl"]
    else:
        chunk_paths = sorted(args.processed_root.glob("*/chunks.jsonl"))

    for chunks_path in chunk_paths:
        slug = chunks_path.parent.name
        count = build_index(
            chunks_path,
            args.index_root / slug,
            args.ollama_url,
            args.model,
            args.limit,
            args.checkpoint_every,
        )
        print(f"{slug}: indexed {count} chunks")


if __name__ == "__main__":
    main()
