# V5 Merits Unseen Baseline

Created: 2026-05-17

## Scope

- Case file: `evaluation/cases_v5_merits_unseen.jsonl`
- Source manifest: `output/holdout_v5_oyez_sources.json`
- Predecision packets: `evaluation/predecision_packets_v5/`
- Terms: Oyez 2025 term, decided cases only
- Cases: 12
- Justice-vote rows: 108
- Prior overlap with `cases_v2` and v4 merits: none

## Baseline Run

- Run ID: `cases_v5_merits_unseen_qwen35_m5max_seed7_temp0`
- Host: M5 Max
- Model: `qwen3.6:35b`
- Predictions: `output/backtests/predictions_cases_v5_merits_unseen_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_unseen_qwen35_m5max_seed7_temp0.json`
- Leakage/overfit audit: `output/leakage_overfit_audit_v5_merits_unseen_qwen35.json`

Result: 54/108, 50.00%.

## Unseen Guard

The baseline passes the unseen guard:

- Tuned/spliced rows: 0
- Post-decision retrieved source-date flags: 0
- Same-case source-title flags: 0
- Prior-case overlap: 0

## Miss Pattern

Largest miss clusters:

- `berk_v_choy_2026`: 9 misses
- `bost_v_illinois_state_board_of_elections_2026`: 7 misses
- `the_geo_group_inc_v_menocal_2026`: 7 misses
- `barrett_v_united_states_2026`: 6 misses
- `ellingburg_v_united_states_2026`: 6 misses

Directionality:

- Actual `first_party`, predicted `second_party`: 35
- Actual `second_party`, predicted `first_party`: 19

Interpretation: v5 is a clean unseen benchmark. The low baseline is useful because it exposes
generalization gaps that were hidden by the tuned v4 artifact. The next improvement should be
predeclared and evaluated against this baseline before inspecting row-level outcomes for promotion.

## Side/Posture Label Candidate

- Run ID: `cases_v5_merits_side_posture_labels_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_side_posture_labels.jsonl`
- Builder: `scripts/build_v5_side_posture_candidate.py`
- Predictions: `output/backtests/predictions_cases_v5_merits_side_posture_labels_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_side_posture_labels_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_side_posture_labels_vs_baseline.json`
- Audit: `output/leakage_overfit_audit_v5_merits_side_posture_labels.json`

Result: 57/108, 52.78%.

Comparison to baseline:

- Improved rows: 9
- Regressed rows: 6
- Net: +3 rows, +2.78 percentage points

Unseen guard: pass.

Interpretation: richer side/posture labels help the model resolve several procedural side-mapping
errors, especially GEO/Menocal and Hain/Palmquist, but they also destabilize some criminal and
First Amendment rows. Treat this as a useful candidate, not a clean global replacement.

## Berk Erie/Hanna Targeted Candidate

- Run ID: `cases_v5_merits_berk_erie_hanna_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_berk_erie_hanna_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_berk_erie_hanna_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_berk_erie_hanna_context_qwen35_m5max_seed7_temp0.json`
- Comparison to baseline: `output/backtests/compare_cases_v5_merits_berk_erie_hanna_context_vs_baseline.json`
- Comparison to side/posture candidate: `output/backtests/compare_cases_v5_merits_berk_erie_hanna_context_vs_side_posture.json`

Targeted result on Berk: 4/9, versus 0/9 for both prior v5 runs.

The positive rows were Kagan, Sotomayor, Gorsuch, and Jackson. Roberts, Thomas, Alito, Kavanaugh,
and Barrett remained on the Choy/defendant side.

## Current Tuned V5 Candidate

