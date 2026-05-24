# Docket Features V1 Results

Completed: 2026-05-20

## What changed

Built the first structured feature layer from the official Supreme Court docket corpus collected from `supremecourt.gov`.

- Source metadata: `output/case_documents/scotus_docket_documents_v1.jsonl`
- Text manifest: `output/case_documents/scotus_docket_text_manifest_v1.jsonl`
- Corpus summary: `docs/scotus_docket_collection_summary_v1.md`
- Feature file: `output/case_features/docket_features_v1.jsonl`

Collection coverage:

- 4,838 official docket document rows.
- 64 unique cases.
- 1,971 extracted non-filing PDF texts.
- 1,952 successful PDF text extractions.
- About 100.1M extracted text characters.

## Feature schema

`docket_features_v1` intentionally uses only coarse pre-decision structural signals:

- lower-court family and circuit from the official docket page
- lower-court case number and decision-date availability
- cert petition, merits brief, respondent brief, reply brief, joint appendix, and amicus availability/count buckets
- total official docket document volume bucket
- extracted text volume and text coverage buckets

This pass does not read merits substance yet. It is a structural docket metadata model, not a legal-argument model.

## Validation

All runs used the same temporally guarded structured learner and split-specific training pools already used for v6/v7/v8 validation.

| Model preset | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| `docket_features_case_both_only` | 58/108 | 45/108 | 70/108 |
| `docket_features_case_global_only` | 59/108 | 48/108 | 70/108 |
| `docket_features_full` | 49/108 | 49/108 | 68/108 |
| always-first null | 61/108 | 78/108 | 54/108 |

Best docket-feature artifact:

- v8 prediction file: `output/backtests/predictions_cases_v8_structured_docket_features_case_global_only.jsonl`
- v8 score: `output/backtests/score_cases_v8_structured_docket_features_case_global_only.json`
- v8 comparison against null: `output/backtests/compare_cases_v8_structured_docket_features_case_global_only_vs_always_first.json`
- v8 audit: `output/leakage_overfit_audit_v8_structured_docket_features_case_global_only.json`

## Pre-Decision Filter Follow-Up

After the first docket-feature pass, the feature builder was tightened to exclude official docket/text rows dated on or after each case's decision date. The clean feature file is:

- `output/case_features/docket_features_v2_predecision.jsonl`

Clean pre-decision scores:

| Model preset | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| `docket_features_v2_predecision_case_global_only` | 50/108 | 53/108 | 70/108 |
| `docket_features_v2_predecision_case_both_only` | 50/108 | 47/108 | 70/108 |
| `docket_features_v2_predecision_full` | 46/108 | 52/108 | 68/108 |
| always-first null | 61/108 | 78/108 | 54/108 |

Best clean docket-feature artifact:

- v8 prediction file: `output/backtests/predictions_cases_v8_structured_docket_features_v2_predecision_case_global_only.jsonl`
- v8 score: `output/backtests/score_cases_v8_structured_docket_features_v2_predecision_case_global_only.json`
- v8 comparison against null: `output/backtests/compare_cases_v8_structured_docket_features_v2_predecision_case_global_only_vs_always_first.json`
- v8 audit: `output/leakage_overfit_audit_v8_structured_docket_features_v2_predecision_case_global_only.json`

## Interpretation

The official docket metadata produced a real v8 signal: 70/108 on the balanced unseen split, +16 votes over the always-first null, with 35 improvements and 19 regressions. This survived the stricter pre-decision docket filter. The leakage audit passed.

The same feature family is not promotable yet because it failed v6 and v7, especially v7 where the always-first null remains unusually strong. This looks like another useful but split-sensitive module. The right next move is not to promote the structural docket model by itself, but to mine the newly extracted brief text for semantic pre-decision features that may transfer better.

## Next target

Build `brief_semantic_features_v1` from the official extracted text corpus:

- petitioner's requested action and respondent's requested action
- statutory, constitutional, administrative, criminal, civil-rights, jurisdictional, federalism, and First Amendment signals
- lower-court disposition terms from cert petitions and merits briefs
- key question-presented terms
- government-party and SG-participation signals
- amicus alignment volume where reliably inferable from docket text

Then validate the semantic feature layer across v6/v7/v8 before inspecting misses.
