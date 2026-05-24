#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.robotparser
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_scotus_docket_pdf_texts import compact, extract_pdf


BASE_URL = "https://www.supremecourt.gov/oral_arguments/argument_transcript/{term}"
USER_AGENT = "scotus-agent-sim research transcript collector (educational local prototype)"


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def safe_name(value: object, max_len: int = 120) -> str:
    text = re.sub(r"[^a-zA-Z0-9._-]+", "_", str(value or "").lower()).strip("_")
    return text[:max_len] or "transcript"


def parse_argument_date(value: str, term: int) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    for fmt in ("%m/%d/%y", "%m/%d/%Y"):
        try:
            parsed = datetime.strptime(text, fmt).date()
            return parsed.isoformat()
        except ValueError:
            continue
    # The Court term begins in October and continues into the next calendar year.
    match = re.match(r"^(\d{2})/(\d{2})/(\d{2})$", text)
    if match:
        month, day, year = match.groups()
        century_year = 2000 + int(year)
        if int(month) >= 10 and century_year == term + 1:
            century_year = term
        return date(century_year, int(month), int(day)).isoformat()
    return ""


def parse_decision_date(value: object) -> date | None:
    text = str(value or "").strip()
    if not text:
        return None
    for fmt in ("%Y-%m-%d", "%b %d %Y", "%B %d, %Y", "%B %d %Y"):
        try:
            return datetime.strptime(text[:10] if fmt == "%Y-%m-%d" else text, fmt).date()
        except ValueError:
            continue
    return None


def docket_key(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value or "").lower())


def load_case_map(paths: list[Path]) -> dict[str, list[dict]]:
    case_map: dict[str, list[dict]] = {}
    for path in paths:
        rows = json.loads(path.read_text(encoding="utf-8")) if path.suffix == ".json" else read_jsonl(path)
        for row in rows:
            docket = row.get("docket_number") or row.get("docket")
            if not docket:
                continue
            case_map.setdefault(docket_key(docket), []).append(
                {
                    "case_id": row.get("case_id", ""),
                    "case_name": row.get("case_name", ""),
                    "decision_date": row.get("decision_date", ""),
                    "docket_number": docket,
                }
            )
    return case_map


def allowed_by_robots(url: str, user_agent: str = USER_AGENT) -> bool:
    parser = urllib.robotparser.RobotFileParser()
    parser.set_url("https://www.supremecourt.gov/robots.txt")
    try:
        parser.read()
    except Exception:
        return True
    return parser.can_fetch(user_agent, url)


def parse_transcript_index(html: str, term: int, page_url: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        if "/argument_transcripts/" not in href and "argument_transcripts/" not in href:
            continue
        docket_number = anchor.get_text(" ", strip=True)
        table_row = anchor.find_parent("tr")
        if table_row is None:
            continue
        cells = table_row.find_all("td")
        if len(cells) < 2:
            continue
        first_cell_spans = cells[0].find_all("span")
        case_name = ""
        if len(first_cell_spans) >= 2:
            case_name = first_cell_spans[1].get_text(" ", strip=True)
        if not case_name:
            case_name = cells[0].get_text(" ", strip=True).replace(docket_number, "", 1).strip()
        argued_raw = cells[1].get_text(" ", strip=True)
        transcript_url = urljoin(page_url, href)
        rows.append(
            {
                "argument_date": parse_argument_date(argued_raw, term),
                "argument_date_raw": argued_raw,
                "case_name_official": case_name,
                "docket_number": docket_number,
                "reliability_level": "official",
                "role": "oral_argument_transcript",
                "source": "supremecourt.gov",
                "term": term,
                "transcript_url": transcript_url,
            }
        )
    return rows


def download_pdf(url: str, path: Path, *, sleep_seconds: float) -> tuple[str, str]:
    if path.exists() and path.stat().st_size > 0:
        return "cached", ""
    if not allowed_by_robots(url):
        return "blocked_by_robots", ""
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=45)
    if response.status_code != 200:
        return "download_failed", f"HTTP {response.status_code}"
    if "pdf" not in response.headers.get("content-type", "").lower() and not url.lower().endswith(".pdf"):
        return "download_failed", f"Unexpected content type {response.headers.get('content-type', '')}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)
    if sleep_seconds > 0:
        time.sleep(sleep_seconds)
    return "downloaded", ""


