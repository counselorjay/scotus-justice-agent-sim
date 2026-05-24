#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

USER_AGENT = "scotus-agent-sim educational research collector; contact: local prototype"
SCOTUS_DOCKET_URL = "https://www.supremecourt.gov/search.aspx?filename=/docket/docketfiles/html/public/{docket}.html"


def compact(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()


def safe_name(value, max_len=120):
    text = re.sub(r"[^a-zA-Z0-9._-]+", "_", str(value or "")).strip("_").lower()
    return (text[:max_len] or "document")


def read_jsonl(path):
    rows = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def fetch(url, timeout=60):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


class DocketParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.all_text = []
        self.in_tr = False
        self.tr_text = []
        self.tr_links = []
        self.rows = []
        self.current_link = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag.lower() == "tr":
            self.in_tr = True
            self.tr_text = []
            self.tr_links = []
        if tag.lower() == "a" and attrs.get("href"):
            self.current_link = {"href": attrs["href"], "text": []}

    def handle_data(self, data):
        text = html.unescape(data)
        self.all_text.append(text)
        if self.in_tr:
            self.tr_text.append(text)
        if self.current_link is not None:
            self.current_link["text"].append(text)

    def handle_endtag(self, tag):
        if tag.lower() == "a" and self.current_link is not None:
            self.tr_links.append(
                {
                    "href": self.current_link["href"],
                    "label": compact(" ".join(self.current_link["text"])),
                }
            )
            self.current_link = None
        if tag.lower() == "tr" and self.in_tr:
            self.rows.append(
                {
                    "event_text": compact(" ".join(self.tr_text)),
                    "links": list(self.tr_links),
                }
            )
            self.in_tr = False


def event_date(text):
    match = re.match(r"([A-Z][a-z]{2} \d{2} \d{4})\b", text)
    return match.group(1) if match else ""


def classify_role(label, event_text):
    text = ("%s %s" % (label, event_text)).lower()
    label_text = label.lower()
    if "proof of service" in label_text or "certificate of word count" in label_text:
        return "filing_metadata"
    if "amicus" in text or "amici" in text:
        return "amicus_brief"
    if "petition" in text and "writ of certiorari" in text:
        return "cert_petition"
    if ("brief of petitioner" in text) or ("petitioner" in text and "brief" in text):
        return "merits_brief_petitioner"
    if ("brief of respondent" in text) or ("respondent" in text and "brief" in text):
        return "merits_brief_respondent"
    if "reply" in text:
        return "reply_brief"
    if "joint appendix" in text or label.lower() == "appendix":
        return "joint_appendix"
    if "transcript" in text or "argued" in text:
        return "oral_argument"
    return "case_document"


def classify_phase(event_text):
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


def extract_summary(case, docket_url, text):
    def grab(pattern):
        match = re.search(pattern, text)
        return compact(match.group(1)) if match else ""

    return {
        "case_id": case["case_id"],
        "case_name": case.get("case_name", ""),
        "docket_number": case.get("docket_number", ""),
        "docket_url": docket_url,
        "lower_court": grab(r"Lower Ct:\s*(.+?)\s+Case Numbers:"),
        "lower_court_case_numbers": grab(r"Case Numbers:\s*(.+?)\s+Decision Date:"),
        "lower_court_decision_date": grab(r"Decision Date:\s*([A-Za-z]+ \d{1,2}, \d{4})"),
    }


def parse_case(case, output_root):
    docket_number = str(case.get("docket_number") or "").strip()
    if not docket_number:
        return None, []
    url = SCOTUS_DOCKET_URL.format(docket=docket_number)
    content = fetch(url)
    html_text = content.decode("utf-8", errors="replace")
    parser = DocketParser()
    parser.feed(html_text)
    case_root = Path(output_root) / case["case_id"]
    case_root.mkdir(parents=True, exist_ok=True)
    html_path = case_root / "docket.html"
    html_path.write_text(html_text, encoding="utf-8")
    page_text = compact(" ".join(parser.all_text))
    summary = extract_summary(case, url, page_text)
    summary["docket_html_path"] = str(html_path)
    rows = []
    seen = set()
    for row in parser.rows:
        event_text = row["event_text"]
        for link in row["links"]:
            href = link["href"]
            label = link["label"]
            document_url = urljoin(url, href)
            if "DocketPDF" not in document_url or not label:
                continue
            key = (event_text, label, document_url)
            if key in seen:
                continue
            seen.add(key)
            role = classify_role(label, event_text)
            rows.append(
                {
                    "case_id": case["case_id"],
                    "case_name": case.get("case_name", ""),
                    "docket_number": docket_number,
                    "docket_url": url,
                    "document_label": label,
                    "document_url": document_url,
                    "event_date": event_date(event_text),
                    "event_text": event_text,
                    "local_path": "",
                    "notes": "",
                    "phase": classify_phase(event_text),
                    "reliability_level": "official",
                    "role": role,
                    "source": "supremecourt.gov",
                }
            )
    summary["document_count"] = len(rows)
    return summary, rows


def download_pdf(row, output_root):
    digest = hashlib.sha1(row["document_url"].encode("utf-8")).hexdigest()[:10]
    filename = "%s_%s_%s_%s.pdf" % (
        safe_name(row["event_date"]),
        safe_name(row["role"]),
        safe_name(row["document_label"]),
        digest,
    )
    path = Path(output_root) / row["case_id"] / "pdfs" / filename
    if path.exists():
        row["local_path"] = str(path)
        return row
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.write_bytes(fetch(row["document_url"]))
        row["local_path"] = str(path)
    except Exception as exc:
        row["notes"] = "download_failed: %s" % exc
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", action="append", required=True)
    parser.add_argument("--output", default="output/case_documents/scotus_docket_documents_v1.jsonl")
    parser.add_argument("--summary-output", default="output/case_documents/scotus_docket_summaries_v1.json")
    parser.add_argument("--output-root", default="data/case_documents/scotus_dockets")
    parser.add_argument("--download-pdfs", action="store_true")
    parser.add_argument("--skip-role", action="append", default=["filing_metadata"])
    parser.add_argument("--delay-seconds", type=float, default=0.75)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    cases = []
    seen = set()
    for path in args.cases:
        for case in read_jsonl(path):
            if case["case_id"] in seen:
                continue
            seen.add(case["case_id"])
            cases.append(case)
    if args.limit:
        cases = cases[: args.limit]

    summaries = []
    documents = []
    skip_roles = set(args.skip_role or [])
    for index, case in enumerate(cases, start=1):
        try:
            summary, rows = parse_case(case, args.output_root)
            if summary:
                summaries.append(summary)
            for row in rows:
                if args.download_pdfs and row["role"] not in skip_roles:
                    row = download_pdf(row, args.output_root)
                    time.sleep(args.delay_seconds)
                documents.append(row)
            print(json.dumps({"index": index, "case": case["case_id"], "documents": len(rows)}), flush=True)
        except Exception as exc:
            summaries.append({"case_id": case.get("case_id"), "error": str(exc)})
            print(json.dumps({"index": index, "case": case.get("case_id"), "error": str(exc)}), flush=True)
        time.sleep(args.delay_seconds)

    write_jsonl(args.output, documents)
    Path(args.summary_output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.summary_output).write_text(json.dumps(summaries, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"documents": len(documents), "output": args.output, "summaries": args.summary_output}, indent=2))


if __name__ == "__main__":
    main()
