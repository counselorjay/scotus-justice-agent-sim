from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from scotus_sim.collect_sources import normalize_seed
from scotus_sim.io_utils import read_jsonl, slugify, write_jsonl
from scotus_sim.models import repo_path

GOVINFO_HEARINGS_URL = "https://www.govinfo.gov/collection/supreme-court-nomination-hearings"
SCOTUS_SPEECHES_URL = "https://www.supremecourt.gov/publicinfo/speeches/speeches.aspx"
USER_AGENT = "scotus-agent-sim/0.1 educational-research-prototype"

JUSTICES = {
    "John Roberts": ("john_roberts", "John Roberts"),
    "Clarence Thomas": ("clarence_thomas", "Clarence Thomas"),
    "Samuel Alito": ("samuel_alito", "Samuel Alito"),
    "Sonia Sotomayor": ("sonia_sotomayor", "Sonia Sotomayor"),
    "Elena Kagan": ("elena_kagan", "Elena Kagan"),
    "Neil Gorsuch": ("neil_gorsuch", "Neil Gorsuch"),
    "Brett Kavanaugh": ("brett_kavanaugh", "Brett Kavanaugh"),
    "Amy Coney Barrett": ("amy_coney_barrett", "Amy Coney Barrett"),
    "Ketanji Brown Jackson": ("ketanji_brown_jackson", "Ketanji Brown Jackson"),
}

GOVINFO_HEARING_LABELS = {
    "Roberts": ("john_roberts", "John Roberts"),
    "Thomas": ("clarence_thomas", "Clarence Thomas"),
    "Alito": ("samuel_alito", "Samuel Alito"),
    "Sotomayor": ("sonia_sotomayor", "Sonia Sotomayor"),
    "Kagan": ("elena_kagan", "Elena Kagan"),
    "Gorsuch": ("neil_gorsuch", "Neil Gorsuch"),
    "Kavanaugh": ("brett_kavanaugh", "Brett Kavanaugh"),
    "Coney Barrett": ("amy_coney_barrett", "Amy Coney Barrett"),
    "Brown Jackson": ("ketanji_brown_jackson", "Ketanji Brown Jackson"),
}