def enrich_rows(
    rows: list[dict],
    case_map: dict[str, list[dict]],
    *,
    pdf_root: Path,
    text_root: Path,
    download: bool,
    extract: bool,
    sleep_seconds: float,
) -> list[dict]:
    enriched = []
    seen = set()
    for row in rows:
        digest = hashlib.sha1(row["transcript_url"].encode("utf-8")).hexdigest()[:10]
        pdf_path = pdf_root / str(row["term"]) / f"{safe_name(row['docket_number'])}_{digest}.pdf"
        text_path = text_root / str(row["term"]) / f"{safe_name(row['docket_number'])}_{digest}.txt"
        matches = case_map.get(docket_key(row["docket_number"]), [{}])
        for match in matches:
            out = dict(row)
            out.update(
                {
                    "case_id": match.get("case_id", ""),
                    "case_name": match.get("case_name") or row.get("case_name_official", ""),
                    "decision_date": match.get("decision_date", ""),
                    "download_error": "",
                    "download_status": "metadata_only",
                    "extract_error": "",
                    "extract_status": "not_requested",
                    "text_char_count": 0,
                    "text_path": "",
                    "transcript_pdf_path": str(pdf_path),
                }
            )
            if download:
                status, error = download_pdf(row["transcript_url"], pdf_path, sleep_seconds=sleep_seconds)
                out["download_status"] = status
                out["download_error"] = error
            if extract and pdf_path.exists():
                try:
                    if text_path.exists():
                        text = text_path.read_text(encoding="utf-8", errors="ignore")
                    else:
                        text = compact(extract_pdf(pdf_path))
                        text_path.parent.mkdir(parents=True, exist_ok=True)
                        text_path.write_text(text + "\n", encoding="utf-8")
                    out["extract_status"] = "ok" if len(text) >= 500 else "short_text"
                    out["text_char_count"] = len(text)
                    out["text_path"] = str(text_path)
                except Exception as exc:
                    out["extract_status"] = "failed"
                    out["extract_error"] = str(exc)
            if out.get("case_id"):
                decision_date = parse_decision_date(out.get("decision_date"))
                argument_date = parse_decision_date(out.get("argument_date"))
                out["predecision_for_case"] = bool(
                    decision_date is None or argument_date is None or argument_date < decision_date
                )
            else:
                out["predecision_for_case"] = ""
            key = (out.get("case_id"), out["docket_number"], out["transcript_url"])
            if key in seen:
                continue
            seen.add(key)
            enriched.append(out)
    return enriched


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect official SCOTUS oral argument transcript metadata/PDF text.")
    parser.add_argument("--term", type=int, action="append", required=True, help="Court term year, e.g. 2024.")
    parser.add_argument("--case-map", type=Path, action="append", default=[], help="JSON/JSONL cases or docket summaries with docket_number and case_id.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pdf-root", type=Path, default=Path("data/oral_arguments/supremecourt_transcripts/pdfs"))
    parser.add_argument("--text-root", type=Path, default=Path("data/oral_arguments/supremecourt_transcripts/texts"))
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--extract", action="store_true")
    parser.add_argument("--sleep-seconds", type=float, default=0.2)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    case_map = load_case_map(args.case_map)
    collected = []
    for term in args.term:
        page_url = BASE_URL.format(term=term)
        if not allowed_by_robots(page_url):
            raise RuntimeError(f"robots.txt disallows transcript index fetch: {page_url}")
        response = requests.get(page_url, headers={"User-Agent": USER_AGENT}, timeout=30)
        response.raise_for_status()
        collected.extend(parse_transcript_index(response.text, term, page_url))
    if args.limit is not None:
        collected = collected[: args.limit]
    rows = enrich_rows(
        collected,
        case_map,
        pdf_root=args.pdf_root,
        text_root=args.text_root,
        download=args.download,
        extract=args.extract,
        sleep_seconds=args.sleep_seconds,
    )
    write_jsonl(args.output, rows)
    matched = sum(1 for row in rows if row.get("case_id"))
    extracted = sum(1 for row in rows if row.get("extract_status") == "ok")
    print(json.dumps({"output": str(args.output), "rows": len(rows), "matched_cases": matched, "extracted": extracted}, indent=2))


if __name__ == "__main__":
    main()
