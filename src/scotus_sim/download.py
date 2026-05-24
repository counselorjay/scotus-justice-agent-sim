from __future__ import annotations

import argparse
import json
import mimetypes
import urllib.robotparser
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

from scotus_sim.io_utils import ensure_dir, read_jsonl, sha256_bytes, write_jsonl
from scotus_sim.models import repo_path

USER_AGENT = "scotus-agent-sim/0.1 educational-research-prototype"


def robots_allowed(url: str, user_agent: str = USER_AGENT) -> tuple[bool, str]:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    parser = urllib.robotparser.RobotFileParser()
    parser.set_url(robots_url)
    try:
        parser.read()
    except Exception:
        return False, robots_url
    return parser.can_fetch(user_agent, url), robots_url


def extension_for(response: requests.Response, url: str, source_type: str) -> str:
    if source_type in {"pdf", "html", "txt"}:
        return {"pdf": ".pdf", "html": ".html", "txt": ".txt"}[source_type]
    content_type = response.headers.get("content-type", "").split(";")[0].strip()
    guessed = mimetypes.guess_extension(content_type)
    if guessed:
        return ".html" if guessed in {".htm"} else guessed
    suffix = Path(urlparse(url).path).suffix
    return suffix or ".html"


def row_matches_topic(row: dict, topic_tag: str | None) -> bool:
    if not topic_tag:
        return True
    return topic_tag in {str(tag).lower() for tag in row.get("topic_tags", [])}


def download_metadata_file(
    metadata_path: Path,
    raw_root: Path,
    limit: int | None = None,
    topic_tag: str | None = None,
) -> int:
    rows = read_jsonl(metadata_path)
    changed = 0
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    attempted = 0
    for row in rows:
        if not row_matches_topic(row, topic_tag):
            continue
        if limit is not None and attempted >= limit:
            break
        attempted += 1
        if row.get("download_status") in {"downloaded", "metadata_only", "skipped_copyright"}:
            continue
        if row.get("download_status") == "downloaded" and row.get("raw_path"):
            continue

        url = row["url"]
        allowed, robots_url = robots_allowed(url)
        provenance = {
            "document_id": row["document_id"],
            "url": url,
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "robots_url": robots_url,
            "robots_allowed": allowed,
            "user_agent": USER_AGENT,
        }
        provenance_dir = ensure_dir(raw_root / row["justice_slug"] / "_provenance")
        provenance_path = provenance_dir / f"{row['document_id']}.json"
        row["provenance_path"] = str(provenance_path.relative_to(repo_path()))
        if not allowed:
            row["download_status"] = "skipped_robots"
            row["notes"] = (row.get("notes", "") + " robots.txt disallowed or unavailable.").strip()
            provenance["download_status"] = row["download_status"]
            provenance_path.write_text(json.dumps(provenance, indent=2, sort_keys=True), encoding="utf-8")
            changed += 1
            continue

        try:
            response = session.get(url, timeout=30)
            response.raise_for_status()
        except requests.RequestException as exc:
            row["download_status"] = "failed"
            row["notes"] = (row.get("notes", "") + f" Download failed: {exc}").strip()
            provenance["download_status"] = row["download_status"]
            provenance["error"] = str(exc)
            provenance_path.write_text(json.dumps(provenance, indent=2, sort_keys=True), encoding="utf-8")
            changed += 1
            continue

        ext = extension_for(response, url, row.get("source_type", ""))
        raw_dir = ensure_dir(raw_root / row["justice_slug"])
        raw_path = raw_dir / f"{row['document_id']}{ext}"
        raw_path.write_bytes(response.content)
        row["raw_path"] = str(raw_path.relative_to(repo_path()))
        row["raw_sha256"] = sha256_bytes(response.content)
        row["download_status"] = "downloaded"
        provenance["download_status"] = row["download_status"]
        provenance["status_code"] = response.status_code
        provenance["content_type"] = response.headers.get("content-type", "")
        provenance["content_length"] = response.headers.get("content-length", "")
        provenance["raw_path"] = row["raw_path"]
        provenance["raw_sha256"] = row["raw_sha256"]
        provenance_path.write_text(json.dumps(provenance, indent=2, sort_keys=True), encoding="utf-8")
        changed += 1

    write_jsonl(metadata_path, rows)
    return changed


def main() -> None:
    parser = argparse.ArgumentParser(description="Download public documents when robots.txt allows.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    parser.add_argument("--raw-root", type=Path, default=repo_path("data", "raw"))
    parser.add_argument("--justice", help="Optional justice slug.")
    parser.add_argument("--limit", type=int)
    parser.add_argument(
        "--topic-tag",
        help="Only attempt rows with this topic tag, matched case-insensitively.",
    )
    args = parser.parse_args()

    paths = [args.metadata_dir / f"{args.justice}.jsonl"] if args.justice else sorted(args.metadata_dir.glob("*.jsonl"))
    for path in paths:
        changed = download_metadata_file(path, args.raw_root, args.limit, args.topic_tag.lower() if args.topic_tag else None)
        print(f"{path.name}: updated {changed} records")


if __name__ == "__main__":
    main()
