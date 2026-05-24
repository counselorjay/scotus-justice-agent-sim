# Rolling Benchmark V3 Scdb Current Justice Votes

- Cases: 439
- Folds: 6
- Minimum prior train years: 2

## Year Counts

- 2018: 3 cases, always-first 13/19, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2019: 73 cases, always-first 299/505, warnings: none
- 2020: 64 cases, always-first 273/447, warnings: case_outcome_skew: one side exceeds 65% of case outcomes
- 2021: 60 cases, always-first 306/474, warnings: case_outcome_skew: one side exceeds 65% of case outcomes
- 2022: 59 cases, always-first 320/470, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2023: 59 cases, always-first 327/530, warnings: none
- 2024: 62 cases, always-first 357/556, warnings: case_outcome_skew: one side exceeds 65% of case outcomes
- 2025: 59 cases, always-first 353/528, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes

## Folds

- rolling_year_2020: train years 2018, 2019; test cases 64; always-first 273/447; warnings: case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2021: train years 2018, 2019, 2020; test cases 60; always-first 306/474; warnings: case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2022: train years 2018, 2019, 2020, 2021; test cases 59; always-first 320/470; warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2023: train years 2018, 2019, 2020, 2021, 2022; test cases 59; always-first 327/530; warnings: none
- rolling_year_2024: train years 2018, 2019, 2020, 2021, 2022, 2023; test cases 62; always-first 357/556; warnings: case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2025: train years 2018, 2019, 2020, 2021, 2022, 2023, 2024; test cases 59; always-first 353/528; warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes

## Notes

- This is a rolling-year validation harness over currently available benchmark packets.
- It is not yet a broad SCDB/Oyez multi-term benchmark.
- Use train years strictly before the test year to mimic real forecasting.
