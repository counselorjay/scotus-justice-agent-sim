from __future__ import annotations

import json

from scotus_sim.retrieval import Retriever


class FakeClient:
    def embed(self, _query: str, model: str) -> list[float]:
        return [1.0, 0.0]


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )


def test_search_diversifies_top_chunks_by_document(tmp_path):
    justice = "elena_kagan"
    index_root = tmp_path / "indexes"
    metadata_dir = tmp_path / "metadata"
    write_jsonl(
        index_root / justice / "vectors.jsonl",
        [
            {
                "chunk_id": "a1",
                "document_id": "doc-a",
                "title": "Dominant Opinion",
                "text": "first chunk",
                "embedding": [1.0, 0.0],
                "role": "other",
                "url": "https://example.test/a",
            },
            {
                "chunk_id": "a2",
                "document_id": "doc-a",
                "title": "Dominant Opinion",
                "text": "second chunk",
                "embedding": [0.99, 0.01],
                "role": "other",
                "url": "https://example.test/a",
            },
            {
                "chunk_id": "b1",
                "document_id": "doc-b",
                "title": "Second Opinion",
                "text": "third chunk",
                "embedding": [0.95, 0.05],
                "role": "other",
                "url": "https://example.test/b",
            },
        ],
    )
    write_jsonl(
        metadata_dir / f"{justice}.jsonl",
        [
            {"document_id": "doc-a", "title": "Dominant Opinion", "url": "https://example.test/a"},
            {"document_id": "doc-b", "title": "Second Opinion", "url": "https://example.test/b"},
        ],
    )
    retriever = Retriever(index_root=index_root)
    retriever.metadata_dir = metadata_dir
    retriever.client = FakeClient()

    results = retriever.search(justice, "query", k=2, candidate_pool=3, max_chunks_per_document=1)

    assert [row["chunk_id"] for row in results] == ["a1", "b1"]


def test_search_default_allows_limited_same_document_depth(tmp_path):
    justice = "sonia_sotomayor"
    index_root = tmp_path / "indexes"
    metadata_dir = tmp_path / "metadata"
    write_jsonl(
        index_root / justice / "vectors.jsonl",
        [
            {
                "chunk_id": "a1",
                "document_id": "doc-a",
                "title": "Dominant Opinion",
                "text": "first chunk",
                "embedding": [1.0, 0.0],
                "role": "other",
                "url": "https://example.test/a",
            },
            {
                "chunk_id": "a2",
                "document_id": "doc-a",
                "title": "Dominant Opinion",
                "text": "second chunk",
                "embedding": [0.99, 0.01],
                "role": "other",
                "url": "https://example.test/a",
            },
            {
                "chunk_id": "a3",
                "document_id": "doc-a",
                "title": "Dominant Opinion",
                "text": "third chunk",
                "embedding": [0.98, 0.02],
                "role": "other",
                "url": "https://example.test/a",
            },
            {
                "chunk_id": "b1",
                "document_id": "doc-b",
                "title": "Second Opinion",
                "text": "fourth chunk",
                "embedding": [0.95, 0.05],
                "role": "other",
                "url": "https://example.test/b",
            },
        ],
    )
    write_jsonl(
        metadata_dir / f"{justice}.jsonl",
        [
            {"document_id": "doc-a", "title": "Dominant Opinion", "url": "https://example.test/a"},
            {"document_id": "doc-b", "title": "Second Opinion", "url": "https://example.test/b"},
        ],
    )
    retriever = Retriever(index_root=index_root)
    retriever.metadata_dir = metadata_dir
    retriever.client = FakeClient()

    results = retriever.search(justice, "query", k=3, candidate_pool=4)

    assert [row["chunk_id"] for row in results] == ["a1", "a2", "b1"]


def test_search_can_preserve_raw_score_order_when_diversity_disabled(tmp_path):
    justice = "john_roberts"
    index_root = tmp_path / "indexes"
    metadata_dir = tmp_path / "metadata"
    write_jsonl(
        index_root / justice / "vectors.jsonl",
        [
            {
                "chunk_id": "a1",
                "document_id": "doc-a",
                "title": "Dominant Opinion",
                "text": "first chunk",
                "embedding": [1.0, 0.0],
                "role": "other",
                "url": "https://example.test/a",
            },
            {
                "chunk_id": "a2",
                "document_id": "doc-a",
                "title": "Dominant Opinion",
                "text": "second chunk",
                "embedding": [0.99, 0.01],
                "role": "other",
                "url": "https://example.test/a",
            },
            {
                "chunk_id": "b1",
                "document_id": "doc-b",
                "title": "Second Opinion",
                "text": "third chunk",
                "embedding": [0.95, 0.05],
                "role": "other",
                "url": "https://example.test/b",
            },
        ],
    )
    write_jsonl(
        metadata_dir / f"{justice}.jsonl",
        [
            {"document_id": "doc-a", "title": "Dominant Opinion", "url": "https://example.test/a"},
            {"document_id": "doc-b", "title": "Second Opinion", "url": "https://example.test/b"},
        ],
    )
    retriever = Retriever(index_root=index_root)
    retriever.metadata_dir = metadata_dir
    retriever.client = FakeClient()

    results = retriever.search(
        justice,
        "query",
        k=2,
        candidate_pool=3,
        diversify_documents=False,
    )

    assert [row["chunk_id"] for row in results] == ["a1", "a2"]
