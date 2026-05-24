# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 267 (60.82%)
- Cases with both merits sides: 236 (53.76%)
- Cases with any merits side: 256 (58.31%)
- Cases with amicus text: 256 (58.31%)
- Total predecision text chars: 411627885

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 29/64 matched (45.31%), 23 merits-pair (35.94%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 51/86 matched (59.30%), 43 merits-pair (50.00%)
- `10`: 11/15 matched (73.33%), 10 merits-pair (66.67%)
- `11`: 3/6 matched (50.00%), 0 merits-pair (0.00%)
- `12`: 7/9 matched (77.78%), 7 merits-pair (77.78%)
- `13`: 4/6 matched (66.67%), 3 merits-pair (50.00%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 45/75 matched (60.00%), 39 merits-pair (52.00%)
- `3`: 22/31 matched (70.97%), 20 merits-pair (64.52%)
- `4`: 11/17 matched (64.71%), 10 merits-pair (58.82%)
- `5`: 5/8 matched (62.50%), 3 merits-pair (37.50%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 5/14 matched (35.71%), 5 merits-pair (35.71%)
- `8`: 65/111 matched (58.56%), 62 merits-pair (55.86%)
- `9`: 31/51 matched (60.78%), 28 merits-pair (54.90%)
- `unknown`: 1/3 matched (33.33%), 1 merits-pair (33.33%)

## By Justice

- `amy_coney_barrett`: 123/294 matched (41.84%), 109 merits-pair (37.07%)
- `brett_kavanaugh`: 258/430 matched (60.00%), 227 merits-pair (52.79%)
- `clarence_thomas`: 267/439 matched (60.82%), 236 merits-pair (53.76%)
- `elena_kagan`: 266/438 matched (60.73%), 235 merits-pair (53.65%)
- `john_roberts`: 267/439 matched (60.82%), 236 merits-pair (53.76%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 266/437 matched (60.87%), 235 merits-pair (53.78%)
- `samuel_alito`: 266/436 matched (61.01%), 235 merits-pair (53.90%)
- `sonia_sotomayor`: 266/438 matched (60.73%), 236 merits-pair (53.88%)

## Side Balance

- Petitioner merits count: 237
- Respondent merits count: 255
- Petitioner-only merits count: 1
- Respondent-only merits count: 19

## Warnings

- `low_term_merits_pair_coverage`: 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