MANUAL_METADATA_ONLY_SOURCES = [
    {
        "justice": "John Roberts",
        "justice_slug": "john_roberts",
        "title": "Chief Justice's Year-End Reports on the Federal Judiciary",
        "role": "other",
        "court_or_publication": "Supreme Court of the United States",
        "topic_tags": ["deep", "year-end report", "official", "metadata-only"],
        "url": "https://www.supremecourt.gov/publicinfo/year-end/year-endreports.aspx",
        "citation": "Supreme Court of the United States, Chief Justice's Year-End Reports",
        "reliability_level": "official",
        "notes": "Directory for Chief Justice Roberts's annual judiciary reports; collect linked reports separately in a later pass.",
        "source_type": "html",
        "download_status": "metadata_only",
    },
    {
        "justice": "Clarence Thomas",
        "justice_slug": "clarence_thomas",
        "title": "My Grandfather's Son: A Memoir",
        "date": "2007",
        "role": "other",
        "court_or_publication": "HarperCollins",
        "topic_tags": ["deep", "book", "memoir", "metadata-only"],
        "url": "https://www.harpercollins.com/products/my-grandfathers-son-clarence-thomas",
        "citation": "Clarence Thomas, My Grandfather's Son: A Memoir (2007)",
        "reliability_level": "publisher",
        "notes": "Copyrighted book; store bibliographic metadata/link only unless a licensed text is provided.",
        "source_type": "html",
        "download_status": "metadata_only",
    },
    {
        "justice": "Sonia Sotomayor",
        "justice_slug": "sonia_sotomayor",
        "title": "My Beloved World",
        "date": "2013",
        "role": "other",
        "court_or_publication": "Penguin Random House",
        "topic_tags": ["deep", "book", "memoir", "metadata-only"],
        "url": "https://www.penguinrandomhouse.com/books/310101/my-beloved-world-by-sonia-sotomayor/",
        "citation": "Sonia Sotomayor, My Beloved World (2013)",
        "reliability_level": "publisher",
        "notes": "Copyrighted book; store bibliographic metadata/link only unless a licensed text is provided.",
        "source_type": "html",
        "download_status": "metadata_only",
    },
    {
        "justice": "Elena Kagan",
        "justice_slug": "elena_kagan",
        "title": "Presidential Administration",
        "date": "2001",
        "role": "article",
        "court_or_publication": "Harvard Law Review",
        "topic_tags": ["deep", "article", "administrative law", "metadata-only"],
        "url": "https://harvardlawreview.org/print/vol-114/presidential-administration/",
        "citation": "Elena Kagan, Presidential Administration, 114 Harv. L. Rev. 2245 (2001)",
        "reliability_level": "institutional",
        "notes": "Law review article; store metadata/link first and verify full-text reuse permissions before storing text.",
        "source_type": "html",
        "download_status": "metadata_only",
    },
    {
        "justice": "Neil Gorsuch",
        "justice_slug": "neil_gorsuch",
        "title": "A Republic, If You Can Keep It",
        "date": "2019",
        "role": "other",
        "court_or_publication": "Penguin Random House",
        "topic_tags": ["deep", "book", "metadata-only"],
        "url": "https://www.penguinrandomhouse.com/books/592106/a-republic-if-you-can-keep-it-by-neil-gorsuch/",
        "citation": "Neil Gorsuch, A Republic, If You Can Keep It (2019)",
        "reliability_level": "publisher",
        "notes": "Copyrighted book; store bibliographic metadata/link only unless a licensed text is provided.",
        "source_type": "html",
        "download_status": "metadata_only",
    },
    {
        "justice": "Brett Kavanaugh",
        "justice_slug": "brett_kavanaugh",
        "title": "Separation of Powers During the Forty-Fourth Presidency and Beyond",
        "date": "2009",
        "role": "article",
        "court_or_publication": "Minnesota Law Review",
        "topic_tags": ["deep", "article", "separation of powers", "metadata-only"],
        "url": "https://minnesotalawreview.org/article/separation-of-powers-during-the-forty-fourth-presidency-and-beyond/",
        "citation": "Brett M. Kavanaugh, 93 Minn. L. Rev. 1454 (2009)",
        "reliability_level": "institutional",
        "notes": "Law review article; store metadata/link first and verify full-text reuse permissions before storing text.",
        "source_type": "html",
        "download_status": "metadata_only",
    },
    {
        "justice": "Amy Coney Barrett",
        "justice_slug": "amy_coney_barrett",
        "title": "Precedent and Jurisprudential Disagreement",
        "date": "2013",
        "role": "article",
        "court_or_publication": "Texas Law Review",
        "topic_tags": ["deep", "article", "stare decisis", "metadata-only"],
        "url": "https://scholarship.law.nd.edu/law_faculty_scholarship/293/",
        "citation": "Amy Coney Barrett, Precedent and Jurisprudential Disagreement, 91 Tex. L. Rev. 1711 (2013)",
        "reliability_level": "institutional",
        "notes": "Institutional repository metadata page; verify license before storing full text.",
        "source_type": "html",
        "download_status": "metadata_only",
    },
    {
        "justice": "Ketanji Brown Jackson",
        "justice_slug": "ketanji_brown_jackson",
        "title": "Lovely One: A Memoir",
        "date": "2024",
        "role": "other",
        "court_or_publication": "Penguin Random House",
        "topic_tags": ["deep", "book", "memoir", "metadata-only"],
        "url": "https://www.penguinrandomhouse.com/books/723953/lovely-one-by-ketanji-brown-jackson/",
        "citation": "Ketanji Brown Jackson, Lovely One: A Memoir (2024)",
        "reliability_level": "publisher",
        "notes": "Copyrighted book; store bibliographic metadata/link only unless a licensed text is provided.",
        "source_type": "html",
        "download_status": "metadata_only",
    },
]


