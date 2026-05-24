# Rolling Benchmark V3 Structured Sweep Results

Fold-level regularized structured-feature sweep over the SCDB current-justice vote-side benchmark.
Each candidate trains on prior rolling years only and predicts the next decision year.

## Aggregate Scores

- `case_both_only`: 1614/2656 (60.77%)
- `case_global_only`: 1576/2656 (59.34%)
- `case_interaction_only`: 1595/2656 (60.05%)
- `full`: 1595/2656 (60.05%)
- `issue_only`: 1557/2656 (58.62%)
- `justice_issue_only`: 1547/2656 (58.25%)
- `justice_lower_only`: 1611/2656 (60.66%)
- `justice_only`: 1645/2656 (61.94%)
- `lower_only`: 1608/2656 (60.54%)
- `no_case_features`: 1544/2656 (58.13%)

## Fold Deltas Vs Always First

- `case_both_only`: rolling_year_2012: +1, rolling_year_2013: -4, rolling_year_2014: -29, rolling_year_2015: -35, rolling_year_2016: +18, rolling_year_2017: -34, rolling_year_2018: +6
- `case_global_only`: rolling_year_2012: -6, rolling_year_2013: -10, rolling_year_2014: -46, rolling_year_2015: -35, rolling_year_2016: +13, rolling_year_2017: -37, rolling_year_2018: +6
- `case_interaction_only`: rolling_year_2012: -3, rolling_year_2013: -5, rolling_year_2014: -24, rolling_year_2015: -13, rolling_year_2016: +10, rolling_year_2017: -56, rolling_year_2018: -5
- `full`: rolling_year_2012: +5, rolling_year_2013: -5, rolling_year_2014: -34, rolling_year_2015: -26, rolling_year_2016: +13, rolling_year_2017: -53, rolling_year_2018: +4
- `issue_only`: rolling_year_2012: +25, rolling_year_2013: -30, rolling_year_2014: -30, rolling_year_2015: -24, rolling_year_2016: +25, rolling_year_2017: -102, rolling_year_2018: +2
- `justice_issue_only`: rolling_year_2012: +17, rolling_year_2013: -15, rolling_year_2014: -39, rolling_year_2015: -30, rolling_year_2016: +20, rolling_year_2017: -98, rolling_year_2018: +1
- `justice_lower_only`: rolling_year_2012: -24, rolling_year_2013: -7, rolling_year_2014: +6, rolling_year_2015: -9, rolling_year_2016: -2, rolling_year_2017: -44, rolling_year_2018: +0
- `justice_only`: rolling_year_2012: +0, rolling_year_2013: +0, rolling_year_2014: +0, rolling_year_2015: +0, rolling_year_2016: +0, rolling_year_2017: -46, rolling_year_2018: +0
- `lower_only`: rolling_year_2012: -20, rolling_year_2013: -11, rolling_year_2014: +7, rolling_year_2015: -9, rolling_year_2016: +1, rolling_year_2017: -51, rolling_year_2018: +0
- `no_case_features`: rolling_year_2012: +14, rolling_year_2013: -24, rolling_year_2014: -37, rolling_year_2015: -40, rolling_year_2016: +17, rolling_year_2017: -87, rolling_year_2018: +10

## Promotion Guard

- Rule: candidate must beat always_first_party by at least one vote on every V3 rolling fold.
- Robust null beaters: none.
