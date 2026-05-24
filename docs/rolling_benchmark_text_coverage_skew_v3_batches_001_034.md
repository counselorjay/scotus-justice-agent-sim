# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 397 (90.43%)
- Cases with both merits sides: 356 (81.09%)
- Cases with any merits side: 381 (86.79%)
- Cases with amicus text: 385 (87.70%)
- Total predecision text chars: 689181175

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 64/64 matched (100.00%), 58 merits-pair (90.62%)
- `2022`: 58/58 matched (100.00%), 53 merits-pair (91.38%)
- `2023`: 59/59 matched (100.00%), 55 merits-pair (93.22%)
- `2024`: 21/63 matched (33.33%), 19 merits-pair (30.16%)

## By Issue Area

- `1`: 77/86 matched (89.53%), 67 merits-pair (77.91%)
- `10`: 15/15 matched (100.00%), 14 merits-pair (93.33%)
- `11`: 6/6 matched (100.00%), 0 merits-pair (0.00%)
- `12`: 8/9 matched (88.89%), 8 merits-pair (88.89%)
- `13`: 6/6 matched (100.00%), 5 merits-pair (83.33%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 68/75 matched (90.67%), 59 merits-pair (78.67%)
- `3`: 28/31 matched (90.32%), 26 merits-pair (83.87%)
- `4`: 16/17 matched (94.12%), 15 merits-pair (88.24%)
- `5`: 8/8 matched (100.00%), 6 merits-pair (75.00%)
- `6`: 3/3 matched (100.00%), 3 merits-pair (100.00%)
- `7`: 14/14 matched (100.00%), 14 merits-pair (100.00%)
- `8`: 99/111 matched (89.19%), 94 merits-pair (84.68%)
- `9`: 42/51 matched (82.35%), 39 merits-pair (76.47%)
- `unknown`: 3/3 matched (100.00%), 3 merits-pair (100.00%)

## By Justice

- `amy_coney_barrett`: 252/294 matched (85.71%), 228 merits-pair (77.55%)
- `brett_kavanaugh`: 388/430 matched (90.23%), 347 merits-pair (80.70%)
- `clarence_thomas`: 397/439 matched (90.43%), 356 merits-pair (81.09%)
- `elena_kagan`: 396/438 matched (90.41%), 355 merits-pair (81.05%)
- `john_roberts`: 397/439 matched (90.43%), 356 merits-pair (81.09%)
- `ketanji_brown_jackson`: 136/178 matched (76.40%), 125 merits-pair (70.22%)
- `neil_gorsuch`: 396/437 matched (90.62%), 355 merits-pair (81.24%)
- `samuel_alito`: 395/436 matched (90.60%), 354 merits-pair (81.19%)
- `sonia_sotomayor`: 396/438 matched (90.41%), 356 merits-pair (81.28%)

## Side Balance

- Petitioner merits count: 357
- Respondent merits count: 380
- Petitioner-only merits count: 1
- Respondent-only merits count: 24

## Warnings

- `low_term_merits_pair_coverage`: none
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: none

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
