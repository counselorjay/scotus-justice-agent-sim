from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from scotus_sim.evaluation import read_jsonl, write_jsonl

USER_AGENT = "scotus-agent-sim educational research collector; contact: local prototype"
SCOTUS_DOCKET_URL = "https://www.supremecourt.gov/search.aspx?filename=/docket/docketfiles/html/public/{docket}.html"


@dataclass(frozen=True)
class DocketDocument:
    case_id: str
    case_name: str
    docket_number: str
    docket_url: str
    document_label: str
    document_url: str
    event_date: str
    event_text: str
    phase: str
    role: str
    source: str = "supremecourt.gov"
    reliability_level: str = "official"
    local_path: str = ""
    notes: str = ""

    def as_dict(self) -> dict:
        return {
            "case_id": self.case_id,
            "case_name": self.case_name,
            "docket_number": self.docket_number,
            "docket_url": self.docket_url,
            "document_label": self.document_label,
            "document_url": self.document_url,
            "event_date": self.event_date,
            "event_text": self.event_text,
            "local_path": self.local_path,
            "notes": self.notes,
            "phase": self.phase,
            "reliability_level": self.reliability_level,
            "role": self.role,
            "source": self.source,
        }


def compact(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def safe_name(value: str, max_len: int = 120) -> str:
    text = re.sub(r"[^a-zA-Z0-9._-]+", "_", value).strip("_").lower()
    return text[:max_len] or "document"


def docket_url(docket_number: str) -> str:
    return SCOTUS_DOCKET_URL.format(docket=docket_number)


def event_date(text: str) -> str:
    match = re.match(r"([A-Z][a-z]{2} \d{2} \d{4})\b", text)
    return match.group(1) if match else ""


def classify_role(label: str, event_text: str) -> str:
    text = f"{label} {event_text}".lower()
    label_text = label.lower()
    if "proof of service" in label_text or "certificate of word count" in label_text:
        return "filing_metadata"
    if "petition" in text and "writ of certiorari" in text:
        return "cert_petition"
    if "amicus" in text or "amici" in text:
        return "amicus_brief"
    if "brief of petitioner" in text or "petitioner" in text and "brief" in text:
        return "merits_brief_petitioner"
    if "brief of respondent" in text or "respondent" in text and "brief" in text:
        return "merits_brief_respondent"
    if "reply" in text:
        return "reply_brief"
    if "joint appendix" in text or label.lower() == "appendix":
        return "joint_appendix"
    if "opinion" in text:
        return "scotus_opinion"
    if "transcript" in text or "argued" in text:
        return "oral_argument"
    if "proof of service" in text or "certificate of word count" in text:
        return "filing_metadata"
    return "case_document"


def classify_phase(event_text: str) -> str:
    text = event_text.lower()
    if "petition for a writ of certiorari" in text or "in opposition" in text:
        return "cert_stage"
    if "brief of petitioner" in text or "brief of respondent" in text or "reply of petitioner" in text:
        return "merits_stage"
    if "amicus" in text or "amici" in text:
        return "amicus_stage"
    if "argued" in text or "argument" in text:
        return "oral_argument_stage"
    if "judgment" in text or "opinion" in text:
        return "post_decision"
    return "docket_stage"


def fetch_text(session: requests.Session, url: str, timeout: int = 45) -> str:
    response = session.get(url, timeout=timeout)
    response.raise_for_status()
    return response.text


def fetch_bytes(session: requests.Session, url: str, timeout: int = 60) -> bytes:
    response = session.get(url, timeout=timeout)
    response.raise_for_status()
    return response.content


def event_blocks(soup: BeautifulSoup) -> list[tuple[str, list]]:
    blocks = []
    for anchor in soup.find_all("a", href=True):
        label = compact(anchor.get_text(" "))
        if not label:
            continue
        row = anchor.find_parent("tr")
        container = row if row is not None else anchor.parent
        event_text = compact(container.get_text(" ")) if container is not None else label
        if not event_text:
            continue
        links = container.find_all("a", href=True) if container is not None else [anchor]
        blocks.append((event_text, links))
    return blocks


def parse_docket(case: dict, html: str, docket_page_url: str) -> tuple[dict, list[DocketDocument]]:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text("\n")
    lower_court = re.search(r"Lower Ct:\s*(.+)", text)
    lower_case_numbers = re.search(r"Case Numbers:\s*(.+)", text)
    lower_decision_date = re.search(r"Decision Date:\s*(.+)", text)
    summary = {
        "case_id": case["case_id"],
        "case_name": case.get("case_name", ""),
        "docket_number": case.get("docket_number", ""),
        "docket_url": docket_page_url,
        "lower_court": compact(lower_court.group(1)) if lower_court else "",
        "lower_court_case_numbers": compact(lower_case_numbers.group(1)) if lower_case_numbers else "",
        "lower_court_decision_date": compact(lower_decision_date.group(1)) if lower_decision_date else "",
    }
    docs = []
    seen = set()
    for event_text, links in event_blocks(soup):
        date = event_date(event_text)
        for link in links:
            label = compact(link.get_text(" "))
            href = link.get("href", "")
            if not href or not label:
                continue
            url = urljoin(docket_page_url, href)
            if "DocketPDF" not in url:
                continue
            key = (event_text, label, url)
            if key in seen:
                continue
            seen.add(key)
            docs.append(
                DocketDocument(
                    case_id=case["case_id"],
                    case_name=case.get("case_name", ""),
                    docket_number=case.get("docket_number", ""),
                    docket_url=docket_page_url,
                    document_label=label,
                    document_url=url,
                    event_date=date,
                    event_text=event_text,
                    phase=classify_phase(event_text),
                    role=classify_role(label, event_text),
                )
            )
    return summary, docs


def download_document(
    session: requests.Session,
    document: DocketDocument,
    output_root: Path,
    delay_seconds: float,
) -> DocketDocument:
    digest = hashlib.sha1(document.document_url.encode("utf-8")).hexdigest()[:10]
    filename = f"{safe_name(document.event_date)}_{safe_name(document.role)}_{safe_name(document.document_label)}_{digest}.pdf"
    path = output_root / document.case_id / "pdfs" / filename
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(fetch_bytes(session, document.document_url))
        if delay_seconds:
            time.sleep(delay_seconds)
    return DocketDocument(**{**document.as_dict(), "local_path": str(path)})


def write_collection_outputs(output: Path, summary_output: Path, rows: list[dict], summaries: list[dict]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    write_jsonl(output, rows)
    summary_output.parent.mkdir(parents=True, exist_ok=True)
    summary_output.write_text(json.dumps(summaries, indent=2, sort_keys=True), encoding="utf-8")


def collect_cases(args: argparse.Namespace) -> list[dict]:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    cases = []
    seen_cases = set()
    for case_path in args.cases:
        for case in read_jsonl(case_path):
            if case["case_id"] in seen_cases:
                continue
            seen_cases.add(case["case_id"])
            cases.append(case)
    if args.limit:
        cases = cases[: args.limit]

    rows = []
    summaries = []
    errors = []
    for index, case in enumerate(cases, start=1):
        docket_number = str(case.get("docket_number") or "").strip()
        if not docket_number:
            continue
        url = docket_url(docket_number)
        try:
            html = fetch_text(session, url)
        except requests.RequestException as exc:
            error = {
                "case": case["case_id"],
                "docket_number": docket_number,
                "error": str(exc),
                "index": index,
                "url": url,
            }
            errors.append(error)
            print(json.dumps({"collection_error": error}, sort_keys=True), flush=True)
            if getattr(args, "continue_on_error", False):
                if getattr(args, "incremental_write", False):
                    write_collection_outputs(args.output, args.summary_output, rows, summaries)
                continue
            raise
        case_root = args.output_root / case["case_id"]
        case_root.mkdir(parents=True, exist_ok=True)
        html_path = case_root / "docket.html"
        html_path.write_text(html, encoding="utf-8")
        summary, documents = parse_docket(case, html, url)
        summary["docket_html_path"] = str(html_path)
        summary["document_count"] = len(documents)
        summaries.append(summary)
        for document in documents:
            if args.download_pdfs and document.role not in set(args.skip_role or []):
                try:
                    document = download_document(session, document, args.output_root, args.delay_seconds)
                except requests.RequestException as exc:
                    document = DocketDocument(**{**document.as_dict(), "notes": f"download_failed: {exc}"})
            rows.append(document.as_dict())
        if args.delay_seconds:
            time.sleep(args.delay_seconds)
        print(
            json.dumps(
                {"case": case["case_id"], "index": index, "documents": len(documents), "url": url},
                sort_keys=True,
            ),
            flush=True,
        )
        if getattr(args, "incremental_write", False):
            write_collection_outputs(args.output, args.summary_output, rows, summaries)
    write_collection_outputs(args.output, args.summary_output, rows, summaries)
    if errors and getattr(args, "error_output", None):
        args.error_output.parent.mkdir(parents=True, exist_ok=True)
        args.error_output.write_text(json.dumps(errors, indent=2, sort_keys=True), encoding="utf-8")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect official SCOTUS docket case documents.")
    parser.add_argument("--cases", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, default=Path("output/case_documents/scotus_docket_documents_v1.jsonl"))
    parser.add_argument("--summary-output", type=Path, default=Path("output/case_documents/scotus_docket_summaries_v1.json"))
    parser.add_argument("--output-root", type=Path, default=Path("data/case_documents/scotus_dockets"))
    parser.add_argument("--download-pdfs", action="store_true")
    parser.add_argument("--skip-role", action="append", default=["filing_metadata"])
    parser.add_argument("--delay-seconds", type=float, default=0.75)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--continue-on-error", action="store_true")
    parser.add_argument("--incremental-write", action="store_true")
    parser.add_argument("--error-output", type=Path, default=None)
    args = parser.parse_args()
    rows = collect_cases(args)
    print(json.dumps({"output": str(args.output), "documents": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
