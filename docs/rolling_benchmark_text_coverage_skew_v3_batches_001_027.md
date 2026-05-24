# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 327 (74.49%)
- Cases with both merits sides: 293 (66.74%)
- Cases with any merits side: 314 (71.53%)
- Cases with amicus text: 316 (71.98%)
- Total predecision text chars: 517758073

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 64/64 matched (100.00%), 58 merits-pair (90.62%)
- `2022`: 30/58 matched (51.72%), 27 merits-pair (46.55%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 64/86 matched (74.42%), 56 merits-pair (65.12%)
- `10`: 14/15 matched (93.33%), 13 merits-pair (86.67%)
- `11`: 5/6 matched (83.33%), 0 merits-pair (0.00%)
- `12`: 8/9 matched (88.89%), 8 merits-pair (88.89%)
- `13`: 5/6 matched (83.33%), 4 merits-pair (66.67%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 55/75 matched (73.33%), 49 merits-pair (65.33%)
- `3`: 24/31 matched (77.42%), 22 merits-pair (70.97%)
- `4`: 12/17 matched (70.59%), 11 merits-pair (64.71%)
- `5`: 6/8 matched (75.00%), 4 merits-pair (50.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 10/14 matched (71.43%), 10 merits-pair (71.43%)
- `8`: 81/111 matched (72.97%), 77 merits-pair (69.37%)
- `9`: 34/51 matched (66.67%), 31 merits-pair (60.78%)
- `unknown`: 3/3 matched (100.00%), 3 merits-pair (100.00%)

## By Justice

- `amy_coney_barrett`: 182/294 matched (61.90%), 165 merits-pair (56.12%)
- `brett_kavanaugh`: 318/430 matched (73.95%), 284 merits-pair (66.05%)
- `clarence_thomas`: 327/439 matched (74.49%), 293 merits-pair (66.74%)
- `elena_kagan`: 326/438 matched (74.43%), 292 merits-pair (66.67%)
- `john_roberts`: 327/439 matched (74.49%), 293 merits-pair (66.74%)
- `ketanji_brown_jackson`: 68/178 matched (38.20%), 64 merits-pair (35.96%)
- `neil_gorsuch`: 326/437 matched (74.60%), 292 merits-pair (66.82%)
- `samuel_alito`: 326/436 matched (74.77%), 292 merits-pair (66.97%)
- `sonia_sotomayor`: 326/438 matched (74.43%), 293 merits-pair (66.89%)

## Side Balance

- Petitioner merits count: 294
- Respondent merits count: 313
- Petitioner-only merits count: 1
- Respondent-only merits count: 20

## Warnings

- `low_term_merits_pair_coverage`: 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: none

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
