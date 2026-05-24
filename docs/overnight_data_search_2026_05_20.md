# Overnight Data Search

Started: 2026-05-20

## Goal

Collect new pre-decision data that can support the next accuracy jump beyond packet-only feature engineering.

Priority data:

- official SCOTUS docket metadata,
- lower-court court, case number, and decision date,
- cert-stage filings,
- merits petitioner/respondent briefs,
- amicus briefs,
- reply briefs,
- joint appendices,
- local PDF paths for later text extraction and structured feature extraction.

## Source

Primary source for this run:

- `supremecourt.gov` public docket pages and linked `DocketPDF` documents.

This keeps the first deep pass on official public materials.

## New Collector

Primary repo collector:

- `src/scotus_sim/collect_case_documents.py`
- CLI: `scotus-collect-case-documents`

M5 Max standalone collector:

- `scripts/run_scotus_docket_deep_search.py`

The standalone script uses only Python standard library modules so it can run on the current M5 Max Python 3.9 environment without installing dependencies.

## M5 Max Run

Host:

- `georges-macbook-pro`

Remote working directory:

- `/Users/george/Documents/Codex/scotus-deep-data-search-2026-05-20`

Process:

- started under `nohup caffeinate -dimsu`
- initial PID observed: `74657`

Command shape:

```sh
python3 scripts/run_scotus_docket_deep_search.py \
  --cases evaluation/cases_v1.jsonl \
  --cases evaluation/cases_v2.jsonl \
  --cases evaluation/cases_v3_holdout.jsonl \
  --cases evaluation/cases_v4_merits_holdout.jsonl \
  --cases evaluation/cases_v5_merits_unseen.jsonl \
  --cases evaluation/cases_v6_merits_unseen.jsonl \
  --cases evaluation/cases_v7_merits_unseen.jsonl \
  --cases evaluation/cases_v8_merits_balanced_unseen.jsonl \
  --output output/case_documents/scotus_docket_documents_v1.jsonl \
  --summary-output output/case_documents/scotus_docket_summaries_v1.json \
  --output-root data/case_documents/scotus_dockets \
  --download-pdfs \
  --skip-role filing_metadata \
  --delay-seconds 0.45
```

Inspect status:

```sh
ssh george@georges-macbook-pro 'cd /Users/george/Documents/Codex/scotus-deep-data-search-2026-05-20 && pgrep -fl "run_scotus_docket_deep_search|caffeinate" && tail -n 40 logs/scotus_docket_deep_search_*.log && du -sh data/case_documents/scotus_dockets'
```

## Early Smoke Result

Local smoke test on `Muldrow v. City of St. Louis`:

- found 77 official docket PDF links,
- extracted lower court as the Eighth Circuit,
- extracted lower-court case number `(20-2975)`,
- extracted lower-court decision date `April 4, 2022`.

Early M5 Max run status:

- older hand-built case files without docket numbers correctly produced zero documents,
- first Oyez-derived case with docket data produced 43 documents,
- PDFs began downloading successfully.

## Next Steps After Completion

1. Sync `output/case_documents/` and `data/case_documents/` back from M5 Max.
2. Extract text from downloaded PDFs.
3. Build deterministic lower-court-winner/disposition features from docket summaries and lower-court records where available.
4. Extract brief argument features from petitioner/respondent/SG/amicus briefs.
5. Re-run feature modules under the null-aware selector protocol.
