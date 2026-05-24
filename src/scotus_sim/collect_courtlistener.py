from __future__ import annotations

import argparse
import time
from pathlib import Path
from urllib.parse import urljoin

import requests

from scotus_sim.collect_sources import normalize_seed
from scotus_sim.io_utils import read_jsonl, slugify, write_jsonl
from scotus_sim.models import repo_path

COURTLISTENER_SEARCH_URL = "https://www.courtlistener.com/api/rest/v4/search/"
COURTLISTENER_PEOPLE = {
    "clarence_thomas": {
        "name": "Clarence Thomas",
        "person_id": 3200,
        "queries": [
            {"court": "scotus", "label": "scotus"},
            {"court": "cadc", "label": "dc_circuit"},
        ],
    },
    "samuel_alito": {
        "name": "Samuel Alito",
        "person_id": 77,
        "queries": [
            {"court": "scotus", "label": "scotus"},
            {"court": "ca3", "label": "third_circuit"},
        ],
    },
    "sonia_sotomayor": {
        "name": "Sonia Sotomayor",
        "person_id": 3045,
        "queries": [
            {"court": "scotus", "label": "scotus"},
            {"court": "ca2", "label": "second_circuit"},
            {"court": "nysd", "label": "sdny"},
        ],
    },
    "john_roberts": {
        "name": "John Roberts",
        "person_id": 2738,
        "queries": [
            {"court": "scotus", "label": "scotus"},
            {"court": "cadc", "label": "dc_circuit"},
        ],
    },
    "elena_kagan": {
        "name": "Elena Kagan",
        "person_id": 1691,
        "queries": [
            {"court": "scotus", "label": "scotus"},
        ],
    },
    "neil_gorsuch": {
        "name": "Neil Gorsuch",
        "person_id": 1250,
        "queries": [
            {"court": "scotus", "label": "scotus"},
            {"court": "ca10", "label": "tenth_circuit"},
        ],
    },
    "brett_kavanaugh": {
        "name": "Brett Kavanaugh",
        "person_id": 1713,
        "queries": [
            {"court": "scotus", "label": "scotus"},
            {"court": "cadc", "label": "dc_circuit"},
        ],
    },
    "amy_coney_barrett": {
        "name": "Amy Coney Barrett",
        "person_id": 8543,
        "queries": [
            {"court": "scotus", "label": "scotus"},
            {"court": "ca7", "label": "seventh_circuit"},
        ],
    },
    "ketanji_brown_jackson": {
        "name": "Ketanji Brown Jackson",
        "person_id": 1609,
        "queries": [
            {"court": "scotus", "label": "scotus"},
            {"court": "cadc", "label": "dc_circuit"},
            {"court": "dcd", "label": "ddc"},
        ],
    },
}

OPINION_ROLE_MAP = {
    "lead-opinion": "majority",
    "plurality-opinion": "majority",
    "concurrence": "concurrence",
    "concurrence-in-part": "concurrence",
    "concurring-in-the-judgment": "concurrence",
    "dissent": "dissent",
    "dissent-in-part": "dissent",
    "combined-opinion": "other",
}


def fetch_author_results(
    person_id: int,
    court: str,
    page_size: int,
    max_pages: int | None,
    delay: float,
) -> list[dict]:
    params = {
        "q": f"author_id:{person_id}",
        "type": "o",
        "court": court,
        "page_size": page_size,
    }
    results = []
    next_url: str | None = COURTLISTENER_SEARCH_URL
    pages = 0
    while next_url:
        for attempt in range(5):
            response = requests.get(
                next_url,
                params=params if next_url == COURTLISTENER_SEARCH_URL else None,
                timeout=30,
            )
            if response.status_code != 429:
                break
            wait_seconds = int(response.headers.get("Retry-After", "0") or "0") or (10 * (attempt + 1))
            print(f"Rate limited by CourtListener; sleeping {wait_seconds}s", flush=True)
            time.sleep(wait_seconds)
        response.raise_for_status()
        payload = response.json()
        results.extend(payload.get("results", []))
        next_url = payload.get("next")
        params = {}
        pages += 1
        if max_pages is not None and pages >= max_pages:
            break
        time.sleep(delay)
    return results


