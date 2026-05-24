# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 167 (38.04%)
- Cases with both merits sides: 153 (34.85%)
- Cases with any merits side: 163 (37.13%)
- Cases with amicus text: 158 (35.99%)
- Total predecision text chars: 244292854

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 51/58 matched (87.93%), 45 merits-pair (77.59%)
- `2020`: 0/64 matched (0.00%), 0 merits-pair (0.00%)
- `2021`: 0/64 matched (0.00%), 0 merits-pair (0.00%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 30/86 matched (34.88%), 26 merits-pair (30.23%)
- `10`: 9/15 matched (60.00%), 8 merits-pair (53.33%)
- `11`: 0/6 matched (0.00%), 0 merits-pair (0.00%)
- `12`: 5/9 matched (55.56%), 5 merits-pair (55.56%)
- `13`: 2/6 matched (33.33%), 2 merits-pair (33.33%)
- `14`: 2/4 matched (50.00%), 2 merits-pair (50.00%)
- `2`: 27/75 matched (36.00%), 24 merits-pair (32.00%)
- `3`: 12/31 matched (38.71%), 11 merits-pair (35.48%)
- `4`: 6/17 matched (35.29%), 6 merits-pair (35.29%)
- `5`: 3/8 matched (37.50%), 1 merits-pair (12.50%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 3/14 matched (21.43%), 3 merits-pair (21.43%)
- `8`: 48/111 matched (43.24%), 47 merits-pair (42.34%)
- `9`: 18/51 matched (35.29%), 16 merits-pair (31.37%)
- `unknown`: 0/3 matched (0.00%), 0 merits-pair (0.00%)

## By Justice

- `amy_coney_barrett`: 43/294 matched (14.63%), 42 merits-pair (14.29%)
- `brett_kavanaugh`: 158/430 matched (36.74%), 144 merits-pair (33.49%)
- `clarence_thomas`: 167/439 matched (38.04%), 153 merits-pair (34.85%)
- `elena_kagan`: 166/438 matched (37.90%), 152 merits-pair (34.70%)
- `john_roberts`: 167/439 matched (38.04%), 153 merits-pair (34.85%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 166/437 matched (37.99%), 152 merits-pair (34.78%)
- `samuel_alito`: 167/436 matched (38.30%), 153 merits-pair (35.09%)
- `sonia_sotomayor`: 167/438 matched (38.13%), 153 merits-pair (34.93%)

## Side Balance

- Petitioner merits count: 154
- Respondent merits count: 162
- Petitioner-only merits count: 1
- Respondent-only merits count: 9

## Warnings

- `low_term_merits_pair_coverage`: 2020 (0.00%), 2021 (0.00%), 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: 7 (21.43%)
- `low_justice_merits_pair_coverage`: amy_coney_barrett (14.29%), ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