def parse_date(value: str) -> str:
    value = " ".join(value.split())
    for fmt in ("%B %d, %Y", "%B %d %Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    return value


def document_id(*parts: str) -> str:
    return "-".join(slugify(part)[:80] for part in parts if part)


def get_soup(url: str) -> BeautifulSoup:
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def govinfo_hearing_rows() -> list[dict]:
    soup = get_soup(GOVINFO_HEARINGS_URL)
    rows = []
    for link in soup.find_all("a", href=True):
        label = " ".join(link.get_text(" ", strip=True).split())
        if label not in GOVINFO_HEARING_LABELS:
            continue
        justice_slug, justice = GOVINFO_HEARING_LABELS[label]
        package_id = link["href"].strip("/").split("/")[2]
        url = f"https://www.govinfo.gov/content/pkg/{package_id}/html/{package_id}.htm"
        rows.append(
            {
                "document_id": document_id(justice_slug, "govinfo", "confirmation-hearing"),
                "justice": justice,
                "justice_slug": justice_slug,
                "title": f"{justice} Supreme Court Confirmation Hearing",
                "role": "testimony",
                "court_or_publication": "GovInfo / Senate Judiciary Committee",
                "topic_tags": ["deep", "confirmation hearing", "govinfo", "testimony"],
                "url": url,
                "citation": f"Supreme Court Nomination Hearing for {justice}, GovInfo",
                "reliability_level": "official",
                "notes": (
                    "GovInfo Supreme Court nomination hearing direct HTML package. "
                    f"Collection landing page: {urljoin('https://www.govinfo.gov', link['href'])}."
                ),
                "source_type": "html",
            }
        )
    return rows


def scotus_speech_rows() -> list[dict]:
    soup = get_soup(SCOTUS_SPEECHES_URL)
    rows = []
    speaker_to_profile = {name: value for name, value in JUSTICES.items()}
    for table_row in soup.find_all("tr"):
        cells = [cell.get_text(" ", strip=True) for cell in table_row.find_all("td")]
        if len(cells) < 3:
            continue
        posted, speaker, subject = cells[:3]
        if speaker not in speaker_to_profile:
            continue
        links = table_row.find_all("a", href=True)
        if not links:
            continue
        justice_slug, justice = speaker_to_profile[speaker]
        url = urljoin(SCOTUS_SPEECHES_URL, links[0]["href"])
        source_type = "pdf" if url.lower().endswith(".pdf") else "html"
        rows.append(
            {
                "document_id": document_id(justice_slug, "scotus-speech", posted, subject),
                "justice": justice,
                "justice_slug": justice_slug,
                "title": subject,
                "date": parse_date(posted),
                "role": "speech",
                "court_or_publication": "Supreme Court of the United States",
                "topic_tags": ["deep", "speech", "official", "supremecourt.gov"],
                "url": url,
                "citation": f"{justice}, {subject}",
                "reliability_level": "official",
                "notes": "Official Supreme Court public-information speech entry.",
                "source_type": source_type,
            }
        )
    return rows


def manual_metadata_rows() -> list[dict]:
    return [
        {
            "document_id": document_id(row["justice_slug"], "manual-deep", row.get("date", ""), row["title"]),
            **row,
        }
        for row in MANUAL_METADATA_ONLY_SOURCES
    ]


def collect_deep_sources(metadata_dir: Path) -> dict[str, int]:
    grouped: dict[str, list[dict]] = {}
    for seed in [*govinfo_hearing_rows(), *scotus_speech_rows(), *manual_metadata_rows()]:
        row = normalize_seed(seed).to_dict()
        grouped.setdefault(row["justice_slug"], []).append(row)

    counts = {}
    for justice_slug, rows in grouped.items():
        path = metadata_dir / f"{justice_slug}.jsonl"
        existing = {row["document_id"]: row for row in read_jsonl(path)}
        before = len(existing)
        for row in rows:
            existing[row["document_id"]] = row
        merged = sorted(existing.values(), key=lambda row: (row.get("date", ""), row["title"], row["document_id"]))
        write_jsonl(path, merged)
        counts[justice_slug] = len(existing) - before
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect deeper institutional metadata for each justice.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    args = parser.parse_args()
    counts = collect_deep_sources(args.metadata_dir)
    for justice_slug, count in sorted(counts.items()):
        print(f"{justice_slug}: added {count} deep metadata records")


if __name__ == "__main__":
    main()
