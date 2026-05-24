# SCOTUS Evaluation Leakage/Overfit Audit

- Predictions: `output/backtests/predictions_cases_v8_structured_logistic_v1_1_issue_only_sanitized.jsonl`
- Cases: `evaluation/cases_v8_merits_balanced_unseen.jsonl`
- Prior cases: `evaluation/cases_v5_merits_unseen.jsonl`
- Score: 72/108 (66.67%)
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
