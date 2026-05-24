# Roberts/Kagan Pilot Dataset Report

Generated: 2026-05-12

## Scope

The pilot dataset covers John Roberts and Elena Kagan first, using:

- CourtListener search API metadata filtered by justice `author_id`
- Official `supremecourt.gov` PDF download URLs exposed by CourtListener
- Curated official confirmation-hearing records
- Curated institutional Kagan scholarship sources

CourtListener `Revisions:` records were skipped during metadata harvesting to reduce duplicate slip
opinion records. Exact raw/text duplicate detection found no exact duplicates in the downloaded set.

## Current Counts

| Justice | Metadata | Downloaded | Extracted | Chunks | Vectors | Coverage |
|---|---:|---:|---:|---:|---:|---|
| John Roberts | 119 | 68 | 68 | 5,879 | 5,879 | strong |
| Elena Kagan | 93 | 79 | 79 | 4,937 | 4,937 | strong |

## Role Classification

Role labels are conservative. CourtListener often exposes `combined-opinion` PDFs, so many records
remain `other` until a more precise opinion parser is added.

| Justice | Majority | Concurrence | Dissent | Article | Testimony | Other |
|---|---:|---:|---:|---:|---:|---:|
| John Roberts | 8 | 13 | 12 | 0 | 1 | 85 |
| Elena Kagan | 5 | 11 | 9 | 2 | 1 | 65 |

## Known Gaps

- Some older `supremecourt.gov` URLs from CourtListener now return 404.
- Some newer official PDFs were skipped by the robots.txt check.
- Congress.gov blocked one Roberts hearing text page with HTTP 403, though the official GovInfo PDF
  record is also in the manifest.
- Roberts lower-court D.C. Circuit metadata was harvested where CourtListener search exposed it, but
  several records are metadata-only because full downloadable text was not available through a public
  URL accepted by the downloader.
- Role classification is intentionally incomplete until the project has a parser for individual
  opinions inside combined SCOTUS PDFs.

## Output Files

- Metadata: `data/metadata/john_roberts.jsonl`, `data/metadata/elena_kagan.jsonl`
- Raw downloads: `data/raw/john_roberts/`, `data/raw/elena_kagan/`
- Cleaned text and chunks: `data/processed/john_roberts/`, `data/processed/elena_kagan/`
- Vector indexes: `data/indexes/john_roberts/`, `data/indexes/elena_kagan/`
- Machine-readable report: `output/pilot_dataset_report.json`

