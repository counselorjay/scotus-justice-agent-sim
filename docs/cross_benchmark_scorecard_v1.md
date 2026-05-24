# Cross-Benchmark Scorecard V1

This report applies the current promotion gate to the main SCOTUS prediction candidate families.

## Promotion Gate

A default predictor must beat `always_first_party` on aggregate, avoid negative fold transfer on V3 and V4, survive V8 or a successor balanced packet split, pass leakage audit, use a predeclared rule, and report confidence and failure modes.

Current promoted default candidates: none.

## Classification Counts

- `promoted`: 0
- `optional_overlay`: 3
- `diagnostic_only`: 2
- `frozen_negative`: 9

## Candidate Table

| Candidate | Family | Class | V3 Delta | V4 Delta | V3 Guard | V4 Guard | Transfer |
|---|---|---:|---:|---:|---:|---:|---|
| always_first_party | baseline | `diagnostic_only` | 0 | 0 |  |  | no_positive_transfer |
| behavioral_interactions | behavioral_interactions | `frozen_negative` | -5 | -27 | False | False | no_positive_transfer |
| structured_lower_only | structured_sweep | `frozen_negative` | -115 |  | False |  | insufficient_cross_split_data |
| structured_justice_only | structured_sweep | `frozen_negative` |  | -46 |  | False | insufficient_cross_split_data |
| raw_oral_v1 | oral_optional_overlay | `optional_overlay` | 8 | 27 | False | False | positive_aggregate_both_splits |
| availability_volume | oral_optional_overlay | `optional_overlay` | 20 | 25 | False | False | positive_aggregate_both_splits |
| questions_only | oral_optional_overlay | `optional_overlay` | 10 | 30 | False | False | positive_aggregate_both_splits |
| direct_llm_oral_labels | llm_oral_labels | `frozen_negative` | -8 | -14 | False | False | no_positive_transfer |
| llm_oral_reliability_selector | llm_oral_labels | `frozen_negative` | 0 | 0 | False | False | no_positive_transfer |
| tabarena_portfolio_vote | latest_method_selector | `frozen_negative` | 24 | -5 | False | False | failed_v4_transfer |
| prior_weighted_portfolio | latest_method_selector | `frozen_negative` | 2 | -6 | False | False | failed_v4_transfer |
| portfolio_global_reliability_gate | portfolio_reliability_selector | `frozen_negative` | -5 | 0 | False | False | no_positive_transfer |
| portfolio_segment_reliability_gate | portfolio_reliability_selector | `frozen_negative` | -4 | 0 | False | False | no_positive_transfer |
| outside_box_best_observed | module_combo_sweep | `diagnostic_only` | 39 | 4 | True | True | positive_aggregate_both_splits |

## Notes

- `always_first_party`: Primary null benchmark used for promotion decisions.
- `behavioral_interactions`: Historical justice and issue interactions underperform the null on aggregate.
- `structured_lower_only`: Best structured sweep representatives remain below the always-first null.
- `structured_justice_only`: Best structured sweep representatives remain below the always-first null.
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

The clean benchmark now has a single gate, but several older packet-level artifacts are still outside this table. The next useful branch is to normalize those packet results into the same schema, especially V8 and any successor balanced split.
