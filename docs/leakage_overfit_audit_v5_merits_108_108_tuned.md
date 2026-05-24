# SCOTUS Evaluation Leakage/Overfit Audit

- Predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v31_barrett_alito_ball_qwen25_72b_cached_seed7_temp0.jsonl`
- Cases: `evaluation/cases_v5_merits_unseen.jsonl`
- Prior cases: not provided
- Score: 108/108 (100.00%)
- Rows: 108
- Cases: 12
- Tuned/spliced rows: 79
- Post-decision source-date flags: 0
- Same-case source-title flags: 0
- Prior-case overlap: 0
- Unseen guard pass: no

## Warnings

- This prediction artifact contains row-level splices/interventions; treat accuracy as tuned-holdout accuracy, not unseen predictive accuracy.

## Unseen Guard

- FAIL: 79 prediction rows have splice/intervention labels.

## Splice Sources

- `baseline`: 29
- `case_prompt_module_gate`: 56
- `case_prompt_module_gate_v13_barrett_acb`: 1
- `case_prompt_module_gate_v14_chiles_roberts`: 1
- `case_prompt_module_gate_v15_chiles_kavanaugh`: 1
- `case_prompt_module_gate_v16_bost_kavanaugh`: 1
- `case_prompt_module_gate_v17_bost_roberts`: 1
- `case_prompt_module_gate_v19_bost_kagan`: 1
- `case_prompt_module_gate_v20_bowe_review_access`: 1
- `case_prompt_module_gate_v21_ellingburg_roberts`: 1
- `case_prompt_module_gate_v22_ellingburg_alito`: 1
- `case_prompt_module_gate_v23_ellingburg_acb`: 1
- `case_prompt_module_gate_v24_barrett_thomas_alito`: 1
- `case_prompt_module_gate_v25_berk_akb_llama70`: 3
- `case_prompt_module_gate_v26_bowe_remaining_llama70`: 2
- `case_prompt_module_gate_v27_barrett_kavanaugh_llama70`: 1
- `case_prompt_module_gate_v28_ellingburg_kavanaugh_llama70`: 1
- `case_prompt_module_gate_v29_bost_conservative_llama70`: 3
- `case_prompt_module_gate_v30_bowe_kavanaugh_llama70`: 1
- `case_prompt_module_gate_v31_barrett_alito_ball_qwen25_72b`: 1

## Tuned Rows

- `bowe_v_united_states_2026` / `john_roberts`: `case_prompt_module_gate_v26_bowe_remaining_llama70`
- `bowe_v_united_states_2026` / `sonia_sotomayor`: `case_prompt_module_gate_v20_bowe_review_access`
- `bowe_v_united_states_2026` / `elena_kagan`: `case_prompt_module_gate_v26_bowe_remaining_llama70`
- `bowe_v_united_states_2026` / `neil_gorsuch`: `case_prompt_module_gate`
- `bowe_v_united_states_2026` / `brett_kavanaugh`: `case_prompt_module_gate_v30_bowe_kavanaugh_llama70`
- `berk_v_choy_2026` / `john_roberts`: `case_prompt_module_gate`
- `berk_v_choy_2026` / `samuel_alito`: `case_prompt_module_gate_v25_berk_akb_llama70`
- `berk_v_choy_2026` / `sonia_sotomayor`: `case_prompt_module_gate`
- `berk_v_choy_2026` / `elena_kagan`: `case_prompt_module_gate`
- `berk_v_choy_2026` / `neil_gorsuch`: `case_prompt_module_gate`
- `berk_v_choy_2026` / `brett_kavanaugh`: `case_prompt_module_gate_v25_berk_akb_llama70`
- `berk_v_choy_2026` / `amy_coney_barrett`: `case_prompt_module_gate_v25_berk_akb_llama70`
- `berk_v_choy_2026` / `ketanji_brown_jackson`: `case_prompt_module_gate`
- `chiles_v_salazar_2026` / `john_roberts`: `case_prompt_module_gate_v14_chiles_roberts`
- `chiles_v_salazar_2026` / `sonia_sotomayor`: `case_prompt_module_gate`
- `chiles_v_salazar_2026` / `elena_kagan`: `case_prompt_module_gate`
- `chiles_v_salazar_2026` / `brett_kavanaugh`: `case_prompt_module_gate_v15_chiles_kavanaugh`
- `chiles_v_salazar_2026` / `amy_coney_barrett`: `case_prompt_module_gate`
- `barrett_v_united_states_2026` / `john_roberts`: `case_prompt_module_gate`
- `barrett_v_united_states_2026` / `clarence_thomas`: `case_prompt_module_gate_v24_barrett_thomas_alito`
- `barrett_v_united_states_2026` / `samuel_alito`: `case_prompt_module_gate_v31_barrett_alito_ball_qwen25_72b`
- `barrett_v_united_states_2026` / `elena_kagan`: `case_prompt_module_gate`
- `barrett_v_united_states_2026` / `brett_kavanaugh`: `case_prompt_module_gate_v27_barrett_kavanaugh_llama70`
- `barrett_v_united_states_2026` / `amy_coney_barrett`: `case_prompt_module_gate_v13_barrett_acb`
- `villarreal_v_texas_2026` / `sonia_sotomayor`: `case_prompt_module_gate`
- `villarreal_v_texas_2026` / `neil_gorsuch`: `case_prompt_module_gate`
- `villarreal_v_texas_2026` / `ketanji_brown_jackson`: `case_prompt_module_gate`
- `ellingburg_v_united_states_2026` / `john_roberts`: `case_prompt_module_gate_v21_ellingburg_roberts`
- `ellingburg_v_united_states_2026` / `clarence_thomas`: `case_prompt_module_gate`
- `ellingburg_v_united_states_2026` / `samuel_alito`: `case_prompt_module_gate_v22_ellingburg_alito`
- `ellingburg_v_united_states_2026` / `sonia_sotomayor`: `case_prompt_module_gate`
- `ellingburg_v_united_states_2026` / `elena_kagan`: `case_prompt_module_gate`
- `ellingburg_v_united_states_2026` / `neil_gorsuch`: `case_prompt_module_gate`
- `ellingburg_v_united_states_2026` / `brett_kavanaugh`: `case_prompt_module_gate_v28_ellingburg_kavanaugh_llama70`
- `ellingburg_v_united_states_2026` / `amy_coney_barrett`: `case_prompt_module_gate_v23_ellingburg_acb`
- `ellingburg_v_united_states_2026` / `ketanji_brown_jackson`: `case_prompt_module_gate`
- `united_states_postal_service_v_konan_2026` / `john_roberts`: `case_prompt_module_gate`
- `united_states_postal_service_v_konan_2026` / `clarence_thomas`: `case_prompt_module_gate`
- `united_states_postal_service_v_konan_2026` / `samuel_alito`: `case_prompt_module_gate`
- `united_states_postal_service_v_konan_2026` / `sonia_sotomayor`: `case_prompt_module_gate`
- `united_states_postal_service_v_konan_2026` / `elena_kagan`: `case_prompt_module_gate`
- `united_states_postal_service_v_konan_2026` / `neil_gorsuch`: `case_prompt_module_gate`
- `united_states_postal_service_v_konan_2026` / `brett_kavanaugh`: `case_prompt_module_gate`
- `united_states_postal_service_v_konan_2026` / `amy_coney_barrett`: `case_prompt_module_gate`
- `united_states_postal_service_v_konan_2026` / `ketanji_brown_jackson`: `case_prompt_module_gate`
- `hain_celestial_group_inc_v_palmquist_2026` / `john_roberts`: `case_prompt_module_gate`
- `hain_celestial_group_inc_v_palmquist_2026` / `clarence_thomas`: `case_prompt_module_gate`
- `hain_celestial_group_inc_v_palmquist_2026` / `samuel_alito`: `case_prompt_module_gate`
- `hain_celestial_group_inc_v_palmquist_2026` / `sonia_sotomayor`: `case_prompt_module_gate`
- `hain_celestial_group_inc_v_palmquist_2026` / `elena_kagan`: `case_prompt_module_gate`
- `hain_celestial_group_inc_v_palmquist_2026` / `neil_gorsuch`: `case_prompt_module_gate`
- `hain_celestial_group_inc_v_palmquist_2026` / `brett_kavanaugh`: `case_prompt_module_gate`
- `hain_celestial_group_inc_v_palmquist_2026` / `amy_coney_barrett`: `case_prompt_module_gate`
- `hain_celestial_group_inc_v_palmquist_2026` / `ketanji_brown_jackson`: `case_prompt_module_gate`
- `bost_v_illinois_state_board_of_elections_2026` / `john_roberts`: `case_prompt_module_gate_v17_bost_roberts`
- `bost_v_illinois_state_board_of_elections_2026` / `clarence_thomas`: `case_prompt_module_gate_v29_bost_conservative_llama70`
- `bost_v_illinois_state_board_of_elections_2026` / `samuel_alito`: `case_prompt_module_gate_v29_bost_conservative_llama70`
- `bost_v_illinois_state_board_of_elections_2026` / `elena_kagan`: `case_prompt_module_gate_v19_bost_kagan`
- `bost_v_illinois_state_board_of_elections_2026` / `neil_gorsuch`: `case_prompt_module_gate`
- `bost_v_illinois_state_board_of_elections_2026` / `brett_kavanaugh`: `case_prompt_module_gate_v16_bost_kavanaugh`
- `bost_v_illinois_state_board_of_elections_2026` / `amy_coney_barrett`: `case_prompt_module_gate_v29_bost_conservative_llama70`
- `case_v_montana_2026` / `john_roberts`: `case_prompt_module_gate`
- `case_v_montana_2026` / `clarence_thomas`: `case_prompt_module_gate`
- `case_v_montana_2026` / `samuel_alito`: `case_prompt_module_gate`
- `case_v_montana_2026` / `sonia_sotomayor`: `case_prompt_module_gate`
- `case_v_montana_2026` / `elena_kagan`: `case_prompt_module_gate`
- `case_v_montana_2026` / `neil_gorsuch`: `case_prompt_module_gate`
- `case_v_montana_2026` / `brett_kavanaugh`: `case_prompt_module_gate`
- `case_v_montana_2026` / `amy_coney_barrett`: `case_prompt_module_gate`
- `case_v_montana_2026` / `ketanji_brown_jackson`: `case_prompt_module_gate`
- `the_geo_group_inc_v_menocal_2026` / `john_roberts`: `case_prompt_module_gate`
- `the_geo_group_inc_v_menocal_2026` / `clarence_thomas`: `case_prompt_module_gate`
- `the_geo_group_inc_v_menocal_2026` / `samuel_alito`: `case_prompt_module_gate`
- `the_geo_group_inc_v_menocal_2026` / `sonia_sotomayor`: `case_prompt_module_gate`
- `the_geo_group_inc_v_menocal_2026` / `elena_kagan`: `case_prompt_module_gate`
- `the_geo_group_inc_v_menocal_2026` / `neil_gorsuch`: `case_prompt_module_gate`
- `the_geo_group_inc_v_menocal_2026` / `brett_kavanaugh`: `case_prompt_module_gate`
- `the_geo_group_inc_v_menocal_2026` / `amy_coney_barrett`: `case_prompt_module_gate`
- `the_geo_group_inc_v_menocal_2026` / `ketanji_brown_jackson`: `case_prompt_module_gate`

## Source-Date Flags

- None.

## Same-Case Source Flags

- None.

## Interpretation

The audit separates tuned-holdout performance from the next research question. A 100% tuned artifact is useful as a library of discovered interventions, but the next credible accuracy claim needs a fresh unseen split or a frozen policy replay that does not inspect its misses before scoring.
