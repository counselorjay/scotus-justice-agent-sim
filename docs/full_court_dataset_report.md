# Full Court Dataset Report

Generated: 2026-05-12

## Summary

All nine currently serving justices now have local metadata, downloaded public text where allowed,
cleaned text, chunks, and per-justice vector indexes built with `bge-m3:latest` on the M5 Max
Ollama endpoint.

| Justice | Metadata | Downloaded | Extracted | Chunks | Vectors | Coverage |
|---|---:|---:|---:|---:|---:|---|
| John Roberts | 119 | 67 | 67 | 5,879 | 5,879 | strong |
| Clarence Thomas | 236 | 95 | 95 | 4,127 | 4,127 | strong |
| Samuel Alito | 102 | 83 | 83 | 5,812 | 5,812 | strong |
| Sonia Sotomayor | 222 | 85 | 85 | 3,335 | 3,335 | strong |
| Elena Kagan | 93 | 78 | 78 | 4,937 | 4,937 | strong |
| Neil Gorsuch | 91 | 70 | 70 | 4,398 | 4,398 | strong |
| Brett Kavanaugh | 73 | 67 | 67 | 3,538 | 3,538 | strong |
| Amy Coney Barrett | 119 | 72 | 72 | 3,000 | 3,000 | strong |
| Ketanji Brown Jackson | 36 | 36 | 36 | 1,492 | 1,492 | strong |

Total indexed chunks: 36,518.

## Sources Used

- CourtListener search API, filtered by justice `author_id`
- Official `supremecourt.gov` PDF links exposed by CourtListener
- Official SCOTUS biography pages
- Lower-court records exposed by CourtListener for justices with pre-SCOTUS federal judicial service
- Curated pilot sources for Roberts and Kagan, including confirmation and institutional scholarship links

## Known Gaps

- This is not yet a truly exhaustive scholarly bibliography for each justice. It is a strong local
  public-text corpus built from implemented source channels.
- Some official PDFs were skipped due to robots.txt or failed due to stale/forbidden URLs.
- CourtListener `Revisions:` records are skipped by default to reduce duplicate slip-opinion noise.
- Exact duplicates are marked, but the chunker currently still includes duplicate-marked records.
  Barrett’s corpus has 41 exact duplicates, so her indexed corpus should be dedupe-filtered next.
- Role classification is conservative and based on surface text patterns. Combined opinion PDFs often
  remain `other` until a proper opinion-section parser is added.
- Non-SCOTUS writings such as books, speeches, interviews, testimony, and law review articles are not
  complete for all justices yet.

## Verification

- `ruff check src scripts` passed.
- `compileall src scripts` passed.
- Retrieval smoke test returned at least one indexed hit for every justice.
- No long-running indexing jobs remained after completion.

Machine-readable report: `output/full_court_dataset_report.json`.

