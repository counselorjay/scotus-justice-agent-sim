# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 307 (69.93%)
- Cases with both merits sides: 275 (62.64%)
- Cases with any merits side: 295 (67.20%)
- Cases with amicus text: 296 (67.43%)
- Total predecision text chars: 486179805

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 64/64 matched (100.00%), 58 merits-pair (90.62%)
- `2022`: 10/58 matched (17.24%), 9 merits-pair (15.52%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 60/86 matched (69.77%), 52 merits-pair (60.47%)
- `10`: 14/15 matched (93.33%), 13 merits-pair (86.67%)
- `11`: 4/6 matched (66.67%), 0 merits-pair (0.00%)
- `12`: 7/9 matched (77.78%), 7 merits-pair (77.78%)
- `13`: 4/6 matched (66.67%), 3 merits-pair (50.00%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 53/75 matched (70.67%), 47 merits-pair (62.67%)
- `3`: 24/31 matched (77.42%), 22 merits-pair (70.97%)
- `4`: 11/17 matched (64.71%), 10 merits-pair (58.82%)
- `5`: 6/8 matched (75.00%), 4 merits-pair (50.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 9/14 matched (64.29%), 9 merits-pair (64.29%)
- `8`: 74/111 matched (66.67%), 71 merits-pair (63.96%)
- `9`: 32/51 matched (62.75%), 29 merits-pair (56.86%)
- `unknown`: 3/3 matched (100.00%), 3 merits-pair (100.00%)

## By Justice

- `amy_coney_barrett`: 162/294 matched (55.10%), 147 merits-pair (50.00%)
- `brett_kavanaugh`: 298/430 matched (69.30%), 266 merits-pair (61.86%)
- `clarence_thomas`: 307/439 matched (69.93%), 275 merits-pair (62.64%)
- `elena_kagan`: 306/438 matched (69.86%), 274 merits-pair (62.56%)
- `john_roberts`: 307/439 matched (69.93%), 275 merits-pair (62.64%)
- `ketanji_brown_jackson`: 48/178 matched (26.97%), 46 merits-pair (25.84%)
- `neil_gorsuch`: 306/437 matched (70.02%), 274 merits-pair (62.70%)
- `samuel_alito`: 306/436 matched (70.18%), 274 merits-pair (62.84%)
- `sonia_sotomayor`: 306/438 matched (69.86%), 275 merits-pair (62.79%)

## Side Balance

- Petitioner merits count: 276
- Respondent merits count: 294
- Petitioner-only merits count: 1
- Respondent-only merits count: 19

## Warnings

- `low_term_merits_pair_coverage`: 2022 (15.52%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: none

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
