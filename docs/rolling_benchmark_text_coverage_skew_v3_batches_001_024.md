# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 297 (67.65%)
- Cases with both merits sides: 266 (60.59%)
- Cases with any merits side: 286 (65.15%)
- Cases with amicus text: 286 (65.15%)
- Total predecision text chars: 464145847

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 59/64 matched (92.19%), 53 merits-pair (82.81%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 60/86 matched (69.77%), 52 merits-pair (60.47%)
- `10`: 12/15 matched (80.00%), 11 merits-pair (73.33%)
- `11`: 3/6 matched (50.00%), 0 merits-pair (0.00%)
- `12`: 7/9 matched (77.78%), 7 merits-pair (77.78%)
- `13`: 4/6 matched (66.67%), 3 merits-pair (50.00%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 51/75 matched (68.00%), 45 merits-pair (60.00%)
- `3`: 23/31 matched (74.19%), 21 merits-pair (67.74%)
- `4`: 11/17 matched (64.71%), 10 merits-pair (58.82%)
- `5`: 6/8 matched (75.00%), 4 merits-pair (50.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 8/14 matched (57.14%), 8 merits-pair (57.14%)
- `8`: 72/111 matched (64.86%), 69 merits-pair (62.16%)
- `9`: 32/51 matched (62.75%), 29 merits-pair (56.86%)
- `unknown`: 2/3 matched (66.67%), 2 merits-pair (66.67%)

## By Justice

- `amy_coney_barrett`: 152/294 matched (51.70%), 138 merits-pair (46.94%)
- `brett_kavanaugh`: 288/430 matched (66.98%), 257 merits-pair (59.77%)
- `clarence_thomas`: 297/439 matched (67.65%), 266 merits-pair (60.59%)
- `elena_kagan`: 296/438 matched (67.58%), 265 merits-pair (60.50%)
- `john_roberts`: 297/439 matched (67.65%), 266 merits-pair (60.59%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 296/437 matched (67.73%), 265 merits-pair (60.64%)
- `samuel_alito`: 296/436 matched (67.89%), 265 merits-pair (60.78%)
- `sonia_sotomayor`: 296/438 matched (67.58%), 266 merits-pair (60.73%)

## Side Balance

- Petitioner merits count: 267
- Respondent merits count: 285
- Petitioner-only merits count: 1
- Respondent-only merits count: 19

## Warnings

- `low_term_merits_pair_coverage`: 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
