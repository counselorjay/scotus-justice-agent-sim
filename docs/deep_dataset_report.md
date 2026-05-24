# Deep Dataset Report

Generated: 2026-05-16

## Summary

The DEEP pass adds higher-value institutional and metadata-only sources on top of the existing full-court corpus.
Downloaded public sources were processed into text/chunks/indexes where allowed; copyrighted books and some scholarship are metadata-only until licensed or clearly reusable text is available.

| Justice | Metadata | Deep Records | Deep Downloaded | Deep Metadata-Only | Texts | Chunks | Vectors |
|---|---:|---:|---:|---:|---:|---:|---:|
| John Roberts | 121 | 2 | 1 | 1 | 68 | 5870 | 5870 |
| Clarence Thomas | 238 | 2 | 1 | 1 | 96 | 4128 | 4128 |
| Samuel Alito | 103 | 1 | 1 | 0 | 84 | 5813 | 5813 |
| Sonia Sotomayor | 224 | 2 | 1 | 1 | 86 | 3336 | 3336 |
| Elena Kagan | 95 | 2 | 1 | 1 | 79 | 5783 | 5783 |
| Neil Gorsuch | 93 | 2 | 1 | 1 | 71 | 5487 | 5487 |
| Brett Kavanaugh | 75 | 2 | 1 | 1 | 68 | 5144 | 5144 |
| Amy Coney Barrett | 121 | 2 | 1 | 1 | 73 | 3935 | 3935 |
| Ketanji Brown Jackson | 41 | 5 | 4 | 1 | 40 | 2526 | 2526 |

## Added Source Channels

- GovInfo Supreme Court nomination hearing landing pages for all nine current justices.
- Official Supreme Court public-information speeches for current justices listed on the Court's speeches page.
- Metadata-only book, memoir, and scholarly article records for selected justices, preserving links and citations without storing copyrighted full text.

## Next Deepening Pass

- Resolve GovInfo package granules into direct PDF/TXT hearing parts where available.
- Add law-review/institutional repository metadata for each justice with license status.
- Add solicitor-general briefs, government service writings, and White House/DOJ archive records where public and relevant.
- Re-run retrieval QA against hard residual benchmark cases after each corpus expansion.
