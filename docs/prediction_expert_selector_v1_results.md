# Prediction Expert Selector V1 Results

Completed: 2026-05-20

## What Changed

Added a predeclared selector over existing prediction experts.

- Code: `scripts/run_prediction_expert_selector.py`
- Tests: `tests/test_run_prediction_expert_selector.py`
- Manifests:
  - `output/backtests/manifest_cases_v6_prediction_expert_selector_v1.json`
  - `output/backtests/manifest_cases_v7_prediction_expert_selector_v1.json`
  - `output/backtests/manifest_cases_v8_prediction_expert_selector_v1.json`

The selector uses a strict null guard:

- target split v6 validates on v7 and v8
- target split v7 validates on v6 and v8
- target split v8 validates on v6 and v7
- a candidate expert must beat `always_first` by at least 1 vote on every declared validation split
- if no candidate qualifies, emit the `always_first` null predictions

Candidate experts:

- always-first null
- justice prior
- behavioral interactions
- clean pre-decision docket v2 case-global
- deterministic modules case-global
- LLM v2 support/alignment
- LLM v2 party/domain
- LLM v2 domain-only

## Results

| Target | Validation splits | Selected | Score |
| --- | --- | --- | ---: |
| v6 | v7, v8 | `always_first` | 61/108 |
| v7 | v6, v8 | `always_first` | 78/108 |
| v8 balanced | v6, v7 | `always_first` | 54/108 |

## Interpretation

The selector is a negative accuracy result but a positive process result.

It correctly blocks the tempting split-specific modules:

- clean docket v2 is strong on v8, 70/108, but not on v6/v7
- LLM domain-only is strong on v6, 71/108, but collapses on v7
- LLM support/alignment is relatively strong on v7/v8, but fails v6

This means the current feature experts are not robust enough to promote. The selector keeps clean validation honest by falling back to the null when transfer evidence is weak.

## Next Step

Move from hard expert selection to calibrated stacking:

- keep the same predeclared splits and null guard
- train only on validation-split prediction probabilities and metadata, not target misses
- include null, behavioral, docket, deterministic, and LLM experts as inputs
- require the stacked model to beat null on each validation split before target scoring
