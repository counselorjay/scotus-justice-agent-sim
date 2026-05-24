# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 337 (76.77%)
- Cases with both merits sides: 302 (68.79%)
- Cases with any merits side: 324 (73.80%)
- Cases with amicus text: 326 (74.26%)
- Total predecision text chars: 539474179

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 64/64 matched (100.00%), 58 merits-pair (90.62%)
- `2022`: 40/58 matched (68.97%), 36 merits-pair (62.07%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 66/86 matched (76.74%), 58 merits-pair (67.44%)
- `10`: 14/15 matched (93.33%), 13 merits-pair (86.67%)
- `11`: 5/6 matched (83.33%), 0 merits-pair (0.00%)
- `12`: 8/9 matched (88.89%), 8 merits-pair (88.89%)
- `13`: 5/6 matched (83.33%), 4 merits-pair (66.67%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 58/75 matched (77.33%), 51 merits-pair (68.00%)
- `3`: 24/31 matched (77.42%), 22 merits-pair (70.97%)
- `4`: 12/17 matched (70.59%), 11 merits-pair (64.71%)
- `5`: 6/8 matched (75.00%), 4 merits-pair (50.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 11/14 matched (78.57%), 11 merits-pair (78.57%)
- `8`: 85/111 matched (76.58%), 81 merits-pair (72.97%)
- `9`: 34/51 matched (66.67%), 31 merits-pair (60.78%)
- `unknown`: 3/3 matched (100.00%), 3 merits-pair (100.00%)

## By Justice

- `amy_coney_barrett`: 192/294 matched (65.31%), 174 merits-pair (59.18%)
- `brett_kavanaugh`: 328/430 matched (76.28%), 293 merits-pair (68.14%)
- `clarence_thomas`: 337/439 matched (76.77%), 302 merits-pair (68.79%)
- `elena_kagan`: 336/438 matched (76.71%), 301 merits-pair (68.72%)
- `john_roberts`: 337/439 matched (76.77%), 302 merits-pair (68.79%)
- `ketanji_brown_jackson`: 78/178 matched (43.82%), 73 merits-pair (41.01%)
- `neil_gorsuch`: 336/437 matched (76.89%), 301 merits-pair (68.88%)
- `samuel_alito`: 336/436 matched (77.06%), 301 merits-pair (69.04%)
- `sonia_sotomayor`: 336/438 matched (76.71%), 302 merits-pair (68.95%)

## Side Balance

- Petitioner merits count: 303
- Respondent merits count: 323
- Petitioner-only merits count: 1
- Respondent-only merits count: 21

## Warnings

- `low_term_merits_pair_coverage`: 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: none

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
