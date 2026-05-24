# V7 Validation Results

Completed: 2026-05-19

## Purpose

V7 is a fresh unseen merits-side validation split created after the frozen v5 108/108 tuned artifact and after the v6 procedural-posture feature-family gain. The goal was to test whether the v6 candidate generalized before doing any further miss-driven tuning.

## Split

- Cases: `evaluation/cases_v7_merits_unseen.jsonl`
- Source manifest: `output/holdout_v7_oyez_sources.json`
- Predecision packets: `evaluation/predecision_packets_v7/`
- Case count: 12
- Vote rows: 108
- Feature rows added to `output/case_features/case_characterization_features_v1_qwen36.jsonl`: 12

Cases:

- `republic_of_hungary_v_simon_2025`
- `food_and_drug_administration_v_r_j_reynolds_vapor_co_2025`
- `mclaughlin_chiropractic_associates_inc_v_mckesson_corporation_2025`
- `fuld_v_palestine_liberation_organization_2025`
- `diamond_alternative_energy_llc_v_environmental_protection_agency_2025`
- `tiktok_inc_v_garland_2025`
- `great_lakes_insurance_se_v_raiders_retreat_realty_co_llc_2024`
- `lindke_v_freed_2024`
- `o_connor_ratcliff_v_garnier_2024`
- `murray_v_ubs_securities_llc_2024`
- `department_of_agriculture_rural_development_rural_housing_service_v_kirtz_2024`
- `vidal_v_elster_2024`

## Results

| Run | Correct | Total | Accuracy |
| --- | ---: | ---: | ---: |
| Always first party null | 78 | 108 | 72.22% |
| Always second party null | 30 | 108 | 27.78% |
| Behavioral interactions | 44 | 108 | 40.74% |
| Behavioral + procedural posture | 43 | 108 | 39.81% |

Key artifacts:

- V7 split report: `docs/cases_v7_merits_unseen_split_report.md`
- V7 split report JSON: `output/split_reports/cases_v7_merits_unseen_split_report.json`
- V6 comparison split report: `docs/cases_v6_merits_unseen_split_report.md`
- V6 comparison split report JSON: `output/split_reports/cases_v6_merits_unseen_split_report.json`
- Always-first score: `output/backtests/score_cases_v7_stat_always_first_party.json`
- Behavioral predictions: `output/backtests/predictions_cases_v7_stat_behavioral_interactions.jsonl`
- Behavioral score: `output/backtests/score_cases_v7_stat_behavioral_interactions.json`
- Procedural-posture predictions: `output/backtests/predictions_cases_v7_stat_casefeat_procedural_posture.jsonl`
- Procedural-posture score: `output/backtests/score_cases_v7_stat_casefeat_procedural_posture.json`
- Procedural-posture audit: `output/leakage_overfit_audit_v7_stat_casefeat_procedural_posture.json`

## Interpretation

The v6 procedural-posture candidate did not generalize to v7. It was one row worse than the behavioral-interactions baseline, with 0 improvements, 1 regression, and 1 changed vote. Both statistical candidates were far below the always-first-party null.

This does not erase the v6 result, but it changes its status: procedural posture is now a v6-positive, v7-negative candidate. It should not be promoted as a robust accuracy boost until it survives additional predeclared validation.

The v7 split is strongly first-party-skewed, which makes the always-first-party null unusually strong. That is still a valid warning because a useful prediction model must beat simple split-aware baselines, not just produce plausible legal reasoning.

The split report quantified the difference:

- V6 vote rows: 61 first-party, 47 second-party. Always-first null: 56.48%.
- V7 vote rows: 78 first-party, 30 second-party. Always-first null: 72.22%.
- V7 also had 9 unanimous cases out of 12, compared with 7 unanimous cases out of 12 in v6.

## Guard Status

The procedural-posture v7 audit passed:

- `unseen_guard_pass`: true
- `tuned_row_count`: 0
- `source_date_leak_count`: 0
- `same_case_source_flag_count`: 0
- `prior_case_overlap_count`: 0
- missing rows: 0

## Next Move

Build a balanced or stratified validation protocol before further tuning:

1. Use `scotus-split-report` to measure first-party/second-party skew, issue mix, unanimity or bloc structure, and case source composition before scoring.
2. Create a balanced v8 or rolling-term evaluation that caps extreme outcome skew where possible.
3. Require every candidate to beat the relevant null baseline for that split, not only the previous model.
4. Keep v5 frozen as tuned-holdout, v6 as exploratory validation, and v7 as a failed generalization check for procedural posture.
