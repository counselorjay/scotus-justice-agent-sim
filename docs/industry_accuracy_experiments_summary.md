# Industry Accuracy Experiment Pass

Completed 2026-05-23.

This pass translated five cross-industry prediction-accuracy patterns into leakage-safe SCOTUS Rolling V3 experiments. All experiments used prior-fold training only and compared against the always-first-party null.

## Industry Patterns Tested

1. **Temporal baselines and rolling validation**
   - Industry analogue: demand forecasting and time-series risk models.
   - SCOTUS test: refreshed Rolling V3 baseline controls.
   - Result: always-first-party remains the control at 1936/3005, 64.43%.

2. **Feature-family engineering**
   - Industry analogue: fraud and churn models using structured feature families and interaction terms.
   - SCOTUS test: structured sweep across justice, issue, lower-court, and case-feature families.
   - Result: best candidate was `lower_only` at 1821/3005, 60.60%, down 115 votes from always-first. No robust null beaters.

3. **Segment or pocket detection**
   - Industry analogue: fraud-detection pockets where rare slices behave differently from the base rate.
   - SCOTUS test: second-party pocket rules with support, rate, and net-gain gates.
   - Result: 1867/3005, 62.13%, down 69 votes. Failed every-fold promotion guard.

4. **Calibration and stability gates**
   - Industry analogue: calibrated medical, credit, and ad-risk models where probabilities must mean something.
   - SCOTUS test: calibrated second-party pockets requiring positive prior-year performance.
   - Result: default calibrated pockets scored 1923/3005, 63.99%, down 13 votes. The broader calibration grid found one aggregate-positive configuration at 1943/3005, 64.66%, up 7 votes, but it had zero robust guard passers.

5. **Guarded ensemble routing**
   - Industry analogue: ensemble expert routing where a model overrides the default only when prior evidence supports the switch.
   - SCOTUS test: guarded selector over baseline and structured-sweep candidates.
   - Result: 1871/3005, 62.26%, down 65 votes. Failed every-fold promotion guard.

## Decision

No model is promoted. The only useful lead is the calibration-grid family, because it produced a small aggregate gain without inspecting misses. The next safe experiment is a stricter transfer test for that family: freeze the best grid configuration, replay it on an older Rolling V4 split or a fresh held-out split, and reject it unless it beats always-first under the same fold guard.

## Outputs

- Baselines: `output/industry_accuracy_experiments/baselines_summary.json`
- Structured sweep: `output/industry_accuracy_experiments/structured_sweep_summary.json`
- Second-party pockets: `output/industry_accuracy_experiments/second_party_pockets_summary.json`
- Calibrated pockets: `output/industry_accuracy_experiments/calibrated_pockets_summary.json`
- Calibration grid: `output/industry_accuracy_experiments/calibration_grid_summary.json`
- Guarded selector: `output/industry_accuracy_experiments/guarded_selector_summary.json`
