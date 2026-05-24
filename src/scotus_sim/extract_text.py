from __future__ import annotations

import argparse
from html.parser import HTMLParser
from pathlib import Path

from bs4 import BeautifulSoup
from pypdf import PdfReader

from scotus_sim.io_utils import compact_whitespace, ensure_dir, read_jsonl, sha256_text, write_jsonl
from scotus_sim.models import repo_path


class _FallbackHTMLTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.parts.append(data)


def extract_html(path: Path) -> str:
    html = path.read_text(encoding="utf-8", errors="ignore")
    try:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        return soup.get_text("\n")
    except Exception:
        parser = _FallbackHTMLTextParser()
        parser.feed(html)
        return "\n".join(parser.parts)


def extract_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n\n".join(pages)


def extract_any(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return extract_pdf(path)
    if suffix in {".html", ".htm"}:
        return extract_html(path)
    return path.read_text(encoding="utf-8", errors="ignore")


def process_metadata_file(metadata_path: Path, processed_root: Path) -> int:
    rows = read_jsonl(metadata_path)
    changed = 0
    for row in rows:
        raw_path = row.get("raw_path")
        if not raw_path:
            continue
        source = repo_path(raw_path)
        if not source.exists():
            continue
        out_dir = ensure_dir(processed_root / row["justice_slug"])
        out_path = out_dir / f"{row['document_id']}.txt"
        try:
            text = compact_whitespace(extract_any(source))
        except Exception as exc:
            row["notes"] = (row.get("notes", "") + f" Text extraction failed: {exc}").strip()
            continue
        out_path.write_text(text + "\n", encoding="utf-8")
        row["text_path"] = str(out_path.relative_to(repo_path()))
        row["text_sha256"] = sha256_text(text)
        changed += 1
    write_jsonl(metadata_path, rows)
    return changed


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract and clean downloaded source text.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    parser.add_argument("--processed-root", type=Path, default=repo_path("data", "processed"))
    parser.add_argument("--justice", help="Optional justice slug.")
    args = parser.parse_args()

    paths = [args.metadata_dir / f"{args.justice}.jsonl"] if args.justice else sorted(args.metadata_dir.glob("*.jsonl"))
    for path in paths:
        changed = process_metadata_file(path, args.processed_root)
        print(f"{path.name}: extracted {changed} documents")


if __name__ == "__main__":
    main()
