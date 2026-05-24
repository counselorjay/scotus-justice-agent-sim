# Latest Accuracy Methods V1

Recent-method-inspired, leakage-safe selectors over Rolling Benchmark V3.
Each method uses prior rolling folds only for model choice, calibration, or gating.

- Always-first reference: 1936/3005 (64.43%)

## Results

- `conservative_agreement_gate`: 1944/3005 (64.69%), delta +8, guard False
- `localized_model_selection`: 1814/3005 (60.37%), delta -122, guard False
- `multicalibrated_subgroup_override`: 1894/3005 (63.03%), delta -42, guard False
- `prior_weighted_portfolio`: 1869/3005 (62.20%), delta -67, guard False
- `tabarena_portfolio_vote`: 1831/3005 (60.93%), delta -105, guard False

## Mapping

- `conservative_agreement_gate`: high-precision agreement gate over historically credible models.
- `localized_model_selection`: localized conformal/model-selection inspired segment routing.
- `multicalibrated_subgroup_override`: multicalibration-inspired subgroup correction.
- `prior_weighted_portfolio`: recent ensemble weighting with prior fold performance.
- `tabarena_portfolio_vote`: TabArena-style model portfolio voting.

## Decision

No method should be promoted unless it beats always-first on every rolling fold.
