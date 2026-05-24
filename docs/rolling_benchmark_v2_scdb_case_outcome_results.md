# Rolling Benchmark V2 SCDB Case Outcome Results

Completed: 2026-05-21

## What Changed

Expanded the rolling benchmark from the current v4-v8 packet set to a larger SCDB-derived case-outcome benchmark.

- Converter: `scripts/build_scdb_rolling_cases.py`
- Converter tests: `tests/test_build_scdb_rolling_cases.py`
- Rolling harness update: `scripts/build_rolling_benchmark.py`
- SCDB case rows: `evaluation/scdb_rolling_cases_2018_2024_case_outcome.jsonl`
- SCDB audit: `output/scdb_rolling_cases_2018_2024_case_outcome_audit.json`
- Rolling manifest: `output/rolling_benchmark_v2_scdb_case_outcome_manifest.json`
- Rolling fold case files: `evaluation/rolling_benchmark_v2_scdb_case_outcome/`
- Rolling markdown: `docs/rolling_benchmark_v2_scdb_case_outcome.md`

## Scope

This is a case-outcome benchmark, not yet a justice-vote benchmark.

Source:

- Supreme Court Database 2025 Release 01
- `SCDB_2025_01_caseCentered_Docket.csv`
- SCDB terms 2018-2024

Rows:

- 511 case-outcome rows
- party-winning codes mapped to:
  - petitioner/first party wins -> `first_party`
  - respondent/second party wins -> `second_party`
- ambiguous/nonstandard party-winning code rows excluded

Important staging note: SCDB outcome labels are post-decision. These generated rows are evaluation labels and must not be reused as pre-decision features.

## Coverage

SCDB terms 2018-2024 produce decision-year rows from 2018 through 2025 because a Supreme Court term spans calendar years.

| Decision year | Cases | Always-first null |
| --- | ---: | ---: |
| 2018 | 4 | 3/4 |
| 2019 | 75 | 45/75 |
| 2020 | 81 | 56/81 |
| 2021 | 72 | 54/72 |
| 2022 | 67 | 54/67 |
| 2023 | 70 | 43/70 |
| 2024 | 72 | 50/72 |
| 2025 | 70 | 52/70 |

## Rolling Folds

Using minimum 2 prior decision years:

| Fold | Train years | Test cases | Always-first null |
| --- | --- | ---: | ---: |
| `rolling_year_2020` | 2018, 2019 | 81 | 56/81 |
| `rolling_year_2021` | 2018, 2019, 2020 | 72 | 54/72 |
| `rolling_year_2022` | 2018, 2019, 2020, 2021 | 67 | 54/67 |
| `rolling_year_2023` | 2018, 2019, 2020, 2021, 2022 | 70 | 43/70 |
| `rolling_year_2024` | 2018, 2019, 2020, 2021, 2022, 2023 | 72 | 50/72 |
| `rolling_year_2025` | 2018, 2019, 2020, 2021, 2022, 2023, 2024 | 70 | 52/70 |

## Interpretation

This is the first benchmark in the project with enough rows to support less brittle rolling validation. It also exposes why raw accuracy can mislead: several decision years have strong petitioner/first-party skew, so the always-first null is high.

The next bounded improvement should be one of:

- build a case-outcome baseline runner that can score SCDB rolling folds directly
- reconstruct justice-level vote-side rows from SCDB justice-centered data
- add pre-decision SCDB-style feature maps for these 511 rows, with outcome fields excluded

The justice-level reconstruction is probably the most important next step because it aligns this larger benchmark with the project’s core justice-agent goal.
