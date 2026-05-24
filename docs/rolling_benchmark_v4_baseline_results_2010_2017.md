# Rolling Benchmark V4 Baseline Results

Predeclared V4 baseline pass over the SCDB current-justice vote-side rolling benchmark for SCDB terms 2010-2017.
All training rows precede the test fold decision year. SCDB vote and outcome labels are evaluation-only.

## Aggregate Scores

- `always_first_party`: 1691/2656 (63.67%)
- `always_second_party`: 965/2656 (36.33%)
- `behavioral_interactions`: 1664/2656 (62.65%)
- `behavioral_scdb_strict`: 1664/2656 (62.65%)
- `global_prior`: 1691/2656 (63.67%)
- `justice_prior`: 1691/2656 (63.67%)

## Fold Deltas Vs Always First

- `always_second_party`: rolling_year_2012: -69, rolling_year_2013: -106, rolling_year_2014: -125, rolling_year_2015: -126, rolling_year_2016: -35, rolling_year_2017: -182, rolling_year_2018: -83
- `behavioral_interactions`: rolling_year_2012: +15, rolling_year_2013: -18, rolling_year_2014: -15, rolling_year_2015: -1, rolling_year_2016: +9, rolling_year_2017: -12, rolling_year_2018: -5
- `behavioral_scdb_strict`: rolling_year_2012: +15, rolling_year_2013: -18, rolling_year_2014: -15, rolling_year_2015: -1, rolling_year_2016: +9, rolling_year_2017: -12, rolling_year_2018: -5
- `global_prior`: rolling_year_2012: +0, rolling_year_2013: +0, rolling_year_2014: +0, rolling_year_2015: +0, rolling_year_2016: +0, rolling_year_2017: +0, rolling_year_2018: +0
- `justice_prior`: rolling_year_2012: +0, rolling_year_2013: +0, rolling_year_2014: +0, rolling_year_2015: +0, rolling_year_2016: +0, rolling_year_2017: +0, rolling_year_2018: +0

## Promotion Guard

- Rule: candidate must beat always_first_party by at least one vote on every V4 rolling fold.
- Robust null beaters: none.
