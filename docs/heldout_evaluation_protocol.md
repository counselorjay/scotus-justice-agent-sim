# Held-Out Evaluation Protocol

Created: 2026-05-16

This protocol separates the calibrated `cases_v2` correction loop from any claim about predictive
generalization. The `cases_v2` policy is frozen as an in-sample benchmark artifact. New accuracy
claims should come from `evaluation/cases_v3_holdout.jsonl` or later held-out files created before
the relevant model run.

## Frozen In-Sample Policy

Policy file:
`evaluation/policies/validated_context_full_coverage_cases_v2.json`

SHA-256:
`ba1f5a339e67f604e5dc8202074214cd126c782d86805ea1d83e41636f15d7f2`

Reference score:
`output/backtests/score_cases_v2_policy_validated_context_full_coverage.json`

Result: 234/234 on `evaluation/cases_v2.jsonl`.

Interpretation: calibrated, reproducible, in-sample performance only. It should not be reported as
held-out predictive accuracy.

## Held-Out Set

Case file:
`evaluation/cases_v3_holdout.jsonl`

SHA-256:
`e583499f63f8762811d4d2e81905f9d1b1bf275fa5be41f0ac1c32fb25333d4d`

Source manifest:
`output/holdout_v3_oyez_sources.json`

Scope:

- 16 cases.
- 144 justice-vote rows.
- Terms 2022, 2023, and 2024.
- Excludes the `cases_v2` tuning file.
- Uses Oyez API case facts, questions, decision dates, and vote alignment.

Labeling note: this first held-out set is a coalition-alignment benchmark. Vote labels are
`majority` and `minority`, because those labels can be generated consistently from Oyez without
case-specific hand-labeling after seeing model outputs. A future higher-quality held-out set should
add pre-decision merits-side labels, e.g. petitioner/respondent or government/challenger, with the
labeling rules recorded before any prediction run.

## Required Comparisons

For each held-out iteration, record at least these artifacts:

1. Baseline generated predictions with the current retrieval setup.
2. One predeclared generic variant, such as issue-family guidance.
3. A comparison file showing shared-row accuracy, changed votes, improvements, and regressions.

Do not transfer the `cases_v2` row-level policy into held-out cases unless a general rule is written
before running predictions. Case-id-specific corrections are not evidence of generalization.

## Tuned V4 Merits Artifact

The merits-side v4 loop is now frozen as a tuned holdout artifact:
`evaluation/policies/frozen_cases_v4_merits_tuned_manifest.json`.

Reference result: 144/144 on `evaluation/cases_v4_merits_holdout.jsonl`.

Interpretation: tuned holdout performance only. The artifact has 87 spliced/intervention rows and
therefore fails the unseen-evaluation guard by design. It remains useful as a record of discovered
case/justice interventions, but it should not be reported as unseen predictive accuracy.

Before making a new predictive-accuracy claim, run `scotus_sim.leakage_audit` with
`--require-unseen-guard` on the candidate prediction artifact. A valid unseen artifact should have no
splice labels, no post-decision retrieved source dates, no same-case source-title flags, no overlap
with the declared training/prior case file, and no missing case rows.

## Reporting Rules

- Always distinguish calibrated/in-sample scores from held-out scores.
- Report total rows, correct rows, accuracy, and vote-confusion.
- Include by-case and by-justice summaries.
- Inspect misses before making exactly one targeted improvement.
- Append every iteration to `docs/experiment_log.md` and `output/experiments.jsonl`.
- Treat all outputs as simulated educational/research outputs, not forecasts of actual justices.
