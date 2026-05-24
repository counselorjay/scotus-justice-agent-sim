# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 287 (65.38%)
- Cases with both merits sides: 256 (58.31%)
- Cases with any merits side: 276 (62.87%)
- Cases with amicus text: 276 (62.87%)
- Total predecision text chars: 438424143

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 49/64 matched (76.56%), 43 merits-pair (67.19%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 54/86 matched (62.79%), 46 merits-pair (53.49%)
- `10`: 11/15 matched (73.33%), 10 merits-pair (66.67%)
- `11`: 3/6 matched (50.00%), 0 merits-pair (0.00%)
- `12`: 7/9 matched (77.78%), 7 merits-pair (77.78%)
- `13`: 4/6 matched (66.67%), 3 merits-pair (50.00%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 50/75 matched (66.67%), 44 merits-pair (58.67%)
- `3`: 23/31 matched (74.19%), 21 merits-pair (67.74%)
- `4`: 11/17 matched (64.71%), 10 merits-pair (58.82%)
- `5`: 5/8 matched (62.50%), 3 merits-pair (37.50%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 8/14 matched (57.14%), 8 merits-pair (57.14%)
- `8`: 71/111 matched (63.96%), 68 merits-pair (61.26%)
- `9`: 32/51 matched (62.75%), 29 merits-pair (56.86%)
- `unknown`: 2/3 matched (66.67%), 2 merits-pair (66.67%)

## By Justice

- `amy_coney_barrett`: 142/294 matched (48.30%), 128 merits-pair (43.54%)
- `brett_kavanaugh`: 278/430 matched (64.65%), 247 merits-pair (57.44%)
- `clarence_thomas`: 287/439 matched (65.38%), 256 merits-pair (58.31%)
- `elena_kagan`: 286/438 matched (65.30%), 255 merits-pair (58.22%)
- `john_roberts`: 287/439 matched (65.38%), 256 merits-pair (58.31%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 286/437 matched (65.45%), 255 merits-pair (58.35%)
- `samuel_alito`: 286/436 matched (65.60%), 255 merits-pair (58.49%)
- `sonia_sotomayor`: 286/438 matched (65.30%), 256 merits-pair (58.45%)

## Side Balance

- Petitioner merits count: 257
- Respondent merits count: 275
- Petitioner-only merits count: 1
- Respondent-only merits count: 19

## Warnings

- `low_term_merits_pair_coverage`: 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
