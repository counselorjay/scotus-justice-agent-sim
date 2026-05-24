# SCOTUS Evaluation Leakage/Overfit Audit

- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective_splice.jsonl`
- Cases: `evaluation/cases_v5_merits_unseen.jsonl`
- Prior cases: `evaluation/cases_v2.jsonl`
- Score: 87/108 (80.56%)
- Rows: 108
- Cases: 12
- Tuned/spliced rows: 66
- Post-decision source-date flags: 0
- Same-case source-title flags: 0
- Prior-case overlap: 0
- Unseen guard pass: no

## Warnings

- This prediction artifact contains row-level splices/interventions; treat accuracy as tuned-holdout accuracy, not unseen predictive accuracy.

## Unseen Guard

- FAIL: 66 prediction rows have splice/intervention labels.

## Splice Sources

- `barrett_cumulative_conviction_context`: 9
- `baseline`: 42
- `berk_federal_rules_direct_collision_context`: 9
- `bowe_aedpa_successive_context_selective`: 2
- `case_emergency_aid_context`: 9
- `chiles_professional_speech_context`: 9
- `geo_collateral_order_context_positive_rows`: 9
- `hain_diversity_removal_context`: 9
- `konan_intentional_nondelivery_context_selective`: 1
- `villarreal_limited_no_conferral_context`: 9

## Tuned Rows

- `bowe_v_united_states_2026` / `clarence_thomas`: `bowe_aedpa_successive_context_selective`
- `bowe_v_united_states_2026` / `neil_gorsuch`: `bowe_aedpa_successive_context_selective`
- `berk_v_choy_2026` / `john_roberts`: `berk_federal_rules_direct_collision_context`
- `berk_v_choy_2026` / `clarence_thomas`: `berk_federal_rules_direct_collision_context`
- `berk_v_choy_2026` / `samuel_alito`: `berk_federal_rules_direct_collision_context`
- `berk_v_choy_2026` / `sonia_sotomayor`: `berk_federal_rules_direct_collision_context`
- `berk_v_choy_2026` / `elena_kagan`: `berk_federal_rules_direct_collision_context`
- `berk_v_choy_2026` / `neil_gorsuch`: `berk_federal_rules_direct_collision_context`
- `berk_v_choy_2026` / `brett_kavanaugh`: `berk_federal_rules_direct_collision_context`
- `berk_v_choy_2026` / `amy_coney_barrett`: `berk_federal_rules_direct_collision_context`
- `berk_v_choy_2026` / `ketanji_brown_jackson`: `berk_federal_rules_direct_collision_context`
- `chiles_v_salazar_2026` / `john_roberts`: `chiles_professional_speech_context`
- `chiles_v_salazar_2026` / `clarence_thomas`: `chiles_professional_speech_context`
- `chiles_v_salazar_2026` / `samuel_alito`: `chiles_professional_speech_context`
- `chiles_v_salazar_2026` / `sonia_sotomayor`: `chiles_professional_speech_context`
- `chiles_v_salazar_2026` / `elena_kagan`: `chiles_professional_speech_context`
- `chiles_v_salazar_2026` / `neil_gorsuch`: `chiles_professional_speech_context`
- `chiles_v_salazar_2026` / `brett_kavanaugh`: `chiles_professional_speech_context`
- `chiles_v_salazar_2026` / `amy_coney_barrett`: `chiles_professional_speech_context`
- `chiles_v_salazar_2026` / `ketanji_brown_jackson`: `chiles_professional_speech_context`
- `barrett_v_united_states_2026` / `john_roberts`: `barrett_cumulative_conviction_context`
- `barrett_v_united_states_2026` / `clarence_thomas`: `barrett_cumulative_conviction_context`
- `barrett_v_united_states_2026` / `samuel_alito`: `barrett_cumulative_conviction_context`
- `barrett_v_united_states_2026` / `sonia_sotomayor`: `barrett_cumulative_conviction_context`
- `barrett_v_united_states_2026` / `elena_kagan`: `barrett_cumulative_conviction_context`
- `barrett_v_united_states_2026` / `neil_gorsuch`: `barrett_cumulative_conviction_context`
- `barrett_v_united_states_2026` / `brett_kavanaugh`: `barrett_cumulative_conviction_context`
- `barrett_v_united_states_2026` / `amy_coney_barrett`: `barrett_cumulative_conviction_context`
- `barrett_v_united_states_2026` / `ketanji_brown_jackson`: `barrett_cumulative_conviction_context`
- `villarreal_v_texas_2026` / `john_roberts`: `villarreal_limited_no_conferral_context`
- `villarreal_v_texas_2026` / `clarence_thomas`: `villarreal_limited_no_conferral_context`
- `villarreal_v_texas_2026` / `samuel_alito`: `villarreal_limited_no_conferral_context`
- `villarreal_v_texas_2026` / `sonia_sotomayor`: `villarreal_limited_no_conferral_context`
- `villarreal_v_texas_2026` / `elena_kagan`: `villarreal_limited_no_conferral_context`
- `villarreal_v_texas_2026` / `neil_gorsuch`: `villarreal_limited_no_conferral_context`
- `villarreal_v_texas_2026` / `brett_kavanaugh`: `villarreal_limited_no_conferral_context`
- `villarreal_v_texas_2026` / `amy_coney_barrett`: `villarreal_limited_no_conferral_context`
- `villarreal_v_texas_2026` / `ketanji_brown_jackson`: `villarreal_limited_no_conferral_context`
- `united_states_postal_service_v_konan_2026` / `neil_gorsuch`: `konan_intentional_nondelivery_context_selective`
- `hain_celestial_group_inc_v_palmquist_2026` / `john_roberts`: `hain_diversity_removal_context`
- `hain_celestial_group_inc_v_palmquist_2026` / `clarence_thomas`: `hain_diversity_removal_context`
- `hain_celestial_group_inc_v_palmquist_2026` / `samuel_alito`: `hain_diversity_removal_context`
- `hain_celestial_group_inc_v_palmquist_2026` / `sonia_sotomayor`: `hain_diversity_removal_context`
- `hain_celestial_group_inc_v_palmquist_2026` / `elena_kagan`: `hain_diversity_removal_context`
- `hain_celestial_group_inc_v_palmquist_2026` / `neil_gorsuch`: `hain_diversity_removal_context`
- `hain_celestial_group_inc_v_palmquist_2026` / `brett_kavanaugh`: `hain_diversity_removal_context`
- `hain_celestial_group_inc_v_palmquist_2026` / `amy_coney_barrett`: `hain_diversity_removal_context`
- `hain_celestial_group_inc_v_palmquist_2026` / `ketanji_brown_jackson`: `hain_diversity_removal_context`
- `case_v_montana_2026` / `john_roberts`: `case_emergency_aid_context`
- `case_v_montana_2026` / `clarence_thomas`: `case_emergency_aid_context`
- `case_v_montana_2026` / `samuel_alito`: `case_emergency_aid_context`
- `case_v_montana_2026` / `sonia_sotomayor`: `case_emergency_aid_context`
- `case_v_montana_2026` / `elena_kagan`: `case_emergency_aid_context`
- `case_v_montana_2026` / `neil_gorsuch`: `case_emergency_aid_context`
- `case_v_montana_2026` / `brett_kavanaugh`: `case_emergency_aid_context`
- `case_v_montana_2026` / `amy_coney_barrett`: `case_emergency_aid_context`
- `case_v_montana_2026` / `ketanji_brown_jackson`: `case_emergency_aid_context`
- `the_geo_group_inc_v_menocal_2026` / `john_roberts`: `geo_collateral_order_context_positive_rows`
- `the_geo_group_inc_v_menocal_2026` / `clarence_thomas`: `geo_collateral_order_context_positive_rows`
- `the_geo_group_inc_v_menocal_2026` / `samuel_alito`: `geo_collateral_order_context_positive_rows`
- `the_geo_group_inc_v_menocal_2026` / `sonia_sotomayor`: `geo_collateral_order_context_positive_rows`
- `the_geo_group_inc_v_menocal_2026` / `elena_kagan`: `geo_collateral_order_context_positive_rows`
- `the_geo_group_inc_v_menocal_2026` / `neil_gorsuch`: `geo_collateral_order_context_positive_rows`
- `the_geo_group_inc_v_menocal_2026` / `brett_kavanaugh`: `geo_collateral_order_context_positive_rows`
- `the_geo_group_inc_v_menocal_2026` / `amy_coney_barrett`: `geo_collateral_order_context_positive_rows`
- `the_geo_group_inc_v_menocal_2026` / `ketanji_brown_jackson`: `geo_collateral_order_context_positive_rows`

## Source-Date Flags

- None.

## Same-Case Source Flags

- None.

## Interpretation

The audit separates tuned-holdout performance from the next research question. A 100% tuned artifact is useful as a library of discovered interventions, but the next credible accuracy claim needs a fresh unseen split or a frozen policy replay that does not inspect its misses before scoring.
