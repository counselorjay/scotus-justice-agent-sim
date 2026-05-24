# Prediction Expert Stacker V1 Results

Completed: 2026-05-20

## What Changed

Added a guarded logistic stacker over precomputed prediction experts.

- Code: `scripts/run_prediction_expert_stacker.py`
- Tests: `tests/test_run_prediction_expert_stacker.py`
- Representative audit: `output/leakage_overfit_audit_v8_prediction_expert_stacker_v1_broad.json`

The stacker trains only on declared validation splits. Before it can score the target split as a stacker, it must pass leave-one-validation-split checks:

- target v6 validates on v7 and v8
- target v7 validates on v6 and v8
- target v8 validates on v6 and v7
- for each validation split, train on the other validation split, score the held validation split, and compare with `always_first`
- require at least +1 vote over `always_first` on every validation split
- otherwise emit the `always_first` null predictions

## Expert Sets

`broad`:

- always-first
- behavioral interactions
- clean docket v2 case-global
- deterministic modules case-global
- LLM v2 support/alignment
- LLM v2 party/domain
- LLM v2 domain-only

`structural`:

- always-first
- behavioral interactions
- clean docket v2 case-global
- deterministic modules case-global

`llm_only`:

- always-first
- LLM v2 support/alignment
- LLM v2 party/domain
- LLM v2 domain-only

`justice_prior` was excluded from this run because the v7 prediction artifact is not present.

## Guarded Results

| Expert set | Target | CV margins over null | Selected | Score |
| --- | --- | ---: | --- | ---: |
| broad | v6 | -30, -15 | `always_first` | 61/108 |
| broad | v7 | -11, -2 | `always_first` | 78/108 |
| broad | v8 balanced | +4, -49 | `always_first` | 54/108 |
| structural | v6 | -2, -18 | `always_first` | 61/108 |
| structural | v7 | -4, -1 | `always_first` | 78/108 |
| structural | v8 balanced | 0, -53 | `always_first` | 54/108 |
| llm_only | v6 | 0, 0 | `always_first` | 61/108 |
| llm_only | v7 | -1, 0 | `always_first` | 78/108 |
| llm_only | v8 balanced | 0, -48 | `always_first` | 54/108 |

## Unguarded Diagnostic

The relaxed diagnostic confirms the guard is necessary:

| Expert set | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| broad | 27/108 | 44/108 | 39/108 |
| structural | 61/108 | 62/108 | 39/108 |
| llm_only | 45/108 | 78/108 | 54/108 |

## Interpretation

This is another negative accuracy result, but it is a useful one. The current experts are not merely hard to select; when stacked naively, they often become worse than the null. That means the problem is not a missing switch between existing experts. We need either better robust features or a less brittle target definition.

Most likely next useful improvements:

- add SCDB-style structured variables, especially issue area, decision direction, lower court disposition, petitioner/respondent type, and cert-origin variables
- build oral-argument features for argued cases
- create a new larger rolling-term benchmark so validation splits are not just 108-row shards with extreme null behavior
- recalibrate the task from justice vote side to case outcome first, then expand back to justice-level votes
