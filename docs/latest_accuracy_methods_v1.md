# Latest Accuracy Methods V1

Recent-method-inspired, leakage-safe selectors over Rolling Benchmark V3.
Each method uses prior rolling folds only for model choice, calibration, or gating.

- Always-first reference: 1936/3005 (64.43%)

## Results

- `conservative_agreement_gate`: 1936/3005 (64.43%), delta +0, guard False
- `localized_model_selection`: 1734/3005 (57.70%), delta -202, guard False
- `multicalibrated_subgroup_override`: 1865/3005 (62.06%), delta -71, guard False
- `prior_weighted_portfolio`: 1938/3005 (64.49%), delta +2, guard False
- `tabarena_portfolio_vote`: 1960/3005 (65.22%), delta +24, guard False

## Mapping

- `conservative_agreement_gate`: high-precision agreement gate over historically credible models.
- `localized_model_selection`: localized conformal/model-selection inspired segment routing.
- `multicalibrated_subgroup_override`: multicalibration-inspired subgroup correction.
- `prior_weighted_portfolio`: recent ensemble weighting with prior fold performance.
- `tabarena_portfolio_vote`: TabArena-style model portfolio voting.

## Decision

No method should be promoted unless it beats always-first on every rolling fold.
