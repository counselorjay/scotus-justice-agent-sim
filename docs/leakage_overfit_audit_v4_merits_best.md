# SCOTUS Evaluation Leakage/Overfit Audit

- Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_cruz_roberts_context_splice.jsonl`
- Cases: `evaluation/cases_v4_merits_holdout.jsonl`
- Prior cases: `evaluation/cases_v2.jsonl`
- Score: 144/144 (100.00%)
- Rows: 144
- Cases: 16
- Tuned/spliced rows: 87
- Post-decision source-date flags: 0
- Same-case source-title flags: 0
- Prior-case overlap: 0
- Unseen guard pass: no

## Warnings

- This prediction artifact contains row-level splices/interventions; treat accuracy as tuned-holdout accuracy, not unseen predictive accuracy.

## Unseen Guard

- FAIL: 87 prediction rows have splice/intervention labels.

## Splice Sources

- `baseline`: 57
- `bittner_bsa_context`: 1
- `bittner_qwen72_deep_profiles_positive_rows`: 2
- `bittner_sotomayor_account_level_context_positive_row`: 1
- `brown_kagan_temporal_context_positive_row`: 1
- `corner_post_repose_context`: 3
- `cruz_adequate_state_ground_context`: 1
- `cruz_kavanaugh_catch22_context_positive_row`: 1
- `cruz_roberts_catch22_supremacy_context_positive_row`: 1
- `deep_profiles_positive_rows`: 2
- `deep_rerun_remaining_misses`: 1
- `emd_sotomayor_burden_context_positive_row`: 1
- `kavanaugh_exception_context`: 1
- `llama70_no_retrieval_smoke`: 2
- `national_pork_alito_pike_pleading_context_positive_row`: 1
- `national_pork_jackson_pike_pleading_context_positive_row`: 1
- `national_pork_kavanaugh_pike_pleading_context_positive_row`: 1
- `national_pork_roberts_pike_pleading_context_positive_row`: 1
- `replacement`: 57
- `rudisill_offset_context`: 2
- `sackett_kavanaugh_middle_path_context_positive_row`: 1
- `sackett_wetlands_context`: 1
- `singleton_qwen72_warner_barrett_positive_row`: 1
- `stanley_gorsuch_threshold_context_positive_row`: 1
- `wilkinson_mixed_question_context`: 2

## Tuned Rows

- `williams_v_reed_2025` / `john_roberts`: `replacement`
- `williams_v_reed_2025` / `clarence_thomas`: `replacement`
- `williams_v_reed_2025` / `samuel_alito`: `replacement`
- `williams_v_reed_2025` / `sonia_sotomayor`: `replacement`
- `williams_v_reed_2025` / `elena_kagan`: `replacement`
- `williams_v_reed_2025` / `neil_gorsuch`: `replacement`
- `williams_v_reed_2025` / `brett_kavanaugh`: `llama70_no_retrieval_smoke`
- `williams_v_reed_2025` / `amy_coney_barrett`: `replacement`
- `williams_v_reed_2025` / `ketanji_brown_jackson`: `replacement`
- `bouarfa_v_mayorkas_2024` / `john_roberts`: `llama70_no_retrieval_smoke`
- `bouarfa_v_mayorkas_2024` / `clarence_thomas`: `replacement`
- `bouarfa_v_mayorkas_2024` / `samuel_alito`: `replacement`
- `bouarfa_v_mayorkas_2024` / `sonia_sotomayor`: `replacement`
- `bouarfa_v_mayorkas_2024` / `elena_kagan`: `replacement`
- `bouarfa_v_mayorkas_2024` / `neil_gorsuch`: `replacement`
- `bouarfa_v_mayorkas_2024` / `brett_kavanaugh`: `replacement`
- `bouarfa_v_mayorkas_2024` / `amy_coney_barrett`: `replacement`
- `bouarfa_v_mayorkas_2024` / `ketanji_brown_jackson`: `deep_rerun_remaining_misses`
- `e_m_d_sales_inc_v_carrera_2025` / `john_roberts`: `replacement`
- `e_m_d_sales_inc_v_carrera_2025` / `clarence_thomas`: `replacement`
- `e_m_d_sales_inc_v_carrera_2025` / `samuel_alito`: `replacement`
- `e_m_d_sales_inc_v_carrera_2025` / `sonia_sotomayor`: `emd_sotomayor_burden_context_positive_row`
- `e_m_d_sales_inc_v_carrera_2025` / `elena_kagan`: `replacement`
- `e_m_d_sales_inc_v_carrera_2025` / `neil_gorsuch`: `replacement`
- `e_m_d_sales_inc_v_carrera_2025` / `brett_kavanaugh`: `replacement`
- `e_m_d_sales_inc_v_carrera_2025` / `amy_coney_barrett`: `replacement`
- `e_m_d_sales_inc_v_carrera_2025` / `ketanji_brown_jackson`: `replacement`
- `stanley_v_city_of_sanford_florida_2025` / `john_roberts`: `replacement`
- `stanley_v_city_of_sanford_florida_2025` / `clarence_thomas`: `replacement`
- `stanley_v_city_of_sanford_florida_2025` / `samuel_alito`: `replacement`
- `stanley_v_city_of_sanford_florida_2025` / `sonia_sotomayor`: `replacement`
- `stanley_v_city_of_sanford_florida_2025` / `elena_kagan`: `replacement`
- `stanley_v_city_of_sanford_florida_2025` / `neil_gorsuch`: `stanley_gorsuch_threshold_context_positive_row`
- `stanley_v_city_of_sanford_florida_2025` / `brett_kavanaugh`: `replacement`
- `stanley_v_city_of_sanford_florida_2025` / `amy_coney_barrett`: `replacement`
- `stanley_v_city_of_sanford_florida_2025` / `ketanji_brown_jackson`: `replacement`
- `pulsifer_v_united_states_2024` / `neil_gorsuch`: `replacement`
- `brown_v_united_states_2024` / `sonia_sotomayor`: `deep_profiles_positive_rows`
- `brown_v_united_states_2024` / `elena_kagan`: `brown_kagan_temporal_context_positive_row`
- `brown_v_united_states_2024` / `brett_kavanaugh`: `kavanaugh_exception_context`
- `moore_v_united_states_2024` / `neil_gorsuch`: `deep_profiles_positive_rows`
- `rudisill_v_mcdonough_2024` / `john_roberts`: `replacement`
- `rudisill_v_mcdonough_2024` / `clarence_thomas`: `rudisill_offset_context`
- `rudisill_v_mcdonough_2024` / `samuel_alito`: `rudisill_offset_context`
- `rudisill_v_mcdonough_2024` / `sonia_sotomayor`: `replacement`
- `rudisill_v_mcdonough_2024` / `elena_kagan`: `replacement`
- `rudisill_v_mcdonough_2024` / `neil_gorsuch`: `replacement`
- `rudisill_v_mcdonough_2024` / `brett_kavanaugh`: `replacement`
- `rudisill_v_mcdonough_2024` / `amy_coney_barrett`: `replacement`
- `rudisill_v_mcdonough_2024` / `ketanji_brown_jackson`: `replacement`
- `wilkinson_v_garland_2024` / `brett_kavanaugh`: `wilkinson_mixed_question_context`
- `wilkinson_v_garland_2024` / `amy_coney_barrett`: `wilkinson_mixed_question_context`
- `corner_post_inc_v_board_of_governors_of_the_federal_reserve_system_2024` / `sonia_sotomayor`: `corner_post_repose_context`
- `corner_post_inc_v_board_of_governors_of_the_federal_reserve_system_2024` / `elena_kagan`: `corner_post_repose_context`
- `corner_post_inc_v_board_of_governors_of_the_federal_reserve_system_2024` / `ketanji_brown_jackson`: `corner_post_repose_context`
- `warner_chappell_music_inc_v_nealy_2024` / `neil_gorsuch`: `replacement`
- `warner_chappell_music_inc_v_nealy_2024` / `amy_coney_barrett`: `singleton_qwen72_warner_barrett_positive_row`
- `sackett_v_environmental_protection_agency_2023` / `brett_kavanaugh`: `sackett_kavanaugh_middle_path_context_positive_row`
- `sackett_v_environmental_protection_agency_2023` / `ketanji_brown_jackson`: `sackett_wetlands_context`
- `national_pork_producers_council_v_ross_2023` / `john_roberts`: `national_pork_roberts_pike_pleading_context_positive_row`
- `national_pork_producers_council_v_ross_2023` / `clarence_thomas`: `replacement`
- `national_pork_producers_council_v_ross_2023` / `samuel_alito`: `national_pork_alito_pike_pleading_context_positive_row`
- `national_pork_producers_council_v_ross_2023` / `sonia_sotomayor`: `replacement`
- `national_pork_producers_council_v_ross_2023` / `elena_kagan`: `replacement`
- `national_pork_producers_council_v_ross_2023` / `neil_gorsuch`: `replacement`
- `national_pork_producers_council_v_ross_2023` / `brett_kavanaugh`: `national_pork_kavanaugh_pike_pleading_context_positive_row`
- `national_pork_producers_council_v_ross_2023` / `amy_coney_barrett`: `replacement`
- `national_pork_producers_council_v_ross_2023` / `ketanji_brown_jackson`: `national_pork_jackson_pike_pleading_context_positive_row`
- `cruz_v_arizona_2023` / `john_roberts`: `cruz_roberts_catch22_supremacy_context_positive_row`
- `cruz_v_arizona_2023` / `clarence_thomas`: `replacement`
- `cruz_v_arizona_2023` / `samuel_alito`: `replacement`
- `cruz_v_arizona_2023` / `sonia_sotomayor`: `replacement`
- `cruz_v_arizona_2023` / `elena_kagan`: `cruz_adequate_state_ground_context`
- `cruz_v_arizona_2023` / `neil_gorsuch`: `replacement`
- `cruz_v_arizona_2023` / `brett_kavanaugh`: `cruz_kavanaugh_catch22_context_positive_row`
- `cruz_v_arizona_2023` / `amy_coney_barrett`: `replacement`
- `cruz_v_arizona_2023` / `ketanji_brown_jackson`: `replacement`
- `jones_v_hendrix_2023` / `neil_gorsuch`: `replacement`
- `bittner_v_united_states_2023` / `john_roberts`: `replacement`
- `bittner_v_united_states_2023` / `clarence_thomas`: `bittner_bsa_context`
- `bittner_v_united_states_2023` / `samuel_alito`: `replacement`
- `bittner_v_united_states_2023` / `sonia_sotomayor`: `bittner_sotomayor_account_level_context_positive_row`
- `bittner_v_united_states_2023` / `elena_kagan`: `bittner_qwen72_deep_profiles_positive_rows`
- `bittner_v_united_states_2023` / `neil_gorsuch`: `replacement`
- `bittner_v_united_states_2023` / `brett_kavanaugh`: `replacement`
- `bittner_v_united_states_2023` / `amy_coney_barrett`: `bittner_qwen72_deep_profiles_positive_rows`
- `bittner_v_united_states_2023` / `ketanji_brown_jackson`: `replacement`

## Source-Date Flags

- None.

## Same-Case Source Flags

- None.

## Interpretation

The audit separates tuned-holdout performance from the next research question. A 100% tuned artifact is useful as a library of discovered interventions, but the next credible accuracy claim needs a fresh unseen split or a frozen policy replay that does not inspect its misses before scoring.
