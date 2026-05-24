# Rolling Benchmark V2 Scdb Case Outcome

- Cases: 511
- Folds: 6
- Minimum prior train years: 2

## Year Counts

- 2018: 4 cases, always-first 3/4, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2019: 75 cases, always-first 45/75, warnings: none
- 2020: 81 cases, always-first 56/81, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2021: 72 cases, always-first 54/72, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2022: 67 cases, always-first 54/67, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2023: 70 cases, always-first 43/70, warnings: none
- 2024: 72 cases, always-first 50/72, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2025: 70 cases, always-first 52/70, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes

## Folds

- rolling_year_2020: train years 2018, 2019; test cases 81; always-first 56/81; warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2021: train years 2018, 2019, 2020; test cases 72; always-first 54/72; warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2022: train years 2018, 2019, 2020, 2021; test cases 67; always-first 54/67; warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2023: train years 2018, 2019, 2020, 2021, 2022; test cases 70; always-first 43/70; warnings: none
- rolling_year_2024: train years 2018, 2019, 2020, 2021, 2022, 2023; test cases 72; always-first 50/72; warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2025: train years 2018, 2019, 2020, 2021, 2022, 2023, 2024; test cases 70; always-first 52/70; warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes

## Notes

- This is a rolling-year validation harness over currently available benchmark packets.
- It is not yet a broad SCDB/Oyez multi-term benchmark.
- Use train years strictly before the test year to mimic real forecasting.
