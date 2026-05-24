from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


VALID_ROLES = {
    "majority",
    "concurrence",
    "dissent",
    "lower_court_opinion",
    "article",
    "speech",
    "testimony",
    "interview",
    "other",
}


@dataclass(slots=True)
class DocumentMetadata:
    document_id: str
    justice: str
    justice_slug: str
    title: str
    role: str
    url: str
    reliability_level: str
    date: str = ""
    court_or_publication: str = ""
    topic_tags: list[str] = field(default_factory=list)
    citation: str = ""
    text_path: str = ""
    raw_path: str = ""
    notes: str = ""
    download_status: str = "pending"
    source_type: str = ""
    raw_sha256: str = ""
    text_sha256: str = ""
    duplicate_of: str = ""
    provenance_path: str = ""

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "DocumentMetadata":
        role = value.get("role", "other")
        if role not in VALID_ROLES:
            role = "other"
        return cls(
            document_id=value["document_id"],
            justice=value["justice"],
            justice_slug=value["justice_slug"],
            title=value["title"],
            role=role,
            url=value["url"],
            reliability_level=value.get("reliability_level", "unknown"),
            date=value.get("date", ""),
            court_or_publication=value.get("court_or_publication", ""),
            topic_tags=list(value.get("topic_tags", [])),
            citation=value.get("citation", ""),
            text_path=value.get("text_path", ""),
            raw_path=value.get("raw_path", ""),
            notes=value.get("notes", ""),
            download_status=value.get("download_status", "pending"),
            source_type=value.get("source_type", ""),
            raw_sha256=value.get("raw_sha256", ""),
            text_sha256=value.get("text_sha256", ""),
            duplicate_of=value.get("duplicate_of", ""),
            provenance_path=value.get("provenance_path", ""),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "document_id": self.document_id,
            "justice": self.justice,
            "justice_slug": self.justice_slug,
            "title": self.title,
            "date": self.date,
            "role": self.role,
            "court_or_publication": self.court_or_publication,
            "topic_tags": self.topic_tags,
            "url": self.url,
            "citation": self.citation,
            "text_path": self.text_path,
            "raw_path": self.raw_path,
            "reliability_level": self.reliability_level,
            "notes": self.notes,
            "download_status": self.download_status,
            "source_type": self.source_type,
            "raw_sha256": self.raw_sha256,
            "text_sha256": self.text_sha256,
            "duplicate_of": self.duplicate_of,
            "provenance_path": self.provenance_path,
        }


@dataclass(slots=True)
class Chunk:
    chunk_id: str
    document_id: str
    justice: str
    justice_slug: str
    text: str
    citation: str
    url: str
    title: str
    role: str
    start_char: int
    end_char: int
    embedding: list[float] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "document_id": self.document_id,
            "justice": self.justice,
            "justice_slug": self.justice_slug,
            "text": self.text,
            "citation": self.citation,
            "url": self.url,
            "title": self.title,
            "role": self.role,
            "start_char": self.start_char,
            "end_char": self.end_char,
            "embedding": self.embedding,
        }


def repo_path(*parts: str) -> Path:
    cwd = Path.cwd()
    if (cwd / "pyproject.toml").exists() and (cwd / "data").exists():
        return cwd.joinpath(*parts)
    return Path(__file__).resolve().parents[2].joinpath(*parts)
