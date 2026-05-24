# Cross-Benchmark Scorecard V2

This report applies the current promotion gate to the main SCOTUS prediction candidate families.

## Promotion Gate

A default predictor must beat `always_first_party` on aggregate, avoid negative fold transfer on V3 and V4, survive V8 or a successor balanced packet split, pass leakage audit, use a predeclared rule, and report confidence and failure modes.

Current promoted default candidates: none.

## Classification Counts

- `promoted`: 0
- `optional_overlay`: 3
- `diagnostic_only`: 7
- `frozen_negative`: 9

## Candidate Table

| Candidate | Family | Class | V3 Delta | V4 Delta | V6 Delta | V7 Delta | V8 Delta | Packet Status |
|---|---|---:|---:|---:|---:|---:|---:|---|
| always_first_party | baseline | `diagnostic_only` | 0 | 0 | 0 | 0 | 0 | tracks_null |
| behavioral_interactions | behavioral_interactions | `frozen_negative` | -5 | -27 | 2 | -34 | -1 | fails_v8_balanced_packet |
| structured_lower_only | structured_sweep | `frozen_negative` | -115 |  |  |  |  | not_available |
| structured_justice_only | structured_sweep | `frozen_negative` |  | -46 |  |  |  | not_available |
| structured_logistic_v1 | structured_packet | `diagnostic_only` |  |  | 3 | -28 | 3 | v8_positive_but_packet_transfer_unstable |
| structured_no_case_features_null_gate_060 | structured_packet | `diagnostic_only` |  |  | -9 | -29 | 8 | v8_positive_but_packet_transfer_unstable |
| structured_docket_features_v2_case_global | docket_packet | `diagnostic_only` |  |  | -11 | -25 | 16 | v8_positive_but_packet_transfer_unstable |
| structured_nullaware_selector_v1_eachsplit | structured_selector | `diagnostic_only` |  |  | 0 | 0 | 0 | tracks_null |
| prediction_expert_stacker_v1_broad | prediction_expert | `diagnostic_only` |  |  | 0 | 0 | 0 | tracks_null |
| raw_oral_v1 | oral_optional_overlay | `optional_overlay` | 8 | 27 |  |  |  | not_available |
| availability_volume | oral_optional_overlay | `optional_overlay` | 20 | 25 |  |  |  | not_available |
| questions_only | oral_optional_overlay | `optional_overlay` | 10 | 30 |  |  |  | not_available |
| direct_llm_oral_labels | llm_oral_labels | `frozen_negative` | -8 | -14 |  |  |  | not_available |
| llm_oral_reliability_selector | llm_oral_labels | `frozen_negative` | 0 | 0 |  |  |  | not_available |
| tabarena_portfolio_vote | latest_method_selector | `frozen_negative` | 24 | -5 |  |  |  | not_available |
| prior_weighted_portfolio | latest_method_selector | `frozen_negative` | 2 | -6 |  |  |  | not_available |
| portfolio_global_reliability_gate | portfolio_reliability_selector | `frozen_negative` | -5 | 0 |  |  |  | not_available |
| portfolio_segment_reliability_gate | portfolio_reliability_selector | `frozen_negative` | -4 | 0 |  |  |  | not_available |
| outside_box_best_observed | module_combo_sweep | `diagnostic_only` | 39 | 4 |  |  |  | not_available |

## Notes

- `always_first_party`: Primary null benchmark used for promotion decisions.
- `behavioral_interactions`: Historical justice and issue interactions underperform the null on aggregate.
- `structured_lower_only`: Best structured sweep representatives remain below the always-first null.
- `structured_justice_only`: Best structured sweep representatives remain below the always-first null.
- `structured_logistic_v1`: Structured logistic is mixed across packets: V6/V8 improve, V7 fails because the split is skewed.
- `structured_no_case_features_null_gate_060`: Null-gated no-case-features model improves V8 but fails V6 and V7.
- `structured_docket_features_v2_case_global`: Official docket features are strongest on V8 but do not transfer to V6 or V7.
- `structured_nullaware_selector_v1_eachsplit`: Null-aware selector protects against losses by falling back to the null, but adds no lift.
- `prediction_expert_stacker_v1_broad`: Prediction-expert stacker tracks the null on packet splits and is not a promoted improvement.
- `raw_oral_v1`: Useful aggregate lift in at least one rolling split, but fold instability blocks default promotion.
- `availability_volume`: Useful aggregate lift in at least one rolling split, but fold instability blocks default promotion.
- `questions_only`: Useful aggregate lift in at least one rolling split, but fold instability blocks default promotion.
- `direct_llm_oral_labels`: LLM oral features either hurt aggregate results or failed to make useful switches.
- `llm_oral_reliability_selector`: LLM oral features either hurt aggregate results or failed to make useful switches.
- `tabarena_portfolio_vote`: Recent-method selector shows useful diagnostics but fails transfer or fold guard.
- `prior_weighted_portfolio`: Recent-method selector shows useful diagnostics but fails transfer or fold guard.
- `portfolio_global_reliability_gate`: Reliability gates were neutral or negative across rolling validation.
- `portfolio_segment_reliability_gate`: Reliability gates were neutral or negative across rolling validation.
- `outside_box_best_observed`: Best observed V3 combo was combo_case_theory__lower_reasoning_proxy; best observed V4 combo was sequence_2. The V3 winner failed V4 transfer, so this remains a diagnostic family.

## Next Validation Gap

The clean benchmark now has packet survival beside V3 and V4. The next useful branch is to add a small release checklist for Annie's pending-case workflow and avoid more model tuning until real pre-decision Trump-case packets exist.
