# Evaluation Results v3: Provisional Justice Profiles

Date: 2026-05-14

## Run

- Benchmark: `evaluation/cases_v2.jsonl`
- Predictions: `output/backtests/predictions_cases_v2_profiles_qwen35_m5pro.jsonl`
- Score: `output/backtests/score_cases_v2_profiles_qwen35_m5pro_current.json`
- Comparison: `output/backtests/compare_cases_v2_profiles_qwen35_m5pro_current.json`
- Dataset: `full-court-v0`
- Model: `qwen3.6:35b-a3b-nvfp4`
- Host: M5 Pro fallback, because M5 Max was occupied by HighSchoolFit work
- Change: added provisional justice profiles to the prompt

## Result

- Baseline qwen35 v2: 177/234, 75.6%
- Profile-prompt v3: 184/234, 78.6%
- Net change: +7 correct, +3.0 percentage points
- Changed rows: 27
- Improvements: 17
- Regressions: 10

## By Justice

| Justice | Correct | Total | Accuracy |
|---|---:|---:|---:|
| Amy Coney Barrett | 23 | 26 | 88.5% |
| John Roberts | 22 | 26 | 84.6% |
| Clarence Thomas | 22 | 26 | 84.6% |
| Samuel Alito | 21 | 26 | 80.8% |
| Brett Kavanaugh | 21 | 26 | 80.8% |
| Neil Gorsuch | 20 | 26 | 76.9% |
| Ketanji Brown Jackson | 20 | 26 | 76.9% |
| Elena Kagan | 18 | 26 | 69.2% |
| Sonia Sotomayor | 17 | 26 | 65.4% |

## Persistent Weak Cases

| Case | Correct | Total | Accuracy |
|---|---:|---:|---:|
| Mallory v. Norfolk Southern | 4 | 9 | 44.4% |
| CFPB v. Community Financial Services Association | 5 | 9 | 55.6% |
| Harrington v. Purdue Pharma | 5 | 9 | 55.6% |
| Murthy v. Missouri | 5 | 9 | 55.6% |
| Andy Warhol Foundation v. Goldsmith | 6 | 9 | 66.7% |
| Biden v. Nebraska | 6 | 9 | 66.7% |
| Campos-Chaves v. Garland | 6 | 9 | 66.7% |
| Garland v. Cargill | 6 | 9 | 66.7% |
| SEC v. Jarkesy | 6 | 9 | 66.7% |

## Interpretation

The profile prompt helped. It recovered many justice-specific alignments that the baseline missed,
especially in Fischer, FDA v. Alliance, CFPB, Sheetz, and Ohio v. EPA. The tradeoff is also clear:
the profiles sometimes overrode technical statutory or procedural signals, causing regressions in
Campos-Chaves, Warhol, Culley, Brackeen, and individual votes in CFPB and Allen.

## Next Iteration

Keep profiles, but add exception discipline:

- Treat profiles as weak priors, not hard rules.
- In technical statutory, procedural, immigration, civil procedure, copyright, bankruptcy, and
  jurisdiction cases, privilege retrieved case-relevant writings and statutory-method evidence.
- Explicitly check for cross-cutting patterns before predicting bloc alignment.
- Watch especially Alito, Gorsuch, Kagan, Kavanaugh, Roberts, and Barrett in procedural/statutory
  cases where the profile prompt produced regressions.
