# Rolling Benchmark V1

- Cases: 64
- Folds: 3
- Minimum prior train years: 1

## Year Counts

- 2023: 5 cases, always-first 22/45, warnings: none
- 2024: 26 cases, always-first 129/234, warnings: none
- 2025: 12 cases, always-first 54/108, warnings: none
- 2026: 21 cases, always-first 116/189, warnings: case_outcome_skew: one side exceeds 65% of case outcomes

## Folds

- rolling_year_2024: train years 2023; test cases 26; always-first 129/234; warnings: none
- rolling_year_2025: train years 2023, 2024; test cases 12; always-first 54/108; warnings: none
- rolling_year_2026: train years 2023, 2024, 2025; test cases 21; always-first 116/189; warnings: case_outcome_skew: one side exceeds 65% of case outcomes

## Notes

- This is a rolling-year validation harness over currently available benchmark packets.
- It is not yet a broad SCDB/Oyez multi-term benchmark.
- Use train years strictly before the test year to mimic real forecasting.
