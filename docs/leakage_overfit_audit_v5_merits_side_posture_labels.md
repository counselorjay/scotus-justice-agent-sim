# SCOTUS Evaluation Leakage/Overfit Audit

- Predictions: `output/backtests/predictions_cases_v5_merits_side_posture_labels_qwen35_m5max_seed7_temp0.jsonl`
- Cases: `output/backtests/cases_v5_merits_side_posture_labels.jsonl`
- Prior cases: `evaluation/cases_v2.jsonl`
- Score: 57/108 (52.78%)
- Rows: 108
- Cases: 12
- Tuned/spliced rows: 0
- Post-decision source-date flags: 0
- Same-case source-title flags: 0
- Prior-case overlap: 0
- Unseen guard pass: yes

## Warnings

- No audit warnings.

## Unseen Guard

- PASS: no splice labels, leakage flags, prior overlap, or missing case rows.

## Splice Sources

- `unlabeled`: 108

## Tuned Rows

- None.

## Source-Date Flags

- None.

## Same-Case Source Flags

- None.

## Interpretation

The audit separates tuned-holdout performance from the next research question. A 100% tuned artifact is useful as a library of discovered interventions, but the next credible accuracy claim needs a fresh unseen split or a frozen policy replay that does not inspect its misses before scoring.
