# Rolling Benchmark Validation Status V1

Date: 2026-05-24

Scope: benchmark integrity and promotion discipline after closing the oral-module branch.

## Current Position

No candidate is promoted into the clean default predictor.

The clean benchmark null remains `always_first_party`:

- Rolling V3: 1936/3005, 64.43%.
- Rolling V4: 1691/2656, 63.67%.
- V8 balanced unseen packets: 54/108, 50.00%.

The project has useful optional modules and diagnostics, but no module has cleared the current promotion standard across validation regimes.

## Validation Inventory

| Benchmark | Scope | Rows | Null Result | Best Useful Finding | Current Status |
| --- | --- | ---: | --- | --- | --- |
| Rolling V3 | 2019-2024 current-justice vote rows | 3005 | always-first 1936/3005 | oral availability/volume +20, fold-unstable | active validation split |
| Rolling V4 | 2010-2017 current-justice vote rows | 2656 | always-first 1691/2656 | oral questions-only +30, fold-unstable | active validation split |
| Unseen V6 | 12 packet cases, 108 votes | 108 | always-first 61/108 | skewed split, useful but limited | diagnostic |
| Unseen V7 | 12 packet cases, 108 votes | 108 | always-first 78/108 | highly skewed split | diagnostic |
| Unseen V8 | 12 packet cases, 108 votes | 108 | always-first 54/108 | balanced split, strongest packet validation | active packet validation |

## What Has Held Up

Benchmark construction improved:

- V3 and V4 are larger rolling vote-side benchmarks.
- V8 is the cleanest small packet split because vote sides are balanced 54/54.
- Split reports now expose vote-side skew, case-outcome skew, unanimity, issue mix, and null baselines.
- Leakage audits separate tuned-holdout artifacts from clean validation claims.

Oral argument ingestion worked as data infrastructure:

- Official transcript coverage is sufficient for V3/V4 experiments.
- Oral modules are now documented as post-argument overlays in `docs/oral_module_status_report_v1.md`.

## What Has Not Held Up

Small split wins have repeatedly failed transfer:

- V6 procedural posture signal failed on V7/V8.
- V8 issue-only and case-global gains did not transfer through predeclared selectors.
- Oral buckets produced aggregate lift but failed no-negative-fold guards.
- LLM oral categorical features improved extraction quality after side-balanced windows, then still reduced accuracy.

Structured sweeps did not beat the main null:

- V3 structured sweep best was lower-only at 1821/3005, below always-first 1936/3005.
- V4 structured sweep best was justice-only at 1645/2656, below always-first 1691/2656.

## Promotion Rule Going Forward

A candidate should be treated as promotable only if it passes all of these checks:

- beats the relevant null in aggregate,
- has no negative fold against the null on Rolling V3,
- has no negative fold against the null on Rolling V4 when applicable,
- survives V8 or a successor balanced packet split,
- has a leakage audit with no postdecision source use,
- has a predeclared rule before miss inspection,
- reports confidence and known failure modes.

Anything else is a diagnostic or optional module.

## Recommended Next Step

Build a cross-benchmark scorecard and promotion gate.

The scorecard should read existing prediction summaries and classify each candidate as:

- promoted,
- optional overlay,
- diagnostic only,
- frozen negative.

The gate should make the standard explicit: future candidates must beat null on V3, V4, and balanced packet validation before any promotion claim.

This is the highest-leverage next move because it prevents the loop from rediscovering split-specific wins.
