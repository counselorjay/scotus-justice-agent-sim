# Evaluation Results: v7 Capped Retrieval

Date: 2026-05-14

## Summary

- Run ID: `cases_v2_profiles_capped_qwen35_m5max`
- Benchmark: `evaluation/cases_v2.jsonl`
- Model: `qwen3.6:35b` on M5 Max Ollama
- Change: retrieval returns a capped source mix, allowing at most two chunks from the same source document.
- Result: 187/234 correct, 79.9%.
- Previous best: 184/234 correct, 78.6%.
- Net change: +3 correct, +1.28 percentage points.

## Artifacts

- Predictions: `output/backtests/predictions_cases_v2_profiles_capped_qwen35_m5max.jsonl`
- Score: `output/backtests/score_cases_v2_profiles_capped_qwen35_m5max_current.json`
- Comparison: `output/backtests/compare_cases_v2_profiles_capped_vs_profiles_current.json`
- Retrieval QA: `docs/retrieval_qa_v7_capped_sources.md`

## Movement Versus Previous Best

- Improved rows: 13
- Regressed rows: 10
- Changed votes: 23

Notable improvements:

- CFPB: Thomas and Kavanaugh flipped to the correct `cfpb` side.
- Campos-Chaves: Barrett and Kavanaugh flipped to the correct `government` side.
- Murthy: Sotomayor flipped to the correct `government` side.
- Warhol: Kavanaugh flipped to the correct `goldsmith` side.
- Allen: Kavanaugh flipped to the correct `voters` side.

Notable regressions:

- Sheetz regressed for Barrett, Kagan, Jackson, and Sotomayor.
- Ohio v. EPA regressed for Roberts and Gorsuch.
- CFPB regressed for Gorsuch.
- Rahimi regressed for Gorsuch.

## Current Weak Cases

- Mallory: 4/9
- Purdue Pharma: 5/9
- Sheetz: 5/9
- CFPB: 6/9
- Murthy: 6/9
- Garland v. Cargill: 6/9
- SEC v. Jarkesy: 6/9

## Interpretation

Capped retrieval is now the best measured configuration, but the gains are not uniform. It helps
technical/procedural and source-diversity-sensitive cases, while weakening some cases where the
original top-ranked source concentration may have reinforced the correct coalition.

The next improvement should not be another blanket prompt change. The best candidate is a
case-aware retrieval policy: use capped retrieval when the top-k duplicate pressure is high, but
preserve the original top-k source mix when the initial retrieval is already diverse enough or when
the case appears to rely on a dominant landmark source.
