# TODO / Handoff Notes

## Immediate Corpus Work

- Expand `config/source_seeds.json` with official SCOTUS opinions for each justice.
- Add CourtListener API harvesting for lower-court opinions where API terms allow.
- Add GovInfo package IDs for confirmation hearings and Senate materials.
- Add Oyez profile and oral-argument metadata links.
- Add institutional archive links for speeches and academic writings.

## Pipeline Hardening

- Add SHA-256 hashing and duplicate detection across raw and processed texts.
- Add provenance snapshots for robots decisions and HTTP headers.
- Add ChromaDB backend behind the existing `Retriever` interface.
- Add tests with small local fixture HTML/PDF/TXT documents.

## Agent Quality

- Replace placeholder profile summaries with cited source-grounded profiles after corpus ingestion.
- Add issue-area classifiers and topic tags from retrieved chunks.
- Add explicit uncertainty language when a justice has sparse retrieved support.
- Add final opinion writer that only cites retrieved chunks used by majority/concurrence/dissent blocs.

