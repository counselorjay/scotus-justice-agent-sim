# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 217 (49.43%)
- Cases with both merits sides: 195 (44.42%)
- Cases with any merits side: 210 (47.84%)
- Cases with amicus text: 206 (46.92%)
- Total predecision text chars: 319943581

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 43/64 matched (67.19%), 36 merits-pair (56.25%)
- `2021`: 0/64 matched (0.00%), 0 merits-pair (0.00%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 44/86 matched (51.16%), 37 merits-pair (43.02%)
- `10`: 10/15 matched (66.67%), 9 merits-pair (60.00%)
- `11`: 2/6 matched (33.33%), 0 merits-pair (0.00%)
- `12`: 6/9 matched (66.67%), 6 merits-pair (66.67%)
- `13`: 3/6 matched (50.00%), 3 merits-pair (50.00%)
- `14`: 3/4 matched (75.00%), 2 merits-pair (50.00%)
- `2`: 34/75 matched (45.33%), 30 merits-pair (40.00%)
- `3`: 15/31 matched (48.39%), 14 merits-pair (45.16%)
- `4`: 7/17 matched (41.18%), 7 merits-pair (41.18%)
- `5`: 4/8 matched (50.00%), 2 merits-pair (25.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 4/14 matched (28.57%), 4 merits-pair (28.57%)
- `8`: 57/111 matched (51.35%), 56 merits-pair (50.45%)
- `9`: 25/51 matched (49.02%), 22 merits-pair (43.14%)
- `unknown`: 1/3 matched (33.33%), 1 merits-pair (33.33%)

## By Justice

- `amy_coney_barrett`: 74/294 matched (25.17%), 69 merits-pair (23.47%)
- `brett_kavanaugh`: 208/430 matched (48.37%), 186 merits-pair (43.26%)
- `clarence_thomas`: 217/439 matched (49.43%), 195 merits-pair (44.42%)
- `elena_kagan`: 216/438 matched (49.32%), 194 merits-pair (44.29%)
- `john_roberts`: 217/439 matched (49.43%), 195 merits-pair (44.42%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 216/437 matched (49.43%), 194 merits-pair (44.39%)
- `samuel_alito`: 216/436 matched (49.54%), 194 merits-pair (44.50%)
- `sonia_sotomayor`: 216/438 matched (49.32%), 195 merits-pair (44.52%)

## Side Balance

- Petitioner merits count: 196
- Respondent merits count: 209
- Petitioner-only merits count: 1
- Respondent-only merits count: 14

## Warnings

- `low_term_merits_pair_coverage`: 2021 (0.00%), 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: amy_coney_barrett (23.47%), ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
