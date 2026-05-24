# Rolling Benchmark V4 Scdb Current Justice Votes 2010 2017

- Cases: 607
- Folds: 7
- Minimum prior train years: 2

## Year Counts

- 2010: 3 cases, always-first 9/13, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2011: 85 cases, always-first 253/397, warnings: case_outcome_skew: one side exceeds 65% of case outcomes
- 2012: 76 cases, always-first 221/373, warnings: none
- 2013: 84 cases, always-first 261/416, warnings: case_outcome_skew: one side exceeds 65% of case outcomes
- 2014: 73 cases, always-first 243/361, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2015: 72 cases, always-first 243/360, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2016: 77 cases, always-first 208/381, warnings: none
- 2017: 67 cases, always-first 267/352, warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- 2018: 70 cases, always-first 248/413, warnings: case_outcome_skew: one side exceeds 65% of case outcomes

## Folds

- rolling_year_2012: train years 2010, 2011; test cases 76; always-first 221/373; warnings: none
- rolling_year_2013: train years 2010, 2011, 2012; test cases 84; always-first 261/416; warnings: case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2014: train years 2010, 2011, 2012, 2013; test cases 73; always-first 243/361; warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2015: train years 2010, 2011, 2012, 2013, 2014; test cases 72; always-first 243/360; warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2016: train years 2010, 2011, 2012, 2013, 2014, 2015; test cases 77; always-first 208/381; warnings: none
- rolling_year_2017: train years 2010, 2011, 2012, 2013, 2014, 2015, 2016; test cases 67; always-first 267/352; warnings: vote_side_skew: one side exceeds 65% of justice-vote rows, case_outcome_skew: one side exceeds 65% of case outcomes
- rolling_year_2018: train years 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017; test cases 70; always-first 248/413; warnings: case_outcome_skew: one side exceeds 65% of case outcomes

## Notes

- This is a rolling-year validation harness over currently available benchmark packets.
- It is not yet a broad SCDB/Oyez multi-term benchmark.
- Use train years strictly before the test year to mimic real forecasting.
