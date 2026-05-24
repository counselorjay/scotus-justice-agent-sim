# Oral Module Status Report V1

Date: 2026-05-24

Scope: post-argument forecasting only. All oral modules use official Supreme Court oral-argument transcript data or features derived from that data. These modules are not valid for pre-argument forecasts.

## Executive Status

No oral module is promoted into the clean default predictor.

The deterministic oral buckets show real aggregate lift, especially:

- V3 availability/volume: +20 votes over no-oral.
- V4 questions-only: +30 votes over no-oral.
- V4 raw oral v1: +27 votes over no-oral.

The problem is fold risk. Every useful oral bucket has negative transfer in at least one fold. Routing attempts did not remove that risk.

## Recommended Use

Use oral modules as opt-in post-argument overlays:

- `no_oral`: clean default baseline.
- `raw_oral_v1`: broad transcript availability, volume, questions, turns, and skepticism buckets.
- `availability_volume`: strongest V3 oral bucket.
- `questions_only`: strongest V4 oral bucket.

When an oral module is active, report:

- the selected module,
- validation split used for comparison,
- aggregate lift versus no-oral,
- negative folds observed,
- warning that oral modules are post-argument and fold-unstable.

Do not route among oral modules with the current selectors.

## Module Results

| Module | V3 Result | V3 Fold Risk | V4 Result | V4 Fold Risk | Status |
| --- | ---: | --- | ---: | --- | --- |
| no_oral | 1931/3005 | baseline | 1664/2656 | baseline | default baseline |
| raw_oral_v1 | +8 | 2023 -8, 2025 -3 | +27 | 2015 -2, 2016 -13 | optional overlay |
| availability_volume | +20 | 2023 -2, 2025 -3 | +25 | 2015 -2, 2016 -13 | optional overlay |
| questions_only | +10 | fold guard failed | +30 | 2015 -2, 2016 -13 | optional overlay |
| oral_family_selector | +7 | 2023 -8, 2025 -3 | +17 | 2015 -2, 2016 -13 | non-promotable |
| transfer_aware_selector | +7 | 2023 -8, 2025 -3 | +16 | 2015 -2, 2016 -13 | non-promotable |
| direct LLM oral labels | -8 | multiple negative folds | -14 | 2013 -14 | frozen negative |
| LLM reliability selector | 0 default, +1 sensitivity | sensitivity 2024 -1 | 0 | sensitivity 2015 -1 | frozen neutral |

## What Worked

Official transcript ingestion worked:

- 992 official transcript PDFs extracted.
- 804 mapped rows available for V3/V4-era experiments.
- Deterministic oral features are cheap, reproducible, and cover far more cases than the 80-case LLM slice.

Oral feature-family ablation produced useful signal:

- V3 favored availability/volume.
- V4 favored justice-question counts.

This suggests oral argument signal is real, but era-sensitive.

## What Failed

Selectors failed to make oral modules safe:

- guarded oral selector,
- oral-family selector,
- issue-regime gate,
- confidence/margin gate,
- cross-split oral policy transfer,
- transfer-aware selector.

Each preserved some aggregate lift or protected some rows, but none eliminated negative folds.

LLM oral labels failed as direct features:

- Head/tail transcript windows had extraction bias.
- Side-balanced windows fixed the extraction quality problem.
- Predictive performance stayed negative after the fix.

The failure appears to come from representation quality as well as extraction quality. The categorical LLM labels are too blunt for the current statistical learner.

## Leakage Position

These modules are leakage-safe only for post-argument forecasting:

- transcript text exists before decision,
- argument-date filtering is predecision,
- selectors use prior-fold labels only,
- target-fold labels are evaluation-only.

They should be excluded from pre-argument or cert-stage forecasts.

## Next Research Direction

Stop selector-rescue work for oral buckets.

Two credible next paths remain:

- Broader validation path: move back to Rolling Benchmark work and keep oral modules as optional post-argument overlays.
- Deeper oral path: expand transcript-derived features beyond the 80-case LLM slice, preferably with richer transcript representations rather than categorical labels.

Current recommendation: return to broader Rolling Benchmark validation and document oral modules as optional, fold-risky overlays.
