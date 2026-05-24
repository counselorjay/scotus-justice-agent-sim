# SCDB Features V1 Results

Completed: 2026-05-21

## Source

Source: Supreme Court Database 2025 Release 01.

- Release page: `https://scdb.la.psu.edu/data/2025-release-01/`
- Release ID: `SCDB_2025_01`
- Release date: 2025-09-01
- Included terms: 1946-2024
- Dataset used: Case Centered Data, organized by docket

The SCDB release page states that case-centered data uses the case as the unit of analysis, while docket-organized data includes a row for each docket. We used docket-organized data because the held-out case packets include docket numbers.

## What Changed

Added SCDB-style feature ingestion and held-out feature generation.

- Code: `scripts/build_scdb_features.py`
- Tests: `tests/test_build_scdb_features.py`
- Raw downloaded archive: `data/scdb/raw/SCDB_2025_01_caseCentered_Docket.csv.zip`
- Raw CSV: `data/scdb/raw/SCDB_2025_01_caseCentered_Docket.csv`
- Strict feature map: `output/case_features/scdb_features_v1_strict.jsonl`
- Strict audit: `output/case_features/scdb_features_v1_strict_audit.json`
- Issue-augmented feature map: `output/case_features/scdb_features_v1_with_issue.jsonl`
- Issue-augmented audit: `output/case_features/scdb_features_v1_with_issue_audit.json`

## Leakage Discipline

The strict feature map excludes direct post-decision outcome/vote fields, including:

- `caseDisposition`
- `partyWinning`
- `decisionDirection`
- `majVotes`
- `minVotes`
- opinion writer/assigner fields
- split-vote and vote-unclear fields

The first run exposed a coverage-leak risk: unmatched 2026 cases were receiving a `scdb_matched=false` feature, which created an artificial release-coverage signal. That field was removed. Unmatched cases now contribute no SCDB features.

## Coverage

SCDB 2025 Release 01 covers terms 1946-2024, so it covers many 2024 and 2025 decisions but not the synthetic/future 2026 cases.

- Held-out rows checked: 64
- Matched by docket: 43
- Unmatched: 21

The unmatched cases are concentrated in v5/v6 future 2026 packets.

## Validation

Strict predecision-ish SCDB map:

| Preset | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| `case_global_only` | 67/108 | 43/108 | 49/108 |
| `case_both_only` | 69/108 | 42/108 | 56/108 |
| `full` | 75/108 | 48/108 | 63/108 |

Issue-augmented SCDB map:

| Preset | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| `case_global_only` | 70/108 | 57/108 | 49/108 |
| `case_both_only` | 68/108 | 43/108 | 54/108 |
| `full` | 72/108 | 47/108 | 63/108 |

Representative audits:

- v6 strict full: `output/leakage_overfit_audit_v6_structured_scdb_features_v1_strict_full.json`
- v8 strict full: `output/leakage_overfit_audit_v8_structured_scdb_features_v1_strict_full.json`

## Selector / Stacker Recheck

SCDB was added to the guarded expert selector and stacker.

Selector V2 with SCDB:

| Target | Selected | Score |
| --- | --- | ---: |
| v6 | `always_first` | 61/108 |
| v7 | `scdb_strict_full` | 48/108 |
| v8 balanced | `always_first` | 54/108 |

Stacker V2 with SCDB:

| Target | CV margins | Selected | Score |
| --- | ---: | --- | ---: |
| v6 | -45, -15 | `always_first` | 61/108 |
| v7 | -6, +1 | `always_first` | 78/108 |
| v8 balanced | +3, -50 | `always_first` | 54/108 |

## Interpretation

SCDB-style features are the strongest new structured signal since clean docket v2, especially on v6 strict full at 75/108. But they still do not transfer cleanly. The v7 selector failure is especially important: validation on v6/v8 selected `scdb_strict_full`, but target v7 dropped to 48/108.

This suggests the current three-split validation geometry is too small and too distribution-sensitive for reliable expert promotion. The next meaningful improvement is a larger rolling-term benchmark or a selector validation design that uses more than two small splits before allowing feature-family promotion.
