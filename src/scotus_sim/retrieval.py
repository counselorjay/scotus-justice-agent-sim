from __future__ import annotations

from collections import Counter
from pathlib import Path

from scotus_sim.indexing import cosine
from scotus_sim.io_utils import read_jsonl
from scotus_sim.justice_dates import parse_date
from scotus_sim.models import repo_path
from scotus_sim.ollama_client import DEFAULT_EMBED_MODEL, DEFAULT_OLLAMA_URL, OllamaClient


ROLE_BOOSTS = {
    "article": 0.08,
    "testimony": 0.05,
    "concurrence": 0.05,
    "dissent": 0.05,
    "majority": 0.04,
    "lower_court_opinion": 0.03,
    "other": 0.0,
}


def document_key(chunk: dict, metadata: dict) -> str:
    for value in (
        metadata.get("canonical_url"),
        metadata.get("url"),
        chunk.get("url"),
        metadata.get("citation"),
        chunk.get("citation"),
        metadata.get("title"),
        chunk.get("title"),
        chunk.get("document_id"),
    ):
        if value:
            return str(value).strip().lower()
    return ""


def issue_boost(chunk: dict, metadata: dict, issue_tags: list[str] | None) -> float:
    if not issue_tags:
        return 0.0
    haystack = " ".join(
        [
            chunk.get("title", ""),
            chunk.get("text", "")[:2500],
            metadata.get("court_or_publication", ""),
            " ".join(metadata.get("topic_tags", [])),
        ]
    ).lower()
    boost = 0.0
    for tag in issue_tags:
        tag = tag.lower().strip()
        if tag and tag in haystack:
            boost += 0.04
    return min(boost, 0.16)


class Retriever:
    def __init__(
        self,
        index_root: Path = repo_path("data", "indexes"),
        ollama_url: str = DEFAULT_OLLAMA_URL,
        embedding_model: str = DEFAULT_EMBED_MODEL,
    ) -> None:
        self.index_root = index_root
        self.client = OllamaClient(ollama_url)
        self.embedding_model = embedding_model
        self.metadata_dir = repo_path("data", "metadata")
        self._metadata_cache: dict[str, dict[str, dict]] = {}

    def metadata_for(self, justice_slug: str) -> dict[str, dict]:
        if justice_slug not in self._metadata_cache:
            rows = read_jsonl(self.metadata_dir / f"{justice_slug}.jsonl")
            self._metadata_cache[justice_slug] = {row["document_id"]: row for row in rows}
        return self._metadata_cache[justice_slug]

    def search(
        self,
        justice_slug: str,
        query: str,
        k: int = 5,
        cutoff_date: str | None = None,
        exclude_duplicates: bool = True,
        issue_tags: list[str] | None = None,
        candidate_pool: int = 50,
        diversify_documents: bool = True,
        max_chunks_per_document: int = 2,
    ) -> list[dict]:
        index_path = self.index_root / justice_slug / "vectors.jsonl"
        chunks = read_jsonl(index_path)
        if not chunks:
            return []
        metadata = self.metadata_for(justice_slug)
        cutoff = parse_date(cutoff_date or "")
        query_embedding = self.client.embed(query, model=self.embedding_model)
        scored = []
        for chunk in chunks:
            row_metadata = metadata.get(chunk["document_id"], {})
            if exclude_duplicates and row_metadata.get("duplicate_of"):
                continue
            doc_date = parse_date(row_metadata.get("date", ""))
            if cutoff and doc_date and doc_date >= cutoff:
                continue
            embedding = chunk.get("embedding")
            if not embedding:
                continue
            base_score = cosine(query_embedding, embedding)
            adjusted_score = (
                base_score
                + ROLE_BOOSTS.get(row_metadata.get("role", chunk.get("role", "other")), 0.0)
                + issue_boost(chunk, row_metadata, issue_tags)
            )
            scored.append((adjusted_score, base_score, chunk, row_metadata))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        candidates = scored[: max(k, candidate_pool)]
        if diversify_documents:
            selected = []
            document_counts: Counter[str] = Counter()
            deferred = []
            for item in candidates:
                _adjusted_score, _score, chunk, row_metadata = item
                key = document_key(chunk, row_metadata)
                if key and document_counts[key] >= max(1, max_chunks_per_document):
                    deferred.append(item)
                    continue
                if key:
                    document_counts[key] += 1
                selected.append(item)
                if len(selected) >= k:
                    break
            if len(selected) < k:
                selected.extend(deferred[: k - len(selected)])
        else:
            selected = candidates[:k]

        results = []
        for adjusted_score, score, chunk, row_metadata in selected:
            row = dict(chunk)
            row["score"] = score
            row["adjusted_score"] = adjusted_score
            row["document_date"] = row_metadata.get("date", "")
            row["duplicate_of"] = row_metadata.get("duplicate_of", "")
            row["topic_tags"] = row_metadata.get("topic_tags", [])
            results.append(row)
        return results
