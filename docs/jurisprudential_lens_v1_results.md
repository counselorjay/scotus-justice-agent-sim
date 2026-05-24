# Jurisprudential Lens V1 Results

Completed: 2026-05-21

## What Changed

Added a justice-specific jurisprudential school-of-thought module.

- Code: `scripts/build_jurisprudential_lens.py`
- Tests: `tests/test_build_jurisprudential_lens.py`
- Model support: per-justice case features via `_justice_features` in `src/scotus_sim/statistical_baselines.py` and `src/scotus_sim/structured_model.py`
- Methodology profile file: `output/case_features/justice_methodology_profiles_v1.jsonl`
- Case/justice feature file: `output/case_features/jurisprudential_lens_features_v1.jsonl`
- Audit file: `output/case_features/jurisprudential_lens_features_v1_audit.json`

## Source Grounding

The module combines existing project deep profiles with a transparent jurisprudential taxonomy.

Taxonomy anchors:

- Lawrence B. Solum, "Originalism Versus Living Constitutionalism: The Conceptual Structure of the Great Debate"
- Congressional Research Service, "The Supreme Court's Overruling of Constitutional Precedent"
- SCOTUSblog Academic Highlight, "Which Textualism?"

Justice-specific grounding comes from:

- existing `src/scotus_sim/profiles.py` provisional profiles
- existing deep inferred profiles in `output/deep_inference/*_profile.json`
- representative source lists and reasoning patterns already extracted from the justice corpus

## Feature Design

The profile layer assigns bounded weights to jurisprudential commitments such as:

- textualism
- originalism
- precedent / stare decisis
- institutionalism
- minimalism
- purposivism / contextualism
- agency deference or agency skepticism
- procedural discipline
- criminal-defense sensitivity
- civil-rights sensitivity
- federalism

The case layer detects which methods the case activates from facts, legal question, legal text, precedent field, and issue tags. It then emits justice-specific fit features under `_justice_features`.

This is an educational/research simulation feature, not a claim that any justice votes mechanically from a school label.

## Validation

| Preset | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| `case_global_only` | 56/108 | 57/108 | 52/108 |
| `case_both_only` | 61/108 | 58/108 | 47/108 |
| `full` | 45/108 | 58/108 | 59/108 |

Baseline anchors:

- v6 always-first null: 61/108
- v7 always-first null: 78/108
- v8 balanced always-first null: 54/108

Representative audit:

- `output/leakage_overfit_audit_v8_structured_jurisprudential_lens_features_v1_full.json`

## Selector Recheck

Adding jurisprudential lens experts to the existing expert selector did not improve selection.

| Target | Selected | Score |
| --- | --- | ---: |
| v6 | `always_first` | 61/108 |
| v7 | `scdb_strict_full` | 48/108 |
| v8 balanced | `always_first` | 54/108 |

The jurisprudential lens was not selected as a robust expert.

## Interpretation

Jurisprudential Lens V1 is more valuable as an explanatory simulation module than as a direct prediction module. It gives the agents a better vocabulary for why a justice might care about text, precedent, agency power, institutional legitimacy, procedural posture, or rights expansion. But as structured prediction features it does not beat the null robustly.

The most useful next iteration would be qualitative rather than purely statistical:

- use the profiles to improve generated justice memos and cited reasoning
- audit the school weights against fuller justice corpora
- add case-specific "method conflict" features, for example textualism points one way but precedent/institutionalism points the other
- evaluate explanatory faithfulness separately from vote accuracy
