# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 277 (63.10%)
- Cases with both merits sides: 246 (56.04%)
- Cases with any merits side: 266 (60.59%)
- Cases with amicus text: 266 (60.59%)
- Total predecision text chars: 423449923

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 39/64 matched (60.94%), 33 merits-pair (51.56%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 53/86 matched (61.63%), 45 merits-pair (52.33%)
- `10`: 11/15 matched (73.33%), 10 merits-pair (66.67%)
- `11`: 3/6 matched (50.00%), 0 merits-pair (0.00%)
- `12`: 7/9 matched (77.78%), 7 merits-pair (77.78%)
- `13`: 4/6 matched (66.67%), 3 merits-pair (50.00%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 47/75 matched (62.67%), 41 merits-pair (54.67%)
- `3`: 22/31 matched (70.97%), 20 merits-pair (64.52%)
- `4`: 11/17 matched (64.71%), 10 merits-pair (58.82%)
- `5`: 5/8 matched (62.50%), 3 merits-pair (37.50%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 7/14 matched (50.00%), 7 merits-pair (50.00%)
- `8`: 69/111 matched (62.16%), 66 merits-pair (59.46%)
- `9`: 31/51 matched (60.78%), 28 merits-pair (54.90%)
- `unknown`: 1/3 matched (33.33%), 1 merits-pair (33.33%)

## By Justice

- `amy_coney_barrett`: 132/294 matched (44.90%), 118 merits-pair (40.14%)
- `brett_kavanaugh`: 268/430 matched (62.33%), 237 merits-pair (55.12%)
- `clarence_thomas`: 277/439 matched (63.10%), 246 merits-pair (56.04%)
- `elena_kagan`: 276/438 matched (63.01%), 245 merits-pair (55.94%)
- `john_roberts`: 277/439 matched (63.10%), 246 merits-pair (56.04%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 276/437 matched (63.16%), 245 merits-pair (56.06%)
- `samuel_alito`: 276/436 matched (63.30%), 245 merits-pair (56.19%)
- `sonia_sotomayor`: 276/438 matched (63.01%), 246 merits-pair (56.16%)

## Side Balance

- Petitioner merits count: 247
- Respondent merits count: 265
- Petitioner-only merits count: 1
- Respondent-only merits count: 19

## Warnings

- `low_term_merits_pair_coverage`: 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
