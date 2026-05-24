# Latest Accuracy Methods V1

Recent-method-inspired, leakage-safe selectors over Rolling Benchmark V3.
Each method uses prior rolling folds only for model choice, calibration, or gating.

- Always-first reference: 1691/2656 (63.67%)

## Results

- `conservative_agreement_gate`: 1674/2656 (63.03%), delta -17, guard False
- `localized_model_selection`: 1535/2656 (57.79%), delta -156, guard False
- `multicalibrated_subgroup_override`: 1608/2656 (60.54%), delta -83, guard False
- `prior_weighted_portfolio`: 1685/2656 (63.44%), delta -6, guard False
- `tabarena_portfolio_vote`: 1686/2656 (63.48%), delta -5, guard False

## Mapping

- `conservative_agreement_gate`: high-precision agreement gate over historically credible models.
- `localized_model_selection`: localized conformal/model-selection inspired segment routing.
- `multicalibrated_subgroup_override`: multicalibration-inspired subgroup correction.
- `prior_weighted_portfolio`: recent ensemble weighting with prior fold performance.
- `tabarena_portfolio_vote`: TabArena-style model portfolio voting.

## Decision

No method should be promoted unless it beats always-first on every rolling fold.