def metadata_from_result(justice: str, justice_slug: str, result: dict, opinion: dict, label: str) -> dict:
    title = result.get("caseName") or result.get("caseNameFull") or f"CourtListener cluster {result['cluster_id']}"
    opinion_type = opinion.get("type") or "other"
    url = opinion.get("download_url") or urljoin("https://www.courtlistener.com", result.get("absolute_url", ""))
    source_type = "pdf" if url.lower().endswith(".pdf") else "html"
    court_name = result.get("court") or result.get("court_id") or "CourtListener"
    citation = "; ".join(result.get("citation") or []) or result.get("neutralCite") or result.get("docketNumber") or ""
    document_id = "-".join(
        part
        for part in [
            justice_slug,
            label,
            result.get("dateFiled", "")[:4],
            str(result.get("cluster_id", "")),
            str(opinion.get("id", "")),
            slugify(title)[:50],
        ]
        if part
    )
    role = OPINION_ROLE_MAP.get(opinion_type, "other")
    if label != "scotus":
        role = "lower_court_opinion"
    return normalize_seed(
        {
            "document_id": document_id,
            "justice": justice,
            "justice_slug": justice_slug,
            "title": title,
            "date": result.get("dateFiled") or "",
            "role": role,
            "court_or_publication": court_name,
            "topic_tags": ["courtlistener", label, opinion_type],
            "url": url,
            "citation": citation,
            "reliability_level": "official" if "supremecourt.gov" in url else "institutional",
            "notes": (
                f"Harvested from CourtListener search API author_id={opinion.get('author_id')}; "
                f"opinion_id={opinion.get('id')}; cluster_id={result.get('cluster_id')}; "
                f"opinion_type={opinion_type}."
            ),
            "source_type": source_type,
        }
    ).to_dict()


def collect_for_justice(
    justice_slug: str,
    metadata_dir: Path,
    page_size: int,
    max_pages: int | None,
    include_revisions: bool,
    delay: float,
) -> int:
    config = COURTLISTENER_PEOPLE[justice_slug]
    existing_path = metadata_dir / f"{justice_slug}.jsonl"
    existing = {row["document_id"]: row for row in read_jsonl(existing_path)}
    added = 0
    for query in config["queries"]:
        results = fetch_author_results(config["person_id"], query["court"], page_size, max_pages, delay)
        for result in results:
            title = result.get("caseName") or ""
            if not include_revisions and "Revisions:" in title:
                continue
            for opinion in result.get("opinions", []):
                if opinion.get("author_id") != config["person_id"]:
                    continue
                row = metadata_from_result(config["name"], justice_slug, result, opinion, query["label"])
                if row["document_id"] not in existing:
                    added += 1
                existing[row["document_id"]] = row
    merged = sorted(existing.values(), key=lambda row: (row.get("date", ""), row["title"], row["document_id"]))
    write_jsonl(existing_path, merged)
    return added


def main() -> None:
    parser = argparse.ArgumentParser(description="Harvest authored opinion metadata from CourtListener.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    parser.add_argument("--justice", choices=sorted(COURTLISTENER_PEOPLE), action="append")
    parser.add_argument("--page-size", type=int, default=100)
    parser.add_argument("--max-pages", type=int)
    parser.add_argument("--include-revisions", action="store_true")
    parser.add_argument("--delay", type=float, default=1.0)
    args = parser.parse_args()

    justices = args.justice or sorted(COURTLISTENER_PEOPLE)
    for justice_slug in justices:
        added = collect_for_justice(
            justice_slug,
            args.metadata_dir,
            args.page_size,
            args.max_pages,
            args.include_revisions,
            args.delay,
        )
        total = len(read_jsonl(args.metadata_dir / f"{justice_slug}.jsonl"))
        print(f"{justice_slug}: added {added}, total {total}")


if __name__ == "__main__":
    main()
