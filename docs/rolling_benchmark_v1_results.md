# Rolling Benchmark V1 Results

Completed: 2026-05-21

## What Changed

Added a rolling-year benchmark harness over the currently available v4-v8 benchmark packets.

- Code: `scripts/build_rolling_benchmark.py`
- Tests: `tests/test_build_rolling_benchmark.py`
- Manifest: `output/rolling_benchmark_v1_manifest.json`
- Null baseline summary: `output/rolling_benchmark_v1_null_baselines.json`
- Fold case files: `evaluation/rolling_benchmark_v1/`
- Markdown manifest: `docs/rolling_benchmark_v1.md`

## Current Coverage

The current packet set contains 64 unique cases:

| Decision year | Cases | Always-first null |
| --- | ---: | ---: |
| 2023 | 5 | 22/45 |
| 2024 | 26 | 129/234 |
| 2025 | 12 | 54/108 |
| 2026 | 21 | 116/189 |

## Rolling Folds

| Fold | Train years | Test cases | Always-first null | Warnings |
| --- | --- | ---: | ---: | --- |
| `rolling_year_2024` | 2023 | 26 | 129/234 | none |
| `rolling_year_2025` | 2023, 2024 | 12 | 54/108 | none |
| `rolling_year_2026` | 2023, 2024, 2025 | 21 | 116/189 | case outcome skew |

## Interpretation

This is a harness milestone, not yet a strong benchmark.

The rolling interface now exists and enforces the right shape: train years strictly before the test year. But the current packets are too thin and uneven for robust model selection:

- 2023 has only 5 cases, so the 2024 fold has a very small training base.
- 2025 has only 12 cases.
- 2026 has 21 cases but includes synthetic/future-style packets and case-outcome skew.

This confirms the earlier diagnosis: v6/v7/v8 are too distribution-sensitive, and even the first rolling view is not broad enough yet.

## Next Step

Expand Rolling Benchmark V2 from external data rather than only existing held-out packets.

Best next path:

- use SCDB/Oyez to build a larger recent-term case list, likely 2018-2024
- map justice-level votes to first-party/second-party where reliable
- keep prediction-stage tiers separate:
  - cert-stage / case metadata only
  - post-briefing pre-decision
  - post-argument later
- then rerun the existing module families on rolling term folds
