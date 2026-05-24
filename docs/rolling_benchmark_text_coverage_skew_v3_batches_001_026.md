# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 317 (72.21%)
- Cases with both merits sides: 284 (64.69%)
- Cases with any merits side: 304 (69.25%)
- Cases with amicus text: 306 (69.70%)
- Total predecision text chars: 497102478

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 64/64 matched (100.00%), 58 merits-pair (90.62%)
- `2022`: 20/58 matched (34.48%), 18 merits-pair (31.03%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 64/86 matched (74.42%), 56 merits-pair (65.12%)
- `10`: 14/15 matched (93.33%), 13 merits-pair (86.67%)
- `11`: 5/6 matched (83.33%), 0 merits-pair (0.00%)
- `12`: 7/9 matched (77.78%), 7 merits-pair (77.78%)
- `13`: 4/6 matched (66.67%), 3 merits-pair (50.00%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 55/75 matched (73.33%), 49 merits-pair (65.33%)
- `3`: 24/31 matched (77.42%), 22 merits-pair (70.97%)
- `4`: 11/17 matched (64.71%), 10 merits-pair (58.82%)
- `5`: 6/8 matched (75.00%), 4 merits-pair (50.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 9/14 matched (64.29%), 9 merits-pair (64.29%)
- `8`: 76/111 matched (68.47%), 73 merits-pair (65.77%)
- `9`: 33/51 matched (64.71%), 30 merits-pair (58.82%)
- `unknown`: 3/3 matched (100.00%), 3 merits-pair (100.00%)

## By Justice

- `amy_coney_barrett`: 172/294 matched (58.50%), 156 merits-pair (53.06%)
- `brett_kavanaugh`: 308/430 matched (71.63%), 275 merits-pair (63.95%)
- `clarence_thomas`: 317/439 matched (72.21%), 284 merits-pair (64.69%)
- `elena_kagan`: 316/438 matched (72.15%), 283 merits-pair (64.61%)
- `john_roberts`: 317/439 matched (72.21%), 284 merits-pair (64.69%)
- `ketanji_brown_jackson`: 58/178 matched (32.58%), 55 merits-pair (30.90%)
- `neil_gorsuch`: 316/437 matched (72.31%), 283 merits-pair (64.76%)
- `samuel_alito`: 316/436 matched (72.48%), 283 merits-pair (64.91%)
- `sonia_sotomayor`: 316/438 matched (72.15%), 284 merits-pair (64.84%)

## Side Balance

- Petitioner merits count: 285
- Respondent merits count: 303
- Petitioner-only merits count: 1
- Respondent-only merits count: 19

## Warnings

- `low_term_merits_pair_coverage`: 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: none

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