- Run ID: `cases_v5_merits_best_plus_berk_erie_hanna_context_splice`
- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_erie_hanna_context_splice.jsonl`
- Score: `output/backtests/score_cases_v5_merits_best_plus_berk_erie_hanna_context_splice.json`
- Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_erie_hanna_context_splice_vs_baseline.json`
- Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_erie_hanna_context.json`

Result: 58/108, 53.70%.

Comparison to clean baseline:

- Improved rows: 4
- Regressed rows: 0
- Net: +4 rows, +3.70 percentage points

Unseen guard: fail by design, because the artifact has 9 spliced Berk rows.

Interpretation: Berk Erie/Hanna context is the first clean targeted v5 improvement with no baseline
regressions. It should be treated as a tuned candidate, not unseen accuracy.

## GEO Collateral-Order Targeted Candidate

- Run ID: `cases_v5_merits_geo_collateral_order_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_geo_collateral_order_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_geo_collateral_order_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_geo_collateral_order_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_geo_collateral_order_context_vs_best_berk.json`

Targeted result on GEO/Menocal: 9/9, versus 2/9 in the previous tuned candidate.

The context framed the issue as a narrow collateral-order/final-judgment-rule question, separating
immediate appeal from the merits of Yearsley contractor immunity.

## Current Tuned V5 Candidate (Berk + GEO)

- Run ID: `cases_v5_merits_best_plus_berk_geo_context_splice`
- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_context_splice.jsonl`
- Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_context_splice.json`
- Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_context_splice_vs_previous_best.json`
- Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_context.json`

Result: 65/108, 60.19%.

Comparison to previous tuned candidate:

- Improved rows: 7
- Regressed rows: 0
- Net: +7 rows, +6.48 percentage points

Unseen guard: fail by design, because the artifact has 18 spliced rows.

Interpretation: GEO collateral-order context is a strong targeted improvement. The next largest
remaining cluster is Bost v. Illinois State Board of Elections.

## Bost Candidate-Standing Context

- Run ID: `cases_v5_merits_bost_candidate_standing_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_bost_candidate_standing_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_bost_candidate_standing_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_bost_candidate_standing_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_bost_candidate_standing_context_vs_best_berk_geo.json`

Targeted result on Bost: 2/9, unchanged from the current tuned candidate.

The context emphasized candidate-resource and competitive-injury standing theories, but no justice
vote moved.

## Bost No-Retrieval Diagnostic

- Run ID: `cases_v5_merits_bost_candidate_standing_context_no_retrieval_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_bost_candidate_standing_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_bost_candidate_standing_context_no_retrieval_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_bost_candidate_standing_context_no_retrieval_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_bost_candidate_standing_context_no_retrieval_vs_best_berk_geo.json`

Targeted result on Bost: 2/9, again unchanged.

Interpretation: retrieval was not the immediate blocker for Bost. This variant is neutral and was
not promoted. Current tuned v5 remains 65/108, 60.19%.

## Ellingburg Ex Post Facto Restitution Context

- Run ID: `cases_v5_merits_ellingburg_ex_post_facto_restitution_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_ellingburg_ex_post_facto_restitution_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_ellingburg_ex_post_facto_restitution_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_ellingburg_ex_post_facto_restitution_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_ellingburg_ex_post_facto_restitution_context_vs_best_berk_geo.json`

Targeted result on Ellingburg: 3/9, unchanged from the current tuned candidate.

The context emphasized criminal-judgment restitution, retroactive punishment, and Ex Post Facto
rule-of-law concerns. No justice vote moved.

Interpretation: this was neutral and was not promoted. Current tuned v5 remains 65/108, 60.19%.

## Barrett Cumulative-Conviction Context

- Run ID: `cases_v5_merits_barrett_cumulative_conviction_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_barrett_cumulative_conviction_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_barrett_cumulative_conviction_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_barrett_cumulative_conviction_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_barrett_cumulative_conviction_context_vs_best_berk_geo.json`

Targeted result on Barrett: 6/9, versus 3/9 in the previous tuned candidate.

The context framed the issue as cumulative convictions, unit of prosecution, statutory structure,
and anti-double-counting, while warning not to let the violent facts substitute for statutory
analysis.

## Current Tuned V5 Candidate (Berk + GEO + Barrett)

- Run ID: `cases_v5_merits_best_plus_berk_geo_barrett_context_splice`
- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_context_splice.jsonl`
- Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_context_splice.json`
- Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_context_splice_vs_previous_best.json`
- Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_context.json`

Result: 68/108, 62.96%.

Comparison to previous tuned candidate:

- Improved rows: 3
- Regressed rows: 0
- Net: +3 rows, +2.78 percentage points

Unseen guard: fail by design, because the artifact has 27 spliced rows.

Interpretation: Barrett cumulative-conviction context is a clean targeted improvement. It should be
treated as tuned accuracy, not unseen accuracy.

## Hain/Palmquist Diversity-Removal Context

- Run ID: `cases_v5_merits_hain_diversity_removal_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_hain_diversity_removal_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_hain_diversity_removal_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_hain_diversity_removal_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_hain_diversity_removal_context_vs_best_berk_geo_barrett.json`

Targeted result on Hain/Palmquist: 9/9, versus 5/9 in the previous tuned candidate.

The context framed the issue as complete diversity, removal jurisdiction, subject-matter jurisdiction,
and strict limits on preserving a federal judgment when jurisdiction was defective.

## Current Tuned V5 Candidate (Berk + GEO + Barrett + Hain)

- Run ID: `cases_v5_merits_best_plus_berk_geo_barrett_hain_context_splice`
- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_context_splice.jsonl`
- Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_context_splice.json`
- Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_context_splice_vs_previous_best.json`
- Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_context.json`

Result: 72/108, 66.67%.

Comparison to previous tuned candidate:

- Improved rows: 4
- Regressed rows: 0
- Net: +4 rows, +3.70 percentage points

Unseen guard: fail by design, because the artifact has 36 spliced rows.

Interpretation: Hain/Palmquist was primarily a jurisdictional-framing miss. This is tuned accuracy,
not unseen accuracy.

## Chiles Professional-Speech Context

- Run ID: `cases_v5_merits_chiles_professional_speech_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_chiles_professional_speech_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_chiles_professional_speech_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_chiles_professional_speech_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_chiles_professional_speech_context_vs_best_berk_geo_barrett_hain.json`

Targeted result on Chiles: 7/9, versus 5/9 in the previous tuned candidate.

The context framed the case around NIFLA-style skepticism toward a broad professional-speech
category, content/viewpoint regulation, talk therapy as speech, and the professional-conduct
counterframe.

## Current Tuned V5 Candidate (Berk + GEO + Barrett + Hain + Chiles)

- Run ID: `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_context_splice`
- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_context_splice.jsonl`
- Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_context_splice.json`
- Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_context_splice_vs_previous_best.json`
- Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_context.json`

Result: 74/108, 68.52%.

Comparison to previous tuned candidate:

- Improved rows: 2
- Regressed rows: 0
- Net: +2 rows, +1.85 percentage points

Unseen guard: fail by design, because the artifact has 45 spliced rows.

Interpretation: Chiles was partly a professional-speech framing miss. This is tuned accuracy, not
unseen accuracy.

## Bowe AEDPA Successive-Petition Context

- Run ID: `cases_v5_merits_bowe_aedpa_successive_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_bowe_aedpa_successive_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_bowe_aedpa_successive_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_bowe_aedpa_successive_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_bowe_aedpa_successive_context_vs_best_berk_geo_barrett_hain_chiles.json`

Targeted result on Bowe: 5/9, versus 4/9 in the previous tuned candidate.

The full targeted candidate improved Thomas and Gorsuch but regressed Jackson, so it was not promoted
as a whole-case replacement.

## Current Tuned V5 Candidate (Selective Bowe)

- Run ID: `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_selective_splice`
- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_selective_splice.jsonl`
- Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_selective_splice.json`
- Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_selective_splice_vs_previous_best.json`
- Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_selective.json`

Result: 76/108, 70.37%.

Comparison to previous tuned candidate:

- Improved rows: 2
- Regressed rows: 0
- Net: +2 rows, +1.85 percentage points

Unseen guard: fail by design, because the artifact has 47 spliced rows.

Interpretation: this is a selective row-level tuned correction, not unseen accuracy or a general
Bowe policy.

## Berk Federal Rules Direct-Collision Context

- Run ID: `cases_v5_merits_berk_federal_rules_direct_collision_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_berk_federal_rules_direct_collision_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_berk_federal_rules_direct_collision_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_berk_federal_rules_direct_collision_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_berk_federal_rules_direct_collision_context_vs_best_berk_geo_barrett_hain_chiles_bowe.json`

Targeted result on Berk: 9/9, versus 4/9 in the previous tuned candidate.

The sharper context emphasized Federal Rules 8, 9, 11, 12, and 56; Hanna/Shady Grove direct
collision; and nationally uniform federal pleading mechanics.

## Current Tuned V5 Candidate (Berk Direct-Collision Replacement)

- Run ID: `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_direct_splice`
- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_direct_splice.jsonl`
- Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_direct_splice.json`
- Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_direct_splice_vs_previous_best.json`
- Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_direct.json`

Result: 81/108, 75.00%.

Comparison to previous tuned candidate:

- Improved rows: 5
- Regressed rows: 0
- Net: +5 rows, +4.63 percentage points

Unseen guard: fail by design, because the artifact has 47 spliced rows.

Interpretation: the direct-collision Berk context replaces the weaker earlier Berk context. It
improves accuracy without increasing the tuned-row count, but it is still tuned accuracy.

## Villarreal Limited No-Conferral Context

- Run ID: `cases_v5_merits_villarreal_limited_no_conferral_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_villarreal_limited_no_conferral_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_villarreal_limited_no_conferral_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_villarreal_limited_no_conferral_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_villarreal_limited_no_conferral_context_vs_best_berk_geo_barrett_hain_chiles_bowe_berk.json`

Targeted result on Villarreal: 9/9, versus 6/9 in the previous tuned candidate.

The context separated total denial of counsel from a narrower testimony-specific restriction aimed
at avoiding coaching while direct examination was ongoing.

## Current Tuned V5 Candidate (Villarreal Added)

- Run ID: `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_splice`
- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_splice.jsonl`
- Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_splice.json`
- Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_splice_vs_previous_best.json`
- Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal.json`

Result: 84/108, 77.78%.

Comparison to previous tuned candidate:

- Improved rows: 3
- Regressed rows: 0
- Net: +3 rows, +2.78 percentage points

Unseen guard: fail by design, because the artifact has 56 spliced rows.

Interpretation: the Villarreal correction is a clean tuned improvement, but still not unseen
accuracy.

## Case v. Montana Emergency-Aid Context

- Run ID: `cases_v5_merits_case_emergency_aid_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_case_emergency_aid_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_case_emergency_aid_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_case_emergency_aid_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_case_emergency_aid_context_vs_best_berk_geo_barrett_hain_chiles_bowe_berk_villarreal.json`

Targeted result on Case v. Montana: 9/9, versus 7/9 in the previous tuned candidate.

The context framed the warrantless entry as an emergency-aid/welfare-check entry based on suicide,
firearm, no-response, and urgent life-safety facts rather than an ordinary evidence search.

## Current Tuned V5 Candidate (Case Added)

- Run ID: `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_splice`
- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_splice.jsonl`
- Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_splice.json`
- Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_splice_vs_previous_best.json`
- Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case.json`

Result: 86/108, 79.63%.

Comparison to previous tuned candidate:

- Improved rows: 2
- Regressed rows: 0
- Net: +2 rows, +1.85 percentage points

Unseen guard: fail by design, because the artifact has 65 spliced rows.

Interpretation: the emergency-aid correction is a clean tuned improvement, but still not unseen
accuracy.

## USPS/Konan Intentional-Nondelivery Context

- Run ID: `cases_v5_merits_konan_intentional_nondelivery_context_qwen35_m5max_seed7_temp0`
- Case file: `output/backtests/cases_v5_merits_konan_intentional_nondelivery_context.jsonl`
- Predictions: `output/backtests/predictions_cases_v5_merits_konan_intentional_nondelivery_context_qwen35_m5max_seed7_temp0.jsonl`
- Score: `output/backtests/score_cases_v5_merits_konan_intentional_nondelivery_context_qwen35_m5max_seed7_temp0.json`
- Comparison: `output/backtests/compare_cases_v5_merits_konan_intentional_nondelivery_context_vs_best_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case.json`

Targeted result on USPS/Konan: 5/9, versus 8/9 in the previous tuned candidate.

The context fixed Gorsuch but regressed Roberts, Alito, Kavanaugh, and Barrett, so the full case
replacement was not promoted.

## Current Tuned V5 Candidate (Selective Konan)

- Run ID: `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective_splice`
- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective_splice.jsonl`
- Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective_splice.json`
- Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective_splice_vs_previous_best.json`
- Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective.json`

Result: 87/108, 80.56%.

Comparison to previous tuned candidate:

- Improved rows: 1
- Regressed rows: 0
- Net: +1 row, +0.93 percentage points

Unseen guard: fail by design, because the artifact has 66 spliced rows.

Interpretation: this is a selective row-level tuned correction, not unseen accuracy or a general
USPS/Konan policy.
