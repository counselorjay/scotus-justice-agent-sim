# Rolling Benchmark V3 SCDB Current Justice Votes Results

Completed: 2026-05-21

## What Changed

Built the first larger rolling benchmark aligned with the project's justice-agent goal: current-justice vote-side prediction.

- Converter: `scripts/build_scdb_justice_rolling_cases.py`
- Converter tests: `tests/test_build_scdb_justice_rolling_cases.py`
- Source: `data/scdb/raw/SCDB_2025_01_justiceCentered_Citation.csv`
- Case rows: `evaluation/scdb_rolling_cases_2018_2024_current_justice_votes.jsonl`
- Audit: `output/scdb_rolling_cases_2018_2024_current_justice_votes_audit.json`
- Rolling manifest: `output/rolling_benchmark_v3_scdb_current_justice_votes_manifest.json`
- Fold files: `evaluation/rolling_benchmark_v3_scdb_current_justice_votes/`
- Rolling markdown: `docs/rolling_benchmark_v3_scdb_current_justice_votes.md`

## Vote Mapping

SCDB justice-centered rows provide:

- `partyWinning`: whether the petitioner/first party won
- `majority`: whether the justice voted with the majority or dissented

The SCDB online codebook defines `majority` as:

- `1`: dissent
- `2`: majority

Mapping rule:

- if the justice was in the majority, assign the winning party side
- if the justice dissented, assign the opposite party side
- skip ambiguous party-winning rows and rows without clear majority/dissent coding
- keep only currently serving justices for this project

Important staging note: SCDB justice-vote labels are post-decision. These rows are evaluation labels and must not be reused as pre-decision features.

## Coverage

SCDB terms 2018-2024 produce decision-year rows from 2018 through 2025.

- Cases: 439
- Current-justice vote rows: 3,529

Vote counts by justice:

| Justice | Vote rows |
| --- | ---: |
| John Roberts | 439 |
| Clarence Thomas | 439 |
| Sonia Sotomayor | 438 |
| Elena Kagan | 438 |
| Neil Gorsuch | 437 |
| Samuel Alito | 436 |
| Brett Kavanaugh | 430 |
| Amy Coney Barrett | 294 |
| Ketanji Brown Jackson | 178 |

Overall vote side counts:

- first_party: 2,248
- second_party: 1,281

## Rolling Folds

Using minimum 2 prior decision years:

| Fold | Train years | Test cases | Test vote rows | Always-first null |
| --- | --- | ---: | ---: | ---: |
| `rolling_year_2020` | 2018, 2019 | 64 | 447 | 273/447 |
| `rolling_year_2021` | 2018, 2019, 2020 | 60 | 474 | 306/474 |
| `rolling_year_2022` | 2018, 2019, 2020, 2021 | 59 | 470 | 320/470 |
| `rolling_year_2023` | 2018, 2019, 2020, 2021, 2022 | 59 | 530 | 327/530 |
| `rolling_year_2024` | 2018, 2019, 2020, 2021, 2022, 2023 | 62 | 556 | 357/556 |
| `rolling_year_2025` | 2018, 2019, 2020, 2021, 2022, 2023, 2024 | 59 | 528 | 353/528 |

## Interpretation

This should become the main validation harness for future prediction work. It is much larger than v6/v7/v8 and preserves the justice-level framing.

It also shows a major modeling challenge: the first-party/petitioner side is dominant in most recent decision years. Any promoted model has to beat a strong always-first null, not just report raw accuracy.

## Next Step

Run existing leakage-safe baselines on V3:

- always-first and always-second are already represented by the fold reports
- justice prior
- behavioral justice x issue/lower-court priors
- SCDB strict predecision feature model

Then decide whether feature-family selectors improve on rolling folds rather than the fragile v6/v7/v8 shards.
