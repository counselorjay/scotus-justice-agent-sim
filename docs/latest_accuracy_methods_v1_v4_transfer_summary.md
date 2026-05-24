# Latest Accuracy Methods V1 V4 Transfer

Completed 2026-05-23.

This replay tested the broad recent-method portfolio signal on the older Rolling V4 SCDB current-justice vote-side benchmark for 2010-2017. The rule was frozen from the V3 experiment before this transfer pass.

## Setup

- Transfer benchmark: `evaluation/rolling_benchmark_v4_scdb_current_justice_votes_2010_2017/`
- Null baseline: always-first-party, 1691/2656, 63.67%.
- Added V4 candidate artifacts:
  - `output/rolling_v4_structured_sweep_2010_2017_summary.json`
  - `output/rolling_v4_second_party_pockets_2010_2017_summary.json`
  - `output/rolling_v4_guarded_selector_2010_2017_summary.json`
- Transfer input symlinks: `output/latest_accuracy_methods_v1_v4_inputs/`

## Results

- `tabarena_portfolio_vote`: 1686/2656, 63.48%, down 5 votes.
- `prior_weighted_portfolio`: 1685/2656, 63.44%, down 6 votes.
- `conservative_agreement_gate`: 1674/2656, 63.03%, down 17 votes.
- `multicalibrated_subgroup_override`: 1608/2656, 60.54%, down 83 votes.
- `localized_model_selection`: 1535/2656, 57.79%, down 156 votes.

The broad portfolio did not transfer. Its fold deltas were +3, -5, +1, -1, +3, -6, and 0 across 2012-2018.

## Decision

Do not promote the broad portfolio rule. The V3 aggregate lift appears benchmark-specific. The next selector work should focus on reliability prediction for when a portfolio is likely to help, using V3 as development and V4 or a fresh split as validation.
