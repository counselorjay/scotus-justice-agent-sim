# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 357 (81.32%)
- Cases with both merits sides: 321 (73.12%)
- Cases with any merits side: 344 (78.36%)
- Cases with amicus text: 346 (78.82%)
- Total predecision text chars: 592883367

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 64/64 matched (100.00%), 58 merits-pair (90.62%)
- `2022`: 58/58 matched (100.00%), 53 merits-pair (91.38%)
- `2023`: 27/59 matched (45.76%), 26 merits-pair (44.07%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 69/86 matched (80.23%), 61 merits-pair (70.93%)
- `10`: 14/15 matched (93.33%), 13 merits-pair (86.67%)
- `11`: 5/6 matched (83.33%), 0 merits-pair (0.00%)
- `12`: 8/9 matched (88.89%), 8 merits-pair (88.89%)
- `13`: 5/6 matched (83.33%), 4 merits-pair (66.67%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 64/75 matched (85.33%), 56 merits-pair (74.67%)
- `3`: 26/31 matched (83.87%), 24 merits-pair (77.42%)
- `4`: 13/17 matched (76.47%), 12 merits-pair (70.59%)
- `5`: 6/8 matched (75.00%), 4 merits-pair (50.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 11/14 matched (78.57%), 11 merits-pair (78.57%)
- `8`: 90/111 matched (81.08%), 86 merits-pair (77.48%)
- `9`: 37/51 matched (72.55%), 34 merits-pair (66.67%)
- `unknown`: 3/3 matched (100.00%), 3 merits-pair (100.00%)

## By Justice

- `amy_coney_barrett`: 212/294 matched (72.11%), 193 merits-pair (65.65%)
- `brett_kavanaugh`: 348/430 matched (80.93%), 312 merits-pair (72.56%)
- `clarence_thomas`: 357/439 matched (81.32%), 321 merits-pair (73.12%)
- `elena_kagan`: 356/438 matched (81.28%), 320 merits-pair (73.06%)
- `john_roberts`: 357/439 matched (81.32%), 321 merits-pair (73.12%)
- `ketanji_brown_jackson`: 97/178 matched (54.49%), 91 merits-pair (51.12%)
- `neil_gorsuch`: 356/437 matched (81.46%), 320 merits-pair (73.23%)
- `samuel_alito`: 356/436 matched (81.65%), 320 merits-pair (73.39%)
- `sonia_sotomayor`: 356/438 matched (81.28%), 321 merits-pair (73.29%)

## Side Balance

- Petitioner merits count: 322
- Respondent merits count: 343
- Petitioner-only merits count: 1
- Respondent-only merits count: 22

## Warnings

- `low_term_merits_pair_coverage`: 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: none

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
