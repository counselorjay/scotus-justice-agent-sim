# Metadata JSONL Format

Each document is represented as one JSON object per line.

```json
{
  "document_id": "john_roberts-2005-confirmation-hearing",
  "justice": "John Roberts",
  "justice_slug": "john_roberts",
  "title": "Confirmation Hearing on the Nomination of John G. Roberts, Jr.",
  "date": "2005-09-12",
  "role": "testimony",
  "court_or_publication": "U.S. Senate Judiciary Committee",
  "topic_tags": ["confirmation", "judicial philosophy"],
  "url": "https://www.govinfo.gov/...",
  "citation": "S. Hrg. 109-158",
  "text_path": "data/processed/john_roberts/john_roberts-2005-confirmation-hearing.txt",
  "raw_path": "data/raw/john_roberts/john_roberts-2005-confirmation-hearing.pdf",
  "reliability_level": "official",
  "notes": "Public government hearing record.",
  "download_status": "pending",
  "source_type": "pdf"
}
```

Required fields:

- `document_id`
- `justice`
- `justice_slug`
- `title`
- `role`
- `url`
- `reliability_level`

Recommended fields:

- `date`
- `court_or_publication`
- `topic_tags`
- `citation`
- `text_path`
- `raw_path`
- `notes`
- `download_status`
- `source_type`

