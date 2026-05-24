# Latest Published Accuracy Methods Pass

Completed 2026-05-23.

This pass looked at recent tabular prediction work and translated the usable ideas into leakage-safe Rolling V3 experiments. The current virtual environment does not include sklearn, AutoGluon, TabPFN, XGBoost, CatBoost, LightGBM, numpy, or pandas, so this pass implemented repo-native approximations over existing prediction artifacts rather than installing a new modeling stack midstream.

## Research Signals Applied

1. **Cross-model tabular ensembles**
   - Recent source: TabArena emphasizes validation protocol, model portfolios, and cross-model ensembles for tabular prediction.
   - SCOTUS test: `tabarena_portfolio_vote`, a portfolio vote over existing baseline, structured, and pocket models.

2. **Prior-performance weighted ensembles**
   - Recent source: recent tabular work continues to show that ensembles help most when weights or model choice follow validation performance.
   - SCOTUS test: `prior_weighted_portfolio`, a prior-fold weighted vote.

3. **Localized model selection**
   - Recent source: localized conformal model-selection work focuses on local adaptivity with post-selection discipline.
   - SCOTUS test: `localized_model_selection`, a segment-level selector using only prior fold benefit/harm.

4. **Multicalibration across subgroups**
   - Recent source: MCGrad frames multicalibration as subgroup-level reliability correction at production scale.
   - SCOTUS test: `multicalibrated_subgroup_override`, a subgroup correction over justice, cohort, issue, and justice-issue segments.

5. **Conservative agreement gating**
   - Recent source: practical high-accuracy systems often route only when several historically credible models agree.
   - SCOTUS test: `conservative_agreement_gate`, an override only when historically credible models agree on second-party.

## Main V1 Results

- Always-first reference: 1936/3005, 64.43%.
- Broad `tabarena_portfolio_vote`: 1960/3005, 65.22%, up 24 votes.
- `prior_weighted_portfolio`: 1938/3005, 64.49%, up 2 votes.
- `conservative_agreement_gate`: 1936/3005, 64.43%, unchanged.
- `multicalibrated_subgroup_override`: 1865/3005, 62.06%, down 71 votes.
- `localized_model_selection`: 1734/3005, 57.70%, down 202 votes.

The broad portfolio is the first recent-method pass to show a meaningful aggregate lift over always-first, but it fails the fold guard: +7 in 2020, +20 in 2021, -5 in 2022, -6 in 2023, -1 in 2024, and +9 in 2025.

## Preset Portfolio Audit

- `default` broad portfolio: best 1960/3005, up 24, failed guard.
- `no_always_second`: best 1960/3005, up 24, failed guard.
- `structured_core`: best 1944/3005, up 8, failed guard.
- `conservative_core`: best 1947/3005, up 11, failed guard.
- `baseline_core`: best 1936/3005, unchanged.

## Decision

No module is promoted. The useful lead is cross-model portfolio voting. The next safe step is to freeze the broad portfolio rule and replay it on Rolling V4 or a fresh held-out split. If it transfers, the next iteration should replace naive majority vote with a fold-guarded selector that learns when the portfolio is reliable.

## Outputs

- Main summary: `output/latest_accuracy_methods_v1_summary.json`
- Main doc: `docs/latest_accuracy_methods_v1.md`
- Baseline-core summary: `output/latest_accuracy_methods_v1_baseline_core_summary.json`
- No-always-second summary: `output/latest_accuracy_methods_v1_no_always_second_summary.json`
- Structured-core summary: `output/latest_accuracy_methods_v1_structured_core_summary.json`
- Conservative-core summary: `output/latest_accuracy_methods_v1_conservative_core_summary.json`
