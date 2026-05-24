# V5 Merits Tuned Champion And Next Validation

## Current State

- Tuned champion: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v31_barrett_alito_ball_qwen25_72b_cached_seed7_temp0.jsonl`
- Score: 108/108, 100.00% on `evaluation/cases_v5_merits_unseen.jsonl`
- Freeze manifest: `evaluation/policies/frozen_cases_v5_merits_108_108_tuned_manifest.json`
- Leakage/overfit audit:
  - JSON: `output/leakage_overfit_audit_v5_merits_108_108_tuned.json`
  - Markdown: `docs/leakage_overfit_audit_v5_merits_108_108_tuned.md`

## Interpretation

This is a tuned-holdout ceiling artifact, not an unseen predictive-accuracy claim.

The audit confirms:

- 108/108 rows correct.
- 0 post-decision source-date flags.
- 0 same-case source-title flags.
- 0 prior-case overlap flags.
- 79 rows have splice/intervention labels.
- Unseen guard fails because the artifact was built through row-level interventions after miss inspection.

That means the artifact is valuable as a discovered-intervention library and model-routing map, but the next credible accuracy number must come from a frozen replay on a fresh split.

## What We Learned

- `qwen3.6:35b` is the best fast iteration model. It moved many rows cheaply but stalled on hard legal-characterization problems.
- `llama3.3:70b-instruct-q4_K_M` materially improved resistant rows in Federal Rules/Erie, Section 2255 reviewability, Ex Post Facto restitution, Bost standing, and Kavanaugh-specific reasoning.
- `qwen2.5:72b-instruct-q4_K_M` fixed the final Barrett/Alito duplicate-conviction miss after llama 70B still missed it.
- The winning pattern is not “bigger model everywhere.” It is a router:
  - use qwen3.6 for broad sweeps and cheap probes;
  - escalate hard legal-characterization rows to llama 70B;
  - reserve qwen2.5 72B for final resistant statutory-structure rows.

## Next Validation Plan

1. Freeze a policy replay file that maps issue families to prompts and model tiers without looking at future misses.
2. Build a fresh v6 unseen merits split from cases not used in v5 tuning.
3. Run the frozen policy once, no row-level promotion during scoring.
4. Score, audit, and only then inspect misses.
5. Compare:
   - qwen3.6 baseline;
   - qwen3.6 plus frozen modules;
   - model-routed frozen policy;
   - strongest-model-everywhere control if compute allows.

## V6 Split Candidate

Created on 2026-05-19:

- Cases: `evaluation/cases_v6_merits_unseen.jsonl`
- Source manifest: `output/holdout_v6_oyez_sources.json`
- Predecision packets: `evaluation/predecision_packets_v6/`
- Builder: `scripts/build_fresh_merits_holdout.py`

The v6 file contains 12 unique Oyez-derived merits cases, excluding prior v2, v4, and v5 benchmark cases:

- `urias_orellana_v_bondi_2026`
- `first_choice_women_s_resource_centers_inc_v_platkin_2026`
- `coney_island_auto_parts_unlimited_inc_v_burton_2026`
- `chevron_usa_inc_v_plaquemines_parish_louisiana_2026`
- `rico_v_united_states_2026`
- `louisiana_v_callais_2026`
- `galette_v_new_jersey_transit_corp_2026`
- `olivier_v_city_of_brandon_mississippi_2026`
- `learning_resources_inc_v_trump_2026`
- `glossip_v_oklahoma_2025`
- `royal_canin_u_s_a_v_wullschleger_2025`
- `wisconsin_bell_inc_cv_united_states_ex_rel_heath_2025`

Builder hardening added during v6 creation:

- Handles `timeline: null` records from Oyez.
- Avoids accidental duplicate terms when `--term` is supplied.
- Deduplicates accepted rows by `case_id`.

## Success Criteria

- Unseen guard must pass on the v6 replay.
- No post-decision source-date flags.
- No same-case source-title flags.
- Accuracy should be reported separately from tuned v5.
- Any subsequent improvement cycle must create a new tuned-v6 artifact, not overwrite the frozen replay result.
