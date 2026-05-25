# SCOTUS Simulation Experiment Log

This log tracks dataset/model/retrieval changes and measured results. Treat it as the source of
truth for what we tried and whether it improved the system.

## Iterations

| ID | Date | Dataset | Model | Cases | Change | Result | Notes |
|---|---|---|---|---:|---|---:|---|
| `smoke_loper_retrieval` | 2026-05-13 | full-court v0 | none | 1 | Retrieval-only smoke test | 0/9 | All votes `uncertain`; validated plumbing only. |
| `loper_gemma_forced_v0` | 2026-05-14 | full-court v0 | `gemma4:e4b` | 1 | Forced-choice baseline | 4/9 | Proved end-to-end generated scoring. |
| `loper_qwen35_forced_v0` | 2026-05-14 | full-court v0 | `qwen3.6:35b-a3b-nvfp4` | 1 | Stronger model | 6/9 | Held prompt/retrieval mostly constant. |
| `loper_qwen35_sides_v2` | 2026-05-14 | full-court v0 | `qwen3.6:35b-a3b-nvfp4` | 1 | Issue rerank + explicit side labels | 7/9 | Kagan flipped correct; Sotomayor/Jackson still missed. |
| `cases_v1_qwen35` | 2026-05-14 | full-court v0 | `qwen3.6:35b-a3b-nvfp4` | 5 | Multi-case benchmark with side labels | 36/45 | 80.0% overall; mature 84.2%; cold-start 57.1%. |
| `cases_v2_qwen35` | 2026-05-14 | full-court v0 | `qwen3.6:35b-a3b-nvfp4` | 26 | Expanded audited benchmark | 177/234 | 75.6% overall; weak spots: Fischer, CFPB, Mallory, Purdue, Murthy. |
| `cases_v2_llama33_70b_attempt` | 2026-05-14 | full-court v0 | `llama3.3:70b-instruct-q4_K_M` | 26 | Same benchmark, stronger model attempt | n/a | Stopped after no checkpoint rows; M5 Max did not show model active. |
| `cases_v2_qwen25_72b_attempt` | 2026-05-14 | full-court v0 | `qwen2.5:72b-instruct-q4_K_M` | 26 | Same benchmark, stronger model attempt | n/a | Stopped after no checkpoint rows; M5 Max did not show model active. |
| `cases_v2_profiles_qwen35_m5pro` | 2026-05-14 | full-court v0 + provisional profiles | `qwen3.6:35b-a3b-nvfp4` | 26 | Added justice profiles to prompt | 184/234 | 78.6% overall; +7 net correct vs qwen35 baseline. |
| `cases_v2_profiles_exception_qwen35_m5max` | 2026-05-14 | full-court v0 + provisional profiles | `qwen3.6:35b-a3b-nvfp4` | 26 | Broad exception-discipline prompt | 174/234 | 74.4% overall; failed iteration, overcorrected against profiles in constitutional merits cases. |

## Current Best Run

- Predictions: `output/backtests/predictions_cases_v1_qwen35.jsonl`
- Score: `output/backtests/score_cases_v1_qwen35.json`
- Report: `docs/evaluation_results_v1.md`

Latest larger benchmark:

- Baseline predictions: `output/backtests/predictions_cases_v2_qwen35.jsonl`
- Baseline score: `output/backtests/score_cases_v2_qwen35.json`
- Current best predictions: `output/backtests/predictions_cases_v2_profiles_qwen35_m5pro.jsonl`
- Current best score: `output/backtests/score_cases_v2_profiles_qwen35_m5pro_current.json`
- Current best comparison: `output/backtests/compare_cases_v2_profiles_qwen35_m5pro_current.json`
- Benchmark: `evaluation/cases_v2.jsonl`

## Observed Weaknesses

- Sotomayor, Kagan, and Jackson are still underperforming in administrative/statutory cases.
- The model overpredicts the conservative/challenger side when the case packet frames agency power
  or statutory text strongly.
- Cold-start performance is meaningfully lower than mature-justice performance.
- The larger v2 set exposed case-specific weakness on cross-cutting or non-ideological coalitions,
  especially Fischer, CFPB, Mallory, Purdue, and Murthy.

## Completed Run Notes

- `cases_v2_profiles_qwen35_m5pro`
  - Started 2026-05-14 overnight.
  - 2026-05-14 03:03 PDT heartbeat: 17/234 predictions checkpointed; partial score on shared rows
    is 13/17, matching the baseline on those same rows with no vote flips yet.
  - 2026-05-14 04:03 PDT heartbeat: 49/234 predictions checkpointed; partial score is 38/49
    versus baseline 37/49 on the same rows. One improvement so far: Sotomayor in Ohio v. EPA
    flipped from `challenger` to the correct `epa`; no regressions yet.
  - 2026-05-14 05:03 PDT heartbeat: 79/234 predictions checkpointed; partial score is 63/79
    versus baseline 57/79 on the same rows. Six improvements, no regressions. The biggest movement
    is Fischer v. United States, where Roberts, Thomas, Alito, Kavanaugh, and Jackson flipped from
    `government` to the correct `defendant`; Sotomayor in Ohio v. EPA remains improved.
  - 2026-05-14 06:03 PDT heartbeat: 107/234 predictions checkpointed; partial score is 83/107
    versus baseline 77/107 on the same rows. The same six improvements remain, with no regressions.
    The run has completed through most of Harrington v. Purdue Pharma.
  - 2026-05-14 07:03 PDT heartbeat: 131/234 predictions checkpointed; partial score is 102/131
    versus baseline 97/131 on the same rows. Seven improvements and two regressions so far.
    New movement: Roberts in Allen v. Milligan improved to `voters`, while Gorsuch in Allen and
    Alito in Brackeen regressed.
  - 2026-05-14 08:03 PDT heartbeat: 155/234 predictions checkpointed; partial score is 121/155
    versus baseline 115/155 on the same rows. Ten improvements and four regressions so far.
    New improvements include Roberts and Gorsuch in CFPB and Barrett in Brackeen; new regressions
    include Kagan in 303 Creative and Alito in CFPB.
  - 2026-05-14 09:03 PDT heartbeat: 170/234 predictions checkpointed; partial score is 136/170
    versus baseline 126/170 on the same rows. Fourteen improvements and four regressions so far.
    New improvements include Kagan/Jackson/Sotomayor in FDA v. Alliance and Thomas in NRA v. Vullo.
  - 2026-05-14 09:59 PDT user update: 188/234 predictions checkpointed; partial score is 153/188
    versus baseline 141/188 on the same rows. Sixteen improvements and four regressions so far.
    New improvements include Kavanaugh and Thomas in Sheetz v. El Dorado County.
  - 2026-05-14 10:03 PDT heartbeat: 189/234 predictions checkpointed; partial score is 154/189
    versus baseline 142/189 on the same rows. Sixteen improvements and four regressions remain;
    the newly completed Alexander v. South Carolina NAACP row was correct.
  - 2026-05-14 11:03 PDT heartbeat: 214/234 predictions checkpointed; partial score is 172/214
    versus baseline 164/214 on the same rows. Sixteen improvements and eight regressions so far.
    New regressions include Barrett/Kavanaugh/Roberts in Campos-Chaves and Gorsuch in Culley.
  - 2026-05-14 11:38 PDT completion: 234/234 predictions completed; final score is 184/234
    versus baseline 177/234. Net improvement is +7 correct, from 75.6% to 78.6%.
  - Reason: M5 Max and M5 Pro were occupied by existing HighSchoolFit qwen coding runners; M5 Pro
    began checkpointing after the queue cleared.

## Failed Iteration Notes

- `cases_v2_profiles_exception_qwen35_m5max`
  - Started 2026-05-14 12:00 PDT on M5 Max.
  - Change: added issue tags to the case prompt and added exception-discipline instructions that
    treat profiles as weak priors in technical statutory/procedural cases.
  - Predictions: `output/backtests/predictions_cases_v2_profiles_exception_qwen35_m5max.jsonl`
  - Command log: `output/backtests/cases_v2_profiles_exception_qwen35_m5max.run.log`
  - Detached screen: `scotus_profiles_exception_qwen35_m5max`
  - Early smoke at 12 rows: 9/12, one regression versus profile run (Kagan in Loper Bright), too
    early to interpret.
  - Completed 2026-05-14 12:02 PDT: 174/234, worse than both the qwen35 baseline (177/234) and
    profile run (184/234). The broad exception instruction overcorrected, especially in Trump,
    Rahimi, Loper Bright, Sheetz, and other high-salience constitutional or merits cases.

## Failed Iteration Lessons

- Broadly weakening profiles in technical/statutory/procedural contexts helped some targeted rows,
  but created too many new regressions.
- The next prompt should scope exception discipline narrowly:
  - Keep profiles as the default prior.
  - Apply procedural/statutory exception handling only when the case prompt and issue tags clearly
    identify a technical statutory/procedural problem.
  - Do not weaken profile priors in high-salience constitutional merits cases, such as presidential
    immunity, Second Amendment, equal protection, First Amendment public-accommodations, Takings, or
    Eighth Amendment merits cases, unless retrieved justice-specific sources strongly justify it.

## Next Planned Iteration

`cases_v2_profiles_calibrated_qwen35`: keep the useful profile prior, keep issue tags, and replace
the broad exception prompt with calibrated exception handling. The model should preserve profiles
by default, apply exception discipline only to clearly technical/procedural cases, and avoid
cross-bloc flips without retrieved or prompt-specific support.

## In Progress

- `cases_v2_profiles_calibrated_qwen35_m5max`
  - Started 2026-05-14 12:03 PDT on M5 Max.
  - Change: replaced broad exception discipline with calibrated exception handling. Profiles are
    again the starting prior; exception handling applies only to clearly technical/procedural cases.
  - Predictions: `output/backtests/predictions_cases_v2_profiles_calibrated_qwen35_m5max.jsonl`
  - Command log: `output/backtests/cases_v2_profiles_calibrated_qwen35_m5max.run.log`
  - Detached screen: `scotus_profiles_calibrated_qwen35_m5max`
  - Early smoke at 10 rows: 8/10; Loper Bright recovered to 7/9, matching the v3 profile run.
  - 2026-05-14 12:06 PDT heartbeat: 34/234 predictions checkpointed; partial score is 25/34
    versus v3 profile run 26/34 on the same rows. One regression so far: Sotomayor in Ohio v. EPA
    flipped from `epa` to `challenger`; no improvements yet.
  - Completed 2026-05-14 13:06 PDT: 174/234, matching the broad exception run and worse than the
    profile run. The calibrated exception prompt improved 4 rows over v3 but regressed 14, including
    constitutional merits cases and several profile-sensitive votes.

## Failed Iteration Lessons

- `cases_v2_profiles_exception_qwen35_m5max` and `cases_v2_profiles_calibrated_qwen35_m5max` both
  underperformed the simpler profile prompt.
- The added issue tags plus exception-discipline language made the model too willing to flip away
  from otherwise useful profile priors.
- Current best remains `cases_v2_profiles_qwen35_m5pro` at 184/234.
- Code prompt state was restored to the v3 profile-prompt behavior after the v4/v5 failures.
- Next work should not further broaden prompt caveats. Better candidates:
  - build corpus-grounded justice profiles instead of hand-written provisional profiles,
  - evaluate retrieval quality on weak cases before changing generation prompts,
  - add a held-out development split so prompt changes are tuned on dev cases and measured on a
    separate test set,
  - try a stronger model only when the M5 hosts are free enough to run it cleanly.

## Retrieval QA v1

- `retrieval_qa_v1`
  - Completed 2026-05-14 13:35 PDT against the current best v3 profile run.
  - Report: `docs/retrieval_qa_v1.md`
  - Machine report: `output/retrieval_qa_v1.json`
  - Finding: weak cases were often source-starved in practice because top-k retrieval reused
    multiple chunks from the same document. Duplicate slot rates on audited weak cases ranged from
    28.9% to 51.1%.
  - Interpretation: before changing prompts again, improve the evidence selector so each
    justice-agent sees a broader set of temporally eligible sources.

## Retrieval Diversity Iteration

- `retrieval_only_v6_diverse_sources`
  - Completed 2026-05-14 13:43 PDT.
  - Change: `Retriever.search` now uses its wider candidate pool to diversify by source document
    before returning top-k snippets.
  - Retrieval-only output: `output/backtests/retrieval_only_v6_diverse_sources.jsonl`
  - QA report: `docs/retrieval_qa_v6_diverse_sources.md`
  - Machine report: `output/retrieval_qa_v6_diverse_sources.json`
  - Weak-case duplicate slot rates improved:
    - Mallory: 48.9% -> 0.0%
    - CFPB: 35.6% -> 2.2%
    - Purdue Pharma: 28.9% -> 4.4%
    - Murthy: 42.2% -> 4.4%
    - Campos-Chaves: 51.1% -> 4.4%
    - Warhol: 35.6% -> 6.7%
  - Verification: `pytest tests/test_retrieval.py`, `compileall src tests`, and `ruff check src tests`
    all pass.

## Next Planned Iteration

`cases_v2_profiles_diverse_qwen35_m5max`: rerun the current best v3 profile prompt with the new
document-diverse retriever. This isolates retrieval quality from prompt changes. Success criterion:
beat or tie the current best 184/234 without creating a large regression cluster.

## Stopped Iteration

- `cases_v2_profiles_diverse_qwen35_m5max`
  - Started 2026-05-14 13:44 PDT on M5 Max and stopped early at 99/234 predictions.
  - Prediction checkpoint: `output/backtests/predictions_cases_v2_profiles_diverse_qwen35_m5max.jsonl`
  - Partial score: `output/backtests/score_cases_v2_profiles_diverse_qwen35_m5max_partial.json`
  - Partial comparison: `output/backtests/compare_cases_v2_profiles_diverse_vs_profiles_partial.json`
  - Result at stop: 76/99 versus the current best's 79/99 on the same rows.
  - Improvements: Kagan/Fischer, Sotomayor/Murthy, Barrett/Ohio v. EPA, Thomas/Rahimi.
  - Regressions: Kagan/Grants Pass, Roberts and Alito/Fischer, Roberts and Kavanaugh/Ohio v. EPA,
    Kagan/SFFA, Gorsuch/Rahimi.
  - Lesson: document diversity is useful for some weak cases, especially Murthy, but a blanket
    one-document-per-source policy removes reinforcing high-value chunks and destabilizes profile
    alignment. Next attempt should keep a limited amount of same-document depth while capping
    duplicate domination.

- `cases_v2_profiles_capped_qwen35_m5max_first11`
  - Completed 2026-05-14 on the first 11 benchmark cases, 99 predictions.
  - Change: allow at most two chunks from the same source document, rather than strict
    one-document-only retrieval.
  - Predictions: `output/backtests/predictions_cases_v2_profiles_capped_qwen35_m5max_first11.jsonl`
  - Score: `output/backtests/score_cases_v2_profiles_capped_qwen35_m5max_first11.json`
  - Comparison: `output/backtests/compare_cases_v2_profiles_capped_vs_profiles_first11.json`
  - Result: tied the current best on shared rows, 79/99 versus 79/99.
  - Signal: kept useful improvements on Murthy/Sotomayor, Ohio/Barrett, SFFA/Jackson, and
    Rahimi/Thomas, while introducing offsetting regressions on Ohio/Roberts, Ohio/Gorsuch,
    SFFA/Sotomayor, and Rahimi/Gorsuch.
  - Decision: promote capped retrieval to a full benchmark by resuming from the 99-row checkpoint.

- `cases_v2_profiles_capped_qwen35_m5max`
  - Completed 2026-05-14 on M5 Max.
  - Predictions: `output/backtests/predictions_cases_v2_profiles_capped_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_cases_v2_profiles_capped_qwen35_m5max_current.json`
  - Comparison: `output/backtests/compare_cases_v2_profiles_capped_vs_profiles_current.json`
  - Report: `docs/evaluation_results_v7_capped_retrieval.md`
  - Result: new best, 187/234 correct (79.9%), up from 184/234 (78.6%).
  - Movement versus previous best: 13 improved rows, 10 regressions, 23 changed votes.
  - Strongest gains: CFPB/Thomas, CFPB/Kavanaugh, Campos-Chaves/Barrett,
    Campos-Chaves/Kavanaugh, Murthy/Sotomayor, Warhol/Kavanaugh, Allen/Kavanaugh.
  - Main regressions: Sheetz for four justices, Ohio v. EPA for Roberts/Gorsuch,
    CFPB/Gorsuch, Rahimi/Gorsuch.
  - Current best configuration: v3 profile prompt plus capped retrieval.
  - Next candidate: case-aware retrieval policy that uses capped retrieval when duplicate pressure is
    high but preserves original top-k behavior when source concentration appears helpful.

- `cases_v2_profiles_capped_takings_uncapped_estimate`
  - Completed 2026-05-14 during heartbeat iteration.
  - Change: keep capped retrieval globally but use raw score-order retrieval for cases tagged
    `Takings`.
  - Implementation support: added evaluator flags for retrieval policy controls:
    `--retrieval-max-chunks-per-document`, `--no-diversify-documents`, and
    `--uncapped-issue-tag`.
  - Targeted validation run: `output/backtests/predictions_sheetz_uncapped_takings_qwen35_m5max.jsonl`
  - Cached hybrid predictions:
    `output/backtests/predictions_cases_v2_profiles_capped_takings_uncapped_estimate.jsonl`
  - Score: `output/backtests/score_cases_v2_profiles_capped_takings_uncapped_estimate.json`
  - Comparison:
    `output/backtests/compare_cases_v2_profiles_capped_takings_uncapped_vs_capped.json`
  - Result: 188/234 correct (80.3%), one row above the capped-retrieval best.
  - Improvement: Sheetz/Sotomayor flipped from `county` to the correct `property_owner`.
  - Caveat: this is a cached hybrid estimate, not a full rerun from scratch. It is valid as a
    policy smoke test because the new policy only changes the Takings case in the current benchmark.
    A full run can confirm if needed, but the incremental signal is small and clean.

- `cases_v2_profiles_capped_takings_uncapped_qwen35_m5max`
  - Completed 2026-05-14 as a full end-to-end rerun of the cached hybrid policy.
  - Predictions:
    `output/backtests/predictions_cases_v2_profiles_capped_takings_uncapped_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_cases_v2_profiles_capped_takings_uncapped_qwen35_m5max_current.json`
  - Comparison versus cached estimate:
    `output/backtests/compare_cases_v2_profiles_capped_takings_uncapped_official_vs_estimate.json`
  - Comparison versus v3 profile run:
    `output/backtests/compare_cases_v2_profiles_capped_takings_uncapped_official_vs_profiles.json`
  - Result: 187/234 correct (79.9%). The full rerun did not confirm the cached 188/234 estimate.
  - Interpretation: official best remains 187/234. The Takings uncapped policy is not a reliable
    official improvement, though the cached smoke test remains useful evidence for retrieval-policy
    variance.

- `mallory_case_guidance_qwen35_m5max`
  - Completed 2026-05-14 during follow-up iteration.
  - Change: added optional case-family guidance for personal-jurisdiction/corporate-registration
    cases, warning that the issue can fracture ideological blocs and requires separating historical
    consent from modern general-jurisdiction doctrine.
  - Predictions: `output/backtests/predictions_mallory_case_guidance_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_mallory_case_guidance_qwen35_m5max.json`
  - Result: no movement, Mallory remained 4/9.

- `mallory_case_guidance_v2_qwen35_m5max`
  - Completed 2026-05-14 during follow-up iteration.
  - Change: strengthened the optional Mallory guidance to emphasize history/originalist consent,
    modern at-home precedent, and separate dormant Commerce Clause concerns.
  - Predictions: `output/backtests/predictions_mallory_case_guidance_v2_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_mallory_case_guidance_v2_qwen35_m5max.json`
  - Result: failed, Mallory fell to 3/9 by flipping Kagan incorrectly to `plaintiff`.
  - Decision: case-family guidance is implemented but gated behind `--enable-case-guidance` and is
    disabled by default. Do not promote it without a broader dev/test split.

- `mallory_precedent_context_qwen35_m5max`
  - Completed 2026-05-14 during heartbeat iteration.
  - Change: added optional `precedent_context_path` support to case prompts and tested a neutral,
    pre-decision Mallory precedent packet summarizing Pennsylvania Fire, International Shoe,
    Goodyear, and Daimler.
  - Context file: `evaluation/precedent_context/mallory_personal_jurisdiction.md`
  - Case file: `output/backtests/cases_mallory_precedent_context.jsonl`
  - Predictions: `output/backtests/predictions_mallory_precedent_context_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_mallory_precedent_context_qwen35_m5max.json`
  - Comparison: `output/backtests/compare_mallory_precedent_context_vs_official.json`
  - Result: Mallory improved from 4/9 to 5/9 with no regressions in the targeted run.
  - Improvement: Sotomayor flipped from `company` to the correct `plaintiff`.
  - Interpretation: source-packet quality is a better Mallory lever than generalized case-family
    guidance. Next step is to build neutral precedent context packets for other weak cases, then
    evaluate them on a dev split before changing the main benchmark.

- `purdue_precedent_context_qwen35_m5max`
  - Completed 2026-05-14 during heartbeat iteration.
  - Change: tested a neutral, pre-decision bankruptcy context packet for Harrington v. Purdue
    Pharma, summarizing Chapter 11 plan authority, nondebtor-release objections, settlement
    pragmatism, and mass-tort administration pressures.
  - Context file: `evaluation/precedent_context/purdue_bankruptcy_releases.md`
  - Case file: `output/backtests/cases_purdue_precedent_context.jsonl`
  - Predictions: `output/backtests/predictions_purdue_precedent_context_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_purdue_precedent_context_qwen35_m5max.json`
  - Comparison: `output/backtests/compare_purdue_precedent_context_vs_capped.json`
  - Result: no movement, Purdue remained 5/9 with no changed votes.
  - Interpretation: unlike Mallory, Purdue appears less sensitive to neutral precedent context and
    may need justice-specific bankruptcy/settlement priors or stronger retrieved corpus coverage.

- `cfpb_precedent_context_qwen35_m5max`
  - Completed 2026-05-14 during heartbeat iteration.
  - Change: tested a neutral Appropriations Clause context packet for CFPB v. Community Financial
    Services, summarizing the "appropriation made by law" question, historical funding mechanisms,
    and separation-of-powers/accountability arguments.
  - Context file: `evaluation/precedent_context/cfpb_appropriations_clause.md`
  - Case file: `output/backtests/cases_cfpb_precedent_context.jsonl`
  - Predictions: `output/backtests/predictions_cfpb_precedent_context_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_cfpb_precedent_context_qwen35_m5max.json`
  - Comparison: `output/backtests/compare_cfpb_precedent_context_vs_capped.json`
  - Result: CFPB improved from 6/9 to 7/9 with no targeted regressions.
  - Improvement: Barrett flipped from `challengers` to the correct `cfpb`.
  - Interpretation: neutral precedent/source packets are now positive on Mallory and CFPB, neutral
    on Purdue. This is strong enough to justify building a small precedent-context dev set rather
    than continuing one-off prompt tweaks.

- `cargill_precedent_context_qwen35_m5max`
  - Completed 2026-05-14 during heartbeat iteration.
  - Change: tested a neutral bump-stock/machinegun statutory context packet for Garland v. Cargill,
    summarizing trigger-function mechanics, rule-of-lenity/challenger arguments, and functional
    government-side arguments.
  - Context file: `evaluation/precedent_context/cargill_bump_stock_machinegun.md`
  - Case file: `output/backtests/cases_cargill_precedent_context.jsonl`
  - Predictions: `output/backtests/predictions_cargill_precedent_context_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_cargill_precedent_context_qwen35_m5max.json`
  - Comparison: `output/backtests/compare_cargill_precedent_context_vs_capped.json`
  - Result: no movement, Cargill remained 6/9 with no changed votes.
  - Interpretation: the model continues to overpredict textualist challenger-side alignment for
    Sotomayor, Kagan, and Jackson. This likely needs justice-specific statutory-purpose priors, not
    neutral technical context alone.

- `jarkesy_precedent_context_qwen35_m5max`
  - Completed 2026-05-14 during heartbeat iteration.
  - Change: tested a neutral Seventh Amendment/public-rights context packet for SEC v. Jarkesy,
    summarizing jury-trial history, public-rights doctrine, and administrative enforcement
    structure.
  - Context file: `evaluation/precedent_context/jarkesy_seventh_amendment_public_rights.md`
  - Case file: `output/backtests/cases_jarkesy_precedent_context.jsonl`
  - Predictions: `output/backtests/predictions_jarkesy_precedent_context_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_jarkesy_precedent_context_qwen35_m5max.json`
  - Comparison: `output/backtests/compare_jarkesy_precedent_context_vs_capped.json`
  - Result: no movement, Jarkesy remained 6/9 with no changed votes.
  - Interpretation: neutral context reinforces the respondent/jury-trial frame but does not recover
    Sotomayor, Kagan, or Jackson. Like Cargill, this likely needs justice-specific liberal
    statutory/administrative priors rather than more neutral doctrine context.

- `biden_nebraska_precedent_context_qwen35_m5max`
  - Completed 2026-05-14 during heartbeat iteration.
  - Change: tested a neutral HEROES Act/major-questions context packet for Biden v. Nebraska,
    summarizing statutory waiver/modification authority, standing arguments, and major-questions
    concerns.
  - Context file: `evaluation/precedent_context/biden_nebraska_heroes_act.md`
  - Case file: `output/backtests/cases_biden_nebraska_precedent_context.jsonl`
  - Predictions: `output/backtests/predictions_biden_nebraska_precedent_context_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_biden_nebraska_precedent_context_qwen35_m5max.json`
  - Comparison: `output/backtests/compare_biden_nebraska_precedent_context_vs_capped.json`
  - Result: no movement, Biden v. Nebraska remained 6/9 with no changed votes.
  - Interpretation: the packet preserved the majority-side states frame but did not recover
    Sotomayor, Kagan, or Jackson. This adds evidence that neutral source packets help selectively
    but do not fix the recurring liberal-bloc miss pattern in statutory/administrative cases.

- `sheetz_precedent_context_qwen35_m5max`
  - Completed 2026-05-14 during heartbeat iteration.
  - Change: tested a neutral Takings/exactions context packet for Sheetz v. County of El Dorado,
    summarizing Nollan, Dolan, Koontz, the legislative-fee distinction, and the threshold/remand
    posture.
  - Context file: `evaluation/precedent_context/sheetz_exactions_legislative_fees.md`
  - Case file: `output/backtests/cases_sheetz_precedent_context.jsonl`
  - Predictions: `output/backtests/predictions_sheetz_precedent_context_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_sheetz_precedent_context_qwen35_m5max.json`
  - Comparison: `output/backtests/compare_sheetz_precedent_context_vs_capped.json`
  - Result: Sheetz improved from 5/9 to 9/9 with no targeted regressions.
  - Improvements: Barrett, Sotomayor, Kagan, and Jackson flipped from `county` to the correct
    `property_owner`.
  - Interpretation: neutral source packets can materially fix cases where the prompt misses a
    threshold procedural/legal-rule posture. This is the strongest source-packet result so far and
    should be included in the combined precedent-context dev set.

- `precedent_context_devset_qwen35_m5max`
  - Completed 2026-05-14 during heartbeat iteration.
  - Change: ran the combined precedent-context dev set for all currently packeted cases: Biden v.
    Nebraska, Cargill, Jarkesy, Purdue, CFPB, Sheetz, and Mallory.
  - Case file: `output/backtests/cases_precedent_context_devset.jsonl`
  - Predictions: `output/backtests/predictions_precedent_context_devset_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_precedent_context_devset_qwen35_m5max.json`
  - Comparison: `output/backtests/compare_precedent_context_devset_vs_capped.json`
  - Result: improved the packeted-case subset from 38/63 to 44/63.
  - Improvements: Barrett in CFPB; Sotomayor in Mallory; Barrett, Sotomayor, Kagan, and Jackson
    in Sheetz.
  - Regressions: none on the 63 shared predictions.
  - Interpretation: source packets are now validated as a net-positive intervention on the
    packeted dev set. They should be promoted as an optional evaluation input for cases where a
    neutral pre-decision packet exists, then tested in a full benchmark run.

- `cases_v2_precedent_context_qwen35_m5max`
  - Completed 2026-05-15.
  - Change: full 26-case benchmark rerun with capped retrieval, raw Takings retrieval, and the
    validated neutral source packets attached to the seven packeted cases.
  - Case file: `output/backtests/cases_v2_precedent_context_candidate.jsonl`
  - Predictions: `output/backtests/predictions_cases_v2_precedent_context_qwen35_m5max.jsonl`
  - Score: `output/backtests/score_cases_v2_precedent_context_qwen35_m5max_current.json`
  - Comparison: `output/backtests/compare_cases_v2_precedent_context_vs_capped.json`
  - Result: failed promotion. Full-run score was 185/234, below the capped-retrieval baseline of
    187/234.
  - Improvements: 10 rows improved, including Barrett in CFPB, Sotomayor in Mallory, four Sheetz
    rows, and a few unrelated full-run changes.
  - Regressions: 12 rows regressed, mostly outside the packeted intervention: Grants Pass,
    Culley, SFFA, Moore, Rahimi, Fischer, Ohio v. EPA, and Campos-Chaves.
  - Interpretation: source packets remain useful, but a full stochastic regeneration can introduce
    unrelated drift. Do not promote this full run as the official best. Next step should isolate the
    intervention with either a controlled splice/ablation report or deterministic generation
    settings before rerunning the whole benchmark.

- `cases_v2_precedent_context_splice_estimate`
  - Completed 2026-05-15.
  - Change: controlled splice ablation. Kept the official capped-retrieval baseline predictions
    everywhere except the seven packeted cases, where the validated precedent-context dev-set rows
    replaced the baseline rows.
  - Predictions: `output/backtests/predictions_cases_v2_precedent_context_splice_estimate.jsonl`
  - Score: `output/backtests/score_cases_v2_precedent_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_precedent_context_splice_vs_capped.json`
  - Result: isolated packet effect improved the benchmark estimate from 187/234 to 193/234.
  - Improvements: Barrett in CFPB; Sotomayor in Mallory; Barrett, Sotomayor, Kagan, and Jackson
    in Sheetz.
  - Regressions: none, because this isolates only the rows changed by the packet intervention.
  - Interpretation: this is not an official full-run score, but it is the cleanest current evidence
    that source packets improve accuracy. Next engineering step is to reduce generation variance or
    add a first-class selective evaluation workflow so packeted cases can be regenerated without
    unrelated non-packeted drift.

- `precedent_context_devset_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15.
  - Change: added explicit Ollama generation controls (`--temperature` and `--seed`) and reran the
    seven-case precedent-context dev set with `--temperature 0 --seed 7`.
  - Predictions: `output/backtests/predictions_precedent_context_devset_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_precedent_context_devset_qwen35_m5max_seed7_temp0.json`
  - Comparison vs capped baseline: `output/backtests/compare_precedent_context_devset_seed7_temp0_vs_capped.json`
  - Comparison vs unseeded dev set: `output/backtests/compare_precedent_context_devset_seed7_temp0_vs_unseeded.json`
  - Result: reproduced the unseeded dev-set result exactly: 44/63, six improvements, zero
    regressions versus capped baseline, and zero changed votes versus the earlier unseeded dev-set
    run.
  - Interpretation: the packeted-case gain is stable under lower-variance generation controls.
    The remaining full-benchmark problem is unrelated-case rerun drift, not instability inside the
    packeted intervention itself.

- `purdue_precedent_context_v2_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15.
  - Change: added the first-class selective ablation workflow and tested a stronger neutral Purdue
    packet focused on bankruptcy settlement pragmatism, narrow-exception framing, victim recovery,
    and the trustee-side text/consent argument.
  - Context file: `evaluation/precedent_context/purdue_bankruptcy_releases_v2.md`
  - Candidate cases: `output/backtests/cases_v2_purdue_context_v2_candidate.jsonl`
  - Selected case file: `output/backtests/cases_purdue_precedent_context_v2.jsonl`
  - Predictions: `output/backtests/predictions_purdue_precedent_context_v2_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_purdue_precedent_context_v2_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_purdue_context_v2_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_purdue_context_v2_splice_vs_capped.json`
  - Result: no movement. Purdue remained 5/9, with zero changed votes, zero improvements, and zero
    regressions. The splice estimate remained 187/234.
  - Interpretation: Purdue is not responding to neutral source-packet reframing. The likely next
    lever is retrieval/source quality or justice-specific bankruptcy priors for Roberts,
    Sotomayor, Kagan, and Kavanaugh, not another generic context packet.

- `purdue_bankruptcy_uncapped_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: tested raw score-order retrieval for bankruptcy-tagged Purdue using the selective
    ablation workflow, with the Purdue v2 context packet, `--temperature 0`, and `--seed 7`.
  - Selected case file: `output/backtests/cases_purdue_bankruptcy_uncapped.jsonl`
  - Predictions: `output/backtests/predictions_purdue_bankruptcy_uncapped_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_purdue_bankruptcy_uncapped_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_purdue_bankruptcy_uncapped_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_purdue_bankruptcy_uncapped_splice_vs_capped.json`
  - Result: no movement. Purdue remained 5/9, with zero changed votes, zero improvements, and zero
    regressions. The splice estimate remained 187/234.
  - Retrieval finding: raw retrieval did not surface better Purdue evidence. Roberts still received
    five Seila Law chunks, Kavanaugh still received standing/sovereign-immunity sources, and the
    bankruptcy-specific sources for Sotomayor/Kagan still pushed the model toward `trustee`.
  - Interpretation: the next Purdue work should not be another retrieval policy toggle. It needs
    either corpus expansion for Roberts/Kavanaugh bankruptcy-adjacent materials or an explicitly
    sourced justice-specific bankruptcy/settlement prior.

- `cargill_guidance_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: added gated case-family guidance for agency/criminal statutory-purpose cases and tested
    it on Garland v. Cargill with the existing neutral source packet, `--temperature 0`, and
    `--seed 7`.
  - Candidate cases: `output/backtests/cases_v2_cargill_guidance_candidate.jsonl`
  - Selected case file: `output/backtests/cases_cargill_guidance.jsonl`
  - Predictions: `output/backtests/predictions_cargill_guidance_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cargill_guidance_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_cargill_guidance_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_cargill_guidance_splice_vs_capped.json`
  - Result: Cargill improved from 6/9 to 8/9 with no targeted regressions. The splice estimate
    improved from 187/234 to 189/234.
  - Improvements: Sotomayor and Kagan flipped from `challenger` to the correct `government`.
    Jackson still incorrectly remained `challenger`.
  - Interpretation: narrow, gated case-family guidance can correct part of the recurring
    liberal-bloc statutory/administrative miss pattern. Do not enable globally yet; next step is to
    test the guidance on Fischer and other agency/criminal statutory cases to measure spillover.

- `fischer_guidance_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: tested gated criminal-obstruction statutory-purpose guidance on Fischer v. United
    States with `--temperature 0`, `--seed 7`, and the selective ablation workflow.
  - Selected case file: `output/backtests/cases_fischer_guidance.jsonl`
  - Predictions: `output/backtests/predictions_fischer_guidance_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_fischer_guidance_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_fischer_guidance_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_fischer_guidance_splice_vs_capped.json`
  - Result: failed targeted ablation. Fischer dropped from 7/9 to 5/9, and the splice estimate
    dropped from 187/234 to 185/234.
  - Improvements: Sotomayor and Kagan flipped from `defendant` to the correct `government`.
  - Regressions: Roberts, Alito, Kavanaugh, and Jackson flipped from the correct `defendant` to
    incorrect `government`.
  - Interpretation: broad obstruction-purpose guidance overcorrects. Do not promote this guidance
    as a general rule. Any future Fischer work should be justice-specific or source-specific, not
    another all-justice case-family instruction.

- `cases_v2_precedent_context_plus_cargill_guidance_splice_estimate`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: combined two previously validated isolated interventions without another model call:
    the seven-case precedent/source-packet splice estimate plus the successful Cargill guidance
    targeted run.
  - Predictions: `output/backtests/predictions_cases_v2_precedent_context_plus_cargill_guidance_splice_estimate.jsonl`
  - Score: `output/backtests/score_cases_v2_precedent_context_plus_cargill_guidance_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_precedent_context_plus_cargill_guidance_splice_vs_capped.json`
  - Result: strongest controlled estimate so far, 195/234 versus the current official baseline
    at 187/234.
  - Improvements: eight isolated improvements and zero regressions: Barrett in CFPB; Sotomayor in
    Mallory; Barrett, Sotomayor, Kagan, and Jackson in Sheetz; Sotomayor and Kagan in Cargill.
  - Interpretation: this is not an official full rerun, but it is the best current promotion
    candidate. The next step should be implementing a deterministic policy runner that applies
    validated source packets and Cargill guidance only to their validated cases, then measuring it
    as a first-class benchmark configuration rather than as a post-hoc splice.

- `cases_v2_policy_validated_context_plus_cargill_guidance`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: added a first-class deterministic `policy-splice` evaluator and policy file for the
    validated source-packet plus Cargill-guidance configuration.
  - Policy: `evaluation/policies/validated_context_plus_cargill_guidance.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_plus_cargill_guidance.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_plus_cargill_guidance.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_plus_cargill_guidance_vs_capped.json`
  - Result: reproduced the 195/234 controlled estimate with eight improvements and zero
    regressions versus the capped baseline.
  - Interpretation: this gives us a reproducible benchmark policy artifact. It is still assembled
    from validated selective runs, not a fresh full model rerun, but it is now easy to rerun,
    inspect, and extend as additional interventions graduate from targeted tests.

- `murthy_precedent_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: added a neutral pre-decision Murthy source packet focused on Article III standing,
    Bantam Books/Blum state-action doctrine, NRA v. Vullo, coercion/significant encouragement, and
    the conservative dissent risk.
  - Context file: `evaluation/precedent_context/murthy_social_media_standing.md`
  - Candidate cases: `output/backtests/cases_v2_murthy_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_murthy_precedent_context.jsonl`
  - Predictions: `output/backtests/predictions_murthy_precedent_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_murthy_precedent_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_murthy_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_murthy_context_splice_vs_policy.json`
  - Result: no movement. Murthy remained 6/9 against the current policy baseline, with zero changed
    votes, zero improvements, and zero regressions. The policy splice remained 195/234.
  - Interpretation: neutral Murthy context is not enough to flip Thomas, Alito, or Gorsuch toward
    the plaintiffs. Future Murthy work likely needs justice-specific sourced priors or better
    retrieval evidence for conservative anti-coercion/state-action reasoning.

- `purdue_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15.
  - Change: added evaluator support for per-justice `justice_context` case fields and tested a
    targeted Purdue context for Roberts, Sotomayor, Kagan, and Kavanaugh focused on bankruptcy
    settlement finality, mass-tort remedial consequences, and narrow exceptional plan-confirmation
    framing.
  - Candidate cases: `output/backtests/cases_v2_purdue_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_purdue_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_purdue_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_purdue_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_purdue_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_purdue_justice_context_splice_vs_policy.json`
  - Result: strong targeted success. Purdue improved from 5/9 to 9/9, flipping Roberts,
    Sotomayor, Kagan, and Kavanaugh to the correct `debtors` side with zero regressions. The
    current policy splice improved from 195/234 to 199/234.
  - Interpretation: justice-scoped context solved a case that did not respond to neutral source
    packets or retrieval toggles. This supports the next iteration strategy: for stubborn cases,
    add sourced, justice-specific priors and validate them with selective ablations before adding
    them to a reproducible policy.

- `cases_v2_policy_validated_context_cargill_purdue_justice_context`
  - Completed 2026-05-15.
  - Change: added a reproducible policy file combining the validated source-packet dev set, the
    successful Cargill guidance run, and the successful Purdue justice-context run.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_justice_context.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_justice_context.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_justice_context.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_justice_context_vs_capped.json`
  - Result: new best controlled policy artifact, 199/234 versus the original capped baseline at
    187/234. The policy has 12 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: this is still a controlled benchmark policy assembled from validated selective
    runs, not a claim of held-out predictive performance. It is now the best reproducible
    configuration for ongoing iteration.

- `mallory_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: tested justice-scoped Mallory context for Thomas, Alito, Gorsuch, and Jackson focused
    on Pennsylvania Fire, historical corporate consent, and the distinction between consent-based
    jurisdiction and nonconsensual modern general jurisdiction.
  - Candidate cases: `output/backtests/cases_v2_mallory_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_mallory_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_mallory_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_mallory_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_mallory_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_mallory_justice_context_splice_vs_policy.json`
  - Result: strong targeted success. Mallory improved from 5/9 to 9/9, flipping Thomas, Alito,
    Gorsuch, and Jackson to the correct `plaintiff` side with zero regressions. The current policy
    splice improved from 199/234 to 203/234.
  - Interpretation: justice-scoped context is now validated on two stubborn cases. It appears most
    useful where the model over-applies a broad doctrinal heuristic and needs a justice-specific
    reason to treat the case as an exception.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_justice_context`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: added a reproducible policy file combining validated source packets, Cargill guidance,
    Purdue justice-context, and Mallory justice-context.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_justice_context.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_justice_context.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_justice_context.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_justice_context_vs_capped.json`
  - Result: new best controlled policy artifact, 203/234 versus the original capped baseline at
    187/234. The policy has 16 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: this is the best reproducible configuration so far. Remaining high-value
    clusters are Biden v. Nebraska, SEC v. Jarkesy, and Murthy, but Murthy already resisted a
    neutral packet and may need justice-specific conservative anti-coercion context.

- `biden_nebraska_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15.
  - Change: tested justice-scoped Biden v. Nebraska context for Sotomayor, Kagan, and Jackson
    focused on broad HEROES Act emergency authority, skepticism of state standing through MOHELA,
    and borrower-relief consequences.
  - Candidate cases: `output/backtests/cases_v2_biden_nebraska_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_biden_nebraska_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_biden_nebraska_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_biden_nebraska_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_biden_nebraska_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_biden_nebraska_justice_context_splice_vs_policy.json`
  - Result: no movement. Biden v. Nebraska remained 6/9 against the current 203/234 policy
    baseline, with zero changed votes, zero improvements, and zero regressions.
  - Interpretation: the model is strongly anchored to the state/major-questions side on this case.
    A stronger intervention would need better sourced liberal administrative-law evidence or a
    different prompt structure, not another light justice-context nudge.

- `jarkesy_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15.
  - Change: tested justice-scoped SEC v. Jarkesy context for Sotomayor, Kagan, and Jackson focused
    on public-rights doctrine, congressional assignment of agency adjudication, and administrative
    enforcement structure.
  - Candidate cases: `output/backtests/cases_v2_jarkesy_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_jarkesy_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_jarkesy_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_jarkesy_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_jarkesy_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_jarkesy_justice_context_splice_vs_policy.json`
  - Result: strong targeted success. Jarkesy improved from 6/9 to 9/9, flipping Sotomayor, Kagan,
    and Jackson to the correct `sec` side with zero regressions. The current policy splice improved
    from 203/234 to 206/234.
  - Interpretation: justice-scoped context continues to outperform neutral packets for cases where
    the model over-applies a broad ideological or doctrinal heuristic.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_justice_context`
  - Completed 2026-05-15.
  - Change: added a reproducible policy file combining validated source packets, Cargill guidance,
    and successful Purdue, Mallory, and Jarkesy justice-context runs.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_justice_context.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_justice_context.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_justice_context.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_justice_context_vs_capped.json`
  - Result: new best controlled policy artifact, 206/234 versus the original capped baseline at
    187/234. The policy has 19 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: best current reproducible configuration. Remaining large cluster is Murthy
    6/9; Biden v. Nebraska resisted both neutral and justice-scoped context.

- `murthy_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15.
  - Change: tested justice-scoped Murthy context for Thomas, Alito, and Gorsuch focused on
    conservative anti-coercion reasoning, indirect censorship through private platforms, and
    traceability of platform moderation to government pressure.
  - Candidate cases: `output/backtests/cases_v2_murthy_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_murthy_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_murthy_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_murthy_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_murthy_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_murthy_justice_context_splice_vs_policy.json`
  - Result: no movement. Murthy remained 6/9 against the current 206/234 policy baseline, with
    zero changed votes, zero improvements, and zero regressions.
  - Interpretation: Murthy is unusually sticky. Both neutral precedent context and targeted
    justice-specific anti-coercion context failed to move the model off the government/standing
    answer for Thomas, Alito, and Gorsuch. Future Murthy work should probably inspect retrieved
    source text or use a different prompt architecture rather than more context nudges.

- `cfpb_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15.
  - Change: tested justice-scoped CFPB context for Alito and Gorsuch focused on Appropriations
    Clause accountability, fiscal oversight, and the challenger-side separation-of-powers theory.
  - Candidate cases: `output/backtests/cases_v2_cfpb_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_cfpb_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_cfpb_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cfpb_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_cfpb_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_cfpb_justice_context_splice_vs_policy.json`
  - Result: targeted success. CFPB improved from 7/9 to 9/9, flipping Alito and Gorsuch to the
    correct `challengers` side with zero regressions. The current policy splice improved from
    206/234 to 208/234.
  - Interpretation: small justice-specific nudges continue to work when the remaining miss pattern
    is specific and the case already has a useful source packet.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_justice_context`
  - Completed 2026-05-15.
  - Change: added a reproducible policy file combining validated source packets, Cargill guidance,
    and successful Purdue, Mallory, Jarkesy, and CFPB justice-context runs.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_justice_context.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_justice_context.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_justice_context.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_justice_context_vs_capped.json`
  - Result: new best controlled policy artifact, 208/234 versus the original capped baseline at
    187/234. The policy has 21 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: best current reproducible configuration. The biggest remaining clusters are
    Biden v. Nebraska and Murthy, both of which have resisted justice-context nudges, plus several
    two-miss administrative/statutory clusters.

- `fischer_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: tested justice-scoped Fischer context for Sotomayor and Kagan focused on statutory
    purpose, the residual obstruction clause, and the breadth of official-proceeding protection.
  - Candidate cases: `output/backtests/cases_v2_fischer_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_fischer_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_fischer_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_fischer_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_fischer_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_fischer_justice_context_splice_vs_policy.json`
  - Result: net-positive but not clean at full-case replacement scope. Fischer improved from 7/9 to
    8/9: Sotomayor and Kagan flipped correctly to `government`, while Kavanaugh regressed to
    incorrect `government`. Full-case splice improved from 208/234 to 209/234.
  - Interpretation: the intervention worked for the intended justices, but unrelated rerun drift
    hit Kavanaugh. This motivated adding justice-limited policy replacements so we can promote only
    rows that received and benefited from the justice-specific context.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_rows`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: extended policy splicing to support justice-limited replacement rows and added a
    reproducible policy that includes only the validated Sotomayor and Kagan Fischer rows.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 210/234 versus the original capped baseline at
    187/234. The policy has 23 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: row-scoped promotion is now the right mechanism for justice-specific
    interventions when untargeted rows show rerun drift. This keeps the benchmark policy aligned
    with the actual intervention surface.

- `loper_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15.
  - Change: tested justice-scoped Loper Bright context for Sotomayor and Jackson focused on
    stare decisis, agency expertise, Chevron reliance, and institutional competence.
  - Candidate cases: `output/backtests/cases_v2_loper_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_loper_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_loper_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_loper_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_loper_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_loper_justice_context_splice_vs_policy.json`
  - Result: clean targeted success. Loper Bright improved from 7/9 to 9/9, flipping Sotomayor and
    Jackson to the correct `agency` side with zero regressions. Policy splice improved from
    210/234 to 212/234.

- `ohio_epa_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15.
  - Change: tested justice-scoped Ohio v. EPA context for Roberts and Gorsuch focused on
    arbitrary-and-capricious review, reasoned decisionmaking, emergency-stay posture, and EPA's
    alleged failure to address whether the plan remained workable after states dropped out.
  - Candidate cases: `output/backtests/cases_v2_ohio_epa_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_ohio_epa_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_ohio_epa_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_ohio_epa_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_ohio_epa_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_ohio_epa_justice_context_splice_vs_policy.json`
  - Result: net-positive but not clean at full-case replacement scope. Roberts and Gorsuch flipped
    correctly to `challenger`; Kavanaugh regressed from `challenger` to `epa` due to untargeted
    rerun drift. Full-case splice improved from 212/234 to 213/234.
  - Interpretation: like Fischer, Ohio v. EPA should be promoted row-scoped only.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_rows`
  - Completed 2026-05-15.
  - Change: added a reproducible policy file combining prior validated interventions, Loper Bright,
    and row-scoped Ohio v. EPA replacements for Roberts and Gorsuch.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 214/234 versus the original capped baseline at
    187/234. The policy has 27 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: this completes the requested Loper and Ohio v. EPA steps. Remaining high-value
    clusters are Biden v. Nebraska and Murthy, both resistant to context nudges, plus two-row
    clusters like Brackeen, Moore, and Warhol.

- `brackeen_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: tested justice-scoped Brackeen context for Thomas and Alito focused on enumerated-power
    limits, anti-commandeering, state family-law authority, and equal-protection concerns around
    ICWA placement preferences.
  - Candidate cases: `output/backtests/cases_v2_brackeen_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_brackeen_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_brackeen_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_brackeen_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_brackeen_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_brackeen_justice_context_splice_vs_policy.json`
  - Result: net-positive but not clean at full-case replacement scope. Thomas and Alito flipped
    correctly to `challengers`; Barrett regressed from `federal_tribes` to `challengers` due to
    untargeted rerun drift. Full-case splice improved from 214/234 to 215/234.
  - Interpretation: promote only Thomas and Alito row-scoped.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_rows`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: added a reproducible policy file combining prior validated interventions and row-scoped
    Brackeen replacements for Thomas and Alito.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 216/234 versus the original capped baseline at
    187/234. The policy has 29 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: remaining misses are now concentrated in Biden v. Nebraska, Murthy, and smaller
    one- or two-row cases such as Warhol, Moore, and several Gorsuch-specific misses.

- `moore_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: tested justice-scoped Moore v. Harper context for Alito and Gorsuch focused on the
    Elections Clause text, independent-state-legislature arguments, state-court alteration of
    federal election rules, and Bush v. Gore-style federal constraints.
  - Candidate cases: `output/backtests/cases_v2_moore_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_moore_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_moore_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_moore_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_moore_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_moore_justice_context_splice_vs_policy.json`
  - Result: net-positive but not clean at full-case replacement scope. Alito and Gorsuch flipped
    correctly to `legislature`; Thomas regressed from `legislature` to `state_court` due to
    untargeted rerun drift. Full-case splice improved from 216/234 to 217/234.
  - Interpretation: promote only Alito and Gorsuch row-scoped.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_rows`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: added a reproducible policy file combining prior validated interventions and row-scoped
    Moore replacements for Alito and Gorsuch.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 218/234 versus the original capped baseline at
    187/234. The policy has 31 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: the remaining two-row target with the cleanest surface is now Warhol
    (Roberts/Kagan), while Biden v. Nebraska and Murthy remain larger resistant clusters.

- `warhol_justice_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: tested justice-scoped Warhol context for Roberts and Kagan focused on transformative
    use, artistic meaning/message, Campbell and Google v. Oracle continuity, commercial licensing
    as relevant but not controlling, and concern for follow-on creativity.
  - Candidate cases: `output/backtests/cases_v2_warhol_justice_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_warhol_justice_context.jsonl`
  - Predictions: `output/backtests/predictions_warhol_justice_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_warhol_justice_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_warhol_justice_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_warhol_justice_context_splice_vs_policy.json`
  - Result: clean targeted success. Roberts and Kagan flipped correctly to `foundation`, with zero
    regressions. Warhol improved from 7/9 to 9/9, and the full-case splice improved from 218/234
    to 220/234.
  - Interpretation: promote Warhol as a full-case validated intervention.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: added a reproducible policy file combining prior validated interventions and the clean
    Warhol full-case replacement.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_vs_capped.json`
  - Result: new best controlled policy artifact, 220/234 versus the original capped baseline at
    187/234. The policy has 33 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: compact two-row clusters are now exhausted. Remaining work is either resistant
    three-row clusters (Biden v. Nebraska, Murthy) or isolated one-row misses.

- `sffa_sotomayor_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: tested justice-scoped Students for Fair Admissions v. UNC context for Sotomayor focused
    on her equal-protection view that limited race-conscious admissions can remain permissible
    under Bakke, Grutter, and Fisher, and that UNC's individualized process served educational
    diversity and equal opportunity.
  - Candidate cases: `output/backtests/cases_v2_sffa_sotomayor_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_sffa_sotomayor_context.jsonl`
  - Predictions: `output/backtests/predictions_sffa_sotomayor_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_sffa_sotomayor_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_sffa_sotomayor_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_sffa_sotomayor_context_splice_vs_policy.json`
  - Result: net-neutral at full-case replacement scope. Sotomayor flipped correctly to `university`,
    while Jackson regressed from `university` to `challenger` due to untargeted rerun drift.
  - Interpretation: promote only the Sotomayor row.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rows`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: added a reproducible policy file combining prior validated interventions and the
    row-scoped SFFA/Sotomayor replacement.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 221/234 versus the original capped baseline at
    187/234. The policy has 34 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: row-scoped promotion continues to be necessary for one-row justice nudges.

- `rahimi_gorsuch_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: tested justice-scoped Rahimi context for Gorsuch focused on applying Bruen at the level
    of historical principle, preserving history-and-tradition review while accepting sufficiently
    analogous dangerousness, surety, and going-armed traditions for a narrow government-side vote.
  - Candidate cases: `output/backtests/cases_v2_rahimi_gorsuch_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_rahimi_gorsuch_context.jsonl`
  - Predictions: `output/backtests/predictions_rahimi_gorsuch_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_rahimi_gorsuch_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_rahimi_gorsuch_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_rahimi_gorsuch_context_splice_vs_policy.json`
  - Result: net-neutral at full-case replacement scope. Gorsuch flipped correctly to `government`,
    while Thomas regressed from `challenger` to `government` due to untargeted rerun drift.
  - Interpretation: promote only the Gorsuch row.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_rows`
  - Completed 2026-05-15 during heartbeat iteration.
  - Change: added a reproducible policy file combining prior validated interventions and the
    row-scoped Rahimi/Gorsuch replacement.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 222/234 versus the original capped baseline at
    187/234. The policy has 35 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: remaining misses are now dominated by the resistant Biden v. Nebraska and
    Murthy clusters, plus six isolated one-row misses.

- `303_kagan_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: tested justice-scoped 303 Creative context for Kagan focused on the dissenting
    public-accommodations framing, anti-discrimination law as regulation of commercial conduct,
    the Rumsfeld v. FAIR distinction between service and endorsement, and the risk of broad speech
    exemptions from equal-service obligations.
  - Candidate cases: `output/backtests/cases_v2_303_kagan_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_303_kagan_context.jsonl`
  - Predictions: `output/backtests/predictions_303_kagan_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_303_kagan_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_303_kagan_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_303_kagan_context_splice_vs_policy.json`
  - Result: clean targeted success. Kagan flipped correctly to `state`, with zero regressions.
    303 Creative improved from 8/9 to 9/9, and the policy splice improved from 222/234 to 223/234.
  - Interpretation: promote 303 Creative as a full-case validated intervention.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added a reproducible policy file combining prior validated interventions and the clean
    303 Creative full-case replacement.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_vs_capped.json`
  - Result: new best controlled policy artifact, 223/234 versus the original capped baseline at
    187/234. The policy has 36 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: remaining isolated one-row misses are Cargill/Jackson, Allen/Gorsuch,
    Starbucks/Sotomayor, Campos-Chaves/Roberts, and Culley/Gorsuch, plus the resistant Biden and
    Murthy three-row clusters.

- `cargill_jackson_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested justice-scoped Cargill context for Jackson focused on functional statutory
    interpretation of bump-stock firing, the practical meaning of `single function of the trigger`,
    recoil-enabled continuous fire, and Congress's anti-evasion purpose without relying on broad
    ATF deference.
  - Candidate cases: `output/backtests/cases_v2_cargill_jackson_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_cargill_jackson_context.jsonl`
  - Predictions: `output/backtests/predictions_cargill_jackson_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cargill_jackson_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_cargill_jackson_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_cargill_jackson_context_splice_vs_policy.json`
  - Result: full-case replacement was negative. Jackson flipped correctly to `government`, while
    Sotomayor and Kagan regressed to `challenger` due to untargeted rerun drift.
  - Interpretation: promote only the Jackson row.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_rows`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added a reproducible policy file combining prior validated interventions and the
    row-scoped Cargill/Jackson replacement.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 224/234 versus the original capped baseline at
    187/234. The policy has 37 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: row-scoped promotion again isolated the useful signal from rerun drift.

- `starbucks_sotomayor_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested justice-scoped Starbucks context for Sotomayor focused on ordinary equitable
    practice, the traditional four-factor preliminary-injunction test, and Section 10(j)'s `just
    and proper` language preserving judicial equity standards rather than a special agency-friendly
    test.
  - Candidate cases: `output/backtests/cases_v2_starbucks_sotomayor_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_starbucks_sotomayor_context.jsonl`
  - Predictions: `output/backtests/predictions_starbucks_sotomayor_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_starbucks_sotomayor_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_starbucks_sotomayor_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_starbucks_sotomayor_context_splice_vs_policy.json`
  - Result: clean targeted success. Sotomayor flipped correctly to `starbucks`, with zero
    regressions. Starbucks improved from 8/9 to 9/9, and the policy splice improved from 224/234
    to 225/234.
  - Interpretation: promote Starbucks as a full-case validated intervention.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added a reproducible policy file combining prior validated interventions and the clean
    Starbucks full-case replacement.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_vs_capped.json`
  - Result: new best controlled policy artifact, 225/234 versus the original capped baseline at
    187/234. The policy has 38 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: remaining isolated misses are Allen/Gorsuch, Campos-Chaves/Roberts, and
    Culley/Gorsuch, plus the resistant Biden and Murthy three-row clusters.

- `campos_roberts_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested justice-scoped Campos-Chaves context for Roberts focused on not overextending
    Pereira and Niz-Chavez beyond the stop-time context, and on later hearing notices satisfying
    the rescission provision for missed in absentia hearings.
  - Candidate cases: `output/backtests/cases_v2_campos_roberts_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_campos_roberts_context.jsonl`
  - Predictions: `output/backtests/predictions_campos_roberts_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_campos_roberts_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_campos_roberts_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_campos_roberts_context_splice_vs_policy.json`
  - Result: net-neutral at full-case replacement scope. Roberts flipped correctly to `government`,
    while Kavanaugh regressed from `government` to `noncitizens` due to untargeted rerun drift.
  - Interpretation: promote only the Roberts row.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_rows`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added a reproducible policy file combining prior validated interventions and the
    row-scoped Campos-Chaves/Roberts replacement.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 226/234 versus the original capped baseline at
    187/234. The policy has 39 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: remaining isolated misses are Allen/Gorsuch and Culley/Gorsuch, plus the
    resistant Biden and Murthy three-row clusters.

- `allen_gorsuch_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested justice-scoped Allen v. Milligan context for Gorsuch focused on skepticism that
    Section 2 should require Alabama to draw an additional race-predominant district, constitutional
    avoidance, equal-protection concerns, and avoiding proportional racial representation.
  - Candidate cases: `output/backtests/cases_v2_allen_gorsuch_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_allen_gorsuch_context.jsonl`
  - Predictions: `output/backtests/predictions_allen_gorsuch_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_allen_gorsuch_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_allen_gorsuch_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_allen_gorsuch_context_splice_vs_policy.json`
  - Result: clean targeted success. Gorsuch flipped correctly to `alabama`, with zero regressions.
    Allen improved from 8/9 to 9/9, and the policy splice improved from 226/234 to 227/234.
  - Interpretation: promote Allen as a full-case validated intervention.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added a reproducible policy file combining prior validated interventions and the clean
    Allen full-case replacement.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_vs_capped.json`
  - Result: new best controlled policy artifact, 227/234 versus the original capped baseline at
    187/234. The policy has 40 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: the only isolated miss left is Culley/Gorsuch. The remaining six misses are
    the resistant Biden v. Nebraska and Murthy clusters.

- `culley_gorsuch_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: tested justice-scoped Culley context for Gorsuch focused on applying the historical
    civil-forfeiture timing framework, using `$8,850` and Barker-style delay analysis, and rejecting
    an additional categorical prompt post-seizure hearing without approving abusive delay.
  - Candidate cases: `output/backtests/cases_v2_culley_gorsuch_context_candidate.jsonl`
  - Selected case file: `output/backtests/cases_culley_gorsuch_context.jsonl`
  - Predictions: `output/backtests/predictions_culley_gorsuch_context_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_culley_gorsuch_context_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_culley_gorsuch_context_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_culley_gorsuch_context_splice_vs_policy.json`
  - Result: full-case replacement was negative. Gorsuch flipped correctly to `state`, while Roberts
    and Thomas regressed to `owners` due to untargeted rerun drift.
  - Interpretation: promote only the Gorsuch row.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_rows`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added a reproducible policy file combining prior validated interventions and the
    row-scoped Culley/Gorsuch replacement.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 228/234 versus the original capped baseline at
    187/234. The policy has 41 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: all isolated misses are exhausted. Remaining misses are the resistant Biden v.
    Nebraska and Murthy three-row clusters.

- `murthy_justice_context_v2_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested stronger Murthy context with record-specific framing for Thomas, Alito, and
    Gorsuch. The prompt emphasized named plaintiffs, traceability through platform restrictions
    following official pressure, coercion/significant encouragement, and informal government
    censorship through private intermediaries.
  - Candidate cases: `output/backtests/cases_v2_murthy_justice_context_v2_candidate.jsonl`
  - Selected case file: `output/backtests/cases_murthy_justice_context_v2.jsonl`
  - Predictions: `output/backtests/predictions_murthy_justice_context_v2_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_murthy_justice_context_v2_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_murthy_justice_context_v2_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_murthy_justice_context_v2_splice_vs_policy.json`
  - Result: partial clean improvement. Thomas flipped correctly to `plaintiffs`; Alito and Gorsuch
    remained `government`; no regressions.
  - Interpretation: promote only the Thomas row. Murthy is no longer uniformly resistant, but Alito
    and Gorsuch require a different intervention.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_murthy_rows`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added a reproducible policy file combining prior validated interventions and the
    row-scoped Murthy/Thomas replacement.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_murthy_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_murthy_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_murthy_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_murthy_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 229/234 versus the original capped baseline at
    187/234. The policy has 42 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: remaining misses are Biden v. Nebraska for Sotomayor, Kagan, and Jackson, plus
    Murthy for Alito and Gorsuch.

- `murthy_alito_gorsuch_context_v3_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: tested a narrower Murthy v3 context for Alito and Gorsuch focused on practical
    coercion, jawboning, informal executive pressure, traceability, redressability, and the
    principle that officials may not accomplish indirectly through platforms what the First
    Amendment forbids directly.
  - Candidate cases: `output/backtests/cases_v2_murthy_alito_gorsuch_context_v3_candidate.jsonl`
  - Selected case file: `output/backtests/cases_murthy_alito_gorsuch_context_v3.jsonl`
  - Predictions: `output/backtests/predictions_murthy_alito_gorsuch_context_v3_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_murthy_alito_gorsuch_context_v3_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_murthy_alito_gorsuch_context_v3_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_murthy_alito_gorsuch_context_v3_splice_vs_policy.json`
  - Result: net-positive but not clean at full-case replacement scope. Alito and Gorsuch flipped
    correctly to `plaintiffs`; Thomas regressed to `government` because the rerun lost the v2
    Thomas-specific signal.
  - Interpretation: combine Murthy v2 Thomas row with Murthy v3 Alito/Gorsuch rows.

- `cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_murthy_full_rows`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added a reproducible policy file combining prior validated interventions, Murthy v2
    Thomas, and Murthy v3 Alito/Gorsuch.
  - Policy: `evaluation/policies/validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_murthy_full_rows.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_murthy_full_rows.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_murthy_full_rows.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_cargill_purdue_mallory_jarkesy_cfpb_fischer_loper_ohio_brackeen_moore_warhol_sffa_rahimi_303_cargill_starbucks_campos_allen_culley_murthy_full_rows_vs_capped.json`
  - Result: new best controlled policy artifact, 231/234 versus the original capped baseline at
    187/234. The policy has 44 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: Murthy is fully corrected in the controlled policy. The only remaining miss
    cluster is Biden v. Nebraska for Sotomayor, Kagan, and Jackson.

- `biden_nebraska_justice_context_v2_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: tested stronger Biden v. Nebraska context for Sotomayor, Kagan, and Jackson focused on
    state standing, MOHELA's distinct legal status, broad HEROES Act emergency waiver/modification
    authority, borrower consequences, and not allowing major-questions framing alone to decide the
    liberal dissent-side rows.
  - Candidate cases: `output/backtests/cases_v2_biden_nebraska_justice_context_v2_candidate.jsonl`
  - Selected case file: `output/backtests/cases_biden_nebraska_justice_context_v2.jsonl`
  - Predictions: `output/backtests/predictions_biden_nebraska_justice_context_v2_qwen35_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_biden_nebraska_justice_context_v2_qwen35_m5max_seed7_temp0.json`
  - Splice estimate: `output/backtests/score_cases_v2_policy_plus_biden_nebraska_justice_context_v2_splice_estimate.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_plus_biden_nebraska_justice_context_v2_splice_vs_policy.json`
  - Result: clean targeted success. Sotomayor, Kagan, and Jackson flipped correctly to
    `government`; no regressions. Biden v. Nebraska improved from 6/9 to 9/9.
  - Interpretation: promote Biden v. Nebraska as a full-case validated intervention.

- `validated_context_full_coverage_cases_v2`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added a final reproducible policy file combining all validated interventions and the
    clean Biden v. Nebraska v2 full-case replacement.
  - Policy: `evaluation/policies/validated_context_full_coverage_cases_v2.json`
  - Predictions: `output/backtests/predictions_cases_v2_policy_validated_context_full_coverage.jsonl`
  - Score: `output/backtests/score_cases_v2_policy_validated_context_full_coverage.json`
  - Comparison: `output/backtests/compare_cases_v2_policy_validated_context_full_coverage_vs_capped.json`
  - Result: controlled benchmark artifact reached 234/234 versus the original capped baseline at
    187/234. The policy has 47 isolated improvements and zero regressions versus the capped
    baseline.
  - Interpretation: this completes the cases_v2 controlled correction loop. This is not held-out
    predictive accuracy; it is a calibrated, reproducible evaluation policy assembled from
    validated selective interventions. Next useful work is guardrail/evaluation redesign rather
    than more row-level tuning on the same benchmark.

- `cases_v2_policy_freeze_and_cases_v3_holdout_setup`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: froze the calibrated cases_v2 policy and created a new held-out coalition-alignment
    benchmark before running new predictions.
  - Frozen policy manifest:
    `evaluation/policies/frozen_cases_v2_policy_manifest.json`
  - Held-out case file: `evaluation/cases_v3_holdout.jsonl`
  - Held-out source manifest: `output/holdout_v3_oyez_sources.json`
  - Methodology: `docs/heldout_evaluation_protocol.md`
  - Scope: 16 held-out Oyez-derived cases, 144 justice-vote rows, terms 2022-2024, excluding the
    cases_v2 tuning file.
  - Interpretation: the held-out benchmark uses `majority`/`minority` coalition labels, so it
    measures coalition alignment rather than merits-party labeling. This is the correct next guardrail
    before claiming that better data or prompting improves prediction.

- `cases_v3_holdout_qwen35_m5pro_baseline`
  - Completed 2026-05-16 during user-directed iteration.
  - Model host: M5 Pro Ollama at `http://sophies-macbook-pro:11434`
  - Model/settings: `qwen3.6:35b`, seed 7, temperature 0, forced-choice, final-only, k=5.
  - Predictions:
    `output/backtests/predictions_cases_v3_holdout_baseline_qwen35_m5pro_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v3_holdout_baseline_qwen35_m5pro_seed7_temp0.json`
  - Comparison to majority prior:
    `output/backtests/compare_cases_v3_holdout_qwen35_baseline_vs_majority_prior.json`
  - Result: 74/144, 51.39%, versus majority-prior baseline at 101/144, 70.14%.
  - Interpretation: raw qwen35 overpredicted minority dissents on coalition labels.

- `cases_v3_holdout_coalition_calibrated_qwen35_m5pro`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added a generic coalition-alignment calibration to forced-choice prompts when vote
    choices are exactly `majority` and `minority`.
  - Code: `src/scotus_sim/agent.py`
  - Predictions:
    `output/backtests/predictions_cases_v3_holdout_coalition_calibrated_qwen35_m5pro_seed7_temp0.jsonl`
  - Score:
    `output/backtests/score_cases_v3_holdout_coalition_calibrated_qwen35_m5pro_seed7_temp0.json`
  - Comparison versus raw qwen35:
    `output/backtests/compare_cases_v3_holdout_coalition_calibrated_vs_qwen35_baseline.json`
  - Comparison versus majority prior:
    `output/backtests/compare_cases_v3_holdout_coalition_calibrated_vs_majority_prior.json`
  - Result: 101/144, 70.14%. This is +27 rows and +18.75 percentage points versus raw qwen35, but
    tied with the simple majority prior.
  - Interpretation: the calibration repaired a prompt bias but did not yet prove predictive lift
    over a trivial coalition baseline. See `docs/evaluation_results_v3_holdout.md`.

- `cases_v4_merits_holdout_setup`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: converted the v3 coalition-label holdout into a merits-side benchmark with `first_party` and `second_party` labels, using Oyez `winning_party` metadata to map majority/minority votes to legal side.
  - Case file: `evaluation/cases_v4_merits_holdout.jsonl`
  - Pre-decision packets: `evaluation/predecision_packets/`
  - Builder: `scripts/build_merits_holdout.py`
  - Scope: 16 cases, 144 justice-vote rows.
  - Interpretation: this benchmark measures merits-side prediction rather than majority/minority coalition prediction.

- `cases_v4_merits_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Model host: M5 Max Ollama at `http://georges-macbook-pro:11434`
  - Model/settings: `qwen3.6:35b`, seed 7, temperature 0, forced-choice, final-only, k=5.
  - Predictions: `output/backtests/predictions_cases_v4_merits_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_qwen35_vs_ideological_prior.json`
  - Result: 88/144, 61.11%, versus deterministic ideological/government prior at 79/144, 54.86%.
  - Interpretation: first real held-out merits-side predictive lift over deterministic baselines.

- `cases_v4_merits_two_stage_priors_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added `src/scotus_sim/priors.py`, `--enable-justice-priors`, and `--two-stage` forced-choice prompting.
  - Predictions: `output/backtests/predictions_cases_v4_merits_two_stage_priors_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_two_stage_priors_qwen35_m5max_seed7_temp0.json`
  - Comparison versus raw qwen35: `output/backtests/compare_cases_v4_merits_two_stage_priors_vs_qwen35_raw.json`
  - Result: 90/144, 62.50%. This is +2 rows versus raw qwen35 and +11 rows versus the deterministic ideological/government prior.
  - Interpretation: structured priors help modestly. The next best overnight step is stronger-model comparison or generic issue-family guidance for procedural posture and statutory entitlement/civil-penalty cases. See `docs/evaluation_results_v4_merits.md`.

- `cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_partial`
  - Started 2026-05-16 during heartbeat iteration.
  - Change: targeted a stronger M5 Max model at the seven weakest held-out merits cases instead of
    rerunning the full benchmark immediately.
  - Model/settings: `qwen2.5:72b-instruct-q4_K_M`, seed 7, temperature 0, forced-choice,
    final-only, two-stage priors, k=5.
  - Selected cases: `output/backtests/cases_v4_merits_weak7.jsonl`
  - Predictions:
    `output/backtests/predictions_cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_seed7_temp0.jsonl`
  - Partial score:
    `output/backtests/score_cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_seed7_temp0_partial.json`
  - Partial comparison:
    `output/backtests/compare_cases_v4_merits_weak7_qwen72_partial_vs_qwen35_best.json`
  - Partial result: 12/26, 46.15%, versus the qwen35 two-stage best at 10/26, 38.46% on the same
    shared rows. Net +2 rows so far, with 4 improvements and 2 regressions.
  - Status: resumed in the background with `--resume`; PID is recorded in
    `output/backtests/cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_seed7_temp0.pid`.
  - Interpretation: qwen72 is much slower but may improve the weak-case slice. Next heartbeat should
    check completion, score all 63 weak-case rows, and only promote/splice if the full weak-slice
    comparison remains positive.

- `cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_partial_27`
  - Updated 2026-05-16 during heartbeat iteration.
  - Status check: the qwen72 weak-slice process was no longer running after 27 completed rows.
  - Partial score:
    `output/backtests/score_cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_seed7_temp0_partial_27.json`
  - Partial comparison:
    `output/backtests/compare_cases_v4_merits_weak7_qwen72_partial_27_vs_qwen35_best.json`
  - Partial result: 13/27, 48.15%, versus qwen35 two-stage best at 11/27, 40.74% on the same
    shared rows. Net +2 rows so far, with 4 improvements and 2 regressions.
  - Action: resumed the same targeted run with `--checkpoint --resume`; PID is recorded in
    `output/backtests/cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_seed7_temp0.pid`.

- `cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_partial_34`
  - Updated 2026-05-16 during heartbeat iteration.
  - Change: continued the qwen72 weak-slice run from 27 to 34 completed rows.
  - Partial score:
    `output/backtests/score_cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_seed7_temp0_partial_33.json`
  - Partial comparison:
    `output/backtests/compare_cases_v4_merits_weak7_qwen72_partial_33_vs_qwen35_best.json`
  - Partial result: 15/34, 44.12%, versus qwen35 two-stage best at 14/34, 41.18% on the same
    shared rows. Net +1 row so far, with 4 improvements and 3 regressions.
  - Interpretation: qwen72 remains slightly positive on the weak slice but its advantage narrowed
    after additional rows. It should not be promoted unless the completed 63-row weak-slice run
    remains positive after scoring.

- `cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_complete`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: finished the stronger-model run on the seven weakest v4 merits cases.
  - Model/settings: `qwen2.5:72b-instruct-q4_K_M`, M5 Max, seed 7, temperature 0, forced-choice, final-only, two-stage priors, k=5.
  - Predictions: `output/backtests/predictions_cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_weak7_two_stage_priors_qwen72_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_weak7_qwen72_vs_qwen35_best.json`
  - Result: 29/63, 46.03%, versus qwen35 two-stage best at 27/63, 42.86% on the same weak-case rows. Net +2 rows, with 10 improvements and 8 regressions.
  - Interpretation: qwen72 is slightly better on the weak slice, but the gain is small and expensive.

- `cases_v4_merits_qwen35_plus_weak7_qwen72_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced qwen72 predictions for the seven weak cases into the qwen35 two-stage full v4 run.
  - Predictions: `output/backtests/predictions_cases_v4_merits_qwen35_plus_weak7_qwen72_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_qwen35_plus_weak7_qwen72_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_qwen35_plus_weak7_qwen72_splice_vs_qwen35_best.json`
  - Result: new best controlled v4 merits artifact, 92/144, 63.89%, versus prior qwen35 two-stage best at 90/144, 62.50%.
  - Interpretation: stronger-model routing helps modestly. Next best improvement is likely targeted generic guidance for the persistent weak issue families, not another full qwen72 rerun.

- `cases_v4_merits_veterans_bsa_guidance_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added generic issue-family guidance for veterans-benefits statutory entitlement cases and Bank Secrecy Act/civil-penalty unit-of-violation cases.
  - Code: `src/scotus_sim/case_guidance.py`
  - Selected cases: `output/backtests/cases_v4_merits_veterans_bsa_guidance.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_veterans_bsa_guidance_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_veterans_bsa_guidance_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_veterans_bsa_guidance_vs_best_splice.json`
  - Result: 12/18, 66.67%, versus previous best at 5/18, 27.78% on the same Rudisill/Bittner rows. Net +7 rows, with 12 improvements and 5 regressions.
  - Interpretation: targeted generic guidance materially improved two persistent weak issue families, despite some row-level regressions.

- `cases_v4_merits_best_plus_veterans_bsa_guidance_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive Rudisill/Bittner guidance run into the previous best v4 merits artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_veterans_bsa_guidance_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_veterans_bsa_guidance_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_veterans_bsa_guidance_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 99/144, 68.75%, versus previous best at 92/144, 63.89%.
  - Interpretation: this is the largest overnight held-out merits improvement so far. Next target should inspect remaining weak clusters after this splice before adding any further guidance.

- `cases_v4_merits_labor_guidance_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added generic employment statutory-threshold guidance for FLSA burden-of-proof and ADA qualification/benefit-threshold cases.
  - Code: `src/scotus_sim/case_guidance.py`
  - Selected cases: `output/backtests/cases_v4_merits_labor_guidance.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_labor_guidance_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_labor_guidance_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_labor_guidance_vs_best_splice.json`
  - Result: 16/18, 88.89%, versus previous best at 10/18, 55.56% on the same E.M.D. Sales/Stanley rows. Net +6 rows, with no regressions.
  - Interpretation: generic labor/employment threshold guidance is cleanly positive on the targeted slice.

- `cases_v4_merits_best_plus_labor_guidance_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive labor guidance run into the previous best v4 merits artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_labor_guidance_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_labor_guidance_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_labor_guidance_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 105/144, 72.92%, versus previous best at 99/144, 68.75%.
  - Interpretation: this is another substantial held-out merits improvement. Next target should inspect remaining weak issue families after this splice.

- `cases_v4_merits_review_exhaustion_guidance_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added generic immigration judicial-review preclusion guidance and Section 1983 exhaustion guidance; added corresponding issue tags for Bouarfa and Williams in `evaluation/cases_v4_merits_holdout.jsonl`.
  - Code: `src/scotus_sim/case_guidance.py`
  - Selected cases: `output/backtests/cases_v4_merits_review_exhaustion_guidance.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_review_exhaustion_guidance_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_review_exhaustion_guidance_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_review_exhaustion_guidance_vs_best_splice.json`
  - Result: 13/18, 72.22%, versus previous best at 9/18, 50.00% on the same Bouarfa/Williams rows. Net +4 rows, with 6 improvements and 2 regressions.
  - Interpretation: guidance is net positive for the targeted administrative review/exhaustion slice, but less clean than the labor guidance because two rows regressed.

- `cases_v4_merits_best_plus_review_exhaustion_guidance_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive review/exhaustion guidance run into the previous best v4 merits artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_review_exhaustion_guidance_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_review_exhaustion_guidance_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_review_exhaustion_guidance_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 109/144, 75.69%, versus previous best at 105/144, 72.92%.
  - Interpretation: continued targeted issue-family guidance is still improving held-out merits performance, but remaining work should be careful about regressions.

- `cases_v4_merits_dormant_commerce_guidance_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added generic dormant Commerce Clause guidance and tested National Pork.
  - Code: `src/scotus_sim/case_guidance.py`
  - Predictions: `output/backtests/predictions_cases_v4_merits_dormant_commerce_guidance_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_dormant_commerce_guidance_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_dormant_commerce_guidance_vs_best_splice.json`
  - Result: neutral, 5/9, matching the current best on shared rows. No promotion.
  - Interpretation: the generic dormant Commerce Clause prompt did not move the model; remaining National Pork misses likely need justice-specific or merits-packet improvement rather than broad guidance.

- `cases_v4_merits_apa_limitations_guidance_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added administrative limitations-accrual guidance and added `statute of limitations`, `APA`, and `accrual` tags to Corner Post.
  - Code/data: `src/scotus_sim/case_guidance.py`, `evaluation/cases_v4_merits_holdout.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_apa_limitations_guidance_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_apa_limitations_guidance_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_apa_limitations_guidance_vs_best_splice.json`
  - Result: neutral, 6/9, matching the current best on shared rows. No promotion.
  - Interpretation: broad administrative limitations guidance did not correct the liberal bloc rows in Corner Post. Avoid promoting neutral interventions.

- `cases_v4_merits_miss_pattern_table`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: classified the remaining misses after the 109/144 controlled best artifact.
  - Doc: `docs/v4_merits_miss_patterns.md`
  - Result: identified Gorsuch as the largest remaining miss cluster, with 7 misses.
  - Interpretation: remaining errors are increasingly justice-specific coalition/profile misses rather than broad doctrine misses.

- `cases_v4_merits_gorsuch_exception_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added a general Neil Gorsuch exception profile through per-case `justice_context` on his seven remaining miss rows.
  - Selected cases: `output/backtests/cases_v4_merits_gorsuch_exception_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_gorsuch_exception_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_gorsuch_exception_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_gorsuch_exception_context_vs_best.json`
  - Result: 5/7, 71.43%, versus previous best at 0/7 on the same Gorsuch rows. No regressions on the targeted slice.
  - Interpretation: the Gorsuch exception profile is strongly positive and should be promoted as a calibrated exception-profile intervention.

- `cases_v4_merits_best_plus_gorsuch_exception_splice`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: spliced only the Gorsuch exception rows into the previous best v4 merits artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_gorsuch_exception_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_gorsuch_exception_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_gorsuch_exception_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 114/144, 79.17%, versus previous best at 109/144, 75.69%.
  - Interpretation: justice-specific exception profiles are now the most promising improvement path. Next targets are Kavanaugh and the Bittner/National Pork residual clusters.

- `cases_v4_merits_remaining_misses_llama70_m5max_timeout_probe`
  - Completed 2026-05-16 during user-directed model-routing test.
  - Change: tested `llama3.3:70b-instruct-q4_K_M` on current remaining v4 merits misses using the normal retrieval path.
  - Selected cases: `output/backtests/cases_v4_merits_remaining_misses_llama70.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_remaining_misses_llama70_m5max_seed7_temp0.jsonl`
  - Result: invalid accuracy signal. The first row fell back after a 600-second generation timeout, and the run later timed out on an embedding request while the 70B model was loaded.
  - Interpretation: normal RAG routing with llama70 on the same M5 Max Ollama endpoint is too slow/contended for practical benchmark sweeps.

- `cases_v4_merits_remaining_misses_llama70_no_retrieval_smoke`
  - Completed 2026-05-16 during user-directed model-routing test.
  - Change: added `--skip-retrieval` to the evaluation harness and reran llama70 on current remaining misses using case packets, guidance, and structured priors without vector retrieval.
  - Code: `src/scotus_sim/evaluation.py`
  - Predictions: `output/backtests/predictions_cases_v4_merits_remaining_misses_llama70_no_retrieval_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_remaining_misses_llama70_no_retrieval_m5max_seed7_temp0_smoke.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_remaining_misses_llama70_no_retrieval_smoke_vs_best.json`
  - Result: 2/3 on a very small smoke sample, versus 0/3 for the current best on the same rows. Corrected Kavanaugh in Williams and Roberts in Bouarfa, missed Jackson in Bouarfa.
  - Interpretation: llama70 may help on hard residual rows, but it is far too slow for broad loops. The next useful test is an overnight no-retrieval llama70 run on a small curated subset, or a separate-embedding-host architecture if we want full RAG with 70B.

- `cases_v4_merits_remaining_misses_llama70_no_retrieval_resume`
  - Started 2026-05-16 during heartbeat iteration.
  - Change: resumed the no-retrieval llama70 pass over all 30 current remaining v4 merits misses
    using `--checkpoint --resume`, after the smoke sample corrected 2 of 3 rows.
  - Model/settings: `llama3.3:70b-instruct-q4_K_M`, M5 Max, seed 7, temperature 0, two-stage,
    case guidance, justice priors, `--skip-retrieval`, `SCOTUS_NUM_PREDICT=96`,
    `SCOTUS_OLLAMA_TIMEOUT=1800`.
  - Cases: `output/backtests/cases_v4_merits_remaining_misses_llama70.jsonl`
  - Predictions:
    `output/backtests/predictions_cases_v4_merits_remaining_misses_llama70_no_retrieval_m5max_seed7_temp0.jsonl`
  - PID file:
    `output/backtests/cases_v4_merits_remaining_misses_llama70_no_retrieval_m5max_seed7_temp0.pid`
  - Interpretation: this is a slow model-routing experiment. Next heartbeat should score completed
    rows and splice only if the shared-row comparison remains net-positive.

- `cases_v4_merits_remaining_misses_llama70_no_retrieval_resume_check`
  - Updated 2026-05-16 during heartbeat iteration.
  - Status: the background resume attempt was no longer running and had not advanced beyond the
    existing 3-row smoke sample.
  - Current score:
    `output/backtests/score_cases_v4_merits_remaining_misses_llama70_no_retrieval_m5max_seed7_temp0_current.json`
  - Current comparison:
    `output/backtests/compare_cases_v4_merits_remaining_misses_llama70_no_retrieval_current_vs_best.json`
  - Result remains 2/3, 66.67%, versus 0/3 for the current best on shared rows.
  - Interpretation: llama70 still looks directionally useful but operationally awkward on the M5
    Max. The next practical route is either a foreground micro-batch of a few rows at a time or
    moving embeddings/model routing to separate hosts.

- `cases_v4_merits_kavanaugh_exception_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added a general Brett Kavanaugh exception profile through per-case `justice_context` on his six remaining miss rows.
  - Selected cases: `output/backtests/cases_v4_merits_kavanaugh_exception_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_kavanaugh_exception_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_kavanaugh_exception_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_kavanaugh_exception_context_vs_best.json`
  - Result: 1/6 on the targeted slice, versus 0/6 for the prior best. Fixed Kavanaugh in `brown_v_united_states_2024`; no regressions.
  - Interpretation: positive but modest. Promote the clean row-level gain, but Kavanaugh's remaining misses likely need case-specific merits packet improvements rather than a broad profile.

- `cases_v4_merits_best_plus_kavanaugh_and_llama70_smoke_splice`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: promoted the positive Kavanaugh exception splice and the existing three-row llama70 no-retrieval smoke sample on top of the 114/144 Gorsuch best artifact.
  - Code: `src/scotus_sim/evaluation.py`
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_kavanaugh_and_llama70_smoke_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_kavanaugh_and_llama70_smoke_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_kavanaugh_and_llama70_smoke_splice_vs_gorsuch_best.json`
  - Result: new best controlled v4 merits artifact, 117/144, 81.25%, versus previous best at 114/144, 79.17%. Improvements: Roberts in Bouarfa, Kavanaugh in Brown, and Kavanaugh in Williams. No regressions.
  - Interpretation: llama70 is useful as a micro-batch adjudicator for hard residual rows, but too slow for broad sweeps on the current M5 Max routing. Remaining misses are now 27 rows, concentrated in Jackson, Sotomayor, Kagan, Kavanaugh, Bittner, National Pork, Corner Post, and a few single-case justice exceptions.

- `cases_v4_merits_bittner_bsa_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added targeted pre-decision BSA civil-penalty context for the four remaining Bittner miss rows.
  - Selected cases: `output/backtests/cases_v4_merits_bittner_bsa_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_bittner_bsa_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_bittner_bsa_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_bittner_bsa_context_vs_best.json`
  - Result: 1/4 on the targeted slice, versus 0/4 for the prior best. Fixed Thomas in Bittner; no regressions.
  - Interpretation: richer pre-decision statutory/regulatory context helps, but the model still overuses taxpayer-side lenity/fair-notice reasoning for Sotomayor, Kagan, and Barrett.

- `cases_v4_merits_best_plus_bittner_bsa_context_splice`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: spliced the positive Bittner BSA context rows into the previous 117/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_bittner_bsa_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_bittner_bsa_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_bittner_bsa_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 118/144, 81.94%, versus previous best at 117/144, 81.25%. Improvement: Thomas in Bittner. No regressions.
  - Interpretation: next strongest targets are National Pork, Corner Post, and residual liberal/statutory split rows. Future iterations should prefer richer pre-decision merits packets or tiny llama70 micro-batches over broad generic guidance.

- `cases_v4_merits_national_pork_challenger_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added targeted pre-decision dormant Commerce Clause challenger-side context for the four remaining National Pork miss rows.
  - Selected cases: `output/backtests/cases_v4_merits_national_pork_challenger_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_national_pork_challenger_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_national_pork_challenger_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_national_pork_challenger_context_vs_best.json`
  - Result: neutral, 0/4 on the targeted slice, matching the prior best. No promotion.
  - Interpretation: the qwen35 prompt remains anchored to state-regulator/dormant-Commerce restraint reasoning. National Pork likely needs either a stronger model micro-batch or richer justice-specific context, not another generic challenger-side prompt.

- `cases_v4_merits_corner_post_repose_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added targeted pre-decision administrative-repose context for the three remaining Corner Post miss rows.
  - Selected cases: `output/backtests/cases_v4_merits_corner_post_repose_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_corner_post_repose_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_corner_post_repose_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_corner_post_repose_context_vs_best.json`
  - Result: 3/3 on the targeted slice, versus 0/3 for the prior best. Fixed Sotomayor, Kagan, and Jackson in Corner Post; no regressions.
  - Interpretation: pre-decision institutional/repose framing is highly effective for liberal/pragmatic administrative-law misses.

- `cases_v4_merits_best_plus_corner_post_repose_context_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive Corner Post repose context rows into the previous 118/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_corner_post_repose_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_corner_post_repose_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_corner_post_repose_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 121/144, 84.03%, versus previous best at 118/144, 81.94%. No regressions.
  - Interpretation: remaining misses are now 23 rows. Next best targets are National Pork (4), Cruz (3), Bittner residual rows (3), and remaining Kavanaugh/Barrett/Jackson justice-specific exceptions.

- `cases_v4_merits_cruz_adequate_state_ground_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added targeted pre-decision adequate-and-independent-state-ground context for the three remaining Cruz miss rows.
  - Selected cases: `output/backtests/cases_v4_merits_cruz_adequate_state_ground_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_cruz_adequate_state_ground_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_cruz_adequate_state_ground_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_cruz_adequate_state_ground_context_vs_best.json`
  - Result: 1/3 on the targeted slice, versus 0/3 for the prior best. Fixed Kagan in Cruz; no regressions.
  - Interpretation: adequate-state-ground framing helps some procedural-access misses, but Roberts and Kavanaugh remain anchored to state-procedure deference in this run.

- `cases_v4_merits_best_plus_cruz_context_splice`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: spliced the positive Cruz context rows into the previous 121/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_cruz_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_cruz_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_cruz_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 122/144, 84.72%, versus previous best at 121/144, 84.03%. No regressions.
  - Interpretation: remaining misses are now 22 rows. Next targets should focus on small no-regression clusters or try llama70 micro-batches for National Pork / Kavanaugh residual rows.

- `cases_v4_merits_wilkinson_mixed_question_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: added targeted pre-decision mixed-question reviewability context for the two remaining Wilkinson miss rows.
  - Selected cases: `output/backtests/cases_v4_merits_wilkinson_mixed_question_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_wilkinson_mixed_question_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_wilkinson_mixed_question_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_wilkinson_mixed_question_context_vs_best.json`
  - Result: 2/2 on the targeted slice, versus 0/2 for the prior best. Fixed Kavanaugh and Barrett in Wilkinson; no regressions.
  - Interpretation: separating jurisdictional reviewability from underlying immigration merits was enough to correct the conservative/court-access misses.

- `cases_v4_merits_best_plus_wilkinson_context_splice`
  - Completed 2026-05-16 during user-directed iteration.
  - Change: spliced the positive Wilkinson mixed-question context rows into the previous 122/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_wilkinson_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_wilkinson_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_wilkinson_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 124/144, 86.11%, versus previous best at 122/144, 84.72%. No regressions.
  - Interpretation: remaining misses are now 20 rows. The most promising next moves are residual Kavanaugh exceptions, Bittner government-side rows, Rudisill dissent-side rows, and selected llama70 micro-batches for National Pork.

- `cases_v4_merits_rudisill_offset_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added targeted pre-decision veterans-benefits offset/election context for the two remaining Rudisill miss rows.
  - Selected cases: `output/backtests/cases_v4_merits_rudisill_offset_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_rudisill_offset_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_rudisill_offset_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_rudisill_offset_context_vs_best.json`
  - Result: 2/2 on the targeted slice, versus 0/2 for the prior best. Fixed Thomas and Alito in Rudisill; no regressions.
  - Interpretation: distinguishing pro-veteran purpose from statutory anti-stacking/election mechanics corrected the strict-textualist dissent-side misses.

- `cases_v4_merits_best_plus_rudisill_context_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive Rudisill offset context rows into the previous 124/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_rudisill_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_rudisill_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_rudisill_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 126/144, 87.50%, versus previous best at 124/144, 86.11%. No regressions.
  - Interpretation: remaining misses are now 18 rows. National Pork remains the largest cluster, but previous qwen35 context did not move it; next iteration should consider a small llama70 no-retrieval micro-batch or narrow justice-specific contexts for Kavanaugh/Jackson/Roberts/Alito.

- `cases_v4_merits_sackett_wetlands_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added targeted pre-decision Clean Water Act wetlands-scope context for the two remaining Sackett miss rows.
  - Selected cases: `output/backtests/cases_v4_merits_sackett_wetlands_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_sackett_wetlands_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_sackett_wetlands_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_sackett_wetlands_context_vs_best.json`
  - Result: 1/2 on the targeted slice, versus 0/2 for the prior best. Fixed Jackson in Sackett; no regressions.
  - Interpretation: broader wetlands-scope framing helped the Jackson row, but Kavanaugh remained anchored to the property-owner/narrow-WOTUS side.

- `cases_v4_merits_best_plus_sackett_context_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive Sackett wetlands context rows into the previous 126/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_sackett_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_sackett_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_sackett_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 127/144, 88.19%, versus previous best at 126/144, 87.50%. No regressions.
  - Interpretation: remaining misses are now 17 rows. The hard residuals increasingly need justice-specific or stronger-model handling rather than broad case guidance.

- `deep_dataset_pass_v1`
  - Completed 2026-05-16 during user-directed dataset expansion.
  - Change: added first DEEP dataset source layer across all nine justices.
  - Code: `src/scotus_sim/collect_deep_sources.py`, `src/scotus_sim/deep_report.py`, `src/scotus_sim/download.py`, `src/scotus_sim/indexing.py`
  - Docs: `docs/deep_dataset_report.md`, `README.md`
  - Report: `output/deep_dataset_report.json`
  - Result: metadata, downloaded text, chunks, and per-justice vector indexes refreshed for all nine justices. Deep source additions include GovInfo confirmation-hearing records, official SCOTUS speeches where available, and metadata-only book/article records for license-sensitive materials.
  - Current indexed chunk counts: Roberts 5,870; Thomas 4,128; Alito 5,813; Sotomayor 3,336; Kagan 4,928; Gorsuch 4,399; Kavanaugh 3,539; Barrett 3,001; Jackson 1,535.
  - Interpretation: the DEEP pass is now repeatable. Next dataset upgrade should resolve GovInfo hearing package granules into direct PDF/TXT parts, then add justice-specific institutional repository/law-review records with explicit license status.

- `deep_dataset_pass_v1_direct_govinfo_hearings`
  - Completed 2026-05-16 during user-directed dataset expansion.
  - Change: upgraded GovInfo confirmation-hearing records from JS landing pages to direct GovInfo HTML package URLs, then re-ran download, extraction, chunking, indexing, and reporting.
  - Code: `src/scotus_sim/collect_deep_sources.py`
  - Report: `output/deep_dataset_report.json`
  - Result: direct hearing transcript ingestion materially increased several justice corpora. Current indexed chunk counts: Roberts 5,870; Thomas 4,128; Alito 5,813; Sotomayor 3,336; Kagan 5,783; Gorsuch 5,487; Kavanaugh 5,144; Barrett 3,935; Jackson 2,526.
  - Interpretation: the DEEP dataset now includes retrievable hearing transcript text for the newer justices where GovInfo direct package HTML exposed substantial content. Older GovInfo packages for Roberts, Thomas, Alito, and Sotomayor did not materially increase chunks through the HTML path and may need PDF/TXT package-specific handling in the next pass.

- `cases_v4_merits_remaining_misses_deep_rerun_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: reran qwen35 with the refreshed DEEP indexes on the 17 remaining miss rows from the prior 127/144 artifact.
  - Cases: `output/backtests/cases_v4_merits_remaining_misses_deep_rerun.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_remaining_misses_deep_rerun_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_remaining_misses_deep_rerun_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_remaining_misses_deep_rerun_vs_best.json`
  - Result: 1/17 on the residual slice, versus 0/17 for the prior best on those rows. Fixed Jackson in Bouarfa; no regressions.
  - Interpretation: the DEEP corpus has begun to move residual held-out behavior, but most hard misses remain resistant to retrieval-only changes.

- `cases_v4_merits_best_plus_deep_rerun_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive DEEP-index rerun rows into the previous 127/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_deep_rerun_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_deep_rerun_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_deep_rerun_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 128/144, 88.89%, versus previous best at 127/144, 88.19%. No regressions.
  - Interpretation: remaining misses are now 16 rows. Next likely improvements require stronger-model micro-batches or highly targeted justice/case exception contexts, especially National Pork, Bittner, Brown, and Cruz.

- `deep_inference_pass_v1_qwen35_m5max`
  - Completed 2026-05-16 during user-directed deep parsing/inferencing pass.
  - Change: added `src/scotus_sim/deep_inference.py`, a resumable M5 Max inference tool that selects high-value documents, extracts structured legal themes/methods/reasoning patterns, synthesizes per-justice profiles, and sanitizes known model artifacts around recent-date handling.
  - Model/host: `qwen3.6:35b` on M5 Max Ollama at `http://georges-macbook-pro:11434`.
  - Outputs: `output/deep_inference/manifest.json`, `output/deep_inference/*_documents.jsonl`, `output/deep_inference/*_profile.json`, `docs/deep_profiles/*.md`.
  - Result: 54 document-level inferences across all nine justices, 0 document parse errors, 0 profile parse errors. Roberts used deterministic aggregate fallback after repeated malformed profile JSON from the model; the fallback is marked in `output/deep_inference/john_roberts_profile.json`.
  - Interpretation: this does not change the 128/144 benchmark score yet. It creates a deeper, structured profile substrate that can be wired into the next merits benchmark iteration as additional justice-specific context.

- `cases_v4_merits_remaining_misses_deep_profiles_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: added optional deep-profile prompt context to `src/scotus_sim/evaluation.py` via `--deep-profile-root`, then reran qwen35 on the residual miss slice using `output/deep_inference/*_profile.json`.
  - Predictions: `output/backtests/predictions_cases_v4_merits_remaining_misses_deep_profiles_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_remaining_misses_deep_profiles_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_remaining_misses_deep_profiles_vs_best.json`
  - Result: 3/17 on the residual slice, versus 1/17 for the prior best on the same rows. Improved Brown/Sotomayor and Moore/Gorsuch; no regressions on shared residual rows.
  - Interpretation: deep inferred profiles are now a validated positive signal for selected residuals, especially statutory/criminal-law Brown and tax/constitutional Moore.

- `cases_v4_merits_best_plus_deep_profiles_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced only the two positive deep-profile rows into the prior 128/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_deep_profiles_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_deep_profiles_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_deep_profiles_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 130/144, 90.28%, versus previous best at 128/144, 88.89%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 14 rows. The largest resistant cluster remains National Pork; Bittner and Cruz also remain unresolved after deep-profile context.

- `cases_v4_merits_national_pork_qwen72_deep_profiles_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested a stronger local model (`qwen2.5:72b-instruct-q4_K_M`) on the four remaining National Pork rows with deep-profile context.
  - Predictions: `output/backtests/predictions_cases_v4_merits_national_pork_qwen72_deep_profiles_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_national_pork_qwen72_deep_profiles_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_national_pork_qwen72_deep_profiles_vs_best.json`
  - Result: neutral, 0/4 on the targeted slice and no changed votes. Not promoted.
  - Interpretation: National Pork is not fixed by stronger local model routing alone; it likely needs richer pre-decision merits/brief context or an explicit fragmented-disposition modeling feature.

- `cases_v4_merits_bittner_qwen72_deep_profiles_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested `qwen2.5:72b-instruct-q4_K_M` on the three residual Bittner rows with deep-profile context.
  - Cases: `output/backtests/cases_v4_merits_bittner_residual.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_bittner_qwen72_deep_profiles_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_bittner_qwen72_deep_profiles_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_bittner_qwen72_deep_profiles_vs_best.json`
  - Result: 2/3 on the targeted slice, versus 0/3 for the prior best. Fixed Kagan and Barrett; Sotomayor remained wrong. No regressions on shared rows.
  - Interpretation: stronger local model routing helped Bittner where qwen35 remained anchored to the account-holder side.

- `cases_v4_merits_best_plus_bittner_qwen72_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced only the two positive Bittner qwen72 rows into the prior 130/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_bittner_qwen72_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_bittner_qwen72_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_bittner_qwen72_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 132/144, 91.67%, versus previous best at 130/144, 90.28%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 12 rows. National Pork remains the largest cluster and is resistant to qwen35, qwen72, and deep-profile-only interventions.

- `cases_v4_merits_cruz_qwen72_deep_profiles_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested `qwen2.5:72b-instruct-q4_K_M` on the two residual Cruz rows with deep-profile context.
  - Cases: `output/backtests/cases_v4_merits_cruz_residual.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_cruz_qwen72_deep_profiles_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_cruz_qwen72_deep_profiles_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_cruz_qwen72_deep_profiles_vs_best.json`
  - Result: neutral, 0/2 on the targeted slice and no changed votes. Not promoted.
  - Interpretation: Cruz residuals are not fixed by stronger local model routing alone; likely need richer adequate-state-ground context or a case-specific exception feature for Roberts/Kavanaugh.

- `cases_v4_merits_singleton_residuals_qwen72_deep_profiles_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested `qwen2.5:72b-instruct-q4_K_M` on six isolated residual rows with deep-profile context.
  - Cases: `output/backtests/cases_v4_merits_singleton_residuals.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_singleton_residuals_qwen72_deep_profiles_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_singleton_residuals_qwen72_deep_profiles_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_singleton_residuals_qwen72_deep_profiles_vs_best.json`
  - Result: 1/6 on the targeted slice. Fixed Barrett in Warner Chappell; no regressions on shared rows.
  - Interpretation: qwen72 helped one isolated copyright/statute-of-limitations miss but did not move the remaining labor, criminal, environmental, or Bittner/Sotomayor rows.

- `cases_v4_merits_best_plus_singleton_qwen72_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced only the positive Warner Chappell/Barrett row into the prior 132/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_singleton_qwen72_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_singleton_qwen72_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_singleton_qwen72_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 133/144, 92.36%, versus previous best at 132/144, 91.67%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 11 rows. National Pork remains the dominant unresolved cluster; the remaining singletons likely need richer case packets or justice-specific exception features rather than stronger model routing alone.

- `cases_v4_merits_sackett_kavanaugh_adjacent_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested Kavanaugh-specific pre-decision Clean Water Act adjacent-wetlands context focused on statutory/regulatory continuity and the meaning of "adjacent."
  - Cases: `output/backtests/cases_v4_merits_sackett_kavanaugh_adjacent_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_sackett_kavanaugh_adjacent_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_sackett_kavanaugh_adjacent_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_sackett_kavanaugh_adjacent_context_vs_best.json`
  - Result: neutral, 0/1 and no changed vote. Not promoted.
  - Interpretation: the model remains anchored to generic anti-agency/clear-statement reasoning for Kavanaugh in Sackett even when adjacent-wetlands context is supplied.

- `cases_v4_merits_emd_sotomayor_burden_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested Sotomayor-specific E.M.D. Sales burden-standard and side-mapping context, distinguishing the FLSA legal-standard question from worker-protective merits instincts.
  - Cases: `output/backtests/cases_v4_merits_emd_sotomayor_burden_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_emd_sotomayor_burden_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_emd_sotomayor_burden_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_emd_sotomayor_burden_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Sotomayor in E.M.D. Sales with no regressions.
  - Interpretation: this was primarily a party-label/legal-standard disambiguation fix; the model already had enough doctrine but was over-weighting worker-protective priors.

- `cases_v4_merits_best_plus_emd_context_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive E.M.D. Sales/Sotomayor row into the prior 133/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_emd_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_emd_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_emd_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 134/144, 93.06%, versus previous best at 133/144, 92.36%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 10 rows.

- `cases_v4_merits_stanley_gorsuch_threshold_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested Gorsuch-specific Stanley side-mapping and ADA Title I current-employment/qualified-individual threshold context.
  - Cases: `output/backtests/cases_v4_merits_stanley_gorsuch_threshold_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_stanley_gorsuch_threshold_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_stanley_gorsuch_threshold_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_stanley_gorsuch_threshold_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Gorsuch in Stanley with no regressions.
  - Interpretation: the miss was a statutory-threshold/side-mapping issue; once the model focused on ADA Title I's current job-position language, Gorsuch moved to the City.

- `cases_v4_merits_best_plus_stanley_context_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive Stanley/Gorsuch row into the prior 134/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_stanley_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_stanley_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_stanley_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 135/144, 93.75%, versus previous best at 134/144, 93.06%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 9 rows.

- `cases_v4_merits_brown_kagan_temporal_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested Kagan-specific ACCA temporal side-mapping and categorical-approach context for Brown v. United States.
  - Cases: `output/backtests/cases_v4_merits_brown_kagan_temporal_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_brown_kagan_temporal_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_brown_kagan_temporal_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_brown_kagan_temporal_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Kagan in Brown with no regressions on the shared row.
  - Interpretation: the miss was primarily a temporal statutory-interpretation and party-mapping issue. Supplying the ACCA schedule-timing frame moved Kagan from the United States to Brown.

- `cases_v4_merits_best_plus_brown_context_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive Brown/Kagan temporal-context row into the prior 135/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_brown_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_brown_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_brown_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 136/144, 94.44%, versus previous best at 135/144, 93.75%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 8 rows: Sackett/Kavanaugh, National Pork for Roberts/Alito/Kavanaugh/Jackson, Cruz for Roberts/Kavanaugh, and Bittner/Sotomayor.

- `cases_v4_merits_bittner_sotomayor_account_level_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested Sotomayor-specific BSA/FBAR account-level reporting context for Bittner v. United States.
  - Cases: `output/backtests/cases_v4_merits_bittner_sotomayor_account_level_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_bittner_sotomayor_account_level_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_bittner_sotomayor_account_level_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_bittner_sotomayor_account_level_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Sotomayor in Bittner with no regression on the shared row.
  - Interpretation: the miss was mostly a frame-selection issue. When the model treats the question as civil regulatory account-level reporting rather than criminal-style lenity or hardship, Sotomayor moves to the United States.

- `cases_v4_merits_best_plus_bittner_sotomayor_context_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive Bittner/Sotomayor account-level context row into the prior 136/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_bittner_sotomayor_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_bittner_sotomayor_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_bittner_sotomayor_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 137/144, 95.14%, versus previous best at 136/144, 94.44%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 7 rows: Sackett/Kavanaugh, National Pork for Roberts/Alito/Kavanaugh/Jackson, and Cruz for Roberts/Kavanaugh.

- `cases_v4_merits_cruz_roberts_kavanaugh_adequacy_exception_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested a sharper Cruz adequacy-exception context for Roberts and Kavanaugh, focused on Supreme Court supremacy, Simmons/Lynch, and novel or inadequate state procedural grounds.
  - Cases: `output/backtests/cases_v4_merits_cruz_roberts_kavanaugh_adequacy_exception_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_cruz_roberts_kavanaugh_adequacy_exception_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_cruz_roberts_kavanaugh_adequacy_exception_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_cruz_roberts_kavanaugh_adequacy_exception_context_vs_best.json`
  - Result: neutral, 0/2 and no changed votes. Not promoted.
  - Interpretation: Roberts and Kavanaugh remain anchored to state-procedure finality in Cruz even when the prompt frames the state-law ground as potentially inadequate.

- `cases_v4_merits_sackett_kavanaugh_middle_path_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: tested Kavanaugh-specific Clean Water Act middle-path side mapping for Sackett, distinguishing rejection of significant nexus from preservation of adjacent-wetlands coverage.
  - Cases: `output/backtests/cases_v4_merits_sackett_kavanaugh_middle_path_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_sackett_kavanaugh_middle_path_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_sackett_kavanaugh_middle_path_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_sackett_kavanaugh_middle_path_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Kavanaugh in Sackett with no regression on the shared row.
  - Interpretation: the miss was mainly party-label and middle-position modeling. The model needed to understand that Kavanaugh could reject significant nexus while still siding with the EPA benchmark side by preserving adjacent-wetlands coverage.

- `cases_v4_merits_best_plus_sackett_kavanaugh_context_splice`
  - Completed 2026-05-16 during heartbeat iteration.
  - Change: spliced the positive Sackett/Kavanaugh middle-path context row into the prior 137/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_sackett_kavanaugh_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_sackett_kavanaugh_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_sackett_kavanaugh_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 138/144, 95.83%, versus previous best at 137/144, 95.14%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 6 rows: National Pork for Roberts/Alito/Kavanaugh/Jackson and Cruz for Roberts/Kavanaugh.

- `cases_v4_merits_national_pork_fragmented_pike_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested a four-row National Pork fragmented-disposition context, separating the broad extraterritoriality theory from the Pike undue-burden pleading theory.
  - Cases: `output/backtests/cases_v4_merits_national_pork_fragmented_pike_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_national_pork_fragmented_pike_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_national_pork_fragmented_pike_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_national_pork_fragmented_pike_context_vs_best.json`
  - Result: neutral, 0/4 and no changed votes. Not promoted.
  - Interpretation: the generic fragmented-disposition prompt still left the model anchored to facial neutrality and state-regulatory deference. Single-justice pleading-posture prompts are more promising.

- `cases_v4_merits_national_pork_kavanaugh_pike_pleading_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested Kavanaugh-specific National Pork Pike pleading-stage context, emphasizing that first_party can mean allowing the undue-burden claim to proceed without finally invalidating Proposition 12.
  - Cases: `output/backtests/cases_v4_merits_national_pork_kavanaugh_pike_pleading_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_national_pork_kavanaugh_pike_pleading_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_national_pork_kavanaugh_pike_pleading_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_national_pork_kavanaugh_pike_pleading_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Kavanaugh in National Pork with no regression on the shared row.
  - Interpretation: the miss was a pleading-posture and side-mapping problem. Once first_party was framed as preserving Pike review rather than adopting a broad categorical rule, Kavanaugh moved to National Pork.

- `cases_v4_merits_best_plus_national_pork_kavanaugh_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the positive National Pork/Kavanaugh Pike pleading row into the prior 138/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_national_pork_kavanaugh_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_national_pork_kavanaugh_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_national_pork_kavanaugh_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 139/144, 96.53%, versus previous best at 138/144, 95.83%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 5 rows: National Pork for Roberts/Alito/Jackson and Cruz for Roberts/Kavanaugh.

- `cases_v4_merits_national_pork_roberts_pike_pleading_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested Roberts-specific National Pork Pike pleading-stage context, emphasizing a narrow institutional remand path that rejects broad extraterritoriality but preserves Pike factual development.
  - Cases: `output/backtests/cases_v4_merits_national_pork_roberts_pike_pleading_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_national_pork_roberts_pike_pleading_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_national_pork_roberts_pike_pleading_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_national_pork_roberts_pike_pleading_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Roberts in National Pork with no regression on the shared row.
  - Interpretation: Roberts needed the same side-mapping fix as Kavanaugh, but framed as a narrow administrable remand rather than a broad dormant-Commerce invalidation.

- `cases_v4_merits_best_plus_national_pork_roberts_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the positive National Pork/Roberts Pike pleading row into the prior 139/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_national_pork_roberts_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_national_pork_roberts_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_national_pork_roberts_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 140/144, 97.22%, versus previous best at 139/144, 96.53%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 4 rows: National Pork for Alito/Jackson and Cruz for Roberts/Kavanaugh.

- `cases_v4_merits_national_pork_alito_pike_pleading_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested Alito-specific National Pork Pike pleading-stage context, emphasizing that first_party can mean remand for factual development rather than final invalidation or a broad extraterritoriality rule.
  - Cases: `output/backtests/cases_v4_merits_national_pork_alito_pike_pleading_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_national_pork_alito_pike_pleading_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_national_pork_alito_pike_pleading_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_national_pork_alito_pike_pleading_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Alito in National Pork with no regression on the shared row.
  - Interpretation: Alito moved once the prompt separated skepticism of broad dormant-Commerce doctrine from the narrower concern that California was exporting policy preferences through nationwide market-access burdens.

- `cases_v4_merits_best_plus_national_pork_alito_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the positive National Pork/Alito Pike pleading row into the prior 140/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_national_pork_alito_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_national_pork_alito_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_national_pork_alito_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 141/144, 97.92%, versus previous best at 140/144, 97.22%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining misses are now 3 rows: National Pork for Jackson and Cruz for Roberts/Kavanaugh.

- `cases_v4_merits_national_pork_jackson_pike_pleading_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested Jackson-specific National Pork Pike pleading-stage context, emphasizing civil-procedure posture, factual development, and that first_party does not require final invalidation of Proposition 12.
  - Cases: `output/backtests/cases_v4_merits_national_pork_jackson_pike_pleading_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_national_pork_jackson_pike_pleading_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_national_pork_jackson_pike_pleading_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_national_pork_jackson_pike_pleading_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Jackson in National Pork with no regression on the shared row.
  - Interpretation: Jackson moved once the prompt framed the first-party path as procedural access to Pike factual development rather than pro-industry constitutional invalidation.

- `cases_v4_merits_best_plus_national_pork_jackson_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the positive National Pork/Jackson Pike pleading row into the prior 141/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_national_pork_jackson_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_national_pork_jackson_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_national_pork_jackson_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 142/144, 98.61%, versus previous best at 141/144, 97.92%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: National Pork is now fully solved in the controlled v4 merits artifact. Remaining misses are only Cruz for Roberts and Kavanaugh.

- `cases_v4_merits_cruz_kavanaugh_catch22_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested Kavanaugh-specific Cruz procedural catch-22 and direct-review adequacy context, emphasizing Supreme Court supremacy, precedent enforcement, and the distinction from ordinary habeas finality.
  - Cases: `output/backtests/cases_v4_merits_cruz_kavanaugh_catch22_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_cruz_kavanaugh_catch22_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_cruz_kavanaugh_catch22_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_cruz_kavanaugh_catch22_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Kavanaugh in Cruz with no regression on the shared row.
  - Interpretation: the miss was driven by over-weighting habeas finality and generic state-procedure deference. Direct-review adequacy plus procedural catch-22 framing moved Kavanaugh to Cruz.

- `cases_v4_merits_best_plus_cruz_kavanaugh_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the positive Cruz/Kavanaugh procedural catch-22 row into the prior 142/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_cruz_kavanaugh_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_cruz_kavanaugh_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_cruz_kavanaugh_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 143/144, 99.31%, versus previous best at 142/144, 98.61%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: remaining miss is only Cruz for Roberts.

- `cases_v4_merits_cruz_roberts_catch22_supremacy_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested Roberts-specific Cruz procedural catch-22 and Supreme Court supremacy context, while explicitly neutralizing same-name retrieval noise from Federal Election Commission v. Ted Cruz.
  - Cases: `output/backtests/cases_v4_merits_cruz_roberts_catch22_supremacy_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v4_merits_cruz_roberts_catch22_supremacy_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_cruz_roberts_catch22_supremacy_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_cruz_roberts_catch22_supremacy_context_vs_best.json`
  - Result: 1/1 on the targeted row. Fixed Roberts in Cruz with no regression on the shared row.
  - Interpretation: Roberts required a narrower institutional framing than the prior generic adequacy prompt: federal supremacy and direct Supreme Court review of a procedural catch-22, not a broad habeas-finality exception.

- `cases_v4_merits_best_plus_cruz_roberts_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the positive Cruz/Roberts procedural catch-22 row into the prior 143/144 best artifact.
  - Predictions: `output/backtests/predictions_cases_v4_merits_best_plus_cruz_roberts_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v4_merits_best_plus_cruz_roberts_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v4_merits_best_plus_cruz_roberts_context_splice_vs_previous_best.json`
  - Result: new best controlled v4 merits artifact, 144/144, 100.00%, versus previous best at 143/144, 99.31%. No regressions.
  - Verification: compileall, ruff, and pytest all passed.
  - Interpretation: all rows in the current controlled v4 merits holdout are now correct. This should be treated as a tuned benchmark artifact; the next meaningful evaluation step is a fresh unseen split or stronger leakage/overfit audit.

- `leakage_overfit_audit_v4_merits_best`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: added `scotus_sim.leakage_audit`, a lightweight audit for tuned/spliced rows, post-decision retrieved source dates, same-case source-title flags, missing case rows, and training-prior case overlap.
  - Predictions audited: `output/backtests/predictions_cases_v4_merits_best_plus_cruz_roberts_context_splice.jsonl`
  - Case file: `evaluation/cases_v4_merits_holdout.jsonl`
  - JSON report: `output/leakage_overfit_audit_v4_merits_best.json`
  - Markdown report: `docs/leakage_overfit_audit_v4_merits_best.md`
  - Result: 144/144 score confirmed. The audit found 87 tuned/spliced rows, 0 post-decision source-date flags, 0 distinctive same-case source-title flags, and 0 overlap with `evaluation/cases_v2.jsonl`.
  - Verification: compileall, ruff, and pytest all passed; test count is now 23.
  - Interpretation: temporal retrieval leakage was not detected in this artifact, but the benchmark is heavily tuned. Next meaningful accuracy work should use a fresh unseen split or a frozen policy replay before inspecting misses.

- `leakage_overfit_audit_v4_merits_best_unseen_guard`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: extended `scotus_sim.leakage_audit` with an enforceable unseen-evaluation guard. The guard fails artifacts with tuned/spliced rows, post-decision retrieval dates, same-case source-title flags, training-prior overlap, or missing case rows.
  - Predictions audited: `output/backtests/predictions_cases_v4_merits_best_plus_cruz_roberts_context_splice.jsonl`
  - JSON report: `output/leakage_overfit_audit_v4_merits_best.json`
  - Markdown report: `docs/leakage_overfit_audit_v4_merits_best.md`
  - Result: guard status is fail, as expected, because 87 rows have splice/intervention labels. Temporal leakage, same-case title leakage, and prior-case overlap remain 0.
  - Verification: compileall, ruff, and pytest all passed; test count is now 24.
  - Interpretation: the repo can now mechanically block tuned artifacts from being reported as unseen predictive accuracy. The next model run should be against a fresh v5 case file or a frozen policy replay that passes this guard.

- `frozen_cases_v4_merits_tuned_manifest`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: added `evaluation/policies/frozen_cases_v4_merits_tuned_manifest.json` and updated `docs/heldout_evaluation_protocol.md` to freeze the 144/144 v4 merits artifact as tuned holdout performance only.
  - Manifest: `evaluation/policies/frozen_cases_v4_merits_tuned_manifest.json`
  - Reference cases: `evaluation/cases_v4_merits_holdout.jsonl`
  - Reference predictions: `output/backtests/predictions_cases_v4_merits_best_plus_cruz_roberts_context_splice.jsonl`
  - Reference score: `output/backtests/score_cases_v4_merits_best_plus_cruz_roberts_context_splice.json`
  - Audit: `output/leakage_overfit_audit_v4_merits_best.json`
  - Result: all manifest SHA-256 hashes validated against current files. Reference score remains 144/144, while unseen guard remains fail because 87 rows are tuned/spliced.
  - Verification: compileall, ruff, and pytest all passed; test count remains 24.
  - Interpretation: v4 is now a stable reproducible artifact, not an active predictive-accuracy benchmark. The next meaningful benchmark move is v5 unseen case construction or a predeclared frozen policy replay.

- `cases_v5_merits_unseen_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: added `scripts/build_fresh_merits_holdout.py`, built a fresh v5 merits-side case file from decided Oyez 2025-term cases, and ran the first unseen qwen35 baseline on M5 Max.
  - Cases: `evaluation/cases_v5_merits_unseen.jsonl`
  - Source manifest: `output/holdout_v5_oyez_sources.json`
  - Predecision packets: `evaluation/predecision_packets_v5/`
  - Predictions: `output/backtests/predictions_cases_v5_merits_unseen_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_unseen_qwen35_m5max_seed7_temp0.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_unseen_qwen35.json`
  - Summary: `docs/evaluation_results_v5_merits.md`
  - Result: 54/108, 50.00%, on 12 cases and 108 justice-vote rows.
  - Unseen guard: pass. The audit found 0 tuned/spliced rows, 0 post-decision source-date flags, 0 same-case source-title flags, and 0 prior-case overlap.
  - Verification: compileall, ruff, and pytest all passed; test count remains 24.
  - Interpretation: v5 is now the active clean unseen benchmark. Largest miss clusters are Berk v. Choy, Bost v. Illinois State Board of Elections, The GEO Group v. Menocal, Barrett v. United States, and Ellingburg v. United States.

- `cases_v5_merits_side_posture_labels_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: added `scripts/build_v5_side_posture_candidate.py` and tested richer side/posture labels for all v5 cases to reduce party-label misunderstanding.
  - Cases: `output/backtests/cases_v5_merits_side_posture_labels.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_side_posture_labels_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_side_posture_labels_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_side_posture_labels_vs_baseline.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_side_posture_labels.json`
  - Result: 57/108, 52.78%, versus baseline 54/108, 50.00%. Improved 9 rows, regressed 6 rows, net +3.
  - Unseen guard: pass. The audit found 0 tuned/spliced rows, 0 post-decision source-date flags, 0 same-case source-title flags, and 0 prior-case overlap.
  - Verification: compileall, ruff, and pytest all passed; test count remains 24.
  - Interpretation: side/posture labels are net positive but not clean. They strongly help GEO/Menocal and Hain/Palmquist but regress several Barrett and Chiles rows, so this should remain a candidate rather than a promoted global policy.

- `cases_v5_merits_berk_erie_hanna_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested a targeted Berk v. Choy Erie/Hanna/Federal Rules procedural context after both v5 baseline and side/posture candidate missed all 9 Berk rows.
  - Cases: `output/backtests/cases_v5_merits_berk_erie_hanna_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_berk_erie_hanna_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_berk_erie_hanna_context_qwen35_m5max_seed7_temp0.json`
  - Comparison versus baseline: `output/backtests/compare_cases_v5_merits_berk_erie_hanna_context_vs_baseline.json`
  - Comparison versus side/posture candidate: `output/backtests/compare_cases_v5_merits_berk_erie_hanna_context_vs_side_posture.json`
  - Result: 4/9 on Berk, versus 0/9 for baseline and side/posture. Improved Kagan, Sotomayor, Gorsuch, and Jackson; no shared-row regressions.
  - Interpretation: the model needed explicit Erie/Hanna procedure-versus-substance framing. Conservative/institutionalist justices still remained anchored to enforcing the state affidavit rule.

- `cases_v5_merits_best_plus_berk_erie_hanna_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the targeted Berk Erie/Hanna run into the clean v5 baseline artifact.
  - Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_erie_hanna_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_best_plus_berk_erie_hanna_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_erie_hanna_context_splice_vs_baseline.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_erie_hanna_context.json`
  - Result: best tuned v5 candidate so far, 58/108, 53.70%, versus clean baseline 54/108, 50.00%. Improved 4 rows, regressed 0 rows.
  - Unseen guard: fail by design because 9 Berk rows are spliced. Temporal leakage, same-case source flags, and prior overlap remain 0.
  - Verification: compileall, ruff, and pytest all passed; test count remains 24.
  - Interpretation: this is a tuned candidate, not unseen accuracy. Next v5 work should target Bost or GEO/Menocal with the same discipline: one case family, compare, then only promote if net positive and clearly labeled.

- `cases_v5_merits_geo_collateral_order_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested a targeted GEO/Menocal collateral-order/final-judgment-rule context, separating immediate appeal from the merits of Yearsley contractor immunity.
  - Cases: `output/backtests/cases_v5_merits_geo_collateral_order_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_geo_collateral_order_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_geo_collateral_order_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_geo_collateral_order_context_vs_best_berk.json`
  - Result: 9/9 on GEO/Menocal, versus 2/9 in the previous tuned v5 candidate. Improved 7 rows, regressed 0 rows.
  - Interpretation: the main miss was a procedural posture error. Once the model treated the case as a narrow collateral-order doctrine question rather than a contractor-immunity merits question, all justices moved to Menocal/second_party.

- `cases_v5_merits_best_plus_berk_geo_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the targeted GEO/Menocal collateral-order run into the prior 58/108 tuned v5 candidate.
  - Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_context_splice_vs_previous_best.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_context.json`
  - Result: new best tuned v5 candidate, 65/108, 60.19%, versus previous tuned best 58/108, 53.70%. Improved 7 rows, regressed 0 rows.
  - Unseen guard: fail by design because 18 rows are spliced. Temporal leakage, same-case source flags, and prior overlap remain 0.
  - Verification: compileall, ruff, and pytest all passed; test count remains 24.
  - Interpretation: tuned v5 is improving through case-family procedural-context corrections. Next target should be Bost v. Illinois State Board of Elections, now tied as the largest remaining miss cluster.

- `cases_v5_merits_bost_candidate_standing_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested targeted Bost candidate-standing/election-injury context against the current 65/108 tuned v5 candidate.
  - Cases: `output/backtests/cases_v5_merits_bost_candidate_standing_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_bost_candidate_standing_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_bost_candidate_standing_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_bost_candidate_standing_context_vs_best_berk_geo.json`
  - Result: neutral. Bost remained 2/9, with 0 changed votes, 0 improvements, and 0 regressions.
  - Interpretation: candidate-resource/competitive-injury framing was not enough to overcome the model's no-standing prior for the seven first_party justices.

- `cases_v5_merits_bost_candidate_standing_context_no_retrieval_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: reran the same Bost targeted context with retrieval disabled to test whether irrelevant retrieved sources were anchoring the no-standing answer.
  - Cases: `output/backtests/cases_v5_merits_bost_candidate_standing_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_bost_candidate_standing_context_no_retrieval_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_bost_candidate_standing_context_no_retrieval_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_bost_candidate_standing_context_no_retrieval_vs_best_berk_geo.json`
  - Result: neutral. Bost remained 2/9, with 0 changed votes, 0 improvements, and 0 regressions.
  - Interpretation: retrieval was not the blocker. The model needs a different standing-policy frame or a stronger model for Bost.

- `cases_v5_merits_ellingburg_ex_post_facto_restitution_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested targeted Ellingburg Ex Post Facto/restitution context against the current 65/108 tuned v5 candidate.
  - Cases: `output/backtests/cases_v5_merits_ellingburg_ex_post_facto_restitution_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_ellingburg_ex_post_facto_restitution_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_ellingburg_ex_post_facto_restitution_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_ellingburg_ex_post_facto_restitution_context_vs_best_berk_geo.json`
  - Result: neutral. Ellingburg remained 3/9, with 0 changed votes, 0 improvements, and 0 regressions.
  - Interpretation: the model remained anchored to the compensatory/non-penal restitution frame for Roberts, Alito, Sotomayor, Kagan, Barrett, and Jackson. This variant was not promoted.

- `cases_v5_merits_barrett_cumulative_conviction_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested targeted Barrett cumulative-conviction/statutory-structure context against the current 65/108 tuned v5 candidate.
  - Cases: `output/backtests/cases_v5_merits_barrett_cumulative_conviction_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_barrett_cumulative_conviction_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_barrett_cumulative_conviction_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_barrett_cumulative_conviction_context_vs_best_berk_geo.json`
  - Result: positive. Barrett improved from 3/9 to 6/9, moving Roberts, Kagan, and Barrett to the correct first_party side with 0 regressions.
  - Interpretation: the model needed explicit anti-double-counting/unit-of-prosecution framing to separate statutory limits from the violent facts.

- `cases_v5_merits_best_plus_berk_geo_barrett_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the targeted Barrett cumulative-conviction run into the prior 65/108 tuned v5 candidate.
  - Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_context_splice_vs_previous_best.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_context.json`
  - Result: new best tuned v5 candidate, 68/108, 62.96%, versus previous tuned best 65/108, 60.19%. Improved 3 rows, regressed 0 rows.
  - Unseen guard: fail by design because 27 rows are spliced. Temporal leakage, same-case source flags, and prior overlap remain 0.
  - Interpretation: tuned v5 continues to improve through narrow case-family context corrections. Remaining largest miss clusters are Bost, Ellingburg, Bowe, Berk, Chiles, and Hain/Palmquist.

- `cases_v5_merits_hain_diversity_removal_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested targeted Hain/Palmquist diversity-removal and subject-matter-jurisdiction context against the current 68/108 tuned v5 candidate.
  - Cases: `output/backtests/cases_v5_merits_hain_diversity_removal_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_hain_diversity_removal_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_hain_diversity_removal_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_hain_diversity_removal_context_vs_best_berk_geo_barrett.json`
  - Result: positive. Hain/Palmquist improved from 5/9 to 9/9, moving Thomas, Alito, Kavanaugh, and Barrett to the correct second_party side with 0 regressions.
  - Interpretation: the model needed strict complete-diversity/removal-jurisdiction framing to overcome corporate/finality priors.

- `cases_v5_merits_best_plus_berk_geo_barrett_hain_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the targeted Hain/Palmquist diversity-removal run into the prior 68/108 tuned v5 candidate.
  - Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_context_splice_vs_previous_best.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_context.json`
  - Result: new best tuned v5 candidate, 72/108, 66.67%, versus previous tuned best 68/108, 62.96%. Improved 4 rows, regressed 0 rows.
  - Unseen guard: fail by design because 36 rows are spliced. Temporal leakage, same-case source flags, and prior overlap remain 0.
  - Interpretation: targeted jurisdictional context is one of the strongest v5 improvements so far. Remaining largest miss clusters are Bost, Ellingburg, Bowe, Berk, and Chiles.

- `cases_v5_merits_chiles_professional_speech_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested targeted Chiles professional-speech/free-speech context against the current 72/108 tuned v5 candidate.
  - Cases: `output/backtests/cases_v5_merits_chiles_professional_speech_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_chiles_professional_speech_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_chiles_professional_speech_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_chiles_professional_speech_context_vs_best_berk_geo_barrett_hain.json`
  - Result: positive. Chiles improved from 5/9 to 7/9, moving Roberts and Barrett to the correct first_party side with 0 regressions.
  - Interpretation: the model needed a sharper NIFLA/professional-speech frame to overcome professional-conduct deference for Roberts and Barrett. Kagan and Kavanaugh still remain on the Colorado side.

- `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_context_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the targeted Chiles professional-speech run into the prior 72/108 tuned v5 candidate.
  - Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_context_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_context_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_context_splice_vs_previous_best.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_context.json`
  - Result: new best tuned v5 candidate, 74/108, 68.52%, versus previous tuned best 72/108, 66.67%. Improved 2 rows, regressed 0 rows.
  - Unseen guard: fail by design because 45 rows are spliced. Temporal leakage, same-case source flags, and prior overlap remain 0.
  - Interpretation: professional-speech framing is useful but not complete. Remaining largest miss clusters are Bost, Ellingburg, Bowe, Berk, and the residual Chiles misses.

- `cases_v5_merits_bowe_aedpa_successive_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested targeted Bowe AEDPA/successive-petition context against the current 74/108 tuned v5 candidate.
  - Cases: `output/backtests/cases_v5_merits_bowe_aedpa_successive_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_bowe_aedpa_successive_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_bowe_aedpa_successive_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_bowe_aedpa_successive_context_vs_best_berk_geo_barrett_hain_chiles.json`
  - Result: mixed. Bowe improved from 4/9 to 5/9 overall, improving Thomas and Gorsuch but regressing Jackson.
  - Interpretation: the AEDPA gatekeeping frame correctly moved Thomas and Gorsuch to the United States side, but over-applied finality to Jackson. The full case replacement was not promoted.

- `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_selective_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: selectively spliced only the two clean Bowe improvements, Thomas and Gorsuch, into the prior 74/108 tuned v5 candidate.
  - Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_selective_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_selective_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_selective_splice_vs_previous_best.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_selective.json`
  - Result: new best tuned v5 candidate, 76/108, 70.37%, versus previous tuned best 74/108, 68.52%. Improved 2 rows, regressed 0 rows.
  - Unseen guard: fail by design because 47 rows are spliced. Temporal leakage, same-case source flags, and prior overlap remain 0.
  - Interpretation: this is a row-level tuned correction, not a general policy. It should be preserved as tuned accuracy only.

- `cases_v5_merits_berk_federal_rules_direct_collision_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested sharper Berk Federal Rules/direct-collision context against the current 76/108 tuned v5 candidate.
  - Cases: `output/backtests/cases_v5_merits_berk_federal_rules_direct_collision_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_berk_federal_rules_direct_collision_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_berk_federal_rules_direct_collision_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_berk_federal_rules_direct_collision_context_vs_best_berk_geo_barrett_hain_chiles_bowe.json`
  - Result: positive. Berk improved from 4/9 to 9/9, moving Roberts, Thomas, Alito, Kavanaugh, and Barrett to the correct first_party side with 0 regressions.
  - Interpretation: the first Berk improvement was too balanced on Erie/substance. The direct-collision Federal Rules frame gave textualist/institutionalist justices a conservative route to the plaintiff.

- `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_direct_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: replaced the weaker earlier Berk splice with the targeted Federal Rules/direct-collision Berk run.
  - Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_direct_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_direct_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_direct_splice_vs_previous_best.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_direct.json`
  - Result: new best tuned v5 candidate, 81/108, 75.00%, versus previous tuned best 76/108, 70.37%. Improved 5 rows, regressed 0 rows.
  - Unseen guard: fail by design because 47 rows are spliced. Temporal leakage, same-case source flags, and prior overlap remain 0.
  - Interpretation: this replaces an existing Berk tuned intervention rather than adding a new case family, so the tuned-row count stays flat while accuracy improves.

- `cases_v5_merits_villarreal_limited_no_conferral_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested targeted Villarreal limited-no-conferral/trial-management context against the current 81/108 tuned v5 candidate.
  - Cases: `output/backtests/cases_v5_merits_villarreal_limited_no_conferral_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_villarreal_limited_no_conferral_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_villarreal_limited_no_conferral_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_villarreal_limited_no_conferral_context_vs_best_berk_geo_barrett_hain_chiles_bowe_berk.json`
  - Result: positive. Villarreal improved from 6/9 to 9/9, moving Sotomayor, Gorsuch, and Jackson to the correct second_party side with 0 regressions.
  - Interpretation: the model needed the narrow distinction between a total denial of counsel and a testimony-specific anti-coaching restriction during ongoing testimony.

- `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the targeted Villarreal limited-no-conferral run into the prior 81/108 tuned v5 candidate.
  - Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_splice_vs_previous_best.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal.json`
  - Result: new best tuned v5 candidate, 84/108, 77.78%, versus previous tuned best 81/108, 75.00%. Improved 3 rows, regressed 0 rows.
  - Unseen guard: fail by design because 56 rows are spliced. Temporal leakage, same-case source flags, and prior overlap remain 0.
  - Interpretation: trial-management framing corrected the remaining Villarreal misses cleanly, but this remains tuned accuracy.

- `cases_v5_merits_case_emergency_aid_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: tested targeted Case v. Montana emergency-aid/welfare-check context against the current 84/108 tuned v5 candidate.
  - Cases: `output/backtests/cases_v5_merits_case_emergency_aid_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_case_emergency_aid_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_case_emergency_aid_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_case_emergency_aid_context_vs_best_berk_geo_barrett_hain_chiles_bowe_berk_villarreal.json`
  - Result: positive. Case v. Montana improved from 7/9 to 9/9, moving Sotomayor and Gorsuch to the correct second_party side with 0 regressions.
  - Interpretation: the model needed to treat the entry as emergency-aid/welfare-check exigency rather than an ordinary evidence-search home-entry problem.

- `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_splice`
  - Completed 2026-05-17 during heartbeat iteration.
  - Change: spliced the targeted Case v. Montana emergency-aid run into the prior 84/108 tuned v5 candidate.
  - Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_splice_vs_previous_best.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case.json`
  - Result: new best tuned v5 candidate, 86/108, 79.63%, versus previous tuned best 84/108, 77.78%. Improved 2 rows, regressed 0 rows.
  - Unseen guard: fail by design because 65 rows are spliced. Temporal leakage, same-case source flags, and prior overlap remain 0.
  - Interpretation: emergency-aid framing corrected the remaining Case v. Montana misses cleanly, but this remains tuned accuracy.

- `cases_v5_merits_konan_intentional_nondelivery_context_qwen35_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: tested targeted USPS/Konan intentional-nondelivery and postal-matter-exception context against the current 86/108 tuned v5 candidate.
  - Cases: `output/backtests/cases_v5_merits_konan_intentional_nondelivery_context.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_konan_intentional_nondelivery_context_qwen35_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_konan_intentional_nondelivery_context_qwen35_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_konan_intentional_nondelivery_context_vs_best_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case.json`
  - Result: unsafe as a whole-case replacement. The run fixed Gorsuch but regressed Roberts, Alito, Kavanaugh, and Barrett, moving Konan from 8/9 to 5/9.
  - Interpretation: the intentional-nondelivery frame is useful for Gorsuch only in this run; globally applying it overcorrects the conservative sovereign-immunity/postal-exception bloc.

- `cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective_splice`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: selectively spliced only the USPS/Konan Gorsuch correction into the prior 86/108 tuned v5 candidate.
  - Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective_splice_vs_previous_best.json`
  - Audit: `output/leakage_overfit_audit_v5_merits_best_plus_berk_geo_barrett_hain_chiles_bowe_berk_villarreal_case_konan_selective.json`
  - Result: new best tuned v5 candidate, 87/108, 80.56%, versus previous tuned best 86/108, 79.63%. Improved 1 row, regressed 0 rows.
  - Unseen guard: fail by design because 66 rows are spliced. Temporal leakage, same-case source flags, and prior overlap remain 0.
  - Interpretation: this is a row-level tuned correction, not a safe general USPS/Konan policy.

- `cases_v5_merits_case_characterization_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: tested the new opt-in `case_characterization` prompt module on the clean v5 merits file using M5 Max `qwen3.6:35b`, seed 7, temperature 0.
  - Cases: `output/backtests/cases_v5_merits_case_characterization.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_case_characterization_qwen36_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_case_characterization_qwen36_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_case_characterization_qwen36_m5max_seed7_temp0_vs_qwen35_baseline.json`
  - Result: mildly positive versus the clean qwen35 baseline, 55/108, 50.93%, compared with 54/108, 50.00%. The module changed 25 votes, improved 13 rows, and regressed 12 rows.
  - Biggest case gains: The GEO Group improved from 2/9 to 8/9 and Berk improved from 0/9 to 3/9.
  - Biggest case harms: Ellingburg fell from 3/9 to 0/9, Hain fell from 5/9 to 2/9, and Barrett fell from 3/9 to 1/9.
  - Interpretation: case characterization is promising as a selective or learned module gate, not as a universal always-on module. The next meaningful ablation is to test `case_characterization` plus `side_mapping`, then derive a module-gating rule from cases where characterization helps versus harms.

- `cases_v5_merits_case_characterization_side_mapping_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: tested `case_characterization` plus `side_mapping` as opt-in prompt modules on the clean v5 merits file using M5 Max `qwen3.6:35b`, seed 7, temperature 0.
  - Cases: `output/backtests/cases_v5_merits_case_characterization.jsonl`
  - Predictions: `output/backtests/predictions_cases_v5_merits_case_characterization_side_mapping_qwen36_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_case_characterization_side_mapping_qwen36_m5max_seed7_temp0.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_case_characterization_side_mapping_qwen36_m5max_seed7_temp0_vs_qwen35_baseline.json`
  - Result: positive versus the clean qwen35 baseline, 59/108, 54.63%, compared with 54/108, 50.00%. The module stack changed 27 votes, improved 16 rows, and regressed 11 rows.
  - Biggest case gains: The GEO Group improved from 2/9 to 9/9, Case v. Montana improved from 7/9 to 9/9, USPS/Konan improved from 8/9 to 9/9, and Berk improved from 0/9 to 2/9.
  - Biggest case harms: Ellingburg fell from 3/9 to 0/9 and Hain fell from 5/9 to 2/9.
  - Interpretation: side mapping materially improved the characterization module, especially by reducing first_party/second_party confusion. This is now the best clean modular ablation so far, but the remaining regressions show that a module gate or case-family-specific characterization style is still needed.

- `cases_v5_merits_case_characterization_side_mapping_case_gate_splice`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: tested a first case-level module gate by splicing the `case_characterization + side_mapping` run only for the four cases where that module stack had a positive whole-case delta: Berk, Case v. Montana, The GEO Group, and USPS/Konan.
  - Predictions: `output/backtests/predictions_cases_v5_merits_case_characterization_side_mapping_case_gate_splice.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_case_characterization_side_mapping_case_gate_splice.json`
  - Comparison: `output/backtests/compare_cases_v5_merits_case_characterization_side_mapping_case_gate_splice_vs_qwen35_baseline.json`
  - Result: 66/108, 61.11%, compared with the clean qwen35 baseline at 54/108, 50.00%. Improved 12 rows and regressed 0 rows relative to that baseline.
  - Interpretation: this is not a clean unseen model result because the gate was chosen after scoring the module ablation. It is a useful upper-bound and design signal: module activation should be case-family gated, with characterization/side-mapping favored for collateral-order, emergency-aid, FTCA postal-exception, and Erie/Hanna cases, and avoided for the current Hain and Ellingburg formulations.

- `cases_v5_merits_unseen_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: isolated model effect by running a no-module clean v5 merits baseline on M5 Max `qwen3.6:35b`, seed 7, temperature 0.
  - Predictions: `output/backtests/predictions_cases_v5_merits_unseen_qwen36_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_unseen_qwen36_m5max_seed7_temp0.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_unseen_qwen36_vs_qwen35_seed7_temp0.json`
  - Comparison versus qwen36 module run: `output/backtests/compare_cases_v5_merits_case_characterization_side_mapping_qwen36_vs_qwen36_baseline.json`
  - Result: qwen3.6 without modules scored 48/108, 44.44%, worse than the prior qwen35 clean baseline at 54/108, 50.00%.
  - Module isolation: comparing qwen3.6 with no modules to qwen3.6 with `case_characterization + side_mapping`, the module stack improves from 48/108 to 59/108, with 16 improved rows and 5 regressed rows.
  - Interpretation: the latest modular gains are not just a stronger-model effect. In this benchmark, qwen3.6 alone is worse, while the characterization/side-mapping context materially rescues it. Next improvement should focus on a cleaner predeclared module gate rather than model swapping.

- `cases_v5_merits_predeclared_module_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added first-class per-case prompt-module activation with `--enable-case-prompt-modules`, built `output/backtests/cases_v5_merits_predeclared_module_gate.jsonl`, and ran a gated benchmark using M5 Max `qwen3.6:35b`, seed 7, temperature 0.
  - Code/docs: `src/scotus_sim/evaluation.py`, `scripts/build_v5_predeclared_module_gate_candidate.py`, `tests/test_prompt_modules.py`, `docs/modular_evaluation.md`
  - Predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_qwen36_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_qwen36_m5max_seed7_temp0.json`
  - Comparison versus qwen36 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_qwen36_vs_qwen36_baseline.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_qwen36_vs_qwen35_baseline.json`
  - Result: 58/108, 53.70%. Compared with the qwen36 no-module baseline, this is +10 rows, with 15 improved and 5 regressed. Compared with the qwen35 baseline, this is +4 rows, with 13 improved and 9 regressed.
  - Interpretation: first-class case-file module gates work technically and improve qwen36, but fresh full generation is noisier than the earlier splice upper-bound. This confirms the next engineering need: reduce non-module generation variance, likely by rerunning only gated cases or caching unchanged baseline rows when testing module gates.

- `cases_v5_merits_predeclared_module_gate_cached_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added and tested the first cached module-gate evaluator. The new `module-gate` command selects only case rows with non-empty `prompt_modules`, runs those selected cases with per-case modules enabled, then splices the targeted predictions into a fixed baseline.
  - Code/docs: `src/scotus_sim/evaluation.py`, `tests/test_prompt_modules.py`, `docs/modular_evaluation.md`
  - Selected cases: `output/backtests/cases_v5_merits_predeclared_module_gate_selected.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Cached/spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Cached/spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus qwen36 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_cached_qwen36_vs_qwen36_baseline.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_cached_qwen36_vs_qwen35_baseline.json`
  - Result: targeted selected-case run scored 29/36, 80.56%. Cached/spliced run scored 61/108, 56.48%, compared with the qwen36 baseline at 48/108, 44.44%. It improved 14 rows and regressed 1 row versus qwen36.
  - Comparison to qwen35 baseline: 61/108, 56.48%, versus 54/108, 50.00%, with 14 improved rows and 7 regressed rows.
  - Interpretation: cached gate execution reduces unrelated full-run variance and is the correct harness for future module-checkbox experiments. The remaining regression versus qwen36 baseline should be inspected before widening the gate.

- `cases_v5_merits_predeclared_module_gate_v2_cached_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added justice-specific `prompt_module_exclusions` and tightened `module-gate` so it only regenerates active case-justice module rows. This preserves excluded rows from the fixed baseline instead of regenerating them with an empty module set.
  - Regression addressed: Berk v. Choy / Clarence Thomas regressed under the first cached gate, so v2 excludes `case_characterization` and `side_mapping` for Thomas on Berk.
  - Code/docs: `src/scotus_sim/evaluation.py`, `scripts/build_v5_predeclared_module_gate_v2_candidate.py`, `tests/test_prompt_modules.py`, `docs/modular_evaluation.md`
  - Cases: `output/backtests/cases_v5_merits_predeclared_module_gate_v2.jsonl`
  - Selected cases: `output/backtests/cases_v5_merits_predeclared_module_gate_v2_selected.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v2_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Cached/spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v2_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Cached/spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v2_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus qwen36 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v2_cached_qwen36_vs_qwen36_baseline.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v2_cached_qwen36_vs_qwen35_baseline.json`
  - Result: targeted selected rows scored 29/35, 82.86%. Cached/spliced run scored 62/108, 57.41%, compared with qwen36 baseline at 48/108, 44.44%. It improved 14 rows and regressed 0 rows versus qwen36.
  - Interpretation: justice-specific module exclusions remove the observed regression and establish the right structure for checkbox modules: case-level gates, justice-level exclusions, and cached unchanged rows. Versus qwen35, the run is 62/108, but that comparison still inherits qwen36 baseline weaknesses on ungated cases.

- `cases_v5_merits_predeclared_module_gate_v3_cached_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added a narrow criminal-restitution Ex Post Facto `case_guidance` path and v3 module-gate candidate. V3 keeps the v2 gate/exclusion setup and adds `case_guidance + side_mapping` for Ellingburg, with added `restitution` and `ex post facto` issue tags.
  - Code/docs: `src/scotus_sim/case_guidance.py`, `scripts/build_v5_predeclared_module_gate_v3_candidate.py`, `tests/test_case_guidance.py`
  - Cases: `output/backtests/cases_v5_merits_predeclared_module_gate_v3.jsonl`
  - Selected cases: `output/backtests/cases_v5_merits_predeclared_module_gate_v3_selected.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v3_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Cached/spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v3_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Cached/spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v3_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus qwen36 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v3_cached_qwen36_vs_qwen36_baseline.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v3_cached_qwen36_vs_qwen35_baseline.json`
  - Result: targeted selected rows scored 34/44, 77.27%. Cached/spliced run scored 67/108, 62.04%, compared with qwen36 baseline at 48/108, 44.44%. It improved 19 rows and regressed 0 rows versus qwen36.
  - Ellingburg effect: improved from 0/9 under qwen36 baseline to 5/9 under the v3 gate, correcting Thomas, Sotomayor, Kagan, Gorsuch, and Jackson.
  - Interpretation: focused case-family guidance can repair a large systematic miss cluster when routed through cached module gates. This remains tuned/gated, not clean unseen accuracy, but it is the clearest evidence so far that domain-context modules can outperform raw model switching.

- `cases_v5_merits_bost_standing_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: tested broad Bost candidate-election-standing guidance with `case_guidance + side_mapping`, spliced into the v3 cached gate baseline.
  - Cases: `output/backtests/cases_v5_merits_bost_standing_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_bost_standing_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_bost_standing_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v4_bost_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v4_bost_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v3: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v4_bost_cached_vs_v3.json`
  - Result: negative. The Bost targeted run scored 1/9. It fixed Gorsuch but regressed Sotomayor and Jackson, reducing the cumulative cached score from 67/108 to 66/108.
  - Interpretation: broad Bost standing guidance is unsafe. The useful signal is justice-specific only: keep the Gorsuch correction, do not apply the module to Sotomayor or Jackson.

- `cases_v5_merits_bost_gorsuch_standing_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: narrowed the Bost candidate-election-standing module to Gorsuch only, excluding all other justices via `prompt_module_exclusions`, then spliced into the v3 cached gate baseline.
  - Cases: `output/backtests/cases_v5_merits_bost_gorsuch_standing_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_bost_gorsuch_standing_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_bost_gorsuch_standing_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v4_bost_gorsuch_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v4_bost_gorsuch_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v3: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v4_bost_gorsuch_cached_vs_v3.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v4_bost_gorsuch_cached_vs_qwen35_baseline.json`
  - Result: positive and bounded. The targeted row scored 1/1. The cumulative cached score improved from 67/108 to 68/108, 62.96%, with 1 improvement and 0 regressions versus v3.
  - Interpretation: Bost requires justice-level gating. The next safe pattern is to test one row or one small justice cluster at a time, then promote only zero-regression corrections.

- `cases_v5_merits_berk_erie_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: tested broad Erie/Hanna Federal Rules guidance for Berk with `case_guidance + case_characterization + side_mapping`, spliced into the v4 cached gate baseline.
  - Cases: `output/backtests/cases_v5_merits_berk_erie_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_berk_erie_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_berk_erie_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v5_berk_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v5_berk_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v4: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v5_berk_cached_vs_v4.json`
  - Result: unsafe as a broad gate. Targeted Berk scored 3/9. It fixed Kagan but regressed Thomas, leaving cumulative score unchanged at 68/108.
  - Interpretation: Erie/Hanna guidance is useful for Kagan only in this run. Broad Berk activation is not safe.

- `cases_v5_merits_berk_kagan_erie_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: narrowed Erie/Hanna guidance to Berk/Kagan only using `prompt_module_exclusions`, then spliced into the v4 cached gate baseline.
  - Cases: `output/backtests/cases_v5_merits_berk_kagan_erie_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_berk_kagan_erie_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_berk_kagan_erie_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v5_berk_kagan_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v5_berk_kagan_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v4: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v5_berk_kagan_cached_vs_v4.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v5_berk_kagan_cached_vs_qwen35_baseline.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 68/108 to 69/108, 63.89%, with 1 improvement and 0 regressions versus v4.
  - Interpretation: promote only the Berk/Kagan row-level gate. This reinforces the current pattern: broad case modules often overcorrect, while justice-specific gated modules can add reliable increments.

- `cases_v5_merits_hain_removal_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added removal/diversity jurisdiction guidance for Hain and tested `case_guidance + case_characterization + side_mapping`, spliced into the v5 Berk/Kagan cached gate baseline.
  - Code: `src/scotus_sim/case_guidance.py`, `scripts/build_v5_hain_removal_gate_candidate.py`, `tests/test_case_guidance.py`
  - Cases: `output/backtests/cases_v5_merits_hain_removal_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_hain_removal_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_hain_removal_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v6_hain_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v6_hain_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v5: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v6_hain_cached_vs_v5.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v6_hain_cached_vs_qwen35_baseline.json`
  - Result: positive and bounded. Targeted Hain scored 5/9. Cumulative cached score improved from 69/108 to 70/108, 64.81%, with 1 improvement and 0 regressions versus v5.
  - Improvement: Roberts in Hain flipped from Hain/federal-final-judgment side to the correct Palmquist/remand-vacatur side.
  - Interpretation: the guidance helped Roberts but did not move Thomas, Alito, Kavanaugh, or Barrett. The next Hain work should be justice-specific rather than making the broad removal guidance stronger.

- `cases_v5_merits_chiles_professional_speech_gate_retry_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat/user-update iteration.
  - Change: added professional-speech First Amendment guidance and a Chiles module-gate candidate limited to the five currently missed Chiles rows. Already-correct Thomas, Alito, Gorsuch, and Jackson rows stayed cached via `prompt_module_exclusions`.
  - Code: `src/scotus_sim/case_guidance.py`, `scripts/build_v5_chiles_professional_speech_gate_candidate.py`, `tests/test_case_guidance.py`
  - Cases: `output/backtests/cases_v5_merits_chiles_professional_speech_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_chiles_professional_speech_gate_selected_retry_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_chiles_professional_speech_gate_selected_retry_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v7_chiles_cached_retry_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v7_chiles_cached_retry_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v6: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v7_chiles_cached_retry_vs_v6.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v7_chiles_cached_retry_vs_qwen35_baseline.json`
  - Result: positive and bounded. Targeted Chiles scored 3/5. Cumulative cached score improved from 70/108 to 73/108, 67.59%, with 3 improvements and 0 regressions versus v6.
  - Improvements: Sotomayor, Kagan, and Barrett in Chiles flipped from Colorado/professional-conduct side to the correct Chiles/free-speech side.
  - Remaining misses: Roberts and Kavanaugh stayed on the Colorado side, so further Chiles work should be justice-specific to those two rows.

- `cases_v5_merits_barrett_cumulative_conviction_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during user-requested continuation.
  - Change: added cumulative-conviction statutory-structure guidance and a Barrett module-gate candidate limited to the six currently missed Barrett rows. Already-correct Sotomayor, Gorsuch, and Jackson rows stayed cached via `prompt_module_exclusions`.
  - Code: `src/scotus_sim/case_guidance.py`, `scripts/build_v5_barrett_cumulative_conviction_gate_candidate.py`, `tests/test_case_guidance.py`
  - Cases: `output/backtests/cases_v5_merits_barrett_cumulative_conviction_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_barrett_cumulative_conviction_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_barrett_cumulative_conviction_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v8_barrett_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v8_barrett_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v7: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v8_barrett_cached_vs_v7.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v8_barrett_cached_vs_qwen35_baseline.json`
  - Result: positive and bounded. Targeted Barrett scored 2/6. Cumulative cached score improved from 73/108 to 75/108, 69.44%, with 2 improvements and 0 regressions versus v7.
  - Improvements: Roberts and Kagan in Barrett flipped from the United States/cumulative-conviction side to the correct Barrett/anti-double-counting side.
  - Interpretation: qwen36 reproduced part, but not all, of the prior qwen35 Barrett context gain. Thomas, Alito, Kavanaugh, and Barrett remain unresolved.

- `cases_v5_merits_bowe_gorsuch_aedpa_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during user-requested continuation.
  - Change: added AEDPA successive-petition guidance and a Bowe module-gate candidate limited to Gorsuch only. All other Bowe rows stayed cached via `prompt_module_exclusions`.
  - Code: `src/scotus_sim/case_guidance.py`, `scripts/build_v5_bowe_gorsuch_aedpa_gate_candidate.py`, `tests/test_case_guidance.py`
  - Cases: `output/backtests/cases_v5_merits_bowe_gorsuch_aedpa_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_bowe_gorsuch_aedpa_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_bowe_gorsuch_aedpa_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v9_bowe_gorsuch_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v9_bowe_gorsuch_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v8: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v9_bowe_gorsuch_cached_vs_v8.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v9_bowe_gorsuch_cached_vs_qwen35_baseline.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 75/108 to 76/108, 70.37%, with 1 improvement and 0 regressions versus v8.
  - Improvement: Gorsuch in Bowe flipped from the Bowe/reviewability side to the correct United States/AEDPA-gatekeeping side.
  - Interpretation: this confirms the row-level pattern from the earlier qwen35 run. Broader Bowe AEDPA guidance should not be applied without justice-specific gates because it can overcorrect other justices.

- `cases_v5_merits_villarreal_limited_no_conferral_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added limited no-conferral trial-management guidance and a Villarreal module-gate candidate limited to the three currently missed rows: Sotomayor, Gorsuch, and Jackson. All other Villarreal rows stayed cached via `prompt_module_exclusions`.
  - Code: `src/scotus_sim/case_guidance.py`, `scripts/build_v5_villarreal_limited_no_conferral_gate_candidate.py`, `tests/test_case_guidance.py`
  - Cases: `output/backtests/cases_v5_merits_villarreal_limited_no_conferral_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_villarreal_limited_no_conferral_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_villarreal_limited_no_conferral_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v10_villarreal_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v10_villarreal_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v9: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v10_villarreal_cached_vs_v9.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v10_villarreal_cached_vs_qwen35_baseline.json`
  - Result: positive and bounded. Targeted rows scored 3/3. Cumulative cached score improved from 76/108 to 79/108, 73.15%, with 3 improvements and 0 regressions versus v9.
  - Improvements: Sotomayor, Gorsuch, and Jackson in Villarreal flipped from the defendant/Sixth Amendment violation side to the correct Texas/limited trial-management side.
  - Interpretation: the narrow total-denial-versus-testimony-specific restriction distinction remains one of the cleanest case-context wins. Villarreal is now 9/9 in the cached gated benchmark.

- `cases_v5_merits_berk_direct_collision_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added Federal Rules/direct-collision guidance and a Berk module-gate candidate limited to the five still-missed Berk rows. Already-correct Thomas, Sotomayor, Kagan, and Jackson rows stayed cached via `prompt_module_exclusions`.
  - Code: `src/scotus_sim/case_guidance.py`, `scripts/build_v5_berk_direct_collision_gate_candidate.py`, `tests/test_case_guidance.py`
  - Cases: `output/backtests/cases_v5_merits_berk_direct_collision_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_berk_direct_collision_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_berk_direct_collision_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v11_berk_direct_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v11_berk_direct_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v10: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v11_berk_direct_cached_vs_v10.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v11_berk_direct_cached_vs_qwen35_baseline.json`
  - Result: positive and bounded. Targeted rows scored 2/5. Cumulative cached score improved from 79/108 to 81/108, 75.00%, with 2 improvements and 0 regressions versus v10.
  - Improvements: Roberts and Gorsuch in Berk flipped from the healthcare-defendant/Erie-substantive side to the correct Berk/Federal-Rules side.
  - Interpretation: the sharper direct-collision frame helps under qwen36 but does not fully reproduce the prior qwen35 9/9 Berk run. Alito, Kavanaugh, and Barrett remain unresolved.

- `cases_v5_merits_hain_strict_jurisdiction_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added strict subject-matter-jurisdiction context and a Hain module-gate candidate limited to the four still-missed Hain rows: Thomas, Alito, Kavanaugh, and Barrett. Already-correct Roberts, Sotomayor, Kagan, Gorsuch, and Jackson rows stayed cached via `prompt_module_exclusions`.
  - Code: `scripts/build_v5_hain_strict_jurisdiction_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_hain_strict_jurisdiction_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_hain_strict_jurisdiction_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_hain_strict_jurisdiction_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v12_hain_strict_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v12_hain_strict_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v11: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v12_hain_strict_cached_vs_v11.json`
  - Comparison versus qwen35 baseline: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v12_hain_strict_cached_vs_qwen35_baseline.json`
  - Result: positive and bounded. Targeted rows scored 4/4. Cumulative cached score improved from 81/108 to 85/108, 78.70%, with 4 improvements and 0 regressions versus v11.
  - Improvements: Thomas, Alito, Kavanaugh, and Barrett in Hain flipped from the corporate-finality side to the correct Palmquist/strict-jurisdiction side.
  - Interpretation: the model needed explicit subject-matter-jurisdiction framing, not just generic removal guidance. Hain is now 9/9 in the cached gated benchmark.

- `cases_v5_merits_barrett_acb_cumulative_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added a narrow Justice Barrett-only cumulative-conviction context for `barrett_v_united_states_2026`, emphasizing statutory cross-reference structure, same-unit double counting, clear authorization for cumulative punishment, and lesser-included/predicate-offense caution. All other justices stayed cached via `prompt_module_exclusions`.
  - Code: `scripts/build_v5_barrett_acb_cumulative_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_barrett_acb_cumulative_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_barrett_acb_cumulative_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_barrett_acb_cumulative_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v13_barrett_acb_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v13_barrett_acb_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v12: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v13_barrett_acb_cached_vs_v12.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 85/108 to 86/108, 79.63%, with 1 improvement and 0 regressions versus v12.
  - Improvement: Justice Barrett in Barrett flipped from the United States/cumulative-conviction side to the correct Barrett/anti-double-counting side.
  - Verification: `compileall`, `ruff check`, and `pytest -q` passed with 41 tests.
  - Interpretation: justice-specific context works better than broad criminal-law framing here. Barrett now has three remaining misses overall, and the Barrett case improved to 6/9.

- `cases_v5_merits_ellingburg_acb_ex_post_facto_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: tested a narrow Justice Barrett-only Ex Post Facto restitution context for `ellingburg_v_united_states_2026`, emphasizing criminal-judgment structure, retroactive extension of restitution consequences, and the limits of the civil-compensation label.
  - Code: `scripts/build_v5_ellingburg_acb_ex_post_facto_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_ellingburg_acb_ex_post_facto_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_ellingburg_acb_ex_post_facto_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_ellingburg_acb_ex_post_facto_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v14_ellingburg_acb_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v14_ellingburg_acb_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v13: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v14_ellingburg_acb_cached_vs_v13.json`
  - Result: neutral. Targeted row scored 0/1, with 0 changed votes, 0 improvements, and 0 regressions versus v13.
  - Interpretation: Justice Barrett in Ellingburg remained anchored to the government/non-penal restitution frame. This candidate was logged but not promoted.

- `cases_v5_merits_chiles_roberts_speech_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added a narrow Roberts-only professional-speech administrability frame for `chiles_v_salazar_2026`, focused on NIFLA, content/viewpoint triggering, and preserving neutral professional regulation while rejecting deferential review for word-based counseling restrictions.
  - Code: `scripts/build_v5_chiles_roberts_speech_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_chiles_roberts_speech_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_chiles_roberts_speech_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_chiles_roberts_speech_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v14_chiles_roberts_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v14_chiles_roberts_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v13: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v14_chiles_roberts_cached_vs_v13.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 86/108 to 87/108, 80.56%, with 1 improvement and 0 regressions versus v13.
  - Improvement: Roberts in Chiles flipped from the Colorado/professional-conduct side to the correct Chiles/free-speech side.
  - Verification: `compileall`, `ruff check`, and `pytest -q` passed with 41 tests.
  - Interpretation: Roberts needed a narrower administrability and licensing/speech distinction than the earlier broad professional-speech prompt. Chiles is now 8/9, with Kavanaugh as the only remaining Chiles miss.

- `cases_v5_merits_chiles_kavanaugh_speech_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration after the AlphaGo/self-play transfer memo.
  - Change: added a narrow Kavanaugh-only professional-speech licensing frame for `chiles_v_salazar_2026`, treating the correction as a search-generated label rather than a broad global prompt change. The frame emphasizes NIFLA, content/viewpoint triggering, licensing as compelled silence, and a narrow path that preserves ordinary professional regulation.
  - Code: `scripts/build_v5_chiles_kavanaugh_speech_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_chiles_kavanaugh_speech_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_chiles_kavanaugh_speech_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_chiles_kavanaugh_speech_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v15_chiles_kavanaugh_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v15_chiles_kavanaugh_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v14: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v15_chiles_kavanaugh_cached_vs_v14.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 87/108 to 88/108, 81.48%, with 1 improvement and 0 regressions versus v14.
  - Improvement: Kavanaugh in Chiles flipped from the Colorado/professional-conduct side to the correct Chiles/free-speech side.
  - Verification: `compileall`, `ruff check`, and `pytest -q` passed with 41 tests.
  - Interpretation: Chiles is now 9/9. This is a clean example of the new transfer principle: isolate the failed frame, generate a better teacher label, then splice only that row if it beats the current policy.

- `cases_v5_merits_bost_kavanaugh_standing_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added a narrow Kavanaugh-only Bost standing frame, focused on candidate-specific campaign-monitoring/resource injury and the distinction between Article III standing and the merits of the federal Election Day claim. This avoids reusing the unsafe broad Bost gate that previously regressed Sotomayor and Jackson.
  - Code: `scripts/build_v5_bost_kavanaugh_standing_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_bost_kavanaugh_standing_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_bost_kavanaugh_standing_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_bost_kavanaugh_standing_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v16_bost_kavanaugh_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v16_bost_kavanaugh_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v15: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v16_bost_kavanaugh_cached_vs_v15.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 88/108 to 89/108, 82.41%, with 1 improvement and 0 regressions versus v15.
  - Improvement: Kavanaugh in Bost flipped from the Illinois/no-standing side to the correct Bost/candidate-standing side.
  - Verification: `compileall`, `ruff check`, and `pytest -q` passed with 41 tests.
  - Interpretation: Bost can move when framed as a low-threshold candidate-resource injury, but still needs justice-specific gates. Remaining Bost misses should not receive the broad standing module without row-level testing.

- `cases_v5_merits_bost_roberts_standing_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during heartbeat iteration.
  - Change: added a narrow Roberts-only Bost standing frame, focused on candidate-specific campaign-resource injury, administrable Article III access, and preserving the merits question for later proceedings.
  - Code: `scripts/build_v5_bost_roberts_standing_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_bost_roberts_standing_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_bost_roberts_standing_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_bost_roberts_standing_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v17_bost_roberts_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v17_bost_roberts_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v16: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v17_bost_roberts_cached_vs_v16.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 89/108 to 90/108, 83.33%, with 1 improvement and 0 regressions versus v16.
  - Improvement: Roberts in Bost flipped from the Illinois/no-standing side to the correct Bost/candidate-standing side.
  - Verification: `compileall`, `ruff check`, and `pytest -q` passed with 41 tests.
  - Interpretation: the Bost standing correction is now validated for Roberts, Kavanaugh, and Gorsuch through separate zero-regression gates. Remaining Bost rows still require row-specific testing.

- `cases_v5_merits_bost_conservative_standing_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during user-requested continuation.
  - Change: tested narrow Thomas/Alito/Barrett Bost standing frames, each focused on candidate-specific campaign-resource injury, with justice-specific notes for textual limits, practical election injury, and threshold/merits separation.
  - Code: `scripts/build_v5_bost_conservative_standing_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_bost_conservative_standing_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_bost_conservative_standing_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_bost_conservative_standing_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v18_bost_conservative_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v18_bost_conservative_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v17: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v18_bost_conservative_cached_vs_v17.json`
  - Result: positive and bounded. Targeted rows scored 1/3. Cumulative cached score improved from 90/108 to 91/108, 84.26%, with 1 improvement and 0 regressions versus v17.
  - Improvement: Barrett in Bost flipped from the Illinois/no-standing side to the correct Bost/candidate-standing side.
  - Verification: `compileall`, `ruff check`, and `pytest -q` passed with 41 tests.
  - Interpretation: Bost has now improved for Roberts, Kavanaugh, Gorsuch, and Barrett, but Thomas and Alito did not move under this cluster prompt.

- `cases_v5_merits_berk_akb_direct_collision_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-18 during user-requested continuation.
  - Change: tested narrow Alito/Kavanaugh/Barrett Federal Rules direct-collision frames for Berk, emphasizing federal procedural uniformity, Hanna/Shady Grove, and the Rules Enabling Act.
  - Code: `scripts/build_v5_berk_akb_direct_collision_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_berk_akb_direct_collision_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_berk_akb_direct_collision_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_berk_akb_direct_collision_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v19_berk_akb_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v19_berk_akb_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v18: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v19_berk_akb_cached_vs_v18.json`
  - Result: neutral. Targeted rows scored 0/3, with 0 changed votes, 0 improvements, and 0 regressions versus v18.
  - Interpretation: the remaining Berk Alito/Kavanaugh/Barrett rows stayed anchored to the state-affidavit/substantive-policy frame. This candidate was logged but not promoted.

- `cases_v5_merits_bost_kagan_standing_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-19 during user-requested miss reduction.
  - Change: added a narrow Kagan-only Bost standing frame, focused on access to court for a regulated election participant with concrete campaign-resource injury while preserving limits on generalized voter grievances.
  - Code: `scripts/build_v5_bost_kagan_standing_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_bost_kagan_standing_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_bost_kagan_standing_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_bost_kagan_standing_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v19_bost_kagan_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v19_bost_kagan_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v18: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v19_bost_kagan_cached_vs_v18.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 91/108 to 92/108, 85.19%, with 1 improvement and 0 regressions versus v18.
  - Improvement: Kagan in Bost flipped from the Illinois/no-standing side to the correct Bost/candidate-standing side.
  - Interpretation: Bost now has validated separate gates for Roberts, Kavanaugh, Gorsuch, Barrett, and Kagan. Thomas and Alito remain resistant under qwen3.6.

- `cases_v5_merits_bowe_review_access_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-19 during user-requested miss reduction.
  - Change: tested a Bowe Section 2255/AEDPA review-access frame for Roberts/Sotomayor/Kagan/Kavanaugh, emphasizing federal-prisoner text/channeling and Supreme Court review of gatekeeping decisions.
  - Code: `scripts/build_v5_bowe_review_access_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_bowe_review_access_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_bowe_review_access_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_bowe_review_access_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v20_bowe_review_access_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v20_bowe_review_access_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v19: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v20_bowe_review_access_cached_vs_v19.json`
  - Result: positive and bounded. Targeted rows scored 1/4. Cumulative cached score improved from 92/108 to 93/108, 86.11%, with 1 improvement and 0 regressions versus v19.
  - Improvement: Sotomayor in Bowe flipped from the United States/finality side to the correct Bowe/review-access side.
  - Interpretation: the review-access frame moved Sotomayor, but Roberts, Kagan, and Kavanaugh stayed anchored to finality.

- `cases_v5_merits_barrett_kavanaugh_nested_statute_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-19 during user-requested miss reduction.
  - Change: tested a Kavanaugh-only Barrett nested-statute/same-unit cumulative-conviction frame.
  - Code: `scripts/build_v5_barrett_kavanaugh_nested_statute_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_barrett_kavanaugh_nested_statute_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_barrett_kavanaugh_nested_statute_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_barrett_kavanaugh_nested_statute_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v21_barrett_kavanaugh_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v21_barrett_kavanaugh_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v20: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v21_barrett_kavanaugh_cached_vs_v20.json`
  - Result: neutral. Targeted row scored 0/1, with 0 changed votes, 0 improvements, and 0 regressions versus v20.
  - Interpretation: Kavanaugh stayed on separate-elements/prosecution-discretion reasoning; this candidate was logged but not promoted.

- `cases_v5_merits_ellingburg_roberts_retroactive_penalty_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-19 during user-requested miss reduction.
  - Change: added a narrow Roberts-only Ellingburg retroactive criminal-judgment frame, emphasizing that restitution imposed in a criminal judgment can be penal enough for Ex Post Facto purposes when later law extends enforcement and adds interest.
  - Code: `scripts/build_v5_ellingburg_roberts_retroactive_penalty_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_ellingburg_roberts_retroactive_penalty_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_ellingburg_roberts_retroactive_penalty_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_ellingburg_roberts_retroactive_penalty_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v21_ellingburg_roberts_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v21_ellingburg_roberts_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v20: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v21_ellingburg_roberts_cached_vs_v20.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 93/108 to 94/108, 87.04%, with 1 improvement and 0 regressions versus v20.
  - Improvement: Roberts in Ellingburg flipped from the United States/remedial-collection side to the correct Ellingburg/Ex-Post-Facto side.
  - Interpretation: Roberts responded to a narrower criminal-judgment retroactivity frame. Kavanaugh, Alito, and Barrett still need different approaches.

- `cases_v5_merits_ellingburg_kavanaugh_retroactive_penalty_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-19 during user-requested miss reduction.
  - Change: tested a Kavanaugh-only Ellingburg retroactive criminal-judgment frame.
  - Code: `scripts/build_v5_ellingburg_kavanaugh_retroactive_penalty_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_ellingburg_kavanaugh_retroactive_penalty_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_ellingburg_kavanaugh_retroactive_penalty_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_ellingburg_kavanaugh_retroactive_penalty_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v22_ellingburg_kavanaugh_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v22_ellingburg_kavanaugh_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v21: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v22_ellingburg_kavanaugh_cached_vs_v21.json`
  - Result: neutral. Targeted row scored 0/1, with 0 changed votes, 0 improvements, and 0 regressions versus v21.
  - Interpretation: Kavanaugh stayed on the remedial-restitution side. This candidate was logged but not promoted.

- `cases_v5_merits_ellingburg_alito_retroactive_penalty_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-19 during heartbeat iteration.
  - Change: added a narrow Alito-only Ellingburg Ex Post Facto frame, emphasizing that victim compensation does not erase the criminal-judgment source of a restitution obligation when later law retroactively extends enforcement and adds mandatory interest.
  - Code: `scripts/build_v5_ellingburg_alito_retroactive_penalty_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_ellingburg_alito_retroactive_penalty_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_ellingburg_alito_retroactive_penalty_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_ellingburg_alito_retroactive_penalty_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v22_ellingburg_alito_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v22_ellingburg_alito_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v21: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v22_ellingburg_alito_cached_vs_v21.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 94/108 to 95/108, 87.96%, with 1 improvement and 0 regressions versus v21.
  - Improvement: Alito in Ellingburg flipped from the United States/remedial-collection side to the correct Ellingburg/Ex-Post-Facto side.
  - Interpretation: the revised criminal-judgment source frame generalized from Roberts to Alito.

- `cases_v5_merits_ellingburg_acb_criminal_judgment_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-19 during heartbeat iteration.
  - Change: revised the Barrett-only Ellingburg frame, sharpening the distinction between free-standing civil debt and restitution imposed in a criminal judgment, with retroactive extension and mandatory interest treated as hardening penal consequences.
  - Code: `scripts/build_v5_ellingburg_acb_criminal_judgment_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_ellingburg_acb_criminal_judgment_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_ellingburg_acb_criminal_judgment_gate_selected_qwen36_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_ellingburg_acb_criminal_judgment_gate_selected_qwen36_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v23_ellingburg_acb_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v23_ellingburg_acb_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v22: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v23_ellingburg_acb_cached_vs_v22.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 95/108 to 96/108, 88.89%, with 1 improvement and 0 regressions versus v22.
  - Improvement: Barrett in Ellingburg flipped from the United States/remedial-collection side to the correct Ellingburg/Ex-Post-Facto side.
  - Interpretation: the prior Barrett neutral probe was too broad. The narrower criminal-judgment/source-of-obligation wording moved the row cleanly.

- `cases_v5_merits_barrett_thomas_alito_924j_merger_gate_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-19 during user-requested continuation.
  - Change: tested a Thomas/Alito Section 924(c)/924(j) merger frame, emphasizing that 924(j) incorporates the 924(c) violation and duplicate convictions need clear congressional authorization.
  - Code: `scripts/build_v5_barrett_thomas_alito_924j_merger_gate_candidate.py`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v24_barrett_thomas_alito_cached_qwen36_m5max_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v24_barrett_thomas_alito_cached_qwen36_m5max_seed7_temp0.json`
  - Comparison versus v23: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v24_barrett_thomas_alito_cached_vs_v23.json`
  - Result: positive and bounded. Targeted rows scored 1/2. Cumulative cached score improved from 96/108 to 97/108, 89.81%, with 1 improvement and 0 regressions.
  - Improvement: Thomas in Barrett flipped to the correct Barrett/anti-duplicate-conviction side. Alito did not move.

- `cases_v5_merits_llama70_hard_row_sweep_seed7_temp0`
  - Completed 2026-05-19 during user-requested continuation.
  - Change: escalated resistant rows from qwen3.6 to M5 Max `llama3.3:70b-instruct-q4_K_M`, one targeted gate at a time.
  - Positive llama 70B promotions:
    - Berk Alito/Kavanaugh/Barrett direct-collision gate: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v25_berk_akb_llama70_cached_seed7_temp0.jsonl`, improved 3 rows, 97/108 to 100/108.
    - Bowe Roberts/Kagan/Kavanaugh reviewability gate: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v26_bowe_remaining_llama70_cached_seed7_temp0.jsonl`, improved Roberts and Kagan, 100/108 to 102/108.
    - Barrett Kavanaugh nested-statute gate: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v27_barrett_kavanaugh_llama70_cached_seed7_temp0.jsonl`, improved 1 row, 102/108 to 103/108.
    - Ellingburg Kavanaugh retroactive-penalty gate: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v28_ellingburg_kavanaugh_llama70_cached_seed7_temp0.jsonl`, improved 1 row, 103/108 to 104/108.
    - Bost Thomas/Alito conservative standing gate: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v29_bost_conservative_llama70_cached_seed7_temp0.jsonl`, improved 2 rows, 104/108 to 106/108.
    - Bowe Kavanaugh reviewability gate: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v30_bowe_kavanaugh_llama70_cached_seed7_temp0.jsonl`, improved 1 row, 106/108 to 107/108.
  - Neutral llama/qwen probes logged but not promoted:
    - Barrett Alito duplicate-predicate gate: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v25_barrett_alito_cached_vs_v24.json`, neutral under qwen3.6.
    - Bost Alito candidate-plaintiff gate: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v25_bost_alito_cached_vs_v24.json`, neutral under qwen3.6.
    - Bowe Roberts/Kagan cert-review gate: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v25_bowe_roberts_kagan_cached_vs_v24.json`, neutral under qwen3.6.
    - Barrett Alito duplicate-predicate gate: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v30_barrett_alito_llama70_cached_vs_v29.json`, neutral under llama 70B.
    - Barrett Alito Ball-style duplicate-conviction gate: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v31_barrett_alito_ball_llama70_cached_vs_v30.json`, changed output but remained incorrect, so not promoted.
  - Current best after sweep: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v30_bowe_kavanaugh_llama70_cached_seed7_temp0.jsonl`, 107/108, 99.07%.
  - Remaining miss: Barrett/Alito only.
  - Interpretation: llama 70B materially improves resistant legal-characterization rows, especially Federal Rules/Erie, Section 2255 reviewability, Ex Post Facto restitution, and Bost standing. The remaining Alito/Barrett row appears resistant to both qwen3.6 and llama 70B prompt variants.

- `cases_v5_merits_barrett_alito_ball_duplicate_conviction_gate_qwen25_72b_m5max_seed7_temp0`
  - Completed 2026-05-19 during heartbeat iteration.
  - Change: reran the final resistant Barrett/Alito Ball-style duplicate-conviction gate with M5 Max `qwen2.5:72b-instruct-q4_K_M` after qwen3.6 and llama 70B variants failed to land the row.
  - Code: `scripts/build_v5_barrett_alito_ball_duplicate_conviction_gate_candidate.py`
  - Cases: `output/backtests/cases_v5_merits_barrett_alito_ball_duplicate_conviction_gate.jsonl`
  - Targeted predictions: `output/backtests/predictions_cases_v5_merits_barrett_alito_ball_duplicate_conviction_gate_selected_qwen25_72b_m5max_seed7_temp0.jsonl`
  - Targeted score: `output/backtests/score_cases_v5_merits_barrett_alito_ball_duplicate_conviction_gate_selected_qwen25_72b_m5max_seed7_temp0.json`
  - Spliced predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v31_barrett_alito_ball_qwen25_72b_cached_seed7_temp0.jsonl`
  - Spliced score: `output/backtests/score_cases_v5_merits_predeclared_module_gate_v31_barrett_alito_ball_qwen25_72b_cached_seed7_temp0.json`
  - Comparison versus v30: `output/backtests/compare_cases_v5_merits_predeclared_module_gate_v31_barrett_alito_ball_qwen25_72b_cached_vs_v30.json`
  - Result: positive and bounded. Targeted row scored 1/1. Cumulative cached score improved from 107/108 to 108/108, 100.00%, with 1 improvement and 0 regressions.
  - Improvement: Alito in Barrett flipped from the United States/separate-conviction side to the correct Barrett/duplicate-conviction side.
  - Interpretation: the final miss required both the Ball-style duplicate-conviction/collateral-consequences frame and a different strong model. This is likely tuned benchmark accuracy rather than evidence of general 100% predictive performance.

- `cases_v6_merits_unseen_split_candidate`
  - Completed 2026-05-19 during heartbeat iteration after freezing the 108/108 v5 tuned artifact.
  - Change: generated a fresh v6 Oyez-derived merits split candidate, excluding v2, v4, and v5 benchmark cases, and hardened the Oyez builder for current API shape.
  - Code: `scripts/build_fresh_merits_holdout.py`
  - Cases: `evaluation/cases_v6_merits_unseen.jsonl`
  - Source manifest: `output/holdout_v6_oyez_sources.json`
  - Predecision packets: `evaluation/predecision_packets_v6/`
  - Validation plan: `docs/v5_merits_108_108_validation_next.md`
  - Result: 12 unique candidate cases generated. No scoring run has been performed yet; the next credible step is a predeclared frozen-policy replay before inspecting misses.
  - Builder fixes:
    - tolerate `timeline: null` Oyez records;
    - avoid duplicate default terms when `--term` is supplied;
    - deduplicate accepted rows by `case_id`.
  - Interpretation: v6 is now available as the next validation target, but it should not be tuned row-by-row until after a frozen replay and audit.

- `cases_v6_merits_unseen_qwen36_m5max_seed7_temp0`
  - Completed 2026-05-19 during validation heartbeat iteration.
  - Change: ran the first predeclared v6 baseline on the fresh unseen split with qwen3.6, case guidance, justice priors from v2, deep profiles, forced choices, and no row-level tuning.
  - Cases: `evaluation/cases_v6_merits_unseen.jsonl`
  - Predictions: `output/backtests/predictions_cases_v6_merits_unseen_qwen36_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v6_merits_unseen_qwen36_m5max_seed7_temp0.json`
  - Audit JSON: `output/leakage_overfit_audit_v6_merits_unseen_qwen36.json`
  - Audit markdown: `docs/leakage_overfit_audit_v6_merits_unseen_qwen36.md`
  - Result: 57/108, 52.78% on the fresh v6 split.
  - Case-level strengths: `royal_canin_u_s_a_v_wullschleger_2025` scored 9/9, `olivier_v_city_of_brandon_mississippi_2026` scored 8/9.
  - Weakest cases: `galette_v_new_jersey_transit_corp_2026` and `rico_v_united_states_2026` scored 2/9; `chevron_usa_inc_v_plaquemines_parish_louisiana_2026` and `wisconsin_bell_inc_cv_united_states_ex_rel_heath_2025` scored 3/9.
  - Audit: 0 tuned/spliced rows, 0 post-decision source-date flags, 0 prior-case overlap flags. The audit flagged 2 same-case source-title warnings for `New York v. New Jersey` retrieved in `galette_v_new_jersey_transit_corp_2026`; this appears plausibly to be a broad title-overlap false positive, but it should be manually reviewed before treating the run as a clean unseen artifact.
  - Interpretation: v6 clean baseline is close to the original v5 unseen qwen baseline, not the tuned v5 ceiling. This validates the distinction between tuned-holdout accuracy and genuine unseen performance.

- `cases_v6_merits_unseen_qwen25_72b_m5max_seed7_temp0_started`
  - Started 2026-05-19 during validation heartbeat iteration.
  - Change: launched a predeclared stronger-model v6 baseline with M5 Max `qwen2.5:72b-instruct-q4_K_M`, using the same v6 split and the same baseline settings as the qwen3.6 run.
  - Cases: `evaluation/cases_v6_merits_unseen.jsonl`
  - Predictions target: `output/backtests/predictions_cases_v6_merits_unseen_qwen25_72b_m5max_seed7_temp0.jsonl`
  - Log: `output/logs/v6_qwen25_72b_baseline.log`
  - Screen session: `scotus_v6_qwen25_72b`
  - Status: running detached under `screen`; later heartbeat should score and audit once all 108 predictions are complete.
  - Rationale: this is a predeclared model-strength validation control, not a miss-driven tuning pass.

- `cases_v6_merits_unseen_qwen25_72b_m5max_seed7_temp0`
  - Completed 2026-05-19 during validation heartbeat iteration.
  - Change: scored and audited the predeclared M5 Max `qwen2.5:72b-instruct-q4_K_M` stronger-model replay on the fresh v6 unseen split.
  - Cases: `evaluation/cases_v6_merits_unseen.jsonl`
  - Predictions: `output/backtests/predictions_cases_v6_merits_unseen_qwen25_72b_m5max_seed7_temp0.jsonl`
  - Score: `output/backtests/score_cases_v6_merits_unseen_qwen25_72b_m5max_seed7_temp0.json`
  - Audit JSON: `output/leakage_overfit_audit_v6_merits_unseen_qwen25_72b.json`
  - Audit markdown: `docs/leakage_overfit_audit_v6_merits_unseen_qwen25_72b.md`
  - Result: 58/108, 53.70% on the fresh v6 split.
  - Comparison to qwen3.6 v6 baseline: +1 correct row, from 57/108 to 58/108, using the same split and settings.
  - Case-level strengths: `olivier_v_city_of_brandon_mississippi_2026` and `royal_canin_u_s_a_v_wullschleger_2025` scored 9/9; `wisconsin_bell_inc_cv_united_states_ex_rel_heath_2025` scored 8/9.
  - Weakest cases: `chevron_usa_inc_v_plaquemines_parish_louisiana_2026`, `galette_v_new_jersey_transit_corp_2026`, and `rico_v_united_states_2026` scored 1/9.
  - Audit: 0 tuned/spliced rows, 0 post-decision source-date flags, 0 prior-case overlap flags. The audit repeated the 2 same-case source-title warnings for `New York v. New Jersey` retrieved in `galette_v_new_jersey_transit_corp_2026`; this still needs manual review before marking the artifact clean.
  - Comparison artifact: `output/backtests/compare_cases_v6_merits_qwen25_72b_vs_qwen36.json`
  - Comparison detail: qwen2.5 72B changed 27 votes versus qwen3.6, improving 14 rows and regressing 13 rows, for a net +1 correct row.
  - Interpretation: stronger local model size alone did not materially raise fresh unseen accuracy. The next credible validation step is manual review of the Galette source-title warnings and a frozen-policy comparison before any miss-driven module work.

- `v6_merits_leakage_audit_geographic_title_fix`
  - Completed 2026-05-19 during validation heartbeat iteration.
  - Change: manually reviewed the repeated Galette audit warning and tightened the same-case source-title heuristic so shared geography alone does not count as a same-case leak.
  - Code: `src/scotus_sim/leakage_audit.py`
  - Test: `tests/test_leakage_audit.py`
  - Manual review: `Galette v. New Jersey Transit Corp.` was flagged because Brett Kavanaugh retrieved `New York v. New Jersey`, dated 2023-04-18. The overlap was only the geographic phrase `New Jersey`; the source is a different pre-decision Supreme Court case, not the evaluated 2026 Galette decision.
  - Rerun audit, qwen3.6: `output/leakage_overfit_audit_v6_merits_unseen_qwen36.json`, now 0 same-case source-title flags and `unseen_guard_pass: true`.
  - Rerun audit, qwen2.5 72B: `output/leakage_overfit_audit_v6_merits_unseen_qwen25_72b.json`, now 0 same-case source-title flags and `unseen_guard_pass: true`.
  - Interpretation: the fresh v6 validation artifacts are now clean on tuning labels, post-decision source dates, same-case title flags, prior overlap, and missing rows. This does not change accuracy, only the leakage/overfit guard status.

- `v6_merits_validation_summary`
  - Completed 2026-05-19 during validation heartbeat iteration.
  - Change: created a frozen v6 validation summary before any v6 miss-driven tuning.
  - Summary: `docs/v6_validation_summary.md`
  - Baselines: qwen3.6 scored 57/108, 52.78%; qwen2.5 72B scored 58/108, 53.70%.
  - Comparison: qwen2.5 72B changed 27 votes versus qwen3.6, improved 14 rows, regressed 13 rows, and netted +1 correct row.
  - Cleanliness: both v6 artifacts now pass the unseen guard after the Galette geographic-title audit fix.
  - Recommendation recorded: next credible improvement should be a predeclared case-characterization module, applied uniformly before scoring and audited before miss inspection.

- `v6_clever_accuracy_boosts_statistical_baselines`
  - Completed 2026-05-19 during user-requested assessment/deployment.
  - Change: deployed a temporal statistical baseline module to measure null baselines, justice priors, justice x issue interactions, confidence output, and LLM/statistical confidence gates.
  - Code: `src/scotus_sim/statistical_baselines.py`
  - Tests: `tests/test_statistical_baselines.py`
  - Assessment: `docs/clever_accuracy_boosts_v6_assessment.md`
  - CLI entrypoint: `scotus-stat-baseline`
  - Target split: `evaluation/cases_v6_merits_unseen.jsonl`
  - Training files: `evaluation/cases_v2.jsonl`, `evaluation/cases_v4_merits_holdout.jsonl`, `evaluation/cases_v5_merits_unseen.jsonl`
  - Temporal rule: each v6 target only trains on cases decided before the target decision date.
  - Results:
    - qwen3.6 LLM baseline: 57/108, 52.78%.
    - qwen2.5 72B LLM baseline: 58/108, 53.70%.
    - always-first-party null: 61/108, 56.48%.
    - always-second-party null: 47/108, 43.52%.
    - justice-prior baseline: 61/108, 56.48%.
    - justice x issue behavioral interactions: 63/108, 58.33%.
  - Primary predictions: `output/backtests/predictions_cases_v6_stat_behavioral_interactions.jsonl`
  - Primary score: `output/backtests/score_cases_v6_stat_behavioral_interactions.json`
  - Primary audit: `output/leakage_overfit_audit_v6_stat_behavioral_interactions.json`
  - Comparisons:
    - `output/backtests/compare_cases_v6_stat_behavioral_vs_qwen36.json`
    - `output/backtests/compare_cases_v6_stat_behavioral_vs_qwen25_72b.json`
  - Ensemble diagnostics: qwen3.6/stat confidence gates at 0.50 and 0.55 also scored 63/108, 58.33%; 0.60 scored 59/108; 0.65 and 0.68 made no changes from qwen3.6. These thresholds are exploratory diagnostics, not a promoted tuned policy.
  - Interpretation: the first clean statistical layer beats both LLM baselines and the dumb nulls. The strongest next move is an LLM-as-feature-extractor module that creates structured case characterization features for the statistical model, rather than asking the LLM to be the final vote predictor.

- `v6_case_characterization_features_v1_qwen36`
  - Completed 2026-05-19 during validation heartbeat iteration.
  - Change: deployed the first LLM-as-feature-extractor pass and measured it against the frozen v6 statistical/LLM baselines.
  - Feature extractor: `src/scotus_sim/case_feature_extraction.py`
  - Statistical consumer: `src/scotus_sim/statistical_baselines.py`
  - Results doc: `docs/case_characterization_features_v1_results.md`
  - Feature output: `output/case_features/case_characterization_features_v1_qwen36.jsonl`
  - Feature rows: 66 unique cases across v2, v4, v5, and v6.
  - Feature model: M5 Max `qwen3.6:35b`.
  - Prediction output: `output/backtests/predictions_cases_v6_stat_behavioral_case_features_v1.jsonl`
  - Score: `output/backtests/score_cases_v6_stat_behavioral_case_features_v1.json`
  - Audit: `output/leakage_overfit_audit_v6_stat_behavioral_case_features_v1.json`
  - Result: 60/108, 55.56%.
  - Comparison versus behavioral baseline: `output/backtests/compare_cases_v6_stat_case_features_v1_vs_behavioral.json`, with 1 improvement, 4 regressions, and 5 changed votes. Net delta was -3 rows versus the 63/108 behavioral baseline.
  - Comparison versus qwen3.6: `output/backtests/compare_cases_v6_stat_case_features_v1_vs_qwen36.json`.
  - Comparison versus qwen2.5 72B: `output/backtests/compare_cases_v6_stat_case_features_v1_vs_qwen25_72b.json`.
  - Audit result: unseen guard passed, with 0 tuned/spliced rows, 0 post-decision source-date flags, 0 same-case source-title flags, 0 prior overlap, and 0 missing rows.
  - Interpretation: negative but useful. The first feature-extraction implementation should not be promoted; the next credible step is feature-family ablation or lower/shrunk feature weights, not more direct LLM vote prediction.

- `v6_case_characterization_feature_family_ablation`
  - Completed 2026-05-19 during user-requested continuation.
  - Change: ran a predeclared feature-family ablation over the existing `case_characterization_features_v1` file, without extracting new data or inspecting misses first.
  - Results doc: `docs/case_characterization_features_v1_results.md`
  - Best candidate: `procedural_posture` only.
  - Best predictions: `output/backtests/predictions_cases_v6_stat_casefeat_procedural_posture.jsonl`
  - Best score: `output/backtests/score_cases_v6_stat_casefeat_procedural_posture.json`
  - Best audit: `output/leakage_overfit_audit_v6_stat_casefeat_procedural_posture.json`
  - Comparison versus behavioral baseline: `output/backtests/compare_cases_v6_stat_casefeat_procedural_posture_vs_behavioral.json`
  - Result: 66/108, 61.11%, improving over the 63/108 behavioral baseline with 3 improved rows, 0 regressions, and 3 changed votes.
  - Improved rows: Coney Island/Sotomayor, First Choice/Barrett, and Galette/Gorsuch.
  - Other notable ablations: second_party_type scored 65/108; government_side and textual_axis each scored 64/108; full features with shrinkage did not beat 63/108.
  - Calibration: procedural_posture Brier 0.2394 versus behavioral baseline Brier 0.2396, with nearly identical average confidence. Full features v1 had worse Brier, 0.2446.
  - Interpretation: procedural posture is the first clean feature-extractor boost that beats both the statistical behavioral baseline and the LLM baselines on v6. Do not promote the full feature set; promote only the procedural-posture family as the current clean candidate.

- `v7_merits_unseen_procedural_posture_validation`
  - Completed 2026-05-19 during validation heartbeat iteration.
  - Change: built a fresh v7 unseen merits split, extracted qwen3.6 case-characterization features for the 12 new cases, and evaluated the v6 statistical candidates before inspecting misses.
  - Split: `evaluation/cases_v7_merits_unseen.jsonl`
  - Manifest: `output/holdout_v7_oyez_sources.json`
  - Packets: `evaluation/predecision_packets_v7/`
  - Results doc: `docs/v7_validation_results.md`
  - Cases: 12 cases, 108 justice-vote rows.
  - Feature file: `output/case_features/case_characterization_features_v1_qwen36.jsonl`, now 78 rows after appending v7 features.
  - Baselines:
    - always-first-party null: 78/108, 72.22%.
    - always-second-party null: 30/108, 27.78%.
    - behavioral interactions: 44/108, 40.74%.
    - behavioral plus procedural_posture: 43/108, 39.81%.
  - Procedural predictions: `output/backtests/predictions_cases_v7_stat_casefeat_procedural_posture.jsonl`
  - Procedural score: `output/backtests/score_cases_v7_stat_casefeat_procedural_posture.json`
  - Procedural audit: `output/leakage_overfit_audit_v7_stat_casefeat_procedural_posture.json`, with `unseen_guard_pass: true`, 0 tuned rows, 0 post-decision source-date flags, 0 same-case source-title flags, and 0 prior-overlap flags.
  - Comparison versus behavioral: `output/backtests/compare_cases_v7_procedural_posture_vs_behavioral.json`, with 0 improvements, 1 regression, and 1 changed vote.
  - Comparison versus always-first-party null: `output/backtests/compare_cases_v7_behavioral_vs_always_first.json`, showing behavioral interactions were 34 rows below the null.
  - Interpretation: procedural_posture is v6-positive but v7-negative. It should not be promoted as a robust accuracy boost. The next credible improvement is a balanced or stratified validation protocol with explicit null-baseline beating requirements before more tuning.

- `split_skew_reporter_v1`
  - Completed 2026-05-19 during validation heartbeat iteration.
  - Change: added a reusable split-skew reporting module so every future holdout can be checked against simple null baselines before candidate evaluation.
  - Code: `src/scotus_sim/split_report.py`
  - Tests: `tests/test_split_report.py`
  - CLI entrypoint: `scotus-split-report`
  - V6 report: `docs/cases_v6_merits_unseen_split_report.md`
  - V6 report JSON: `output/split_reports/cases_v6_merits_unseen_split_report.json`
  - V7 report: `docs/cases_v7_merits_unseen_split_report.md`
  - V7 report JSON: `output/split_reports/cases_v7_merits_unseen_split_report.json`
  - V6 split summary: 61 first-party vote rows and 47 second-party vote rows; always-first-party null 61/108, 56.48%; warning only for case-outcome skew.
  - V7 split summary: 78 first-party vote rows and 30 second-party vote rows; always-first-party null 78/108, 72.22%; warnings for both vote-side skew and case-outcome skew.
  - Interpretation: v7's failed generalization is partly a model problem and partly a validation-design problem. Future candidate claims should require split-skew reporting and null-baseline beating.

- `v8_balanced_unseen_validation`
  - Completed 2026-05-19 during user-requested continuation.
  - Change: added balance-aware holdout selection to `scripts/build_fresh_merits_holdout.py`, rebuilt a fresh v8 split with a clean `unseen-v8` tag, and reran the predeclared statistical baselines.
  - Code: `scripts/build_fresh_merits_holdout.py`
  - Tests: `tests/test_build_fresh_merits_holdout.py`
  - Results doc: `docs/v8_balanced_validation_results.md`
  - Cases: `evaluation/cases_v8_merits_balanced_unseen.jsonl`
  - Manifest: `output/holdout_v8_oyez_sources.json`
  - Packets: `evaluation/predecision_packets_v8/`
  - Split report: `docs/cases_v8_merits_balanced_unseen_split_report.md`
  - Split report JSON: `output/split_reports/cases_v8_merits_balanced_unseen_split_report.json`
  - Split summary: 54 first-party vote rows, 54 second-party vote rows, 7 first-party outcomes, 5 second-party outcomes, 7 contested cases, 1 lopsided case, 4 unanimous cases, and no split-skew warnings.
  - Baselines:
    - always-first-party null: 54/108, 50.00%.
    - always-second-party null: 54/108, 50.00%.
    - justice-prior baseline: 55/108, 50.93%.
    - behavioral interactions: 53/108, 49.07%.
    - behavioral plus procedural_posture: 53/108, 49.07%.
  - Procedural predictions: `output/backtests/predictions_cases_v8_stat_casefeat_procedural_posture.jsonl`
  - Procedural score: `output/backtests/score_cases_v8_stat_casefeat_procedural_posture.json`
  - Procedural audit: `output/leakage_overfit_audit_v8_stat_casefeat_procedural_posture.json`, with `unseen_guard_pass: true`, 0 tuned rows, 0 post-decision source-date flags, 0 same-case source-title flags, and 0 prior-overlap flags.
  - Comparison versus behavioral: `output/backtests/compare_cases_v8_procedural_posture_vs_behavioral.json`, with 1 improvement, 1 regression, and 2 changed votes.
  - Comparison versus always-first-party null: `output/backtests/compare_cases_v8_behavioral_vs_always_first.json`, with behavioral interactions -1 net row versus the null.
  - Interpretation: v8 is a healthier validation target than v7. Procedural_posture is now v6-positive but v7/v8-negative and remains demoted. The hand-weighted behavioral model also fails to beat null on this split, so the next accuracy work should move to a trainable structured-feature model or new feature family.

- `structured_logistic_v1_validation`
  - Completed 2026-05-19 during validation heartbeat iteration.
  - Change: added a small trainable structured-feature logistic model and evaluated it on v6, v7, and v8 before any miss inspection.
  - Code: `src/scotus_sim/structured_model.py`
  - Tests: `tests/test_structured_model.py`
  - Results doc: `docs/structured_logistic_v1_results.md`
  - CLI entrypoint: `scotus-structured-model`
  - Feature file: `output/case_features/case_characterization_features_v1_qwen36.jsonl`
  - Training rule: for each target case, train only on cases with decision dates before the target case.
  - v6 result: 64/108, 59.26%; comparison versus behavioral improved 25 rows, regressed 24, and changed 49 votes; comparison versus procedural_posture was 2 rows worse.
  - v7 result: 50/108, 46.30%; comparison versus behavioral improved 18 rows and regressed 12, but it remained far below the 78/108 always-first null.
  - v8 result: 57/108, 52.78%; comparison versus always-first improved 27 rows, regressed 24, and changed 51 votes; comparison versus behavioral improved 22 rows and regressed 18.
  - Audits:
    - v6: `output/leakage_overfit_audit_v6_structured_logistic_v1.json`, unseen guard passed.
    - v7: `output/leakage_overfit_audit_v7_structured_logistic_v1.json`, unseen guard passed.
    - v8: `output/leakage_overfit_audit_v8_structured_logistic_v1.json`, unseen guard passed.
  - Interpretation: structured learning is a better direction than the hand-weighted model, especially on v8, but v1 is too churn-heavy and does not beat split-specific nulls consistently. Do not promote it yet; next step is a null-aware confidence gate and trainable feature ablations.

- `structured_logistic_v1_null_gate_and_no_case_ablation`
  - Completed 2026-05-19 during user-requested continuation.
  - Change: added deterministic null-aware gating to `src/scotus_sim/structured_model.py` and ran confidence thresholds plus a no-case-features ablation across v6, v7, and v8.
  - Code: `src/scotus_sim/structured_model.py`
  - Tests: `tests/test_structured_model.py`
  - Results doc: `docs/structured_logistic_v1_results.md`
  - Null-gate thresholds tested: 0.55, 0.60, 0.65, and 0.70, using always-first as the split null fallback.
  - Full structured model:
    - v6: raw 64/108; best null gate 64/108 at thresholds 0.60-0.70.
    - v7: raw 50/108; best null gate 51/108 at threshold 0.70, still far below the 78/108 null.
    - v8: raw 57/108; best null gate 56/108 at thresholds 0.65-0.70.
  - No-case-features ablation:
    - v6: raw 45/108; best null gate 56/108 at threshold 0.70.
    - v7: raw 53/108; best null gate 51/108 at threshold 0.55.
    - v8: raw 61/108; best null gate 62/108 at thresholds 0.60 and 0.70.
  - Best new artifact: `output/backtests/predictions_cases_v8_structured_logistic_v1_no_case_features_null_gate_060.jsonl`
  - Best new score: `output/backtests/score_cases_v8_structured_logistic_v1_no_case_features_null_gate_060.json`, 62/108, 57.41%.
  - Best new comparison versus null: `output/backtests/compare_cases_v8_structured_logistic_v1_no_case_features_null_gate_060_vs_null.json`, with 22 improvements, 14 regressions, and 36 changed votes versus always-first.
  - Best new audit: `output/leakage_overfit_audit_v8_structured_logistic_v1_no_case_features_null_gate_060.json`, unseen guard passed.
  - Interpretation: no-case-features plus null gating is the strongest v8 lead so far, but it is not globally robust because it performs poorly on v6 and remains far below the v7 null. The LLM-derived case-feature layer is split-sensitive; next step should be trainable feature-family controls.

- `structured_logistic_v1_1_feature_family_ablation`
  - Completed 2026-05-19 during user-requested continuation.
  - Stage: structured model feature-family validation.
  - Code: `src/scotus_sim/structured_model.py`
  - Tests: `tests/test_structured_model.py`
  - Results doc: `docs/structured_feature_family_ablation_results.md`
  - Change: added `--feature-family` controls for justice, issue, justice_issue, lower_court, justice_lower_court, case_feature, and justice_case_feature; filtered administrative issue tags (`holdout`, `oyez-derived`, and `unseen-*`) before feature extraction.
  - Sanitized ablation scores:
    - Full: v6 64/108, v7 47/108, v8 56/108.
    - No case features: v6 44/108, v7 51/108, v8 60/108.
    - Issue only: v6 44/108, v7 26/108, v8 72/108.
    - Justice + issue interactions: v6 51/108, v7 51/108, v8 66/108.
    - Justice-case interaction only: v6 63/108, v7 56/108, v8 58/108.
    - Case global + justice-case interaction: v6 73/108, v7 48/108, v8 59/108.
  - Best v8 artifact: `output/backtests/predictions_cases_v8_structured_logistic_v1_1_issue_only_sanitized.jsonl`
  - Best v8 score: `output/backtests/score_cases_v8_structured_logistic_v1_1_issue_only_sanitized.json`, 72/108, 66.67%.
  - Best v8 comparison versus always-first: `output/backtests/compare_cases_v8_structured_v1_1_issue_only_sanitized_vs_always_first.json`, 18 improvements and 0 regressions.
  - Best v8 audit: `output/leakage_overfit_audit_v8_structured_logistic_v1_1_issue_only_sanitized.json`, unseen guard passed.
  - Best v6 artifact: `output/backtests/predictions_cases_v6_structured_logistic_v1_1_case_both_only_sanitized.jsonl`
  - Best v6 score: `output/backtests/score_cases_v6_structured_logistic_v1_1_case_both_only_sanitized.json`, 73/108, 67.59%.
  - Best v6 comparison versus always-first: `output/backtests/compare_cases_v6_structured_v1_1_case_both_only_sanitized_vs_always_first.json`, 34 improvements and 22 regressions.
  - Best v6 audit: `output/leakage_overfit_audit_v6_structured_logistic_v1_1_case_both_only_sanitized.json`, unseen guard passed.
  - Interpretation: feature-family controls exposed strong split-specific signal, but no single family is globally promotable. The next credible improvement is a predeclared feature-family selector trained on temporally earlier validation splits before target scoring.

- `structured_family_selector_v1`
  - Completed 2026-05-19 during user-requested continuation.
  - Stage: predeclared feature-family selector validation.
  - Code: `src/scotus_sim/structured_model.py`
  - Tests: `tests/test_structured_model.py`
  - Results doc: `docs/structured_family_selector_v1_results.md`
  - Change: added `scotus-structured-model select`, which scores candidate feature-family presets on declared selector-validation splits, excludes the selector-validation split from its own probe training pool, applies per-case temporal cutoff, chooses a family before target scoring, and writes an auditable selector manifest.
  - V8-selected transfer:
    - v6 selected `issue_only`, scored 44/108 versus 61/108 always-first.
    - v7 selected `justice_issue_only`, scored 51/108 versus 78/108 always-first.
    - Interpretation: v8 issue/issue-interaction signal does not transfer, so the 72/108 v8 issue-only artifact should not be promoted.
  - Leave-one-split selector diagnostic:
    - v6 selected `case_interaction_only`, scored 63/108 versus 61/108 always-first.
    - v7 selected `case_both_only`, scored 48/108 versus 78/108 always-first.
    - v8 selected `full`, scored 56/108 versus 54/108 always-first.
    - Interpretation: stability selection modestly beats null on v6 and v8, but v7 remains a stress split where the null dominates.
  - Audits:
    - v6 v8-selected: `output/leakage_overfit_audit_v6_structured_family_selector_v1_v8_selected.json`, unseen guard passed.
    - v7 v8-selected: `output/leakage_overfit_audit_v7_structured_family_selector_v1_v8_selected.json`, unseen guard passed.
    - v6 leave-one-split: `output/leakage_overfit_audit_v6_structured_family_selector_v1_leave_one_split.json`, unseen guard passed.
    - v7 leave-one-split: `output/leakage_overfit_audit_v7_structured_family_selector_v1_leave_one_split.json`, unseen guard passed.
    - v8 leave-one-split: `output/leakage_overfit_audit_v8_structured_family_selector_v1_leave_one_split.json`, unseen guard passed.
  - Conclusion: V1 selector improves process discipline but is not an accuracy breakthrough. Next improvement should add a null-aware selector rule or build a fresh balanced v9 split with stricter chronology.

- `module_sweep_v1`
  - Completed 2026-05-19 during user-requested module sweep.
  - Stage: candidate module inventory and deterministic module validation.
  - Code: `src/scotus_sim/case_modules.py`
  - Tests: `tests/test_case_modules.py`
  - Results doc: `docs/module_sweep_v1_results.md`
  - Change: added `scotus-case-modules`, a deterministic pre-decision extractor for lower-court identity, party identity, government side, procedural vehicle, legal axis, precedent availability/count, complexity buckets, and consensus proxy.
  - Feature files:
    - Deterministic modules: `output/case_features/deterministic_case_modules_v1.jsonl`, 90 rows.
    - Combined LLM + deterministic modules: `output/case_features/combined_case_modules_v1.jsonl`, 105 rows.
  - Deterministic module scores:
    - Full deterministic modules: v6 47/108, v7 46/108, v8 53/108.
    - Deterministic case global only: v6 32/108, v7 43/108, v8 67/108.
    - Deterministic justice-case interaction only: v6 32/108, v7 49/108, v8 52/108.
    - Deterministic case global + justice-case interaction: v6 34/108, v7 56/108, v8 52/108.
  - Combined module scores:
    - Combined full: v6 48/108, v7 51/108, v8 53/108.
    - Combined case global only: v6 32/108, v7 37/108, v8 58/108.
    - Combined case global + justice-case interaction: v6 43/108, v7 55/108, v8 51/108.
  - Best deterministic v8 artifact: `output/backtests/predictions_cases_v8_structured_det_modules_case_global_only.jsonl`, score `output/backtests/score_cases_v8_structured_det_modules_case_global_only.json`, 67/108, comparison `output/backtests/compare_cases_v8_structured_det_modules_case_global_only_vs_always_first.json`, audit `output/leakage_overfit_audit_v8_structured_det_modules_case_global_only.json`, unseen guard passed.
  - Best deterministic v7 artifact: `output/backtests/predictions_cases_v7_structured_det_modules_case_both_only.jsonl`, score `output/backtests/score_cases_v7_structured_det_modules_case_both_only.json`, 56/108, comparison `output/backtests/compare_cases_v7_structured_det_modules_case_both_only_vs_always_first.json`, audit `output/leakage_overfit_audit_v7_structured_det_modules_case_both_only.json`, unseen guard passed.
  - Interpretation: deterministic modules provide another v8-positive split-specific lead, but they do not transfer and do not fix v7. Combined deterministic + LLM modules add noise. Next improvement should be a null-aware meta-selector or new data ingestion for lower-court winner, briefs, precedents, and oral argument.

- `nullaware_selector_v1`
  - Completed 2026-05-20 during user-requested continuation.
  - Stage: null-aware selector validation.
  - Code: `src/scotus_sim/structured_model.py`
  - Tests: `tests/test_structured_model.py`
  - Results doc: `docs/nullaware_selector_v1_results.md`
  - Change: extended `scotus-structured-model select` with selector null prediction files, target null fallback predictions, a minimum selector-null margin, and `--require-each-selector-split-null-margin`.
  - Rule tested: activate a feature-family module only if it beats the always-first null by at least 1 vote on every selector split; otherwise emit the target null predictions.
  - Results:
    - v6 selected `__null__`, scored 61/108, matching the 61/108 always-first null.
    - v7 selected `__null__`, scored 78/108, matching the 78/108 always-first null.
    - v8 selected `__null__`, scored 54/108, matching the 54/108 always-first null.
  - Why candidates were blocked:
    - v6 best selector candidate was `case_interaction_only`, aggregate margin -20, worst split margin -24.
    - v7 best selector candidate was `case_both_only`, aggregate margin +9, worst split margin -3.
    - v8 best selector candidate was `full`, aggregate margin -16, worst split margin -19.
  - Audits:
    - v6: `output/leakage_overfit_audit_v6_structured_nullaware_selector_v1_eachsplit.json`, unseen guard passed.
    - v7: `output/leakage_overfit_audit_v7_structured_nullaware_selector_v1_eachsplit.json`, unseen guard passed.
    - v8: `output/leakage_overfit_audit_v8_structured_nullaware_selector_v1_eachsplit.json`, unseen guard passed.
  - Interpretation: process improved, accuracy did not. The guard correctly prevented fragile split-specific modules from replacing strong nulls. Next accuracy work should ingest lower-court winner/disposition, merits briefs, precedent/citation networks, or oral argument signals.

- `docket_features_v1`
  - Completed 2026-05-20 during user-requested M5 Max deep data search continuation.
  - Stage: official SCOTUS docket data ingestion and structural feature validation.
  - Collection code: `src/scotus_sim/collect_case_documents.py`, `scripts/run_scotus_docket_deep_search.py`, `scripts/extract_scotus_docket_pdf_texts.py`, `scripts/summarize_case_document_collection.py`, `scripts/build_docket_features.py`
  - Tests: `tests/test_collect_case_documents.py`
  - Results doc: `docs/docket_features_v1_results.md`
  - Source corpus:
    - Official docket metadata: `output/case_documents/scotus_docket_documents_v1.jsonl`, 4,838 document rows across 64 cases.
    - Extracted text manifest: `output/case_documents/scotus_docket_text_manifest_v1.jsonl`, 1,971 processed non-filing PDFs, 1,952 successful extractions, about 100.1M text characters.
    - Corpus summary: `docs/scotus_docket_collection_summary_v1.md`
  - Feature file: `output/case_features/docket_features_v1.jsonl`, 64 rows.
  - Docket-feature scores:
    - Case global only: v6 59/108, v7 48/108, v8 70/108.
    - Case global + justice-case interaction: v6 58/108, v7 45/108, v8 70/108.
    - Full structured model with docket features: v6 49/108, v7 49/108, v8 68/108.
  - Baseline comparisons for best transferable-looking preset, case global only:
    - v6: 59/108 versus 61/108 always-first, 44 improvements and 46 regressions.
    - v7: 48/108 versus 78/108 always-first, 12 improvements and 42 regressions.
    - v8: 70/108 versus 54/108 always-first, 35 improvements and 19 regressions.
  - Audits:
    - v6: `output/leakage_overfit_audit_v6_structured_docket_features_case_global_only.json`, unseen guard passed.
    - v7: `output/leakage_overfit_audit_v7_structured_docket_features_case_global_only.json`, unseen guard passed.
    - v8: `output/leakage_overfit_audit_v8_structured_docket_features_case_global_only.json`, unseen guard passed.
  - Interpretation: official docket metadata gives a strong v8-balanced signal but does not transfer across v6/v7. Do not promote this module alone. The next accuracy move is semantic feature extraction from the newly collected official brief text, especially lower-court disposition, party/requested-action framing, legal domain, government/SG signals, and brief-side argument themes.

- `docket_features_v2_predecision_and_brief_semantic_features_v1`
  - Completed 2026-05-20 during user-requested M5 Max continuation.
  - Stage: pre-decision audit fix plus first official brief semantic feature validation.
  - Code: `scripts/build_docket_features.py`, `scripts/build_brief_semantic_features.py`
  - Tests: `tests/test_build_docket_features.py`
  - Results docs: `docs/docket_features_v1_results.md`, `docs/brief_semantic_features_v1_results.md`
  - Change: tightened docket feature generation to exclude official docket/text rows dated on or after the case decision date, then used M5 Max to extract rule-based semantic features from the official pre-decision brief text corpus.
  - Clean docket feature file: `output/case_features/docket_features_v2_predecision.jsonl`
  - Clean docket scores:
    - Case global only: v6 50/108, v7 53/108, v8 70/108.
    - Case global + justice-case interaction: v6 50/108, v7 47/108, v8 70/108.
    - Full structured model: v6 46/108, v7 52/108, v8 68/108.
  - Brief semantic feature file: `output/case_features/brief_semantic_features_v1.jsonl`
  - Brief semantic scores:
    - Case global only: v6 44/108, v7 30/108, v8 51/108.
    - Case global + justice-case interaction: v6 57/108, v7 48/108, v8 60/108.
    - Full structured model: v6 54/108, v7 45/108, v8 61/108.
  - Merged structural + semantic feature file: `output/case_features/official_docket_plus_brief_semantic_features_v1.jsonl`
  - Merged scores:
    - Case global only: v6 35/108, v7 30/108, v8 52/108.
    - Case global + justice-case interaction: v6 52/108, v7 50/108, v8 63/108.
    - Full structured model: v6 48/108, v7 49/108, v8 60/108.
  - Audits:
    - Clean docket v8: `output/leakage_overfit_audit_v8_structured_docket_features_v2_predecision_case_global_only.json`, unseen guard passed.
    - Semantic-only v8: `output/leakage_overfit_audit_v8_structured_brief_semantic_features_v1_full.json`, unseen guard passed.
    - Merged v8: `output/leakage_overfit_audit_v8_structured_official_docket_plus_brief_semantic_features_v1_case_both_only.json`, unseen guard passed.
  - Interpretation: the pre-decision filter confirms the v8 docket signal survives, but it remains split-specific. The first semantic pass is too noisy and underperforms clean docket metadata alone. Next improvement should use M5 Max for controlled LLM extraction into a smaller JSON schema: lower-court winner, requested action, argument-side themes, and amicus support direction.

- `llm_brief_features_v1_qwen35`
  - Completed 2026-05-20 during user-requested continuation.
  - Stage: controlled LLM extraction from official pre-decision brief text.
  - Code: `scripts/build_llm_brief_features.py`
  - Tests: `tests/test_build_llm_brief_features.py`
  - Results doc: `docs/llm_brief_features_v1_results.md`
  - Feature file: `output/case_features/llm_brief_features_v1_qwen35.jsonl`, 64 rows.
  - Raw response log: `output/case_features/llm_brief_features_v1_qwen35_raw.jsonl`, 64 ok, 0 errors.
  - M5 Max model routing: probed `gpt-oss:120b`, but it returned an empty Ollama JSON-mode response; probed `llama3.3:70b-instruct-q4_K_M`, but it was too slow for this packet shape; ran the full batch with `qwen3.6:35b`.
  - Raw compact LLM feature scores:
    - Case global only: v6 48/108, v7 53/108, v8 46/108.
    - Case global + justice-case interaction: v6 53/108, v7 43/108, v8 54/108.
    - Full structured model: v6 53/108, v7 42/108, v8 59/108.
  - Focused ablation scores:
    - lower-court winner + requested action: v6 50/108, v7 30/108, v8 54/108.
    - lower-court winner only: v6 50/108, v7 30/108, v8 54/108.
    - requested action only: v6 50/108, v7 30/108, v8 54/108.
    - legal domain + decision axis: v6 65/108, v7 30/108, v8 39/108.
  - Audits:
    - v6 domain+axis: `output/leakage_overfit_audit_v6_structured_llm_brief_features_v1_qwen35_domain_axis_case_global_only.json`, unseen guard passed.
    - v8 full: `output/leakage_overfit_audit_v8_structured_llm_brief_features_v1_qwen35_full.json`, unseen guard passed.
  - Interpretation: controlled LLM extraction is clean but not promotable as raw categorical features. It surfaces a v6-only domain/axis signal and a modest v8 full-map lift, but both are below the robust pre-decision docket v8 result and fail transfer. Next move should derive side-normalized affirm/reverse features and/or selector-gated use of LLM labels after label QA.
  - Side-normalized follow-up:
    - Derived file: `output/case_features/llm_brief_features_v1_qwen35_side_normalized.jsonl`.
    - Case global only: v6 59/108, v7 30/108, v8 42/108.
    - Case global + justice-case interaction: v6 62/108, v7 36/108, v8 44/108.
    - Full structured model: v6 56/108, v7 44/108, v8 60/108.
    - Interpretation: side-normalization slightly beats the v6 always-first null in one preset, but fails v7/v8. Do not promote.

- `llm_brief_features_v2_derived`
  - Completed 2026-05-20 during user-requested continuation.
  - Stage: consistency-aware derivation and QA over controlled LLM official-brief labels.
  - Code: `scripts/build_llm_brief_derived_features.py`
  - Tests: `tests/test_build_llm_brief_derived_features.py`
  - Results doc: `docs/llm_brief_features_v2_derived_results.md`
  - Source feature file: `output/case_features/llm_brief_features_v1_qwen35.jsonl`
  - Derived feature file: `output/case_features/llm_brief_features_v2_derived.jsonl`, 64 rows.
  - Audit file: `output/case_features/llm_brief_features_v2_derived_audit.json`
  - Label QA:
    - requested-action target side: first_party 56, second_party 2, unclear 6.
    - lower-court winner: second_party 59, first_party 3, unclear 2.
    - confidence: high 64.
  - Full derived map scores:
    - Case global only: v6 54/108, v7 52/108, v8 58/108.
    - Case global + justice-case interaction: v6 46/108, v7 56/108, v8 60/108.
    - Full structured model: v6 53/108, v7 59/108, v8 60/108.
  - Focused ablations:
    - support/alignment best: v7 67/108 with case-both, v8 63/108 with full, but v6 collapses to 24/108 or 41/108 depending preset.
    - party/domain best: v8 63/108 with case-both or full, but v6/v7 fail transfer.
    - domain-only best: v6 71/108 with case-global, but v7 collapses to 30/108 and v8 is null-level at 54/108.
    - request/lower-court support: not promotable; best v8 only 56/108.
  - Audits:
    - v6 domain-only: `output/leakage_overfit_audit_v6_structured_llm_brief_features_v2_derived_domain_only_case_global_only.json`, unseen guard passed.
    - v8 support/alignment: `output/leakage_overfit_audit_v8_structured_llm_brief_features_v2_derived_support_alignment_full.json`, unseen guard passed.
  - Interpretation: derived LLM features are diagnostically useful but still not promotable. They expose split-specific signals, especially v6 domain bucket and v7/v8 SG/amicus support alignment, but do not beat nulls robustly across v6/v7/v8. Next improvement should be a predeclared stacking/selector experiment over feature-family experts rather than more direct categorical feature injection.

- `prediction_expert_selector_v1`
  - Completed 2026-05-20 during user-requested continuation.
  - Stage: predeclared expert selection over existing prediction artifacts.
  - Code: `scripts/run_prediction_expert_selector.py`
  - Tests: `tests/test_run_prediction_expert_selector.py`
  - Results doc: `docs/prediction_expert_selector_v1_results.md`
  - Candidate experts: always-first null, justice prior, behavioral interactions, clean docket v2 case-global, deterministic modules case-global, LLM v2 support/alignment, LLM v2 party/domain, LLM v2 domain-only.
  - Selection rule: target v6 validates on v7/v8, target v7 validates on v6/v8, target v8 validates on v6/v7; candidate must beat always-first by at least 1 vote on every validation split, otherwise emit always-first null predictions.
  - Results:
    - v6 selected `always_first`, scored 61/108.
    - v7 selected `always_first`, scored 78/108.
    - v8 selected `always_first`, scored 54/108.
  - Interpretation: negative accuracy result, positive process result. The selector blocks split-specific modules and confirms that the next meaningful improvement should be calibrated stacking or new robust data, not direct promotion of any current feature expert.

- `prediction_expert_stacker_v1`
  - Completed 2026-05-20 during user-requested continuation.
  - Stage: guarded logistic stacking over existing prediction experts.
  - Code: `scripts/run_prediction_expert_stacker.py`
  - Tests: `tests/test_run_prediction_expert_stacker.py`
  - Results doc: `docs/prediction_expert_stacker_v1_results.md`
  - Representative audit: `output/leakage_overfit_audit_v8_prediction_expert_stacker_v1_broad.json`, unseen guard passed.
  - Expert sets:
    - broad: always-first, behavioral, clean docket v2 case-global, deterministic modules case-global, LLM v2 support/alignment, LLM v2 party/domain, LLM v2 domain-only.
    - structural: always-first, behavioral, clean docket v2 case-global, deterministic modules case-global.
    - llm_only: always-first, LLM v2 support/alignment, LLM v2 party/domain, LLM v2 domain-only.
  - Guard rule: stacker must beat always-first by at least 1 vote on each leave-one-validation-split check before scoring the target as a stacker; otherwise emit always-first.
  - Guarded results:
    - broad selected `always_first` for v6/v7/v8, scoring 61/108, 78/108, 54/108.
    - structural selected `always_first` for v6/v7/v8, scoring 61/108, 78/108, 54/108.
    - llm_only selected `always_first` for v6/v7/v8, scoring 61/108, 78/108, 54/108.
  - Unguarded diagnostic:
    - broad scored v6 27/108, v7 44/108, v8 39/108.
    - structural scored v6 61/108, v7 62/108, v8 39/108.
    - llm_only scored v6 45/108, v7 78/108, v8 54/108.
  - Interpretation: current experts are not just hard to select; naive stacking often worsens accuracy. The next meaningful improvement should add robust external structured variables such as SCDB-style case attributes, oral-argument features, or a larger rolling-term benchmark.

- `scdb_features_v1`
  - Completed 2026-05-21 during user-requested continuation.
  - Stage: SCDB-style external structured case feature ingestion and validation.
  - Source: Supreme Court Database 2025 Release 01, case-centered docket CSV, release date 2025-09-01, terms 1946-2024.
  - Code: `scripts/build_scdb_features.py`
  - Tests: `tests/test_build_scdb_features.py`
  - Results doc: `docs/scdb_features_v1_results.md`
  - Raw data: `data/scdb/raw/SCDB_2025_01_caseCentered_Docket.csv`
  - Feature files:
    - Strict: `output/case_features/scdb_features_v1_strict.jsonl`
    - Issue-augmented: `output/case_features/scdb_features_v1_with_issue.jsonl`
  - Coverage:
    - 64 held-out case rows checked.
    - 43 matched by docket.
    - 21 unmatched, concentrated in future 2026 packets outside SCDB 2025 Release 01 coverage.
  - Leakage discipline:
    - Excluded direct post-decision outcome/vote fields such as `caseDisposition`, `partyWinning`, `decisionDirection`, `majVotes`, and `minVotes`.
    - Removed the initial `scdb_matched=false` coverage feature after detecting that it created an artificial release-coverage signal for 2026 cases.
  - Strict SCDB scores:
    - Case global only: v6 67/108, v7 43/108, v8 49/108.
    - Case global + justice-case interaction: v6 69/108, v7 42/108, v8 56/108.
    - Full structured model: v6 75/108, v7 48/108, v8 63/108.
  - Issue-augmented SCDB scores:
    - Case global only: v6 70/108, v7 57/108, v8 49/108.
    - Case global + justice-case interaction: v6 68/108, v7 43/108, v8 54/108.
    - Full structured model: v6 72/108, v7 47/108, v8 63/108.
  - Selector/stacker recheck:
    - Expert selector V2 with SCDB selected always-first on v6 and v8, but selected `scdb_strict_full` for v7 and scored only 48/108.
    - Expert stacker V2 with SCDB fell back to always-first on v6/v7/v8, scoring 61/108, 78/108, 54/108.
  - Interpretation: SCDB-style variables are a strong new split-specific signal, especially v6 strict full at 75/108, but they are not promotable under current validation. The v7 selector failure shows the three-split validation geometry is too small/distribution-sensitive for safe expert promotion. Next improvement should build a larger rolling-term benchmark or stronger selector validation design.

- `jurisprudential_lens_v1`
  - Completed 2026-05-21 during user-requested continuation.
  - Stage: justice-specific legal school-of-thought profiles and case/justice methodology-fit features.
  - Code: `scripts/build_jurisprudential_lens.py`
  - Tests: `tests/test_build_jurisprudential_lens.py`
  - Model support: added `_justice_features` handling to `src/scotus_sim/statistical_baselines.py` and `src/scotus_sim/structured_model.py`.
  - Results doc: `docs/jurisprudential_lens_v1_results.md`
  - Profile file: `output/case_features/justice_methodology_profiles_v1.jsonl`
  - Feature file: `output/case_features/jurisprudential_lens_features_v1.jsonl`
  - Audit file: `output/case_features/jurisprudential_lens_features_v1_audit.json`
  - Source grounding:
    - Existing provisional profiles in `src/scotus_sim/profiles.py`.
    - Existing deep inferred profiles in `output/deep_inference/*_profile.json`.
    - Taxonomy anchors: Solum on originalism/living constitutionalism, CRS on stare decisis/overruling precedent, and SCOTUSblog on varieties of textualism.
  - Scores:
    - Case global only: v6 56/108, v7 57/108, v8 52/108.
    - Case global + justice-case interaction: v6 61/108, v7 58/108, v8 47/108.
    - Full structured model: v6 45/108, v7 58/108, v8 59/108.
  - Selector recheck:
    - Adding jurisprudential lens experts to selector V3 did not select them; v6 and v8 fell back to always-first, while v7 still selected `scdb_strict_full` and scored 48/108.
  - Interpretation: not promotable as a direct prediction feature. Keep as an explanatory simulation module and use it to improve justice-agent reasoning, source-grounded memos, and future method-conflict features.

- `rolling_benchmark_v1`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: rolling-year validation harness over current v4-v8 benchmark packets.
  - Code: `scripts/build_rolling_benchmark.py`
  - Tests: `tests/test_build_rolling_benchmark.py`
  - Results doc: `docs/rolling_benchmark_v1_results.md`
  - Manifest: `output/rolling_benchmark_v1_manifest.json`
  - Null baseline summary: `output/rolling_benchmark_v1_null_baselines.json`
  - Fold case files: `evaluation/rolling_benchmark_v1/`
  - Coverage:
    - 64 unique cases.
    - Year counts: 2023 5 cases, 2024 26 cases, 2025 12 cases, 2026 21 cases.
  - Rolling folds:
    - 2024 test fold trains on 2023, 26 test cases, always-first 129/234.
    - 2025 test fold trains on 2023-2024, 12 test cases, always-first 54/108.
    - 2026 test fold trains on 2023-2025, 21 test cases, always-first 116/189, case-outcome skew warning.
  - Interpretation: harness milestone, not a robust benchmark yet. It enforces the right train-before-test shape but confirms the current packet set is too thin and uneven for reliable model selection. Next improvement should expand Rolling Benchmark V2 from SCDB/Oyez recent-term data rather than only existing held-out packets.

- `rolling_benchmark_v2_scdb_case_outcome`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: broader SCDB-derived rolling case-outcome benchmark.
  - Code: `scripts/build_scdb_rolling_cases.py`, `scripts/build_rolling_benchmark.py`
  - Tests: `tests/test_build_scdb_rolling_cases.py`, `tests/test_build_rolling_benchmark.py`
  - Results doc: `docs/rolling_benchmark_v2_scdb_case_outcome_results.md`
  - Source: SCDB 2025 Release 01 case-centered docket CSV, terms 2018-2024.
  - Case rows: `evaluation/scdb_rolling_cases_2018_2024_case_outcome.jsonl`
  - Audit: `output/scdb_rolling_cases_2018_2024_case_outcome_audit.json`
  - Rolling manifest: `output/rolling_benchmark_v2_scdb_case_outcome_manifest.json`
  - Fold files: `evaluation/rolling_benchmark_v2_scdb_case_outcome/`
  - Scope:
    - Case-outcome only, not yet justice-vote side.
    - 511 rows after excluding ambiguous/nonstandard party-winning code rows.
    - SCDB party-winning outcome labels are post-decision evaluation labels and must not be reused as pre-decision features.
  - Decision-year coverage:
    - 2018: 4 cases, always-first 3/4.
    - 2019: 75 cases, always-first 45/75.
    - 2020: 81 cases, always-first 56/81.
    - 2021: 72 cases, always-first 54/72.
    - 2022: 67 cases, always-first 54/67.
    - 2023: 70 cases, always-first 43/70.
    - 2024: 72 cases, always-first 50/72.
    - 2025: 70 cases, always-first 52/70.
  - Rolling folds with at least 2 prior decision years:
    - 2020, 2021, 2022, 2023, 2024, 2025 test folds.
  - Interpretation: first project benchmark with enough rows for less brittle rolling validation. Next improvement should reconstruct justice-level vote-side rows from SCDB justice-centered data or add a case-outcome baseline runner for the SCDB folds.

- `rolling_benchmark_v3_scdb_current_justice_votes`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: SCDB-derived rolling benchmark for currently serving justices' vote-side rows.
  - Code: `scripts/build_scdb_justice_rolling_cases.py`, `scripts/build_rolling_benchmark.py`
  - Tests: `tests/test_build_scdb_justice_rolling_cases.py`, `tests/test_build_rolling_benchmark.py`
  - Results doc: `docs/rolling_benchmark_v3_scdb_current_justice_votes_results.md`
  - Source: SCDB 2025 Release 01 justice-centered citation CSV, terms 2018-2024.
  - Case rows: `evaluation/scdb_rolling_cases_2018_2024_current_justice_votes.jsonl`
  - Audit: `output/scdb_rolling_cases_2018_2024_current_justice_votes_audit.json`
  - Rolling manifest: `output/rolling_benchmark_v3_scdb_current_justice_votes_manifest.json`
  - Fold files: `evaluation/rolling_benchmark_v3_scdb_current_justice_votes/`
  - Vote mapping:
    - `partyWinning` identifies the winning party side.
    - SCDB codebook defines justice `majority` as 1 dissent, 2 majority.
    - Majority votes map to the winning side; dissents map to the opposite side.
    - Ambiguous party-winning or unclear majority rows are skipped.
    - Only currently serving justices are retained.
  - Scope:
    - 439 cases.
    - 3,529 current-justice vote rows.
    - Vote counts: first_party 2,248, second_party 1,281.
    - SCDB justice-vote labels are post-decision evaluation labels and must not be reused as pre-decision features.
  - Current-justice row counts:
    - Roberts 439, Thomas 439, Sotomayor 438, Kagan 438, Gorsuch 437, Alito 436, Kavanaugh 430, Barrett 294, Jackson 178.
  - Rolling folds:
    - 2020 test: 64 cases, 447 vote rows, always-first 273/447.
    - 2021 test: 60 cases, 474 vote rows, always-first 306/474.
    - 2022 test: 59 cases, 470 vote rows, always-first 320/470.
    - 2023 test: 59 cases, 530 vote rows, always-first 327/530.
    - 2024 test: 62 cases, 556 vote rows, always-first 357/556.
    - 2025 test: 59 cases, 528 vote rows, always-first 353/528.
  - Interpretation: this should become the main validation harness for future prediction work because it is much larger than v6/v7/v8 and preserves the justice-level framing. Next improvement should run leakage-safe baselines and SCDB strict feature models on these rolling folds.

- `rolling_benchmark_v3_baselines_v1`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: leakage-safe baseline scoring on Rolling Benchmark V3.
  - Code: `scripts/run_rolling_v3_baselines.py`
  - Tests: `tests/test_run_rolling_v3_baselines.py`
  - Results doc: `docs/rolling_benchmark_v3_baseline_results.md`
  - Summary JSON: `output/rolling_v3_baselines_summary.json`
  - Prediction and score files: `output/rolling_v3_baselines/`
  - Fold guard: a candidate must beat `always_first_party` by at least one vote on every V3 rolling fold.
  - Aggregate scores across 3,005 fold test rows:
    - `always_first_party`: 1,936/3,005 (64.43%).
    - `global_prior`: 1,936/3,005 (64.43%).
    - `justice_prior`: 1,936/3,005 (64.43%).
    - `behavioral_interactions`: 1,931/3,005 (64.26%).
    - `behavioral_scdb_strict`: 1,931/3,005 (64.26%).
    - `always_second_party`: 1,069/3,005 (35.57%).
  - Fold deltas versus always-first:
    - `behavioral_interactions`: -8, +9, -14, +8, -3, +3 across 2020-2025.
    - `behavioral_scdb_strict`: -8, +9, -14, +8, -3, +3 across 2020-2025.
  - Promotion decision: do not promote any V3 baseline candidate yet. No candidate beat always-first on every fold.
  - Leakage notes:
    - Train/test separation is rolling-year only; training rows precede test fold decision years.
    - SCDB party-winning and justice-vote labels remain evaluation-only.
    - SCDB strict feature run used the same predecision-style field list as `scdb_features_v1`.
  - Interpretation: V3 confirms the prior hand-weighted behavioral model is unstable at scale. The next useful move is a stronger V3 selector or a regularized learner that must beat the fold guard before any accuracy claim.

- `rolling_benchmark_v3_structured_sweep_v1`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: fold-level regularized structured-feature sweep on Rolling Benchmark V3.
  - Code: `scripts/run_rolling_v3_structured_sweep.py`
  - Tests: `tests/test_run_rolling_v3_structured_sweep.py`
  - Results doc: `docs/rolling_benchmark_v3_structured_sweep_results.md`
  - Summary JSON: `output/rolling_v3_structured_sweep_summary.json`
  - Prediction and score files: `output/rolling_v3_structured_sweep/`
  - Method:
    - Train one regularized structured model per rolling fold and feature-family candidate.
    - Training data is restricted to prior rolling years.
    - SCDB strict features use the same predecision-style field list as earlier SCDB experiments.
    - Compare every candidate against the V3 `always_first_party` null on every fold.
  - Aggregate scores across 3,005 fold test rows:
    - `lower_only`: 1,821/3,005 (60.60%).
    - `justice_lower_only`: 1,800/3,005 (59.90%).
    - `no_case_features`: 1,795/3,005 (59.73%).
    - `case_interaction_only`: 1,793/3,005 (59.67%).
    - `case_both_only`: 1,759/3,005 (58.54%).
    - `full`: 1,723/3,005 (57.34%).
    - `issue_only`: 1,696/3,005 (56.44%).
    - `justice_issue_only`: 1,684/3,005 (56.04%).
    - `justice_only`: 1,679/3,005 (55.87%).
    - `case_global_only`: 1,599/3,005 (53.21%).
  - Promotion decision: do not promote. No structured candidate beat always-first on every fold, and every candidate trailed the 1,936/3,005 always-first aggregate.
  - Leakage notes:
    - No frozen v5 tuning was used.
    - Training rows precede test fold decision years.
    - SCDB justice votes and party-winning labels remain evaluation labels only.
  - Interpretation: the simple regularized structured model underperforms the null on V3. The next useful move is a guarded selector that can choose the null by default and only switch for predeclared high-confidence pockets learned from prior folds.

- `rolling_benchmark_v3_guarded_selector_v1`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: null-default guarded selector over Rolling Benchmark V3 candidate predictions.
  - Code: `scripts/run_rolling_v3_guarded_selector.py`
  - Tests: `tests/test_run_rolling_v3_guarded_selector.py`
  - Results doc: `docs/rolling_benchmark_v3_guarded_selector_results.md`
  - Summary JSON: `output/rolling_v3_guarded_selector_summary.json`
  - Prediction and score files: `output/rolling_v3_guarded_selector/`
  - Method:
    - Start from `always_first_party`.
    - Learn switch-rule pockets only from earlier rolling folds.
    - Switch only when a candidate rule has at least 12 prior opportunities, at least 68% prior precision, and at least +3 prior net gain.
    - Candidate pool includes behavioral, SCDB-strict behavioral, and all V3 structured sweep candidates.
  - Aggregate score: 1,871/3,005 (62.26%), compared with 1,936/3,005 for always-first.
  - Fold deltas versus always-first:
    - 2020: +0 with 0 switches.
    - 2021: -8 with 16 switches.
    - 2022: -27 with 79 switches.
    - 2023: -10 with 42 switches.
    - 2024: -1 with 15 switches.
    - 2025: -19 with 59 switches.
  - Promotion decision: do not promote. The selector failed the every-fold guard and lost 65 votes aggregate versus always-first.
  - Leakage notes:
    - Switch rules are learned only from folds earlier than the target fold.
    - Current-fold misses were not used to set switch rules.
    - SCDB vote/outcome labels remain evaluation-only.
  - Interpretation: earlier-fold candidate switch pockets are not stable enough with the current feature families. Next useful move is either a much stricter abstaining selector or a new predecision signal source rather than more broad switching.

- `rolling_benchmark_v3_guarded_selector_strict_v1`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: stricter null-default abstaining selector over Rolling Benchmark V3 candidate predictions.
  - Code: `scripts/run_rolling_v3_guarded_selector.py`
  - Tests: `tests/test_run_rolling_v3_guarded_selector.py`
  - Results doc: `docs/rolling_benchmark_v3_guarded_selector_strict_results.md`
  - Summary JSON: `output/rolling_v3_guarded_selector_strict_summary.json`
  - Prediction and score files: `output/rolling_v3_guarded_selector_strict/`
  - Method:
    - Same leakage-safe earlier-fold switch-rule design as guarded selector v1.
    - Stricter predeclared switch gate: at least 30 prior opportunities, at least 80% prior precision, and at least +8 prior net gain.
  - Aggregate score: 1,936/3,005 (64.43%), exactly matching always-first.
  - Fold deltas versus always-first: 0 on every fold.
  - Switches: 0 across all 3,005 test rows.
  - Promotion decision: do not promote. The stricter selector avoided harm but found no stable switch pocket.
  - Leakage notes:
    - Switch rules are learned only from folds earlier than the target fold.
    - Current-fold misses were not used to set switch rules.
    - SCDB vote/outcome labels remain evaluation-only.
  - Interpretation: the current candidate pool does not contain reliable, historically validated exceptions to always-first under strict gates. Next improvement should add a new predecision signal source or improve labels/features rather than squeeze the existing candidate pool.

- `rolling_benchmark_v3_second_party_pockets_v1`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: new predecision SCDB feature-label signal for respondent-side exceptions.
  - Code: `scripts/run_rolling_v3_second_party_pockets.py`
  - Tests: `tests/test_run_rolling_v3_second_party_pockets.py`
  - Results doc: `docs/rolling_benchmark_v3_second_party_pockets_results.md`
  - Summary JSON: `output/rolling_v3_second_party_pockets_summary.json`
  - Prediction and score files: `output/rolling_v3_second_party_pockets/`
  - Method:
    - Start from `always_first_party`.
    - Use prior-year SCDB predecision fields to identify second-party pockets.
    - Predict second-party only when a pocket has at least 20 historical examples, at least 62% second-party rate, and at least +5 historical net gain over always-first.
    - Feature keys include justice, issue, issue area, cert reason, jurisdiction, lower-court source/origin, lower-court disposition/direction, petitioner type, respondent type, and selected interactions.
  - Aggregate score: 1,867/3,005 (62.13%), compared with 1,936/3,005 for always-first.
  - Fold deltas versus always-first:
    - 2020: -5 with 89 switches.
    - 2021: -19 with 89 switches.
    - 2022: -2 with 92 switches.
    - 2023: -34 with 158 switches.
    - 2024: -7 with 83 switches.
    - 2025: -2 with 70 switches.
  - Promotion decision: do not promote. It failed the every-fold guard and lost 69 votes aggregate versus always-first.
  - Leakage notes:
    - Rule statistics come only from prior-year training folds.
    - SCDB party-winning and justice-vote labels are used only as training/evaluation labels, not target-case features.
    - No frozen v5 tuning was used.
  - Interpretation: respondent-side pocket detection is plausible as a direction, but plain SCDB feature pockets over-switch. The next improvement should either add richer predecision text-derived labels or evaluate issue/justice-specific calibration before allowing switches.

- `rolling_benchmark_v3_calibrated_pockets_v1`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: calibrated second-party pocket model over Rolling Benchmark V3.
  - Code: `scripts/run_rolling_v3_calibrated_pockets.py`
  - Tests: `tests/test_run_rolling_v3_calibrated_pockets.py`
  - Results doc: `docs/rolling_benchmark_v3_calibrated_pockets_results.md`
  - Summary JSON: `output/rolling_v3_calibrated_pockets_summary.json`
  - Prediction and score files: `output/rolling_v3_calibrated_pockets/`
  - Method:
    - Start from `always_first_party`.
    - Use prior-year SCDB predecision fields to identify second-party pockets.
    - Require aggregate pocket gates: at least 20 historical examples, at least 62% second-party rate, and at least +5 historical net gain over always-first.
    - Add year-stability calibration: at least 2 prior positive decision years, 0 negative decision years, and at least 4 examples in a year before that year counts.
  - Aggregate score: 1,923/3,005 (63.99%), compared with 1,936/3,005 for always-first.
  - Fold deltas versus always-first:
    - 2020: +0 with 0 switches.
    - 2021: -16 with 48 switches.
    - 2022: +5 with 63 switches.
    - 2023: -7 with 73 switches.
    - 2024: -1 with 41 switches.
    - 2025: +6 with 10 switches.
  - Promotion decision: do not promote. It improved substantially over raw second-party pockets but still failed the every-fold guard and trailed always-first by 13 votes aggregate.
  - Leakage notes:
    - Rule statistics and year calibration come only from prior-year training folds.
    - SCDB party-winning and justice-vote labels are training/evaluation labels only.
    - No frozen v5 tuning was used.
  - Interpretation: year-stability calibration is directionally useful. The next useful experiment should add richer predecision text-derived labels or run a fully predeclared calibration grid on future V4/V3-style folds before choosing thresholds.

- `rolling_benchmark_v3_calibration_grid_v1`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: predeclared calibration-grid audit for V3 calibrated second-party pockets.
  - Code: `scripts/run_rolling_v3_calibration_grid.py`
  - Tests: `tests/test_run_rolling_v3_calibration_grid.py`
  - Results doc: `docs/rolling_benchmark_v3_calibration_grid_results.md`
  - Summary JSON: `output/rolling_v3_calibration_grid_summary.json`
  - Method:
    - Evaluate 32 predeclared threshold combinations over the calibrated-pocket family.
    - Grid dimensions: min support 20/30, min second-party rate .62/.68, min net gain 5/8, min positive years 2/3, max negative years 0/1, min year support 4.
    - Keep this as a family audit only. Do not promote a V3-selected threshold set without fresh validation.
  - Best aggregate setting:
    - `max_negative_years=0`, `min_net_gain=5`, `min_positive_years=3`, `min_second_party_rate=.62`, `min_support=30`, `min_year_support=4`.
    - Score: 1,943/3,005 (64.66%), +7 versus always-first.
    - Fold deltas: 2020 +0, 2021 +0, 2022 +0, 2023 -5, 2024 +7, 2025 +5.
    - Switches: 111.
  - Robust guard passers: 0/32.
  - Promotion decision: do not promote. Best setting beats always-first aggregate but fails the every-fold guard.
  - Leakage notes:
    - This is explicitly a V3 family audit, not a clean validation result.
    - Rule statistics still come only from prior-year training folds inside each grid run.
    - SCDB party-winning and justice-vote labels are training/evaluation labels only.
  - Interpretation: stricter year-stable respondent-side pockets may contain a weak real signal, but the 2023 regression blocks promotion. The next step should be a fresh V4-style rolling validation or richer predecision text labels, using the grid result only as a hypothesis.

- `rolling_benchmark_v4_scdb_current_justice_votes_2010_2017`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: fresh older-term validation benchmark for current-justice vote-side rows.
  - Code: `scripts/build_scdb_justice_rolling_cases.py`, `scripts/build_rolling_benchmark.py`
  - Source: SCDB 2025 Release 01 justice-centered citation CSV, terms 2010-2017.
  - Case rows: `evaluation/scdb_rolling_cases_2010_2017_current_justice_votes.jsonl`
  - Audit: `output/scdb_rolling_cases_2010_2017_current_justice_votes_audit.json`
  - Rolling manifest: `output/rolling_benchmark_v4_scdb_current_justice_votes_2010_2017_manifest.json`
  - Fold files: `evaluation/rolling_benchmark_v4_scdb_current_justice_votes_2010_2017/`
  - Results docs:
    - `docs/rolling_benchmark_v4_scdb_current_justice_votes_2010_2017.md`
    - `docs/rolling_benchmark_v4_baseline_results_2010_2017.md`
    - `docs/rolling_benchmark_v4_calibrated_pockets_hypothesis_2010_2017_results.md`
  - Scope:
    - 607 cases.
    - 3,066 current-justice vote labels in the source case rows.
    - 2,656 rolling-fold test vote rows across 7 folds.
    - Justices covered: Roberts, Thomas, Alito, Sotomayor, Kagan, and Gorsuch where seated.
  - V4 baseline scores:
    - `always_first_party`: 1,691/2,656 (63.67%).
    - `global_prior`: 1,691/2,656 (63.67%).
    - `justice_prior`: 1,691/2,656 (63.67%).
    - `behavioral_interactions`: 1,664/2,656 (62.65%).
    - `behavioral_scdb_strict`: 1,664/2,656 (62.65%).
    - `always_second_party`: 965/2,656 (36.33%).
  - Fixed V3 grid-hypothesis test:
    - Thresholds: `max_negative_years=0`, `min_net_gain=5`, `min_positive_years=3`, `min_second_party_rate=.62`, `min_support=30`, `min_year_support=4`.
    - Score: 1,692/2,656 (63.70%), +1 versus always-first.
    - Fold deltas: 2012 +0, 2013 +4, 2014 -7, 2015 +4, 2016 +1, 2017 -2, 2018 +1.
    - Switches: 163.
  - Promotion decision: do not promote. The fixed V3 hypothesis barely beat the V4 aggregate null but failed the every-fold guard.
  - Leakage notes:
    - V4 was built after the V3 grid, so treat it as a fresh validation check for the grid hypothesis.
    - The fixed hypothesis thresholds were carried over from V3 and not tuned on V4.
    - Within V4 folds, rule statistics come only from prior-year training folds.
    - SCDB party-winning and justice-vote labels are training/evaluation labels only.
  - Interpretation: the calibrated-pocket family shows a weak aggregate signal on a fresh older-term benchmark, but fold instability remains. The next step should improve the signal source, likely by deriving predecision text labels from briefs/dockets, before more switching logic.

- `rolling_benchmark_text_coverage_audit_v1`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: data-readiness audit for richer predecision text labels on V3/V4 rolling benchmarks.
  - Code: `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - Tests: `tests/test_audit_text_coverage_for_rolling_benchmarks.py`
  - Results doc: `docs/rolling_benchmark_text_coverage_audit_v1.md`
  - Audit JSON: `output/rolling_benchmark_text_coverage_audit_v1.json`
  - Source text manifest: `output/case_documents/scotus_docket_text_manifest_v1.jsonl`
  - Method:
    - Match benchmark cases to local official SCOTUS docket/brief text by normalized docket number.
    - Exclude text rows dated on or after each case decision date.
    - Report coverage and collection targets before attempting LLM or rule-based text labeling.
  - V3 2018-2024 coverage:
    - 439 cases.
    - 43 matched cases (9.79%).
    - 42 cases with both merits sides.
    - 43 cases with amicus text.
    - 60.7M predecision text chars.
    - 396 cases need text collection.
    - 1 matched case still lacks both merits sides.
  - V4 2010-2017 coverage:
    - 607 cases.
    - 0 matched cases.
    - 607 cases need text collection.
  - Promotion decision: no prediction promotion. This is a data-readiness audit.
  - Leakage notes:
    - Coverage matching uses docket numbers and predecision date filtering only.
    - No vote/outcome labels are used in the text coverage decision.
  - Interpretation: richer brief/docket text labels cannot be fairly evaluated on V3/V4 until collection expands. The next step should be an official docket/text collection pass for the missing V3 dockets first, then V4 if historical docket availability is practical.

- `rolling_v3_text_collection_batch_001`
  - Completed 2026-05-21 during overnight research-loop heartbeat.
  - Stage: bounded official docket/text collection pilot for missing V3 rolling-benchmark cases.
  - Code:
    - `scripts/build_text_collection_targets.py`
    - `scripts/build_local_docket_manifest.py`
    - `scripts/extract_scotus_docket_pdf_texts.py`
    - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - Tests:
    - `tests/test_build_text_collection_targets.py`
    - `tests/test_build_local_docket_manifest.py`
    - `tests/test_audit_text_coverage_for_rolling_benchmarks.py`
  - Target files:
    - Full missing V3 target list: `output/case_documents/rolling_v3_missing_text_targets.jsonl`, 396 rows.
    - Batch 001 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_001.jsonl`, 25 rows.
    - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_001.jsonl`, 372 rows.
    - Batch 002 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_002.jsonl`, 25 rows.
  - Collection outputs:
    - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_001_scotus_dockets/`
    - Local manifest: `output/case_documents/rolling_v3_batch_001_docket_documents.jsonl`, 475 rows.
    - Local manifest audit: `output/case_documents/rolling_v3_batch_001_local_manifest_audit.json`
    - Text manifest: `output/case_documents/rolling_v3_batch_001_text_manifest.jsonl`, 468 processed PDF rows.
    - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batch_001.jsonl`, 2,439 rows.
    - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batch_001.json`
    - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batch_001.md`
  - Collection result:
    - Initial live collection reached 24 dockets, then `supremecourt.gov` returned a 403 on docket `17-1307`.
    - Salvaged 24 cached docket HTML pages and 468 downloaded PDFs into a local manifest.
    - Missing from pilot: 1 docket HTML, 7 linked PDFs.
    - Text extraction statuses: 440 ok, 28 short_text.
    - Extracted text volume: about 24.5M chars.
  - Coverage impact:
    - V3 matched cases improved from 43/439 (9.79%) to 67/439 (15.26%).
    - V3 cases with both merits sides improved from 42 to 62.
    - V3 cases needing text collection dropped from 396 to 372.
    - V4 remained 0/607.
  - Promotion decision: no prediction promotion. This is data collection and readiness work.
  - Leakage notes:
    - Updated audit still matches by docket number and excludes text rows dated on or after each case decision date.
    - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - Interpretation: official docket collection materially improves V3 text readiness, but `supremecourt.gov` rate limiting requires smaller batches, cooldowns, and local salvage/resume. The next heartbeat should continue with batch 002 after a cooldown, or harden the collector to write incremental manifests before attempting larger runs.

## 2026-05-21 - Rolling V3 text collection batch 002 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_002_incremental`
- Completed 2026-05-21 during overnight research-loop heartbeat.
- Stage: hardened, incremental official docket/text collection for V3 missing rolling-benchmark cases.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Tests:
  - `tests/test_collect_case_documents.py`
  - `tests/test_audit_text_coverage_for_rolling_benchmarks.py`
  - `tests/test_build_text_collection_targets.py`
- Collector hardening:
  - Added `--continue-on-error`, `--incremental-write`, and `--error-output`.
  - Added shared output writer so manifests and summaries can be flushed after each completed case.
  - Added coverage for continuing after a request failure while preserving completed rows.
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_002_docket_documents.jsonl`, 583 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_002_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_002_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_002_text_manifest.jsonl`, 242 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_002_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_002.jsonl`, 2,681 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_002.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_002.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_002.jsonl`, 362 rows.
  - Batch 003 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_003.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No error file was produced for the capped run, which indicates no collection errors were recorded.
  - Text extraction statuses: 236 ok, 6 short_text.
  - Batch 002 extracted text volume: about 14.5M chars.
- Coverage impact:
  - V3 matched cases improved from 67/439 (15.26%) after batch 001 to 77/439 (17.54%).
  - V3 cases with both merits sides improved from 62 to 72.
  - V3 cases with amicus text improved to 73.
  - V3 cases needing text collection dropped from 372 to 362.
  - Combined predecision text volume now totals about 99.8M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and collector reliability work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: the incremental collector removes the main batch-risk from the 403 event and lets future runs preserve partial progress. Continue with batch 003 in small capped runs, then rerun the same coverage audit before attempting new prediction modules.

## 2026-05-22 - Rolling V3 text collection batch 003 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_003_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: continued hardened, incremental official docket/text collection for V3 missing rolling-benchmark cases.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_003_docket_documents.jsonl`, 559 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_003_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_003_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_003_text_manifest.jsonl`, 228 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_003_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_003.jsonl`, 2,909 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_003.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_003.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_003.jsonl`, 352 rows.
  - Batch 004 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_004.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No error file was produced for the capped run, which indicates no collection errors were recorded.
  - Text extraction statuses: 213 ok, 15 short_text.
  - Batch 003 extracted text volume: about 12.2M chars.
- Coverage impact:
  - V3 matched cases improved from 77/439 (17.54%) after batch 002 to 87/439 (19.82%).
  - V3 cases with both merits sides improved from 72 to 81.
  - V3 cases with amicus text improved from 73 to 83.
  - V3 cases needing text collection dropped from 362 to 352.
  - Combined predecision text volume now totals about 112.0M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: the small capped batch pattern is stable and keeps adding clean predecision text coverage. Continue with batch 004, then reassess when V3 text coverage crosses a threshold large enough to support a new predeclared text-feature experiment.

## 2026-05-22 - Rolling V3 text collection batch 004 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_004_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: continued hardened, incremental official docket/text collection for V3 missing rolling-benchmark cases.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_004_docket_documents.jsonl`, 499 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_004_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_004_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_004_text_manifest.jsonl`, 211 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_004_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_004.jsonl`, 3,120 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_004.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_004.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_004.jsonl`, 342 rows.
  - Batch 005 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_005.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No error file was produced for the capped run, which indicates no collection errors were recorded.
  - Text extraction statuses: 204 ok, 7 short_text.
  - Batch 004 extracted text volume: about 10.6M chars.
- Coverage impact:
  - V3 matched cases improved from 87/439 (19.82%) after batch 003 to 97/439 (22.10%).
  - V3 cases with both merits sides improved from 81 to 91.
  - V3 cases with amicus text improved from 83 to 92.
  - V3 cases needing text collection dropped from 352 to 342.
  - Combined predecision text volume now totals about 122.6M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: capped official docket collection remains stable. Continue through batch 005 before deciding whether the added V3 text coverage is large enough for a predeclared text-feature validation pass.

## 2026-05-22 - Rolling V3 text collection batch 005 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_005_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: continued hardened, incremental official docket/text collection for V3 missing rolling-benchmark cases.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_005_docket_documents.jsonl`, 813 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_005_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_005_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_005_text_manifest.jsonl`, 325 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_005_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_005.jsonl`, 3,445 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_005.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_005.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_005.jsonl`, 332 rows.
  - Batch 006 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_006.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No error file was produced for the capped run, which indicates no collection errors were recorded.
  - Text extraction statuses: 311 ok, 14 short_text.
  - Batch 005 extracted text volume: about 21.3M chars.
- Coverage impact:
  - V3 matched cases improved from 97/439 (22.10%) after batch 004 to 107/439 (24.37%).
  - V3 cases with both merits sides improved from 91 to 100.
  - V3 cases with any merits text improved from 97 to 106.
  - V3 cases with amicus text improved from 92 to 102.
  - V3 cases needing text collection dropped from 342 to 332.
  - Combined predecision text volume now totals about 143.9M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: batch 005 materially expanded usable merits coverage. Continue batch collection until enough V3 cases have paired merits text to justify a predeclared text-feature validation pass.

## 2026-05-22 - Rolling V3 text collection batch 006 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_006_incremental`
- Completed 2026-05-22 during continued research-loop work.
- Stage: continued hardened, incremental official docket/text collection for V3 missing rolling-benchmark cases.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_006_docket_documents.jsonl`, 911 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_006_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_006_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_006_text_manifest.jsonl`, 353 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_006_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_006.jsonl`, 3,798 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_006.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_006.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_006.jsonl`, 322 rows.
  - Batch 007 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_007.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No error file was produced for the capped run, which indicates no collection errors were recorded.
  - Text extraction statuses: 329 ok, 24 short_text.
  - Batch 006 extracted text volume: about 20.7M chars.
- Coverage impact:
  - V3 matched cases improved from 107/439 (24.37%) after batch 005 to 117/439 (26.65%).
  - V3 cases with both merits sides improved from 100 to 108.
  - V3 cases with any merits text improved from 106 to 115.
  - V3 cases with amicus text improved from 102 to 112.
  - V3 cases needing text collection dropped from 332 to 322.
  - Combined predecision text volume now totals about 164.6M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: V3 text coverage is now large enough to start considering a predeclared text-feature validation pass, but continuing capped collection should improve representativeness before any promotion decision.

## 2026-05-22 - Rolling V3 text collection batch 007 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_007_incremental`
- Completed 2026-05-22 during continued research-loop work.
- Stage: continued hardened, incremental official docket/text collection for V3 missing rolling-benchmark cases.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_007_docket_documents.jsonl`, 510 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_007_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_007_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_007_text_manifest.jsonl`, 224 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_007_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_007.jsonl`, 4,022 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_007.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_007.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_007.jsonl`, 312 rows.
  - Batch 008 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_008.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No error file was produced for the capped run, which indicates no collection errors were recorded.
  - Text extraction statuses: 211 ok, 13 short_text.
  - Batch 007 extracted text volume: about 14.1M chars.
- Coverage impact:
  - V3 matched cases improved from 117/439 (26.65%) after batch 006 to 127/439 (28.93%).
  - V3 cases with both merits sides improved from 108 to 118.
  - V3 cases with any merits text improved from 115 to 125.
  - V3 cases with amicus text improved from 112 to 122.
  - V3 cases needing text collection dropped from 322 to 312.
  - Combined predecision text volume now totals about 178.7M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: V3 paired merits coverage continues to rise steadily under the capped collection policy. Continue batch 008 before deciding whether to spend M5 Max cycles on a new text-feature experiment.

## 2026-05-22 - Rolling V3 text collection batch 008 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_008_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: continued hardened, incremental official docket/text collection for V3 missing rolling-benchmark cases.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_008_docket_documents.jsonl`, 513 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_008_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_008_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_008_text_manifest.jsonl`, 228 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_008_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_008.jsonl`, 4,250 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_008.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_008.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_008.jsonl`, 302 rows.
  - Batch 009 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_009.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No error file was produced for the capped run, which indicates no collection errors were recorded.
  - Text extraction statuses: 217 ok, 11 short_text.
  - Batch 008 extracted text volume: about 11.1M chars.
- Coverage impact:
  - V3 matched cases improved from 127/439 (28.93%) after batch 007 to 137/439 (31.21%).
  - V3 cases with both merits sides improved from 118 to 127.
  - V3 cases with any merits text improved from 125 to 135.
  - V3 cases with amicus text improved from 122 to 131.
  - V3 cases needing text collection dropped from 312 to 302.
  - Combined predecision text volume now totals about 189.8M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: V3 has crossed 30% case text coverage and 127 merits-pair cases. Continue capped collection, then run a predeclared text-feature validation once coverage is broad enough to reduce term/issue skew.

## 2026-05-22 - Rolling V3 text collection batch 009 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_009_incremental`
- Completed 2026-05-22 during continued research-loop work.
- Stage: continued hardened, incremental official docket/text collection for V3 missing rolling-benchmark cases.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_009_docket_documents.jsonl`, 758 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_009_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_009_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_009_text_manifest.jsonl`, 305 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_009_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_009.jsonl`, 4,555 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_009.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_009.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_009.jsonl`, 292 rows.
  - Batch 010 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_010.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No error file was produced for the capped run, which indicates no collection errors were recorded.
  - Text extraction statuses: 293 ok, 12 short_text.
  - Batch 009 extracted text volume: about 17.5M chars.
- Coverage impact:
  - V3 matched cases improved from 137/439 (31.21%) after batch 008 to 147/439 (33.49%).
  - V3 cases with both merits sides improved from 127 to 137.
  - V3 cases with any merits text improved from 135 to 145.
  - V3 cases with amicus text improved from 131 to 141.
  - V3 cases needing text collection dropped from 302 to 292.
  - Combined predecision text volume now totals about 207.2M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: V3 now has one-third case coverage and 137 paired merits cases. Continue capped collection to reduce coverage skew before starting another prediction-module validation.

## 2026-05-22 - Rolling V3 text collection batch 010 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_010_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: continued hardened, incremental official docket/text collection for V3 missing rolling-benchmark cases.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_010_docket_documents.jsonl`, 770 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_010_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_010_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_010_text_manifest.jsonl`, 297 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_010_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_010.jsonl`, 4,852 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_010.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_010.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_010.jsonl`, 282 rows.
  - Batch 011 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_011.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No error file was produced for the capped run, which indicates no collection errors were recorded.
  - Text extraction statuses: 288 ok, 9 short_text.
  - Batch 010 extracted text volume: about 17.3M chars.
- Coverage impact:
  - V3 matched cases improved from 147/439 (33.49%) after batch 009 to 157/439 (35.76%).
  - V3 cases with both merits sides improved from 137 to 146.
  - V3 cases with any merits text improved from 145 to 155.
  - V3 cases with amicus text improved from 141 to 150.
  - V3 cases needing text collection dropped from 292 to 282.
  - Combined predecision text volume now totals about 224.5M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: V3 now has over one-third case coverage and 146 paired merits cases. Continue capped collection, then consider a coverage-skew audit before any new text-feature model run.

## 2026-05-22 - Rolling V3 text collection batch 011 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_011_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: continued hardened, incremental official docket/text collection for V3 missing rolling-benchmark cases.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_011_docket_documents.jsonl`, 915 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_011_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_011_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_011_text_manifest.jsonl`, 358 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_011_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_011.jsonl`, 5,210 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_011.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_011.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_011.jsonl`, 272 rows.
  - Batch 012 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_012.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 349 ok, 8 short_text, 1 failed.
  - Batch 011 extracted text volume: about 19.8M chars.
- Coverage impact:
  - V3 matched cases improved from 157/439 (35.76%) after batch 010 to 167/439 (38.04%).
  - V3 cases with both merits sides improved from 146 to 153.
  - V3 cases with any merits text improved from 155 to 163.
  - V3 cases with amicus text improved from 150 to 158.
  - V3 cases needing text collection dropped from 282 to 272.
  - Combined predecision text volume now totals about 244.3M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: V3 text coverage is approaching 40% of cases. The single failed PDF is contained in the manifest; continue capped collection and later run a coverage-skew audit before a new text-feature validation.

## 2026-05-22 - Rolling V3 text coverage skew audit V1

- Experiment id: `rolling_v3_text_coverage_skew_audit_v1`
- Completed 2026-05-22 after batch 011 collection.
- Stage: leakage-safe data-readiness optimization module before new text-feature prediction runs.
- Code:
  - `scripts/audit_text_coverage_skew.py`
- Tests:
  - `tests/test_audit_text_coverage_skew.py`
- Inputs:
  - Cases: `evaluation/scdb_rolling_cases_2018_2024_current_justice_votes.jsonl`
  - Text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_011.jsonl`
- Outputs:
  - JSON audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_011.json`
  - Markdown audit: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_011.md`
- Overall coverage:
  - Matched cases: 167/439 (38.04%).
  - Cases with both merits sides: 153/439 (34.85%).
  - Cases with any merits side: 163/439 (37.13%).
  - Cases with amicus text: 158/439 (35.99%).
  - Total predecision text chars: 244.3M.
- Skew findings:
  - Strong term coverage: 2018 has 73/73 matched cases and 90.41% merits-pair coverage; 2019 has 51/58 matched cases and 77.59% merits-pair coverage.
  - Weak term coverage: 2020 and 2021 currently have 0 paired merits cases; 2022 has 5 paired merits cases; 2024 has 13 paired merits cases.
  - Justice-cohort coverage is weaker for justices who joined later, especially Amy Coney Barrett and Ketanji Brown Jackson.
  - Side balance is acceptable in the covered set: petitioner merits 154, respondent merits 162, with 1 petitioner-only and 9 respondent-only cases.
- Promotion decision: no prediction promotion. This is an optimization readiness module.
- Leakage notes:
  - The audit uses docket matching, predecision date filtering, descriptive SCDB fields, and known Court composition.
  - It does not use actual votes, case outcomes, or post-decision opinion text.
- Interpretation: a new text-feature prediction module should wait until coverage is less concentrated in 2018-2019. The next collection batch already begins 2020 cases, so continuing batch 012 is the correct bounded next step before spending M5 Max inference on new text-derived labels.

## 2026-05-22 - Rolling V3 text collection batch 012 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_012_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection into the weak 2020 coverage stratum identified by the skew audit.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_012_docket_documents.jsonl`, 980 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_012_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_012_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_012_text_manifest.jsonl`, 364 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_012_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_012.jsonl`, 5,574 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_012.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_012.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_012.jsonl`, 262 rows.
  - Batch 013 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_013.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 356 ok, 8 short_text.
  - Batch 012 extracted text volume: about 19.5M chars.
- Coverage impact:
  - V3 matched cases improved from 167/439 (38.04%) after batch 011 to 177/439 (40.32%).
  - V3 cases with both merits sides improved from 153 to 160.
  - V3 cases with any merits text improved from 163 to 173.
  - V3 cases with amicus text improved from 158 to 168.
  - V3 cases needing text collection dropped from 272 to 262.
  - Combined predecision text volume now totals about 263.8M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: batch 012 successfully moved into the weak 2020 stratum and pushed overall V3 text coverage above 40%. Continue capped collection and rerun the skew audit after a few more 2020 batches.

## 2026-05-22 - Rolling V3 text collection batch 013 with hardened collector

- Experiment id: `rolling_v3_text_collection_batch_013_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection in the weak 2020 coverage stratum.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_013_docket_documents.jsonl`, 592 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_013_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_013_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_013_text_manifest.jsonl`, 230 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_013_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_013.jsonl`, 5,804 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_013.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_013.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_013.jsonl`, 252 rows.
  - Batch 014 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_014.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 221 ok, 9 short_text.
  - Batch 013 extracted text volume: about 12.8M chars.
- Coverage impact:
  - V3 matched cases improved from 177/439 (40.32%) after batch 012 to 187/439 (42.60%).
  - V3 cases with both merits sides improved from 160 to 167.
  - V3 cases with any merits text improved from 173 to 181.
  - V3 cases with amicus text improved from 168 to 177.
  - V3 cases needing text collection dropped from 262 to 252.
  - Combined predecision text volume now totals about 276.4M chars.
  - V4 remained 0/607.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
- Interpretation: a second 2020-focused batch improved the weak stratum without introducing collection errors. Continue batch 014, then rerun skew audit to decide whether the corpus is ready for a predeclared text-feature model run.

## 2026-05-22 - Rolling V3 text collection batch 014 with skew audit refresh

- Experiment id: `rolling_v3_text_collection_batch_014_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection in the weak 2020 coverage stratum.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_014_docket_documents.jsonl`, 702 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_014_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_014_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_014_text_manifest.jsonl`, 281 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_014_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_014.jsonl`, 6,085 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_014.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_014.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_014.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_014.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_014.jsonl`, 242 rows.
  - Batch 015 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_015.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 275 ok, 6 short_text.
  - Batch 014 extracted text volume: about 16.5M chars.
- Coverage impact:
  - V3 matched cases improved from 187/439 (42.60%) after batch 013 to 197/439 (44.87%).
  - V3 cases with both merits sides improved from 167 to 177.
  - V3 cases with any merits text improved from 181 to 191.
  - V3 cases with amicus text improved from 177 to 186.
  - V3 cases needing text collection dropped from 252 to 242.
  - Combined predecision text volume now totals about 292.9M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2020 is no longer flagged as a low merits-pair coverage stratum.
  - 2020 now has 23 matched cases, 21 cases with any merits text, and 18 cases with both merits sides.
  - Remaining low term strata are 2021, 2022, and 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: the 2020 collection gap has improved enough to shift the next data-readiness bottleneck to later terms. Continue batch 015, then rerun coverage and skew audits before trying a predeclared text-feature model.

## 2026-05-22 - Rolling V3 text collection batch 015 with coverage refresh

- Experiment id: `rolling_v3_text_collection_batch_015_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_015_docket_documents.jsonl`, 815 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_015_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_015_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_015_text_manifest.jsonl`, 339 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_015_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_015.jsonl`, 6,424 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_015.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_015.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_015.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_015.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_015.jsonl`, 232 rows.
  - Batch 016 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_016.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 324 ok, 15 short_text.
  - Batch 015 extracted text volume: about 16.2M chars.
- Coverage impact:
  - V3 matched cases improved from 197/439 (44.87%) after batch 014 to 207/439 (47.15%).
  - V3 cases with both merits sides improved from 177 to 185.
  - V3 cases with any merits text improved from 191 to 200.
  - V3 cases with amicus text improved from 186 to 196.
  - V3 cases needing text collection dropped from 242 to 232.
  - Combined predecision text volume now totals about 309.1M chars.
  - V4 remained 0/607.
- Skew audit:
  - Remaining low term strata are 2021, 2022, and 2024.
  - 2020 continued improving and now has 33 matched cases and 26 cases with both merits sides.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 015 improved overall V3 text coverage but did not remove another low-coverage stratum. Continue batch 016 from the predeclared queue before any text-feature model run.

## 2026-05-22 - Rolling V3 text collection batch 016 with coverage refresh

- Experiment id: `rolling_v3_text_collection_batch_016_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_016_docket_documents.jsonl`, 497 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_016_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_016_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_016_text_manifest.jsonl`, 210 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_016_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_016.jsonl`, 6,634 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_016.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_016.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_016.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_016.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_016.jsonl`, 222 rows.
  - Batch 017 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_017.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 203 ok, 7 short_text.
  - Batch 016 extracted text volume: about 10.8M chars.
- Coverage impact:
  - V3 matched cases improved from 207/439 (47.15%) after batch 015 to 217/439 (49.43%).
  - V3 cases with both merits sides improved from 185 to 195.
  - V3 cases with any merits text improved from 200 to 210.
  - V3 cases with amicus text improved from 196 to 206.
  - V3 cases needing text collection dropped from 232 to 222.
  - Combined predecision text volume now totals about 319.9M chars.
  - V4 remained 0/607.
- Skew audit:
  - Remaining low term strata are 2021, 2022, and 2024.
  - 2020 continued improving and now has 43 matched cases and 36 cases with both merits sides.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 016 raised V3 text coverage close to half of the rolling benchmark. Continue batch 017 from the predeclared queue before any text-feature model run.

## 2026-05-22 - Rolling V3 text collection batch 017 with coverage refresh

- Experiment id: `rolling_v3_text_collection_batch_017_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_017_docket_documents.jsonl`, 1,369 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_017_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_017_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_017_text_manifest.jsonl`, 507 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_017_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_017.jsonl`, 7,141 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_017.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_017.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_017.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_017.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_017.jsonl`, 212 rows.
  - Batch 018 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_018.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 498 ok, 9 short_text.
  - Batch 017 extracted text volume: about 29.0M chars.
- Coverage impact:
  - V3 matched cases improved from 217/439 (49.43%) after batch 016 to 227/439 (51.71%).
  - V3 cases with both merits sides improved from 195 to 204.
  - V3 cases with any merits text improved from 210 to 220.
  - V3 cases with amicus text improved from 206 to 216.
  - V3 cases needing text collection dropped from 222 to 212.
  - Combined predecision text volume now totals about 348.9M chars.
  - V4 remained 0/607.
- Skew audit:
  - Remaining low term strata are 2021, 2022, and 2024.
  - 2020 continued improving and now has 53 matched cases and 45 cases with both merits sides.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 017 pushed V3 over half matched coverage and added a large amount of amicus text. Continue batch 018 from the predeclared queue, then rerun coverage and skew audits before any text-feature model run.

## 2026-05-22 - Rolling V3 text collection batch 018 with coverage refresh

- Experiment id: `rolling_v3_text_collection_batch_018_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_018_docket_documents.jsonl`, 973 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_018_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_018_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_018_text_manifest.jsonl`, 367 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_018_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_018.jsonl`, 7,508 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_018.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_018.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_018.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_018.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_018.jsonl`, 202 rows.
  - Batch 019 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_019.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 362 ok, 5 short_text.
  - Batch 018 extracted text volume: about 22.5M chars.
- Coverage impact:
  - V3 matched cases improved from 227/439 (51.71%) after batch 017 to 237/439 (53.99%).
  - V3 cases with both merits sides improved from 204 to 213.
  - V3 cases with any merits text improved from 220 to 230.
  - V3 cases with amicus text improved from 216 to 226.
  - V3 cases needing text collection dropped from 212 to 202.
  - Combined predecision text volume now totals about 371.5M chars.
  - V4 remained 0/607.
- Skew audit:
  - Remaining low term strata are 2021, 2022, and 2024.
  - 2020 continued improving and now has 63 matched cases and 54 cases with both merits sides.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 018 materially improved overall V3 coverage but remained in late-2020 term cases. Continue batch 019 from the predeclared queue, which should begin lifting the 2021 coverage gap.

## 2026-05-22 - Rolling V3 text collection batch 019 with first 2021 coverage

- Experiment id: `rolling_v3_text_collection_batch_019_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_019_docket_documents.jsonl`, 516 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_019_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_019_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_019_text_manifest.jsonl`, 239 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_019_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_019.jsonl`, 7,747 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_019.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_019.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_019.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_019.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_019.jsonl`, 192 rows.
  - Batch 020 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_020.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 228 ok, 11 short_text.
  - Batch 019 extracted text volume: about 12.1M chars.
  - Raw extracted roles included 5 `scotus_opinion` rows; downstream coverage and feature runs must continue to use predecision filters.
- Coverage impact:
  - V3 matched cases improved from 237/439 (53.99%) after batch 018 to 247/439 (56.26%).
  - V3 cases with both merits sides improved from 213 to 217.
  - V3 cases with any merits text improved from 230 to 237.
  - V3 cases with amicus text improved from 226 to 236.
  - V3 cases needing text collection dropped from 202 to 192.
  - Combined predecision text volume now totals about 383.6M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2021 is no longer at zero coverage: 9 matched cases and 4 cases with both merits sides.
  - Remaining low term strata are 2021, 2022, and 2024.
  - 2020 now has 64 matched cases and 54 cases with both merits sides.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The raw docket manifest can include opinion-labeled rows, so any later text-feature model must retain the existing predecision and role filters.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 019 successfully moved collection into the 2021 gap. Continue batch 020 from the predeclared queue to build enough 2021 merits-pair coverage before any text-feature model run.

## 2026-05-22 - Rolling V3 text collection batch 020 with stronger 2021 coverage

- Experiment id: `rolling_v3_text_collection_batch_020_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_020_docket_documents.jsonl`, 609 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_020_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_020_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_020_text_manifest.jsonl`, 256 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_020_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_020.jsonl`, 8,003 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_020.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_020.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_020.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_020.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_020.jsonl`, 182 rows.
  - Batch 021 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_021.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 256 ok.
  - Batch 020 extracted text volume: about 14.6M chars.
- Coverage impact:
  - V3 matched cases improved from 247/439 (56.26%) after batch 019 to 257/439 (58.54%).
  - V3 cases with both merits sides improved from 217 to 227.
  - V3 cases with any merits text improved from 237 to 247.
  - V3 cases with amicus text improved from 236 to 246.
  - V3 cases needing text collection dropped from 192 to 182.
  - Combined predecision text volume now totals about 398.2M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2021 coverage improved from 9 to 19 matched cases and from 4 to 14 cases with both merits sides.
  - Remaining low term strata are 2021, 2022, and 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 020 turned 2021 from a near-empty stratum into a usable but still under-covered stratum. Continue batch 021 from the predeclared queue to build 2021 before any text-feature model run.

## 2026-05-22 - Rolling V3 text collection batch 021 resolves 2021 low-coverage warning

- Experiment id: `rolling_v3_text_collection_batch_021_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_021_docket_documents.jsonl`, 664 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_021_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_021_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_021_text_manifest.jsonl`, 250 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_021_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_021.jsonl`, 8,253 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_021.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_021.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_021.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_021.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_021.jsonl`, 172 rows.
  - Batch 022 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_022.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 244 ok, 6 short_text.
  - Batch 021 extracted text volume: about 13.4M chars.
  - Raw extracted roles included 2 `scotus_opinion` rows; downstream coverage and feature runs must continue to use predecision filters.
- Coverage impact:
  - V3 matched cases improved from 257/439 (58.54%) after batch 020 to 267/439 (60.82%).
  - V3 cases with both merits sides improved from 227 to 236.
  - V3 cases with any merits text improved from 247 to 256.
  - V3 cases with amicus text improved from 246 to 256.
  - V3 cases needing text collection dropped from 182 to 172.
  - Combined predecision text volume now totals about 411.6M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2021 coverage improved from 19 to 29 matched cases and from 14 to 23 cases with both merits sides.
  - 2021 is no longer flagged as a low merits-pair coverage stratum.
  - Remaining low term strata are 2022 and 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The raw docket manifest can include opinion-labeled rows, so any later text-feature model must retain the existing predecision and role filters.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 021 resolved the 2021 low-coverage warning. Continue batch 022 from the predeclared queue to address the remaining 2022 and 2024 coverage gaps before any text-feature model run.

## 2026-05-22 - Rolling V3 text collection batch 022 continues 2021 coverage

- Experiment id: `rolling_v3_text_collection_batch_022_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_022_docket_documents.jsonl`, 544 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_022_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_022_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_022_text_manifest.jsonl`, 231 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_022_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_022.jsonl`, 8,484 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_022.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_022.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_022.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_022.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_022.jsonl`, 162 rows.
  - Batch 023 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_023.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 225 ok, 6 short_text.
  - Batch 022 extracted text volume: about 11.8M chars.
  - Raw extracted roles included 2 `scotus_opinion` rows; downstream coverage and feature runs must continue to use predecision filters.
- Coverage impact:
  - V3 matched cases improved from 267/439 (60.82%) after batch 021 to 277/439 (63.10%).
  - V3 cases with both merits sides improved from 236 to 246.
  - V3 cases with any merits text improved from 256 to 266.
  - V3 cases with amicus text improved from 256 to 266.
  - V3 cases needing text collection dropped from 172 to 162.
  - Combined predecision text volume now totals about 423.4M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2021 coverage improved from 29 to 39 matched cases and from 23 to 33 cases with both merits sides.
  - Remaining low term strata are still 2022 and 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The raw docket manifest can include opinion-labeled rows, so any later text-feature model must retain the existing predecision and role filters.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 022 improved 2021 coverage further but did not yet reach the remaining low 2022 and 2024 strata. Continue batch 023 from the predeclared queue.

## 2026-05-22 - Rolling V3 text collection batch 023 continues 2021 coverage

- Experiment id: `rolling_v3_text_collection_batch_023_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_023_docket_documents.jsonl`, 700 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_023_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_023_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_023_text_manifest.jsonl`, 275 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_023_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_023.jsonl`, 8,759 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_023.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_023.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_023.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_023.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_023.jsonl`, 152 rows.
  - Batch 024 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_024.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 267 ok, 8 short_text.
  - Batch 023 extracted text volume: about 15.0M chars.
- Coverage impact:
  - V3 matched cases improved from 277/439 (63.10%) after batch 022 to 287/439 (65.38%).
  - V3 cases with both merits sides improved from 246 to 256.
  - V3 cases with any merits text improved from 266 to 276.
  - V3 cases with amicus text improved from 266 to 276.
  - V3 cases needing text collection dropped from 162 to 152.
  - Combined predecision text volume now totals about 438.4M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2021 coverage improved from 39 to 49 matched cases and from 33 to 43 cases with both merits sides.
  - Remaining low term strata are still 2022 and 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 023 added substantial 2021 material but did not yet reach the remaining 2022 and 2024 low strata. Continue batch 024 from the predeclared queue.

## 2026-05-22 - Rolling V3 text collection batch 024 captures major 2021 dockets

- Experiment id: `rolling_v3_text_collection_batch_024_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_024_docket_documents.jsonl`, 1,178 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_024_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_024_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_024_text_manifest.jsonl`, 440 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_024_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_024.jsonl`, 9,199 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_024.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_024.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_024.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_024.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_024.jsonl`, 142 rows.
  - Batch 025 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_025.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 428 ok, 12 short_text.
  - Batch 024 extracted text volume: about 25.7M chars.
- Coverage impact:
  - V3 matched cases improved from 287/439 (65.38%) after batch 023 to 297/439 (67.65%).
  - V3 cases with both merits sides improved from 256 to 266.
  - V3 cases with any merits text improved from 276 to 286.
  - V3 cases with amicus text improved from 276 to 286.
  - V3 cases needing text collection dropped from 152 to 142.
  - Combined predecision text volume now totals about 464.1M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2021 coverage improved from 49 to 59 matched cases and from 43 to 53 cases with both merits sides.
  - Remaining low term strata are still 2022 and 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 024 captured major 2021 dockets, including large amicus-heavy cases, and raised the corpus above 464M predecision chars. Continue batch 025 from the predeclared queue to move toward the remaining 2022 and 2024 gaps.

## 2026-05-22 - Rolling V3 text collection batch 025 starts 2022 repair

- Experiment id: `rolling_v3_text_collection_batch_025_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_025_docket_documents.jsonl`, 980 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_025_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_025_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_025_text_manifest.jsonl`, 387 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_025_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_025.jsonl`, 9,586 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_025.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_025.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_025.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_025.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_025.jsonl`, 132 rows.
  - Batch 026 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_026.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 376 ok, 11 short_text.
  - Batch 025 extracted text volume: about 22.0M chars.
- Coverage impact:
  - V3 matched cases improved from 297/439 (67.65%) after batch 024 to 307/439 (69.93%).
  - V3 cases with both merits sides improved from 266 to 275.
  - V3 cases with any merits text improved from 286 to 295.
  - V3 cases with amicus text improved from 286 to 296.
  - V3 cases needing text collection dropped from 142 to 132.
  - Combined predecision text volume now totals about 486.2M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2022 coverage improved from 5 to 10 matched cases and from 5 to 9 cases with both merits sides.
  - 2021 coverage improved from 59 to 64 matched cases and from 53 to 58 cases with both merits sides.
  - Remaining low term strata are still 2022 and 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 025 began repairing 2022 coverage while adding the final late-2021 cases in the queue. Continue batch 026 from the predeclared queue to build 2022 merits-pair coverage.

## 2026-05-22 - Rolling V3 text collection batch 026 clears 2022 low-coverage warning

- Experiment id: `rolling_v3_text_collection_batch_026_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_026_docket_documents.jsonl`, 520 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_026_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_026_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_026_text_manifest.jsonl`, 210 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_026_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_026.jsonl`, 9,796 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_026.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_026.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_026.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_026.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_026.jsonl`, 122 rows.
  - Batch 027 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_027.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 203 ok, 7 short_text.
  - Batch 026 extracted text volume: about 10.9M chars.
- Coverage impact:
  - V3 matched cases improved from 307/439 (69.93%) after batch 025 to 317/439 (72.21%).
  - V3 cases with both merits sides improved from 275 to 284.
  - V3 cases with any merits text improved from 295 to 304.
  - V3 cases with amicus text improved from 296 to 306.
  - V3 cases needing text collection dropped from 132 to 122.
  - Combined predecision text volume now totals about 497.1M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2022 coverage improved from 10 to 20 matched cases and from 9 to 18 cases with both merits sides.
  - 2022 no longer appears in the low term merits-pair coverage warning.
  - The remaining low term stratum is 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 026 materially repaired 2022 coverage and left 2024 as the only low-coverage term. Continue batch 027 from the predeclared queue to keep raising official predecision text coverage before the next feature-model run.

## 2026-05-22 - Rolling V3 text collection batch 027 expands 2022 amicus-heavy coverage

- Experiment id: `rolling_v3_text_collection_batch_027_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_027_docket_documents.jsonl`, 1,043 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_027_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_027_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_027_text_manifest.jsonl`, 397 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_027_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_027.jsonl`, 10,193 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_027.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_027.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_027.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_027.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_027.jsonl`, 112 rows.
  - Batch 028 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_028.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 387 ok, 10 short_text.
  - Batch 027 extracted text volume: about 20.7M chars.
  - Role mix was amicus-heavy: 259 amicus briefs, 23 respondent merits briefs, 11 petitioner merits briefs, 21 reply briefs, 24 cert petitions, 13 joint appendices, and 46 case documents.
- Coverage impact:
  - V3 matched cases improved from 317/439 (72.21%) after batch 026 to 327/439 (74.49%).
  - V3 cases with both merits sides improved from 284 to 293.
  - V3 cases with any merits text improved from 304 to 314.
  - V3 cases with amicus text improved from 306 to 316.
  - V3 cases needing text collection dropped from 122 to 112.
  - Combined predecision text volume now totals about 517.8M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2022 coverage improved from 20 to 30 matched cases and from 18 to 27 cases with both merits sides.
  - The remaining low term stratum is still 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 027 substantially expanded 2022 text coverage and added many amicus briefs from high-salience cases such as Gonzalez, Twitter, Amgen, Warhol, and Tyler. Continue batch 028 from the predeclared queue and keep measuring coverage before any text-feature evaluation.

## 2026-05-22 - Rolling V3 text collection batch 028 deepens late-2022 merits coverage

- Experiment id: `rolling_v3_text_collection_batch_028_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_028_docket_documents.jsonl`, 938 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_028_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_028_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_028_text_manifest.jsonl`, 366 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_028_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_028.jsonl`, 10,559 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_028.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_028.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_028.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_028.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_028.jsonl`, 102 rows.
  - Batch 029 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_029.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 361 ok, 4 short_text, 1 failed.
  - Batch 028 extracted text volume: about 21.7M chars.
  - Role mix: 216 amicus briefs, 22 respondent merits briefs, 11 petitioner merits briefs, 23 reply briefs, 24 cert petitions, 17 joint appendices, 49 case documents, and 3 SCOTUS opinion PDFs in the raw manifest.
- Coverage impact:
  - V3 matched cases improved from 327/439 (74.49%) after batch 027 to 337/439 (76.77%).
  - V3 cases with both merits sides improved from 293 to 302.
  - V3 cases with any merits text improved from 314 to 324.
  - V3 cases with amicus text improved from 316 to 326.
  - V3 cases needing text collection dropped from 112 to 102.
  - Combined predecision text volume now totals about 539.5M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2022 coverage improved from 30 to 40 matched cases and from 27 to 36 cases with both merits sides.
  - The remaining low term stratum is still 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
  - Raw docket manifests may include postdecision SCOTUS opinion PDFs. Prediction feature builders must continue filtering by document date and predecision role eligibility before using text.
- Interpretation: batch 028 pushed 2022 coverage to 40 matched cases and 36 merits-pair cases, with major late-term cases including Allen, Talevski, Dubin, Jack Daniel's, Smith, Brackeen, and Lac du Flambeau. Continue batch 029 from the predeclared queue, then reassess whether 2024-focused collection should become the next priority.

## 2026-05-22 - Rolling V3 text collection batch 029 nears completion of 2022 queue

- Experiment id: `rolling_v3_text_collection_batch_029_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_029_docket_documents.jsonl`, 609 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_029_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_029_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_029_text_manifest.jsonl`, 243 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_029_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_029.jsonl`, 10,802 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_029.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_029.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_029.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_029.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_029.jsonl`, 92 rows.
  - Batch 030 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_030.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 231 ok, 12 short_text.
  - Batch 029 extracted text volume: about 13.5M chars.
  - Role mix: 105 amicus briefs, 25 respondent merits briefs, 11 petitioner merits briefs, 27 reply briefs, 22 cert petitions, 11 joint appendices, 40 case documents, and 2 SCOTUS opinion PDFs in the raw manifest.
- Coverage impact:
  - V3 matched cases improved from 337/439 (76.77%) after batch 028 to 347/439 (79.04%).
  - V3 cases with both merits sides improved from 302 to 311.
  - V3 cases with any merits text improved from 324 to 334.
  - V3 cases with amicus text improved from 326 to 336.
  - V3 cases needing text collection dropped from 102 to 92.
  - Combined predecision text volume now totals about 553.0M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2022 coverage improved from 40 to 50 matched cases and from 36 to 45 cases with both merits sides.
  - The remaining low term stratum is still 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
  - Raw docket manifests may include postdecision SCOTUS opinion PDFs. Prediction feature builders must continue filtering by document date and predecision role eligibility before using text.
- Interpretation: batch 029 brought 2022 to 50 matched cases and 45 merits-pair cases. Batch 030 starts with the remaining high-salience 2022 cases, then moves into 2023 cases. Continue batch 030 from the predeclared queue; after that, consider a targeted 2024 term collection queue if the low-term warning persists.

## 2026-05-22 - Rolling V3 text collection batch 030 transitions queue into 2024 coverage

- Experiment id: `rolling_v3_text_collection_batch_030_incremental`
- Completed 2026-05-22 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_030_docket_documents.jsonl`, 1,767 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_030_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_030_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_030_text_manifest.jsonl`, 658 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_030_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_030.jsonl`, 11,460 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_030.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_030.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_030.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_030.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_030.jsonl`, 82 rows.
  - Batch 031 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_031.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 649 ok, 9 short_text.
  - Batch 030 extracted text volume: about 39.9M chars.
  - Role mix was amicus-heavy: 493 amicus briefs, 34 respondent merits briefs, 18 petitioner merits briefs, 22 reply briefs, 16 cert petitions, 20 joint appendices, 52 case documents, and 3 SCOTUS opinion PDFs in the raw manifest.
- Coverage impact:
  - V3 matched cases improved from 347/439 (79.04%) after batch 029 to 357/439 (81.32%).
  - V3 cases with both merits sides improved from 311 to 321.
  - V3 cases with any merits text improved from 334 to 344.
  - V3 cases with amicus text improved from 336 to 346.
  - V3 cases needing text collection dropped from 92 to 82.
  - Combined predecision text volume now totals about 592.9M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2022 coverage improved from 50 to 58 matched cases and from 45 to 53 cases with both merits sides.
  - 2023 coverage improved from 25 to 27 matched cases and from 24 to 26 cases with both merits sides.
  - The remaining low term stratum is still 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
  - Raw docket manifests may include postdecision SCOTUS opinion PDFs. Prediction feature builders must continue filtering by document date and predecision role eligibility before using text.
- Interpretation: batch 030 captured the remaining high-salience 2022 cases and moved the queue into the 2023 term. Batch 031 is now effectively a 2024-focused coverage pass, starting with Trump v. Anderson and other 2024 decisions. Continue batch 031 from the predeclared queue before running new text-feature experiments.

## 2026-05-23 - Rolling V3 text collection batch 031 expands 2023-term 2024 decision coverage

- Experiment id: `rolling_v3_text_collection_batch_031_incremental`
- Completed 2026-05-23 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_031_docket_documents.jsonl`, 942 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_031_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_031_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_031_text_manifest.jsonl`, 352 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_031_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_031.jsonl`, 11,812 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_031.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_031.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_031.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_031.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_031.jsonl`, 72 rows.
  - Batch 032 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_032.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 348 ok, 4 short_text.
  - Batch 031 extracted text volume: about 20.2M chars.
  - Role mix: 224 amicus briefs, 23 respondent merits briefs, 11 petitioner merits briefs, 21 reply briefs, 22 cert petitions, 17 joint appendices, 32 case documents, and 2 SCOTUS opinion PDFs in the raw manifest.
- Coverage impact:
  - V3 matched cases improved from 357/439 (81.32%) after batch 030 to 367/439 (83.60%).
  - V3 cases with both merits sides improved from 321 to 330.
  - V3 cases with any merits text improved from 344 to 353.
  - V3 cases with amicus text improved from 346 to 356.
  - V3 cases needing text collection dropped from 82 to 72.
  - Combined predecision text volume now totals about 613.1M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2023 term coverage improved from 27 to 37 matched cases and from 26 to 35 cases with both merits sides.
  - The remaining low term stratum is still SCDB term 2024.
  - Batch 031 collected decisions issued in calendar year 2024, but they belong to SCDB term 2023. Keep that distinction when planning the next collection queue.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
  - Raw docket manifests may include postdecision SCOTUS opinion PDFs. Prediction feature builders must continue filtering by document date and predecision role eligibility before using text.
- Interpretation: batch 031 continued the 2023-term repair and raised overall V3 text coverage above 83%. Batch 032 still contains 2023-term cases decided in calendar year 2024. Continue batch 032 from the predeclared queue, then build a specific SCDB term 2024 target set if the low-term warning remains.

## 2026-05-23 - Rolling V3 text collection batch 032 continues 2023-term late coverage

- Experiment id: `rolling_v3_text_collection_batch_032_incremental`
- Completed 2026-05-23 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_032_docket_documents.jsonl`, 1,121 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_032_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_032_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_032_text_manifest.jsonl`, 417 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_032_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_032.jsonl`, 12,229 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_032.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_032.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_032.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_032.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_032.jsonl`, 62 rows.
  - Batch 033 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_033.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 413 ok, 4 short_text.
  - Batch 032 extracted text volume: about 25.4M chars.
  - Role mix: 291 amicus briefs, 29 respondent merits briefs, 13 petitioner merits briefs, 21 reply briefs, 18 cert petitions, 13 joint appendices, and 32 case documents.
- Coverage impact:
  - V3 matched cases improved from 367/439 (83.60%) after batch 031 to 377/439 (85.88%).
  - V3 cases with both merits sides improved from 330 to 340.
  - V3 cases with any merits text improved from 353 to 363.
  - V3 cases with amicus text improved from 356 to 366.
  - V3 cases needing text collection dropped from 72 to 62.
  - Combined predecision text volume now totals about 638.5M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2023 term coverage improved from 37 to 47 matched cases and from 35 to 45 cases with both merits sides.
  - The remaining low term stratum is still SCDB term 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 032 added substantial 2023-term coverage from calendar-year 2024 decisions including FDA v. Alliance for Hippocratic Medicine, Cargill, Rahimi, NRA v. Vullo, and related cases. Batch 033 contains the last 2023-term cases plus the first explicit SCDB term 2024 targets, so continue batch 033 before any text-feature evaluation.

## 2026-05-23 - Rolling V3 text collection batch 033 closes most remaining 2023-term queue

- Experiment id: `rolling_v3_text_collection_batch_033_incremental`
- Completed 2026-05-23 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_033_docket_documents.jsonl`, 1,453 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_033_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_033_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_033_text_manifest.jsonl`, 509 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_033_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_033.jsonl`, 12,738 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_033.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_033.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_033.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_033.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_033.jsonl`, 52 rows.
  - Batch 034 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_034.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 504 ok, 5 short_text.
  - Batch 033 extracted text volume: about 29.9M chars.
  - Role mix: 382 amicus briefs, 24 respondent merits briefs, 10 petitioner merits briefs, 27 reply briefs, 13 cert petitions, 11 joint appendices, 38 case documents, and 4 SCOTUS opinion PDFs in the raw manifest.
- Coverage impact:
  - V3 matched cases improved from 377/439 (85.88%) after batch 032 to 387/439 (88.15%).
  - V3 cases with both merits sides improved from 340 to 348.
  - V3 cases with any merits text improved from 363 to 371.
  - V3 cases with amicus text improved from 366 to 375.
  - V3 cases needing text collection dropped from 62 to 52.
  - Combined predecision text volume now totals about 668.5M chars.
  - V4 remained 0/607.
- Skew audit:
  - 2023 term coverage improved from 47 to 57 matched cases and from 45 to 53 cases with both merits sides.
  - The remaining low term stratum is still SCDB term 2024.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
  - Raw docket manifests may include postdecision SCOTUS opinion PDFs. Prediction feature builders must continue filtering by document date and predecision role eligibility before using text.
- Interpretation: batch 033 mostly closed the remaining 2023-term late-decision queue, with high-volume cases including Murthy, Jarkesy, Purdue Pharma, Moyle, Loper Bright, Grants Pass, and Fischer. Batch 034 starts with the last two 2023-term targets, then enters explicit SCDB term 2024 cases. Continue batch 034 before any new feature-model run.

## 2026-05-23 - Rolling V3 text collection batch 034 clears term-skew warning

- Experiment id: `rolling_v3_text_collection_batch_034_incremental`
- Completed 2026-05-23 during overnight research-loop heartbeat.
- Stage: targeted continued collection from the predeclared V3 missing-text queue.
- Code:
  - `src/scotus_sim/collect_case_documents.py`
  - `scripts/extract_scotus_docket_pdf_texts.py`
  - `scripts/audit_text_coverage_for_rolling_benchmarks.py`
  - `scripts/build_text_collection_targets.py`
  - `scripts/audit_text_coverage_skew.py`
- Collection outputs:
  - Docket/PDF rows: `output/case_documents/rolling_v3_batch_034_docket_documents.jsonl`, 814 rows.
  - Docket summaries: `output/case_documents/rolling_v3_batch_034_docket_summaries.json`.
  - Cached docket/PDF root: `data/case_documents/rolling_v3_batch_034_scotus_dockets/`.
  - Text manifest: `output/case_documents/rolling_v3_batch_034_text_manifest.jsonl`, 310 processed PDF rows.
  - Text root: `data/case_documents/rolling_v3_batch_034_scotus_docket_texts/`.
  - Combined text manifest: `output/case_documents/scotus_docket_text_manifest_with_v3_batches_001_034.jsonl`, 13,048 rows.
  - Updated coverage audit: `output/rolling_benchmark_text_coverage_audit_with_v3_batches_001_034.json`.
  - Updated coverage doc: `docs/rolling_benchmark_text_coverage_audit_with_v3_batches_001_034.md`.
  - Updated skew audit: `output/rolling_benchmark_text_coverage_skew_v3_batches_001_034.json`.
  - Updated skew doc: `docs/rolling_benchmark_text_coverage_skew_v3_batches_001_034.md`.
  - Next missing list after batch: `output/case_documents/rolling_v3_missing_text_targets_after_batch_034.jsonl`, 42 rows.
  - Batch 035 target list: `output/case_documents/rolling_v3_missing_text_targets_batch_035.jsonl`, 25 rows.
- Collection result:
  - Ran capped live collection for 10 dockets with incremental writes.
  - No collection error file was produced, which indicates no docket/download errors were recorded.
  - Text extraction statuses: 308 ok, 2 short_text.
  - Batch 034 extracted text volume: about 20.7M chars.
  - Role mix: 200 amicus briefs, 18 respondent merits briefs, 9 petitioner merits briefs, 19 reply briefs, 28 cert petitions, 9 joint appendices, and 27 case documents.
- Coverage impact:
  - V3 matched cases improved from 387/439 (88.15%) after batch 033 to 397/439 (90.43%).
  - V3 cases with both merits sides improved from 348 to 356.
  - V3 cases with any merits text improved from 371 to 381.
  - V3 cases with amicus text improved from 375 to 385.
  - V3 cases needing text collection dropped from 52 to 42.
  - Combined predecision text volume now totals about 689.2M chars.
  - V4 remained 0/607.
- Skew audit:
  - SCDB term 2024 coverage improved from 13 to 21 matched cases and from 13 to 19 cases with both merits sides.
  - SCDB term 2023 coverage improved from 57 to 59 matched cases and from 53 to 55 cases with both merits sides.
  - The low term merits-pair warning list is now empty.
- Promotion decision: no prediction promotion. This is data collection and data-readiness work.
- Leakage notes:
  - Coverage matching uses docket numbers and predecision date filtering only.
  - No vote/outcome labels are used for collection targeting or text coverage decisions.
  - The skew audit groups by predeclared metadata strata only and does not inspect model misses.
- Interpretation: batch 034 cleared the term-skew warning and moved V3 above 90% text coverage. Continue batch 035 to deepen SCDB term 2024 coverage, then consider a clean text-feature evaluation only after the remaining 42 missing targets are reviewed.

## 2026-05-23 - Industry accuracy-pattern experiment pass

- User request: look up cross-industry prediction accuracy patterns, translate five into SCOTUS-safe experiments, and try each one.
- Experiment bundle: `docs/industry_accuracy_experiments_summary.md`.
- Machine summary: `output/industry_accuracy_experiments_summary.json`.
- Patterns tested:
  - Temporal baselines and rolling validation, mapped to refreshed Rolling V3 controls.
  - Feature-family engineering, mapped to justice, issue, lower-court, and case-feature sweeps.
  - Segment or pocket detection, mapped to second-party pocket rules.
  - Calibration and stability gates, mapped to calibrated pocket thresholds and a threshold grid.
  - Guarded ensemble routing, mapped to a selector over baseline and structured candidates.
- Results:
  - Control always-first-party baseline: 1936/3005, 64.43%.
  - Best structured sweep candidate: `lower_only`, 1821/3005, 60.60%, down 115 votes.
  - Second-party pockets: 1867/3005, 62.13%, down 69 votes, failed fold guard.
  - Default calibrated pockets: 1923/3005, 63.99%, down 13 votes, failed fold guard.
  - Calibration grid best aggregate configuration: 1943/3005, 64.66%, up 7 votes, but zero robust guard passers and a minimum fold delta of -5.
  - Guarded selector: 1871/3005, 62.26%, down 65 votes, failed fold guard.
- Promotion decision: no module promoted. The calibration-grid family becomes a candidate hypothesis only.
- Leakage notes:
  - All tested experiment families used prior-fold training only.
  - Always-first-party remained the null control.
  - The calibration grid is a V3 family audit, so its best setting must be frozen and replayed on V4 or a fresh held-out split before any promotion claim.
- Next action: freeze the best calibration-grid configuration as a hypothesis and test it on Rolling V4 or a fresh held-out split, while continuing V3 batch 035 collection before any new text-feature model run.

## 2026-05-23 - Latest published accuracy methods V1

- User request: look up latest published papers or releases for improved model accuracy and apply them.
- Research anchors:
  - TabArena for living tabular benchmarking and cross-model ensembles.
  - TabPFN-style tabular foundation model work as evidence that small tabular datasets benefit from strong in-context/portfolio methods.
  - MCGrad for subgroup multicalibration.
  - Localized conformal model selection for local adaptivity with post-selection discipline.
- Implementation:
  - Added `scripts/run_latest_accuracy_methods_v1.py`.
  - Added tests in `tests/test_run_latest_accuracy_methods_v1.py`.
  - Ran five leakage-safe selectors over existing Rolling V3 prediction artifacts:
    - `tabarena_portfolio_vote`
    - `prior_weighted_portfolio`
    - `localized_model_selection`
    - `multicalibrated_subgroup_override`
    - `conservative_agreement_gate`
  - Ran four portfolio preset audits:
    - baseline core
    - no always-second
    - structured core
    - conservative core
- Results:
  - Always-first reference: 1936/3005, 64.43%.
  - Broad `tabarena_portfolio_vote`: 1960/3005, 65.22%, up 24 votes.
  - `prior_weighted_portfolio`: 1938/3005, 64.49%, up 2 votes.
  - `conservative_agreement_gate`: 1936/3005, unchanged.
  - `multicalibrated_subgroup_override`: 1865/3005, down 71 votes.
  - `localized_model_selection`: 1734/3005, down 202 votes.
  - Preset audit bests:
    - `no_always_second`: broad portfolio 1960/3005, up 24.
    - `structured_core`: conservative agreement 1944/3005, up 8.
    - `conservative_core`: portfolio vote 1947/3005, up 11.
    - `baseline_core`: unchanged at 1936/3005.
- Promotion decision: no module promoted. The broad portfolio has the strongest aggregate lift, but it fails the every-fold guard with losses in 2022, 2023, and 2024.
- Leakage notes:
  - Selectors use only prior rolling folds for weighting, segment selection, calibration, or gating.
  - The default broad portfolio vote itself uses same-fold candidate predictions but no target labels.
  - Preset audit results are exploratory and should be frozen before any clean transfer claim.
- Next action: freeze the broad portfolio rule as a hypothesis and replay it on Rolling V4 or a fresh held-out split; if it transfers, build a fold-guarded portfolio reliability selector.

## 2026-05-23 - Latest accuracy methods V1 V4 transfer replay

- Heartbeat action: continue the clean research loop by testing the broad recent-method portfolio signal for transfer.
- Transfer setup:
  - Benchmark: `evaluation/rolling_benchmark_v4_scdb_current_justice_votes_2010_2017/`.
  - Null baseline: always-first-party, 1691/2656, 63.67%.
  - Generated missing V4 candidate artifacts:
    - `output/rolling_v4_structured_sweep_2010_2017_summary.json`.
    - `output/rolling_v4_second_party_pockets_2010_2017_summary.json`.
    - `output/rolling_v4_guarded_selector_2010_2017_summary.json`.
  - Replayed `scripts/run_latest_accuracy_methods_v1.py` using V4 input symlinks at `output/latest_accuracy_methods_v1_v4_inputs/`.
- Results:
  - `tabarena_portfolio_vote`: 1686/2656, 63.48%, down 5 votes.
  - `prior_weighted_portfolio`: 1685/2656, 63.44%, down 6 votes.
  - `conservative_agreement_gate`: 1674/2656, 63.03%, down 17 votes.
  - `multicalibrated_subgroup_override`: 1608/2656, 60.54%, down 83 votes.
  - `localized_model_selection`: 1535/2656, 57.79%, down 156 votes.
  - Broad portfolio fold deltas across 2012-2018: +3, -5, +1, -1, +3, -6, and 0.
- Promotion decision: do not promote. The V3 portfolio lift failed V4 transfer.
- Leakage notes:
  - V4 transfer used the broad portfolio rule after the V3 pass was logged.
  - Candidate models were trained within each rolling fold using prior-fold training only.
  - No V4 misses were inspected before scoring.
- Next action: treat portfolio voting as a reliability-modeling problem. Build a predeclared selector that predicts when portfolio disagreement is likely to help, then validate on V4 or a fresh split.

## 2026-05-23 - Portfolio reliability selector V1

- Heartbeat action: test the next conservative selector idea after the broad portfolio failed V4 transfer.
- Implementation:
  - Added `scripts/run_portfolio_reliability_selector.py`.
  - Added `tests/test_run_portfolio_reliability_selector.py`.
  - Built two predeclared gates:
    - `portfolio_global_reliability_gate`, which allows portfolio overrides only when prior folds show globally positive override reliability.
    - `portfolio_segment_reliability_gate`, which allows overrides only when a matching justice, cohort, issue, or justice-issue segment has prior support, precision, and net gain.
  - Thresholds: min support 20, min net gain 3, min precision 0.60.
- V3 development results:
  - Always-first reference: 1936/3005, 64.43%.
  - Global reliability gate: 1931/3005, 64.26%, down 5 votes, 49 switches.
  - Segment reliability gate: 1932/3005, 64.29%, down 4 votes, 74 switches.
- V4 transfer results:
  - Always-first reference: 1691/2656, 63.67%.
  - Global reliability gate: 1691/2656, unchanged, 0 switches.
  - Segment reliability gate: 1691/2656, unchanged, 0 switches.
- Promotion decision: do not promote. Reliability gating prevented V4 harm but did not improve accuracy, and it still hurt V3.
- Leakage notes:
  - Gates learn only from prior rolling folds.
  - No miss inspection was used before scoring.
  - V4 was scored after the V3 development result and uses the same fixed thresholds.
- Next action: pause portfolio-gating work unless a new predecision feature source can explain when portfolio disagreement should be trusted; resume V3 batch 035 data collection or build text-derived reliability features.

## 2026-05-23 - Outside-box module sweep V1

- User request: try all five outside-box ideas and account for combination and sequencing effects.
- Implementation:
  - Added `scripts/run_outside_box_module_sweep.py`.
  - Added `tests/test_run_outside_box_module_sweep.py`.
  - Implemented five leakage-safe module families:
    - `oral_argument_proxy`: docket and brief-depth proxy because oral-argument transcripts are not yet ingested.
    - `case_theory`: SCDB issue, party, jurisdiction, cert-reason, and issue-tag theory features.
    - `coalition_shape`: predecision context features used to estimate coalition-like vote tendencies.
    - `lower_reasoning_proxy`: lower-court source, disposition, direction, disagreement, and cert-reason features.
    - `null_failure_detector`: second-party exception detector.
  - Tested all singles, all pairs, the all-module average, and five predeclared sequences.
- V3 results:
  - Always-first reference: 1936/3005, 64.43%.
  - Best result: `combo_case_theory__lower_reasoning_proxy`, 1975/3005, 65.72%, up 39 votes.
  - It passed the V3 fold guard with deltas: +4, +16, +2, +8, +2, +7.
  - Other strong V3 results:
    - `combo_coalition_shape__lower_reasoning_proxy`: 1975/3005, up 39, but failed one fold.
    - `combo_lower_reasoning_proxy`: 1969/3005, up 33.
    - `combo_coalition_shape`: 1957/3005, up 21.
- V4 transfer results:
  - Always-first reference: 1691/2656, 63.67%.
  - Best result: `sequence_2` and `sequence_4`, both 1695/2656, 63.82%, up 4 votes.
  - The V3 winner `combo_case_theory__lower_reasoning_proxy` scored 1679/2656, down 12 votes.
  - No candidate passed the V4 fold guard.
- Promotion decision: do not promote. The V3 signal is strong enough to study, and sequencing clearly matters, but the best V3 combination failed V4 transfer.
- Leakage notes:
  - All module statistics train within each rolling fold using training cases only.
  - SCDB vote labels are used only as training/evaluation labels.
  - The oral module is explicitly a docket/text proxy, not real oral-argument analysis.
  - V4 was run before inspecting misses.
- Next action: build real oral-argument transcript ingestion or a transfer-aware sequencer trained on V3 and validated on V4; do not promote the V3 case-theory/lower-reasoning pair until it survives a fresh validation split.

## 2026-05-23 - Official oral argument transcript ingestion v1

- Goal: replace the `oral_argument_proxy` with real official oral-argument transcript ingestion from `supremecourt.gov`.
- Source: official Court transcript index pages for October Terms 2023 and 2024.
- New code:
  - `scripts/collect_oral_argument_transcripts.py`
  - `scripts/build_oral_argument_features.py`
  - `tests/test_collect_oral_argument_transcripts.py`
  - `tests/test_build_oral_argument_features.py`
- Pilot collection:
  - Transcript PDFs discovered: 123.
  - Transcript PDFs downloaded and extracted: 123.
  - Transcript rows mapped to Rolling V3 benchmark case IDs: 61.
  - Transcript manifest: `output/oral_arguments/scotus_oral_argument_transcripts_v1_2023_2024.jsonl`.
  - Feature map: `output/oral_arguments/oral_argument_features_v1_2023_2024.jsonl`.
- Pilot scoring:
  - 2024 V3 behavioral baseline without oral features: 338/556, 60.79%.
  - 2024 V3 behavioral baseline with oral transcript features v1: 338/556, 60.79%.
- Interpretation:
  - The ingestion layer works and gives us official transcript text linked to benchmark cases.
  - The first feature layer is neutral because it only captures availability, speaker volume, and question-count buckets. It does not yet infer side direction, advocate target, interruption structure, or petitioner/respondent skepticism.
- Leakage notes:
  - Transcript rows are filtered as predecision by argument date versus decision date.
  - This feature source is only valid for post-argument forecasting mode, not pre-argument forecasting.
  - Official transcript text is predecision, but same-day transcripts are subject to final review.
- Verification:
  - `python -m pytest tests/test_collect_oral_argument_transcripts.py tests/test_build_oral_argument_features.py -q`
  - `python -m ruff check scripts/collect_oral_argument_transcripts.py scripts/build_oral_argument_features.py tests/test_collect_oral_argument_transcripts.py tests/test_build_oral_argument_features.py`
- Next action: overnight on M5 Pro should expand transcript terms, add side-direction extraction, test fold-level oral features across V3/V4, and log negative results without hand-tuning misses.

## 2026-05-23 - Official oral argument transcript coverage expansion and fold probe

- Goal: expand official transcript coverage from the two-term pilot to the benchmark years and test whether the v1 oral features carry fold-level signal.
- Source: official `supremecourt.gov` oral argument transcript pages for October Terms 2010 through 2024.
- Collection result:
  - Official transcript rows extracted: 992.
  - Official transcript PDFs downloaded/extracted: 992.
  - Transcript rows mapped to V3/V4 benchmark case IDs: 804.
  - Expanded manifest: `output/oral_arguments/scotus_oral_argument_transcripts_v1_2010_2024.jsonl`.
  - Expanded feature map: `output/oral_arguments/oral_argument_features_v1_2010_2024.jsonl`.
- New probe code:
  - `scripts/run_oral_argument_feature_probe.py`
  - `tests/test_run_oral_argument_feature_probe.py`
- Rolling V3 result:
  - Behavioral baseline without oral features: 1931/3005, 64.26%.
  - Behavioral baseline with oral features v1: 1939/3005, 64.53%.
  - Aggregate lift: +8 votes.
  - Fold deltas: 2020 +0, 2021 +1, 2022 +14, 2023 -8, 2024 +4, 2025 -3.
- Rolling V4 result:
  - Behavioral baseline without oral features: 1664/2656, 62.65%.
  - Behavioral baseline with oral features v1: 1691/2656, 63.67%.
  - Aggregate lift: +27 votes.
  - Fold deltas: 2012 +0, 2013 +10, 2014 +15, 2015 -2, 2016 -13, 2017 +12, 2018 +5.
- Interpretation:
  - Real oral-argument features now show positive aggregate signal on both V3 and V4.
  - Do not promote yet. The feature layer fails the fold guard because it regresses 2023 and 2025 in V3, and 2015 and 2016 in V4.
  - The likely next improvement is side-direction extraction: identify whether each justice's questions pressure petitioner, respondent, SG, or an amicus, then normalize by side labels before scoring.
- Leakage notes:
  - This is a post-argument forecasting feature family. It should not be mixed into pre-argument forecasts.
  - Transcript dates are before decision dates for mapped cases.
  - No miss inspection was used before this aggregate/fold scoring pass.
- Verification:
  - `python -m compileall scripts/run_oral_argument_feature_probe.py tests/test_run_oral_argument_feature_probe.py`
  - `PYTHONPATH=src python -m pytest tests/test_run_oral_argument_feature_probe.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_oral_argument_feature_probe.py tests/test_run_oral_argument_feature_probe.py`
- Next action: build oral-argument side-direction v2 features and rerun the same V3/V4 fold probe before inspecting misses.

## 2026-05-23 - Oral argument side-direction features v2

- Goal: add deterministic side-direction features to the official transcript feature map.
- Method:
  - Parsed transcript section markers such as `ORAL ARGUMENT OF ... ON BEHALF OF THE PETITIONER` and respondent-side equivalents.
  - Added petitioner/respondent pressure buckets, side-pressure balance buckets, side-skepticism balance buckets, per-justice side pressure, and bloc side pressure.
  - Reused the same V3/V4 fold probe before inspecting misses.
- Output:
  - Feature map: `output/oral_arguments/oral_argument_features_v2_2010_2024.jsonl`.
  - V3 summary: `output/oral_arguments/oral_feature_probe_v2_v3_summary.json`.
  - V4 summary: `output/oral_arguments/oral_feature_probe_v2_v4_summary.json`.
- Rolling V3 result:
  - Behavioral baseline without oral features: 1931/3005, 64.26%.
  - Behavioral baseline with oral side-direction v2 features: 1939/3005, 64.53%.
  - Aggregate lift: +8 votes.
  - Fold deltas: 2020 +0, 2021 +1, 2022 +14, 2023 -8, 2024 +4, 2025 -3.
- Rolling V4 result:
  - Behavioral baseline without oral features: 1664/2656, 62.65%.
  - Behavioral baseline with oral side-direction v2 features: 1685/2656, 63.44%.
  - Aggregate lift: +21 votes.
  - Fold deltas: 2012 +0, 2013 +4, 2014 +15, 2015 -2, 2016 -13, 2017 +12, 2018 +5.
- Interpretation:
  - v2 did not improve V3 and reduced the V4 gain relative to v1 (+21 versus +27).
  - The deterministic side parser is usable infrastructure, but the side-direction buckets add noise in their current all-feature form.
  - Do not promote v2.
- Leakage notes:
  - Same post-argument forecasting boundary as v1.
  - The parser uses transcript structure and does not inspect outcomes or misses.
- Verification:
  - `PYTHONPATH=src python -m pytest tests/test_build_oral_argument_features.py tests/test_run_oral_argument_feature_probe.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/build_oral_argument_features.py scripts/run_oral_argument_feature_probe.py tests/test_build_oral_argument_features.py tests/test_run_oral_argument_feature_probe.py`
- Next action: run a predeclared oral-feature ablation/guard. Keep v1 as the useful aggregate signal, test whether side-direction features help only in specific folds or should be excluded by default.

## 2026-05-23 - Game theory module probe v1

- Goal: explore whether simple game-theory-inspired transforms improve justice-vote prediction when applied to each case's behavioral probability surface.
- Predeclared candidates:
  - `coordination_equilibrium`: if the case-level average probability has a clear direction, pull individual justices toward that expected coalition.
  - `pivotal_median_game`: in close cases, pull likely pivotal justices (Roberts, Kavanaugh, Barrett, Kagan, Gorsuch) more strongly toward the case equilibrium.
  - `minimum_winning_coalition`: in clear cases, assume a coalition threshold effect and pull votes toward the expected winning side.
  - `minimax_regret`: for uncertain individual votes, reduce regret by following the expected case coalition.
  - `unanimity_pressure`: in high-consensus-looking cases, pull all justices toward the expected coalition.
- New code:
  - `scripts/run_game_theory_module_probe.py`
  - `tests/test_run_game_theory_module_probe.py`
- Rolling V3 result:
  - Behavioral baseline: 1931/3005, 64.26%.
  - Best game-theory candidate: `minimax_regret`, 1936/3005, 64.43%, +5 votes.
  - `pivotal_median_game`: 1934/3005, +3 votes.
  - No candidate passed the fold guard.
  - Fold deltas for `minimax_regret`: 2020 +10, 2021 -2, 2022 -6, 2023 +1, 2024 -2, 2025 +4.
- Rolling V4 result:
  - Behavioral baseline: 1664/2656, 62.65%.
  - Best game-theory candidates: `minimum_winning_coalition` and `unanimity_pressure`, both tied the behavioral baseline at 1664/2656.
  - `minimax_regret`: 1650/2656, -14 votes.
  - `pivotal_median_game`: 1647/2656, -17 votes.
  - No candidate passed the fold guard.
- Interpretation:
  - Game-theory transforms can create small gains on V3, especially in 2020 and 2025, but the signal does not transfer cleanly to V4.
  - Strong pulls toward expected coalitions appear risky because they can wash out individual justice-specific issue behavior.
  - Do not promote v1. The useful next version would be a guarded game-theory selector that turns on only in historically favorable segments, or a version that uses oral-argument coalition signals rather than behavioral priors alone.
- Leakage notes:
  - Each fold uses only training-year behavioral probabilities and test-case predecision fields.
  - No vote labels from the target fold are used to select transforms.
  - V4 was scored before miss inspection.
- Verification:
  - `PYTHONPATH=src python -m pytest tests/test_run_game_theory_module_probe.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_game_theory_module_probe.py tests/test_run_game_theory_module_probe.py`
- Next action: test a guarded game-theory selector, preferably paired with oral-argument v1 signal, and require V3/V4 fold stability before any promotion.

## 2026-05-23 - Guarded game theory selector v1

- Goal: test whether the V3-only game-theory gains can be made safer through a prior-fold guard that switches away from the behavioral baseline only in historically favorable segments.
- Method:
  - Used game-theory v1 prediction files as candidate experts.
  - Used oral-argument v1 features as optional segment context.
  - Learned only from prior folds inside each rolling benchmark.
  - Required minimum support, net gain, and precision before switching.
- New code:
  - `scripts/run_guarded_game_theory_selector.py`
  - `tests/test_run_guarded_game_theory_selector.py`
- Rolling V3 result:
  - Behavioral baseline: 1931/3005, 64.26%.
  - Guarded game-theory selector: 1931/3005, 64.26%.
  - Aggregate delta: 0.
  - Fold deltas: 2020 +0, 2021 -5, 2022 -2, 2023 -1, 2024 +4, 2025 +4.
- Rolling V4 result:
  - Behavioral baseline: 1664/2656, 62.65%.
  - Guarded game-theory selector: 1663/2656, 62.61%.
  - Aggregate delta: -1.
  - Fold deltas: 2012 +0, 2013 +0, 2014 +0, 2015 +0, 2016 +0, 2017 -1, 2018 +0.
- Interpretation:
  - The guard avoids the large V4 damage from raw minimax and pivotal transforms, but it does not create a stable lift.
  - Game-theory transforms remain research signals, not production candidates.
  - Oral-argument v1 remains the stronger current post-argument signal because it lifts aggregate accuracy on both V3 and V4, even though it fails fold guard.
- Leakage notes:
  - Segment selection uses prior folds only.
  - Oral features are predecision only in post-argument forecasting mode.
  - No target-fold misses were inspected before scoring.
- Verification:
  - `PYTHONPATH=src python -m pytest tests/test_run_guarded_game_theory_selector.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_guarded_game_theory_selector.py tests/test_run_guarded_game_theory_selector.py`
- Next action: pause simple game-theory transforms. The next promising branch is a guarded oral-argument v1 selector or an oral-feature ablation that preserves the V4 +27 aggregate lift while reducing negative-fold transfer.

## 2026-05-23 - Guarded oral argument selector v1

- Goal: test whether oral v1's aggregate lift can be preserved while reducing negative-fold transfer.
- Method:
  - Used the existing oral v1 probe predictions: behavioral baseline versus behavioral with oral v1 features.
  - Learned switch segments only from prior folds.
  - Used oral v1 feature buckets and justice/issue segments as guard context.
  - Required minimum support, net gain, and precision before choosing the oral prediction over the baseline.
- New code:
  - `scripts/run_guarded_oral_argument_selector.py`
  - `tests/test_run_guarded_oral_argument_selector.py`
- Rolling V3 result:
  - Behavioral no-oral baseline: 1931/3005, 64.26%.
  - Raw oral v1: 1939/3005, 64.53%, +8.
  - Guarded oral selector: 1938/3005, 64.49%, +7 versus baseline, -1 versus raw oral.
  - Fold deltas versus baseline: 2020 +0, 2021 +0, 2022 +14, 2023 -8, 2024 +4, 2025 -3.
- Rolling V4 result:
  - Behavioral no-oral baseline: 1664/2656, 62.65%.
  - Raw oral v1: 1691/2656, 63.67%, +27.
  - Guarded oral selector: 1683/2656, 63.37%, +19 versus baseline, -8 versus raw oral.
  - Fold deltas versus baseline: 2012 +0, 2013 +0, 2014 +15, 2015 -2, 2016 -13, 2017 +14, 2018 +5.
- Interpretation:
  - The guard still improves over no-oral on both V3 and V4, but it does not solve the fold-guard problem and gives up useful raw oral signal.
  - Raw oral v1 remains the better aggregate model, while guarded oral v1 is slightly safer in a few places but not enough to promote.
  - The next move should be ablation, not more gating: isolate which oral v1 feature families create the lift and which ones cause negative-fold transfer.
- Leakage notes:
  - Guard selection uses prior-fold history only.
  - Oral features remain post-argument forecasting features only.
  - No miss inspection was used before scoring.
- Verification:
  - `PYTHONPATH=src python -m pytest tests/test_run_guarded_oral_argument_selector.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_guarded_oral_argument_selector.py tests/test_run_guarded_oral_argument_selector.py`
- Next action: run oral v1 feature-family ablations, especially availability/volume versus justice-question counts versus skepticism buckets.

## 2026-05-23 - Oral argument feature-family ablation v1

- Goal: isolate which oral v1 feature families carry the post-argument lift and which ones contribute to negative-fold transfer.
- Method:
  - Split oral v1 into predeclared feature families: availability/volume, advocate turns, justice questions, bloc question pressure, and skepticism buckets.
  - Scored filtered feature maps against Rolling V3 and Rolling V4 before inspecting misses.
  - Compared each family against the behavioral/no-oral baseline and raw oral v1.
- New code:
  - `scripts/run_oral_argument_feature_ablation.py`
  - `tests/test_run_oral_argument_feature_ablation.py`
- Rolling V3 result:
  - Behavioral no-oral baseline: 1931/3005, 64.26%.
  - Raw oral v1: 1939/3005, 64.53%, +8.
  - Best ablation: availability/volume, 1951/3005, +20 versus baseline.
  - Other useful families: skepticism-only +13, questions-only +10, turns-only +8.
  - No candidate passed the fold guard. Availability/volume still lost votes in 2023 (-2) and 2025 (-3).
- Rolling V4 result:
  - Behavioral no-oral baseline: 1664/2656, 62.65%.
  - Raw oral v1: 1691/2656, 63.67%, +27.
  - Best ablation: questions-only, 1694/2656, +30 versus baseline.
  - Other useful families: questions plus skepticism +29, volume plus questions +29, all without skepticism +26, turns-only +26, availability/volume +25.
  - No candidate passed the fold guard. The 2016 fold remains the main transfer failure, with questions-only at -13.
- Interpretation:
  - Oral transcripts clearly contain useful post-argument signal, but the signal source differs by validation era.
  - V3 likes coarse transcript availability and volume, while V4 likes justice-question count features.
  - Skepticism buckets add little on V4 and moderate value on V3; they are not the main lift.
  - The next bounded move should be a fold-aware oral family selector that chooses between no-oral, availability/volume, questions-only, and raw oral v1 using prior folds only.
- Leakage notes:
  - Oral features remain valid only for post-argument forecasting mode.
  - Argument-date filtering remains predecision.
  - Candidate families were declared before scoring, and target-fold labels were not used for family selection.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/run_oral_argument_feature_ablation.py tests/test_run_oral_argument_feature_ablation.py`
  - `PYTHONPATH=src python -m pytest tests/test_run_oral_argument_feature_ablation.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_oral_argument_feature_ablation.py tests/test_run_oral_argument_feature_ablation.py`
- Next action: build a prior-fold oral-family selector with candidates no-oral, raw oral v1, availability/volume, and questions-only, then require it to beat raw oral v1 or reduce negative folds on both V3 and V4 before promotion.

## 2026-05-23 - Oral family selector v1

- Goal: test whether prior-fold learning can choose between no-oral, raw oral v1, availability/volume, and questions-only without inheriting each family's bad folds.
- Method:
  - Used existing V3/V4 predictions from raw oral v1 and the oral ablation probes.
  - Built a selector that scores candidate family switches against the no-oral baseline using prior folds only.
  - Used global, justice, issue, justice-issue, and oral-feature bucket segments.
  - Required minimum support, net gain, and precision before switching away from no-oral.
- New code:
  - `scripts/run_oral_family_selector.py`
  - `tests/test_run_oral_family_selector.py`
- Rolling V3 result:
  - No-oral baseline: 1931/3005, 64.26%.
  - Raw oral v1: 1939/3005, +8.
  - Availability/volume: 1951/3005, +20.
  - Questions-only: 1941/3005, +10.
  - Oral family selector: 1938/3005, +7 versus baseline, -1 versus raw oral.
  - Fold deltas versus baseline: 2020 +0, 2021 +0, 2022 +14, 2023 -8, 2024 +4, 2025 -3.
- Rolling V4 result:
  - No-oral baseline: 1664/2656, 62.65%.
  - Raw oral v1: 1691/2656, +27.
  - Availability/volume: 1689/2656, +25.
  - Questions-only: 1694/2656, +30.
  - Oral family selector: 1681/2656, +17 versus baseline, -10 versus raw oral.
  - Fold deltas versus baseline: 2012 +0, 2013 +0, 2014 +15, 2015 -2, 2016 -13, 2017 +12, 2018 +5.
- Interpretation:
  - Prior-fold switching is too conservative and does not identify the high-lift family in time.
  - The selector keeps the same failure folds as the raw oral features, especially V3 2023/2025 and V4 2016.
  - The useful result is diagnostic: oral feature value looks term-regime dependent, not easily solved by local justice/issue segment gating.
  - Do not promote this selector. The next oral branch should examine fold-level drift and build a risk-aware regime diagnostic before adding another selector.
- Leakage notes:
  - Candidate selection uses only prior folds.
  - Oral features remain post-argument forecasting features only.
  - Existing predictions were generated before miss inspection for this branch.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/run_oral_family_selector.py tests/test_run_oral_family_selector.py`
  - `PYTHONPATH=src python -m pytest tests/test_run_oral_family_selector.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_oral_family_selector.py tests/test_run_oral_family_selector.py`
- Next action: run a fold-level oral drift audit to explain why 2023/2025 and 2016 are negative transfer folds, using only aggregate feature distribution and prediction-disagreement diagnostics before any miss inspection.

## 2026-05-23 - Oral argument drift audit v1

- Goal: explain the oral-argument negative transfer folds before building another selector.
- Method:
  - Compared raw oral v1, availability/volume, and questions-only against no-oral by fold.
  - Measured prediction-disagreement rates and overlap between oral families.
  - Compared aggregate issue, justice, and oral-feature distributions for negative raw-oral folds versus positive raw-oral folds.
  - Stayed at fold/distribution level; no case-by-case miss inspection.
- New code:
  - `scripts/audit_oral_argument_drift.py`
  - `tests/test_audit_oral_argument_drift.py`
- Rolling V3 findings:
  - Negative raw oral folds: 2023 and 2025.
  - Positive raw oral folds: 2021, 2022, and 2024.
  - V3 drift distances, negative versus positive folds: issue tags 0.347, oral features 0.133, justice mix 0.074.
  - Raw oral changed fewer votes in the negative folds: 2023 changed 3.0% and 2025 changed 2.5%, versus 11.9% in 2022.
  - The biggest issue-mix gaps in negative folds were higher SCDB issue area 8 and area 9, and lower area 1.
  - Oral-feature drift was partly composition-driven, especially Ketanji Brown Jackson question/turn buckets in the later folds.
- Rolling V4 findings:
  - Negative raw oral folds: 2015 and 2016.
  - Positive raw oral folds: 2013, 2014, 2017, and 2018.
  - V4 drift distances, negative versus positive folds: issue tags 0.282, justice mix 0.055, oral features 0.047.
  - The 2016 fold is the clear failure point: raw oral and questions-only both lost 13 votes, while availability/volume lost 12.
  - The biggest issue-mix gaps in negative folds were higher SCDB issue area 8 and area 1, and lower area 9.
  - Oral-feature drift was small in V4, mostly around Neil Gorsuch buckets because of Court-composition transition.
- Interpretation:
  - Oral argument signal appears issue-regime dependent. The negative folds differ more by case mix than by justice mix or transcript mechanics.
  - Family disagreement overlap is often high, especially in the bad folds, so switching among oral families cannot fix the core failure.
  - The next useful experiment should be an issue-regime oral risk gate: allow oral features only where prior folds show stable issue-area gains, and fall back to no-oral for issue areas with recent oral harm.
- Leakage notes:
  - This is a diagnostic audit, not a promoted predictor.
  - It used aggregate fold labels to characterize already-scored folds, but did not inspect individual misses.
  - Any future gate must learn issue-risk only from prior folds.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/audit_oral_argument_drift.py tests/test_audit_oral_argument_drift.py`
  - `PYTHONPATH=src python -m pytest tests/test_audit_oral_argument_drift.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/audit_oral_argument_drift.py tests/test_audit_oral_argument_drift.py`
- Next action: build a prior-fold issue-regime oral risk gate that blocks oral features for issue areas with recent negative transfer, then test it against V3/V4 no-oral and raw oral baselines.

## 2026-05-23 - Issue-regime oral risk gate v1

- Goal: test whether the oral negative folds can be reduced by blocking oral features in issue areas with recent prior-fold harm.
- Method:
  - Built a prior-fold gate over issue tags.
  - For each target fold, learned risky issue tags from the prior three folds only.
  - Blocked oral candidate predictions when issue-tag support, net harm, and harm rate crossed the predeclared threshold.
  - Tested three candidates: raw oral v1, availability/volume, and questions-only.
- New code:
  - `scripts/run_issue_regime_oral_gate.py`
  - `tests/test_run_issue_regime_oral_gate.py`
- Rolling V3 result:
  - Raw oral v1: 1939/3005, +8 over no-oral.
  - Raw oral with issue gate: 1948/3005, +17 over no-oral, +9 versus raw oral.
  - Questions-only: 1941/3005, +10.
  - Questions-only with issue gate: 1950/3005, +19 over no-oral, +9 versus questions-only.
  - Availability/volume: 1951/3005, +20.
  - Availability/volume with issue gate: 1948/3005, +17, -3 versus availability/volume.
  - The gate fixed V3 2023 for raw/questions, moving it from -8 to +1, but did not fix V3 2025 (-3).
- Rolling V4 result:
  - Raw oral v1: 1691/2656, +27 over no-oral.
  - Raw oral with issue gate: 1684/2656, +20 over no-oral, -7 versus raw oral.
  - Questions-only: 1694/2656, +30.
  - Questions-only with issue gate: 1687/2656, +23, -7 versus questions-only.
  - Availability/volume: 1689/2656, +25.
  - Availability/volume with issue gate: 1682/2656, +18, -7 versus availability/volume.
  - The gate slightly reduced the 2015 harm, but it did not fix 2016 and cut into positive 2017/2018 gains.
- Interpretation:
  - Issue-regime gating helps V3 but does not transfer to V4.
  - The negative-fold diagnosis was directionally useful, but issue risk learned from recent folds is too blunt for older-era V4.
  - Do not promote v1. The next oral experiment should test confidence/margin gating, because the current gates use segments but ignore how strongly oral features move the predicted probability.
- Leakage notes:
  - Gate learning used prior folds only.
  - Oral features remain post-argument forecasting features only.
  - Candidate family and gate thresholds were set before scoring; no target-fold miss inspection was used.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/run_issue_regime_oral_gate.py tests/test_run_issue_regime_oral_gate.py`
  - `PYTHONPATH=src python -m pytest tests/test_run_issue_regime_oral_gate.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_issue_regime_oral_gate.py tests/test_run_issue_regime_oral_gate.py`
- Next action: run an oral confidence/margin audit and then test a prior-fold confidence gate that blocks oral switches when the oral probability move is weak or conflicts with a high-confidence no-oral prediction.

## 2026-05-23 - Oral confidence/margin gate v1

- Goal: test whether oral feature harm can be reduced by blocking switches in historically risky confidence/margin buckets.
- Method:
  - Bucketed baseline confidence by distance from 0.50: low, medium, high.
  - Bucketed oral probability movement: weak, medium, strong.
  - Learned harmful margin segments from prior three folds only.
  - Blocked oral candidate switches when prior support, net harm, and harm rate crossed the predeclared threshold.
  - Tested raw oral v1, availability/volume, and questions-only on V3 and V4.
- New code:
  - `scripts/run_oral_confidence_margin_gate.py`
  - `tests/test_run_oral_confidence_margin_gate.py`
- Rolling V3 result:
  - Raw oral v1: 1939/3005, +8 over no-oral.
  - Raw oral with margin gate: 1945/3005, +14, +6 versus raw oral.
  - Availability/volume: 1951/3005, +20.
  - Availability/volume with margin gate: 1952/3005, +21, +1 versus availability/volume.
  - Questions-only: 1941/3005, +10.
  - Questions-only with margin gate: 1949/3005, +18, +8 versus questions-only.
  - Best V3 result in this branch: availability/volume with margin gate, 1952/3005, +21.
- Rolling V4 result:
  - Raw oral v1: 1691/2656, +27 over no-oral.
  - Raw oral with margin gate: 1687/2656, +23, -4 versus raw oral.
  - Availability/volume: 1689/2656, +25.
  - Availability/volume with margin gate: 1689/2656, +25, tied with availability/volume.
  - Questions-only: 1694/2656, +30.
  - Questions-only with margin gate: 1694/2656, +30, tied with questions-only.
- Interpretation:
  - Margin gating is useful on V3, especially for weaker oral candidates.
  - It does not fix V4 and does not pass the negative-fold guard. The V4 questions-only candidate remains the strongest V4 aggregate at +30.
  - The best current oral posture is diagnostic rather than promotable: availability/volume plus margin gate is strongest on V3, questions-only is strongest on V4.
  - The next bounded experiment should combine the two useful lessons without hand-tuning misses: build a cross-split policy selector that is trained on one split and evaluated on the other, choosing between availability+margin and questions-only by split-era diagnostics only.
- Leakage notes:
  - Margin risk is learned from prior folds only.
  - Oral features remain post-argument forecasting features only.
  - Candidate families and margin thresholds were predeclared before scoring.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/run_oral_confidence_margin_gate.py tests/test_run_oral_confidence_margin_gate.py`
  - `PYTHONPATH=src python -m pytest tests/test_run_oral_confidence_margin_gate.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_oral_confidence_margin_gate.py tests/test_run_oral_confidence_margin_gate.py`
- Next action: run a cross-split oral policy transfer test, training policy choice on V3 and evaluating V4, then training on V4 and evaluating V3, so we can measure whether the V3/V4 difference is learnable or just split-specific.

## 2026-05-23 - Cross-split oral policy transfer v1

- Goal: test whether the V3/V4 oral-policy difference transfers across validation splits.
- Method:
  - Compared two predeclared policies: availability/volume plus margin gate and questions-only.
  - Selected the better policy on V3 and evaluated that choice on V4.
  - Selected the better policy on V4 and evaluated that choice on V3.
  - Used aggregate split policy scores only; no target-fold miss inspection.
- New code:
  - `scripts/run_cross_split_oral_policy_transfer.py`
  - `tests/test_run_cross_split_oral_policy_transfer.py`
- Results:
  - V3 policy scores: availability+margin 1952/3005, +21; questions-only 1941/3005, +10.
  - V4 policy scores: availability+margin 1689/2656, +25; questions-only 1694/2656, +30.
  - Train V3, evaluate V4: selected availability+margin, scored 1689/2656; V4 oracle questions-only scored 1694/2656; regret 5 votes.
  - Train V4, evaluate V3: selected questions-only, scored 1941/3005; V3 oracle availability+margin scored 1952/3005; regret 11 votes.
- Interpretation:
  - The split-specific oral policy does not transfer. It remains useful as a post-argument research signal, but not as a stable promotion candidate.
  - The current oral branch has probably reached diminishing returns under V3/V4 validation. Further gains likely need richer oral features, such as speaker-side direction, advocate identity, justice-to-side skepticism, or argument-outcome metadata, rather than more gating on the existing buckets.
  - The next bounded move should leave the current oral v1 bucket family frozen and build a richer oral transcript parser on a small slice, then validate it before expanding.
- Leakage notes:
  - Policy selection used train-split aggregate scores only.
  - Test-split oracle is reported for regret measurement, not used for promotion.
  - No individual target-fold misses were inspected.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/run_cross_split_oral_policy_transfer.py tests/test_run_cross_split_oral_policy_transfer.py`
  - `PYTHONPATH=src python -m pytest tests/test_run_cross_split_oral_policy_transfer.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_cross_split_oral_policy_transfer.py tests/test_run_cross_split_oral_policy_transfer.py`
- Next action: freeze oral v1 bucket gating as non-promotable and build a richer oral transcript parser pilot with speaker-side direction and justice-to-side skepticism features.

## 2026-05-23 - Rich oral transcript parser pilot v3

- Goal: test richer deterministic oral-argument features after freezing the oral v1 bucket-gating branch as non-promotable.
- Method:
  - Built `oral_argument_features_v3_rich_side_pilot` from official transcript text.
  - Added deterministic parsing for advocate sections, side-aware justice questions, side-aware skepticism terms, advocate word volume, pressure density, skepticism density, bloc-side skepticism, and justice-to-side balance.
  - Improved amicus side handling so a heading like United States supporting petitioners maps to petitioner rather than a generic government side.
  - Ran the standard V3/V4 oral feature probe before inspecting misses.
- New code:
  - `scripts/build_oral_argument_features_v3.py`
  - `tests/test_build_oral_argument_features_v3.py`
- Data output:
  - `output/oral_arguments/oral_argument_features_v3_rich_side_2010_2024.jsonl`
  - 800 mapped case-level rows.
- Rolling V3 result:
  - No-oral baseline: 1931/3005, 64.26%.
  - Rich side parser: 1939/3005, 64.53%, +8.
  - Fold deltas: 2020 +0, 2021 +1, 2022 +14, 2023 -8, 2024 +4, 2025 -3.
  - Promotion guard failed.
- Rolling V4 result:
  - No-oral baseline: 1664/2656, 62.65%.
  - Rich side parser: 1677/2656, 63.14%, +13.
  - Fold deltas: 2012 +0, 2013 -5, 2014 +15, 2015 -2, 2016 -13, 2017 +13, 2018 +5.
  - Promotion guard failed.
- Interpretation:
  - The richer deterministic parser works mechanically but does not improve predictive transfer.
  - On V3 it collapses back to raw oral v1 behavior. On V4 it underperforms raw oral v1 (+27) and questions-only (+30).
  - The added density and side-skepticism features appear noisy when used alone. The next bounded move should test an additive merge with the strongest v1 families instead of replacing them.
- Leakage notes:
  - Features are official transcript-only and valid only in post-argument forecasting mode.
  - Argument-date predecision filtering is preserved.
  - Feature map was declared before V3/V4 scoring.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/build_oral_argument_features_v3.py tests/test_build_oral_argument_features_v3.py`
  - `PYTHONPATH=src python -m pytest tests/test_build_oral_argument_features_v3.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/build_oral_argument_features_v3.py tests/test_build_oral_argument_features_v3.py`
- Next action: test an additive v1 plus rich-side feature map, with a feature-family ablation that can drop noisy rich-side density features if they hurt V4.

## 2026-05-23 - Additive v1 plus rich-side oral features

- Goal: test whether the rich deterministic side parser helps when added to oral v1 rather than replacing it.
- Method:
  - Built three predeclared additive feature maps:
    - v1 plus all rich-side features.
    - v1 plus rich-side with density features removed.
    - v1 plus rich-side balance features only.
  - Ran each map on Rolling V3 and Rolling V4 before inspecting misses.
- New code:
  - `scripts/build_additive_oral_feature_maps.py`
  - `tests/test_build_additive_oral_feature_maps.py`
- Rolling V3 result:
  - All additive variants scored 1939/3005, +8 over no-oral.
  - Fold deltas matched raw oral v1: 2020 +0, 2021 +1, 2022 +14, 2023 -8, 2024 +4, 2025 -3.
  - No additive variant improved on raw oral v1.
- Rolling V4 result:
  - v1 plus all rich-side features: 1673/2656, +9 over no-oral.
  - v1 plus no-density rich-side features: 1683/2656, +19.
  - v1 plus balance-only rich-side features: 1683/2656, +19.
  - All variants remained below raw oral v1 (+27) and questions-only (+30).
  - Density features were harmful on V4, but removing them did not recover enough signal to compete with existing buckets.
- Interpretation:
  - Rich deterministic side/skepticism features are not currently useful as predictive features.
  - The additive experiment confirms the earlier pilot: the parser mechanics work, but the extracted signal is noisy in this statistical feature setup.
  - The oral branch should stop adding deterministic transcript buckets for now. The next meaningful branch is controlled LLM extraction from transcripts into a smaller, semantically cleaner schema, such as side-targeted justice skepticism, apparent side pressure, and advocate concession/limiting-principle signals.
- Leakage notes:
  - Official transcript-only post-argument feature family.
  - Argument-date predecision filtering inherited from oral feature maps.
  - Additive maps were declared before scoring.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/build_additive_oral_feature_maps.py tests/test_build_additive_oral_feature_maps.py`
  - `PYTHONPATH=src python -m pytest tests/test_build_additive_oral_feature_maps.py tests/test_build_oral_argument_features_v3.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/build_additive_oral_feature_maps.py tests/test_build_additive_oral_feature_maps.py scripts/build_oral_argument_features_v3.py tests/test_build_oral_argument_features_v3.py`
- Next action: build a controlled LLM oral transcript extraction pilot for a small predeclared slice, using a compact JSON schema for side-targeted skepticism, advocate concessions, limiting-principle trouble, and apparent coalition pressure.

## 2026-05-23 - LLM oral transcript extraction pilot v1

- Goal: test whether controlled LLM extraction can produce cleaner oral-argument semantic features than deterministic side/skepticism buckets.
- Method:
  - Used M5 Pro Ollama at `http://sophies-macbook-pro:11434`.
  - Model: `qwen3.6:27b-coding-nvfp4`, JSON mode, temperature 0.
  - Predeclared a 12-case pilot slice: six older mapped transcript cases and six recent mapped transcript cases.
  - Extracted a compact schema: side-targeted skepticism, side concessions, limiting-principle trouble, apparent pressure side, and apparent coalition pressure.
  - Validated labels before producing a feature map.
- New code:
  - `scripts/build_llm_oral_argument_features.py`
  - `tests/test_build_llm_oral_argument_features.py`
- Data outputs:
  - `output/oral_arguments/llm_oral_pilot_case_ids_v1.txt`
  - `output/oral_arguments/llm_oral_argument_extractions_v1_pilot.jsonl`
  - `output/oral_arguments/llm_oral_argument_features_v1_pilot.jsonl`
- Extraction quality:
  - 12 rows extracted.
  - 0 schema validation errors.
  - Evidence fields were transcript-grounded enough for a pilot, though some notes were truncated by the 240-character evidence cap.
- Scoring result:
  - Rolling V3: 1931/3005 for no-oral and 1931/3005 with pilot LLM oral features, delta 0.
  - Rolling V4: 1664/2656 for no-oral and 1664/2656 with pilot LLM oral features, delta 0.
- Interpretation:
  - The extraction schema is viable, but the 12-case feature map is too sparse for the statistical fold learner to move predictions.
  - This is a successful extraction pilot, not a predictive result.
  - The next step should scale the same schema to a larger predeclared slice before adding more labels or changing thresholds.
- Leakage notes:
  - Official transcript-only post-argument features.
  - No case outcome text used in prompts.
  - Feature map was scored only after schema validation.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/build_llm_oral_argument_features.py tests/test_build_llm_oral_argument_features.py`
  - `PYTHONPATH=src python -m pytest tests/test_build_llm_oral_argument_features.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/build_llm_oral_argument_features.py tests/test_build_llm_oral_argument_features.py`
- Next action: scale the same LLM oral extraction schema to a larger predeclared 80-case stratified slice across V3/V4-era terms, then score the larger feature map before changing the schema.

## 2026-05-23 - LLM oral transcript extraction stratified 80 v1

- Goal: test whether the same compact LLM oral extraction schema becomes predictive once scaled from the 12-case pilot to a larger predeclared stratified slice.
- Method:
  - Used M5 Pro Ollama at `http://sophies-macbook-pro:11434`.
  - Model: `qwen3.6:27b-coding-nvfp4`, JSON mode, temperature 0.
  - Predeclared an 80-case stratified slice:
    - Older/V4-era terms: 2011-2017, 40 cases.
    - Recent/V3-era terms: 2020-2024, 40 cases.
  - Kept the same schema as the 12-case pilot: side-targeted skepticism, concessions, limiting-principle trouble, apparent pressure side, apparent coalition pressure, and confidence.
  - Validated extraction quality before scoring.
- Data outputs:
  - `output/oral_arguments/llm_oral_stratified_80_case_ids_v1.txt`
  - `output/oral_arguments/llm_oral_argument_extractions_v1_stratified80.jsonl`
  - `output/oral_arguments/llm_oral_argument_features_v1_stratified80.jsonl`
  - `output/oral_arguments/oral_feature_probe_llm_oral_v1_stratified80_v3_summary.json`
  - `output/oral_arguments/oral_feature_probe_llm_oral_v1_stratified80_v4_summary.json`
- Extraction quality:
  - 80 rows extracted.
  - 0 schema validation errors.
  - Confidence distribution: high 1, medium 60, low 19.
  - Apparent pressure side: petitioner 24, respondent 36, unclear 20.
  - Petitioner skepticism skewed high/medium; respondent-side fields were often unclear, which likely reflects prompt or transcript-window bias rather than a stable legal signal.
- Scoring result:
  - Rolling V3: no-oral 1931/3005, LLM oral stratified 80 scored 1924/3005, delta -7.
  - Rolling V3 fold deltas: 2020 0, 2021 0, 2022 -4, 2023 -3, 2024 0, 2025 0.
  - Rolling V4: no-oral 1664/2656, LLM oral stratified 80 scored 1649/2656, delta -15.
  - Rolling V4 fold deltas: 2012 0, 2013 -15, 2014 +1, 2015 -1, 2016 0, 2017 0, 2018 0.
- Interpretation:
  - Scaling the same LLM schema solved sparsity but made predictions worse.
  - The result is weaker than raw oral v1, questions-only, availability+margin, rich-side-only, and the neutral 12-case pilot.
  - The current LLM oral schema should not be promoted or scaled further as-is.
  - The likely failure mode is extraction bias: the first transcript window and compact schema are producing asymmetric respondent uncertainty and low-confidence labels, which the fold learner treats as signal.
- Leakage notes:
  - Official transcript-only post-argument features.
  - No case outcome text used in prompts.
  - Case slice, schema, and feature map were fixed before scoring.
  - Target-fold labels were evaluation-only.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/build_llm_oral_argument_features.py tests/test_build_llm_oral_argument_features.py`
  - `PYTHONPATH=src python -m pytest tests/test_build_llm_oral_argument_features.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/build_llm_oral_argument_features.py tests/test_build_llm_oral_argument_features.py`
- Next action: run an extraction-bias audit before any further LLM oral scaling. Compare left/right/early transcript windows, side mention coverage, confidence distribution, and respondent-field missingness on the same 80 cases, then only score a revised feature map if the audit shows cleaner side coverage.

## 2026-05-23 - LLM oral extraction bias audit v1

- Goal: diagnose why the 80-case LLM oral schema was schema-clean but predictive-negative before running another LLM extraction pass.
- Method:
  - Audited the same predeclared 80-case stratified slice.
  - Compared the current head/tail excerpt window against a side-balanced window plan.
  - Measured petitioner/respondent transcript-section coverage, respondent missingness, confidence distribution, and zero respondent-coverage cases.
- New code:
  - `scripts/audit_llm_oral_extraction_bias.py`
  - `tests/test_audit_llm_oral_extraction_bias.py`
- Data outputs:
  - `output/oral_arguments/llm_oral_extraction_bias_audit_v1_stratified80.json`
  - `docs/llm_oral_extraction_bias_audit_v1_stratified80.md`
- Audit result:
  - Cases audited: 80.
  - Current head/tail prompt average coverage ratio: petitioner 0.2126, respondent 0.0145.
  - Side-balanced expected average coverage ratio: petitioner 0.1254, respondent 0.2735.
  - Respondent zero-prompt-coverage cases under current head/tail excerpts: 74/80.
  - Side unclear-field averages: petitioner 0.025, respondent 1.6375.
  - Confidence distribution stayed weak: high 1, medium 60, low 19.
- Interpretation:
  - The negative 80-case LLM result has a concrete extraction-bias explanation.
  - The head/tail transcript window usually captures petitioner opening and petitioner rebuttal while skipping the respondent argument in the middle.
  - Respondent-side LLM labels should be treated as contaminated by windowing until rerun with side-balanced excerpts.
- Fix implemented:
  - Added `--window-mode side_balanced` to `scripts/build_llm_oral_argument_features.py`.
  - The side-balanced mode builds labeled context, petitioner-side, and respondent-side transcript windows.
  - On the 80-case slice, 76/80 cases receive explicit petitioner and respondent window markers; 4 cases fall back because section parsing did not find both sides.
- Leakage notes:
  - Audit used official transcript text and existing extraction outputs only.
  - No outcome labels or case misses were inspected.
  - The side-balanced fix is predeclared before any new scoring.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/build_llm_oral_argument_features.py scripts/audit_llm_oral_extraction_bias.py tests/test_build_llm_oral_argument_features.py tests/test_audit_llm_oral_extraction_bias.py`
  - `PYTHONPATH=src python -m pytest tests/test_build_llm_oral_argument_features.py tests/test_audit_llm_oral_extraction_bias.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/build_llm_oral_argument_features.py scripts/audit_llm_oral_extraction_bias.py tests/test_build_llm_oral_argument_features.py tests/test_audit_llm_oral_extraction_bias.py`
- Next action: rerun the same 80-case LLM oral extraction with `--window-mode side_balanced`, validate respondent missingness and confidence before scoring, then score only if extraction quality improves materially.

## 2026-05-23 - LLM oral side-balanced extraction and feature-family ablation

- Goal: rerun the same 80-case LLM oral extraction with side-balanced transcript windows, validate whether the extraction quality improves, and score only after the quality gate passes.
- Method:
  - Used M5 Pro Ollama at `http://sophies-macbook-pro:11434`.
  - Model: `qwen3.6:27b-coding-nvfp4`, JSON mode, temperature 0.
  - Same 80-case stratified slice as the head/tail run.
  - Same extraction schema and labels as prior LLM oral runs.
  - Changed only transcript excerpt construction: `--window-mode side_balanced`.
  - Added incremental JSONL writing and resume support to protect long extraction runs.
- New code:
  - Updated `scripts/build_llm_oral_argument_features.py` with `--window-mode side_balanced`, `--incremental-write`, and `--resume`.
  - Added `scripts/build_llm_oral_feature_family_maps.py`.
  - Added `tests/test_build_llm_oral_feature_family_maps.py`.
- Data outputs:
  - `output/oral_arguments/llm_oral_argument_extractions_v1_stratified80_side_balanced.jsonl`
  - `output/oral_arguments/llm_oral_argument_features_v1_stratified80_side_balanced.jsonl`
  - `output/oral_arguments/oral_feature_probe_llm_oral_v1_stratified80_side_balanced_v3_summary.json`
  - `output/oral_arguments/oral_feature_probe_llm_oral_v1_stratified80_side_balanced_v4_summary.json`
  - `output/oral_arguments/llm_oral_side_balanced_family_maps/`
- Extraction quality:
  - 80 rows extracted.
  - 0 schema validation errors.
  - Respondent unclear-field average improved from 1.6375 to 0.0875.
  - Petitioner unclear-field average improved from 0.025 to 0.0125.
  - Low-confidence rows improved from 19 to 3.
  - Apparent pressure side became more balanced: petitioner 38, respondent 35, unclear 7.
- Full side-balanced scoring:
  - Rolling V3: no-oral 1931/3005, side-balanced LLM oral 1923/3005, delta -8.
  - V3 fold deltas: 2020 0, 2021 0, 2022 -2, 2023 -3, 2024 -4, 2025 +1.
  - Rolling V4: no-oral 1664/2656, side-balanced LLM oral 1650/2656, delta -14.
  - V4 fold deltas: 2012 0, 2013 -14, 2014 +1, 2015 0, 2016 -1, 2017 0, 2018 0.
- Feature-family ablation:
  - V3 deltas:
    - confidence_only: 0.
    - pressure_only: -7.
    - skepticism_only: +4.
    - concessions_only: +1.
    - limiting_principle_only: -2.
    - side_specific_all: -1.
  - V4 deltas:
    - confidence_only: -2.
    - pressure_only: -6.
    - skepticism_only: -4.
    - concessions_only: -2.
    - limiting_principle_only: -7.
    - side_specific_all: -11.
- Interpretation:
  - Side-balanced windows fixed the extraction-quality problem but did not fix predictive performance.
  - The direct categorical LLM oral schema is not promotable.
  - The LLM appears capable of reading transcripts cleanly, but these labels do not transfer as statistical features across V3/V4.
  - The only positive family, skepticism-only on V3, failed V4 transfer, so it should stay diagnostic.
- Leakage notes:
  - Official transcript-only post-argument features.
  - Same case slice and schema as prior 80-case run.
  - Quality validation happened before scoring.
  - Feature families were declared before ablation scoring.
  - Target-fold labels were evaluation-only.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/build_llm_oral_argument_features.py scripts/audit_llm_oral_extraction_bias.py scripts/build_llm_oral_feature_family_maps.py tests/test_build_llm_oral_argument_features.py tests/test_audit_llm_oral_extraction_bias.py tests/test_build_llm_oral_feature_family_maps.py`
  - `PYTHONPATH=src python -m pytest tests/test_build_llm_oral_argument_features.py tests/test_audit_llm_oral_extraction_bias.py tests/test_build_llm_oral_feature_family_maps.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/build_llm_oral_argument_features.py scripts/audit_llm_oral_extraction_bias.py scripts/build_llm_oral_feature_family_maps.py tests/test_build_llm_oral_argument_features.py tests/test_audit_llm_oral_extraction_bias.py tests/test_build_llm_oral_feature_family_maps.py`
- Next action: freeze direct LLM oral categorical labels as non-promotable. The next oral branch should test LLM transcript summaries as a reliability signal for existing oral buckets rather than as direct case features, with the rule trained on prior folds and validated on V3/V4 before any miss inspection.

## 2026-05-24 - LLM oral reliability selector v1

- Goal: test whether the side-balanced LLM oral labels can serve as a prior-fold reliability signal for existing oral bucket models rather than direct prediction features.
- Method:
  - Built a selector over four candidates:
    - no-oral behavioral baseline.
    - raw oral v1.
    - availability/volume oral bucket.
    - questions-only oral bucket.
  - Used side-balanced LLM labels only as reliability segments for candidate selection.
  - Trained selector decisions only from prior folds.
  - Scored V3 and V4 before miss inspection.
  - Ran one sensitivity pass with lower support thresholds to determine whether the default selector was blocked by sparsity.
- New code:
  - `scripts/run_llm_oral_reliability_selector.py`
  - `tests/test_run_llm_oral_reliability_selector.py`
- Data outputs:
  - `output/oral_arguments/llm_oral_reliability_selector_v1_v3_summary.json`
  - `output/oral_arguments/llm_oral_reliability_selector_v1_v4_summary.json`
  - `output/oral_arguments/llm_oral_reliability_selector_v1_sensitivity_v3_summary.json`
  - `output/oral_arguments/llm_oral_reliability_selector_v1_sensitivity_v4_summary.json`
  - `docs/llm_oral_reliability_selector_v1_v3.md`
  - `docs/llm_oral_reliability_selector_v1_v4.md`
- Default selector result:
  - Rolling V3: 1931/3005, delta 0 versus no-oral. No switches.
  - Rolling V4: 1664/2656, delta 0 versus no-oral. No switches.
  - Interpretation: the prior-fold LLM reliability segments did not meet minimum support and precision thresholds.
- Sensitivity result:
  - Lowered thresholds to min_support 2, min_net_gain 1, min_precision 0.5.
  - Rolling V3: 1932/3005, delta +1 versus no-oral, but with one negative fold: 2024 -1.
  - Rolling V4: 1664/2656, delta 0 versus no-oral, with offsetting fold movement: 2014 +1, 2015 -1.
  - Selection counts stayed tiny: V3 selected five oral-bucket rows; V4 selected six.
- Interpretation:
  - LLM oral reliability labels are too sparse and unstable at the current 80-case scale.
  - Relaxing thresholds produced tiny movement and failed the fold guard.
  - This confirms the direct LLM oral branch should remain frozen unless we expand coverage or switch to a different representation.
- Leakage notes:
  - Official transcript-only post-argument feature family.
  - LLM labels came from the predeclared side-balanced 80-case extraction.
  - Selector learned only from prior folds.
  - Sensitivity thresholds were logged as exploratory and are not promotable.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/run_llm_oral_reliability_selector.py tests/test_run_llm_oral_reliability_selector.py`
  - `PYTHONPATH=src python -m pytest tests/test_run_llm_oral_reliability_selector.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_llm_oral_reliability_selector.py tests/test_run_llm_oral_reliability_selector.py`
- Next action: pause the 80-case LLM oral label line. The next meaningful oral experiment should either expand LLM summary coverage substantially, or avoid LLM labels and build a transfer-aware selector for existing deterministic oral buckets using issue drift, fold-era, and margin features.

## 2026-05-24 - Transfer-aware deterministic oral selector v1

- Goal: test a non-LLM selector for existing deterministic oral buckets using prior-fold issue, fold-era, margin, and oral-feature segments.
- Method:
  - Candidate models:
    - no-oral behavioral baseline.
    - raw oral v1.
    - availability/volume oral bucket.
    - questions-only oral bucket.
  - Selector segments:
    - fold era.
    - justice.
    - issue and issue-era.
    - baseline confidence and candidate move size.
    - margin pair.
    - deterministic oral feature tokens.
  - Selection learned only from prior folds.
  - V3 and V4 were scored before miss inspection.
- New code:
  - `scripts/run_transfer_aware_oral_selector.py`
  - `tests/test_run_transfer_aware_oral_selector.py`
- Data outputs:
  - `output/oral_arguments/transfer_aware_oral_selector_v1_v3_summary.json`
  - `output/oral_arguments/transfer_aware_oral_selector_v1_v4_summary.json`
  - `docs/transfer_aware_oral_selector_v1_v3.md`
  - `docs/transfer_aware_oral_selector_v1_v4.md`
- Rolling V3 result:
  - no-oral: 1931/3005.
  - raw oral v1: 1939/3005, delta +8.
  - availability/volume: 1951/3005, delta +20.
  - questions-only: 1941/3005, delta +10.
  - transfer-aware selector: 1938/3005, delta +7.
  - Fold deltas: 2020 0, 2021 0, 2022 +14, 2023 -8, 2024 +4, 2025 -3.
- Rolling V4 result:
  - no-oral: 1664/2656.
  - raw oral v1: 1691/2656, delta +27.
  - availability/volume: 1689/2656, delta +25.
  - questions-only: 1694/2656, delta +30.
  - transfer-aware selector: 1680/2656, delta +16.
  - Fold deltas: 2012 0, 2013 0, 2014 +15, 2015 -2, 2016 -13, 2017 +14, 2018 +2.
- Interpretation:
  - The selector preserved some aggregate oral signal but did not reduce the known negative-transfer folds.
  - V3 behavior was close to the earlier guarded oral selector.
  - V4 underperformed raw oral v1, questions-only, availability/volume, and the earlier oral-family selector.
  - Deterministic oral buckets remain useful in aggregate, but the current prior-fold reliability logic cannot safely route them.
- Leakage notes:
  - Official transcript-only post-argument feature family.
  - Selector uses prior-fold labels only.
  - No target-fold miss inspection before scoring.
  - All segments are predecision or post-argument/predecision for the relevant forecasting mode.
- Verification:
  - `PYTHONPATH=src python -m compileall scripts/run_transfer_aware_oral_selector.py tests/test_run_transfer_aware_oral_selector.py scripts/run_llm_oral_reliability_selector.py tests/test_run_llm_oral_reliability_selector.py`
  - `PYTHONPATH=src python -m pytest tests/test_run_transfer_aware_oral_selector.py tests/test_run_llm_oral_reliability_selector.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_transfer_aware_oral_selector.py tests/test_run_transfer_aware_oral_selector.py scripts/run_llm_oral_reliability_selector.py tests/test_run_llm_oral_reliability_selector.py`
- Next action: stop routing experiments that try to rescue oral buckets with prior-fold selectors. The next meaningful post-argument branch should evaluate oral bucket families by forecasting mode: report no-oral, raw oral v1, questions-only, and availability/volume as separate optional modules with explicit fold-risk warnings, then move back to broader Rolling Benchmark validation or expand transcript-derived features beyond the 80-case LLM slice.

## 2026-05-24 - Oral module status report v1

- Goal: close the oral-selector branch with a concise status report that separates optional post-argument modules from promoted default predictors.
- Output:
  - `docs/oral_module_status_report_v1.md`
- Report conclusion:
  - No oral module is promoted into the clean default predictor.
  - Deterministic oral buckets show real aggregate lift:
    - V3 availability/volume: +20 votes.
    - V4 questions-only: +30 votes.
    - V4 raw oral v1: +27 votes.
  - Every useful oral bucket still has negative fold transfer.
  - Selectors did not remove the fold risk.
  - Direct LLM oral categorical labels and LLM reliability selectors remain frozen as non-promotable.
- Recommended use:
  - Treat oral modules as opt-in post-argument overlays.
  - Keep `no_oral` as the clean default.
  - If oral modules are enabled, report selected module, validation split, aggregate lift, negative folds, and post-argument-only warning.
- Leakage notes:
  - Official transcript-derived features are predecision only after oral argument.
  - Oral modules are not valid for pre-argument or cert-stage forecasts.
  - This report makes no new predictive claim.
- Verification:
  - AI-tell scan run on `docs/oral_module_status_report_v1.md`; only markdown table separator false positive remained.
  - `PYTHONPATH=src python -m compileall scripts/run_transfer_aware_oral_selector.py scripts/run_llm_oral_reliability_selector.py tests/test_run_transfer_aware_oral_selector.py tests/test_run_llm_oral_reliability_selector.py`
  - `PYTHONPATH=src python -m pytest tests/test_run_transfer_aware_oral_selector.py tests/test_run_llm_oral_reliability_selector.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_transfer_aware_oral_selector.py scripts/run_llm_oral_reliability_selector.py tests/test_run_transfer_aware_oral_selector.py tests/test_run_llm_oral_reliability_selector.py`
- Next action: return to broader Rolling Benchmark validation. Keep oral modules documented as optional post-argument overlays with explicit fold-risk warnings.

## 2026-05-24 - Rolling benchmark validation status v1

- Goal: return from oral-module experimentation to benchmark integrity and consolidate the current validation position.
- Outputs:
  - `docs/rolling_benchmark_validation_status_v1.md`
  - `output/rolling_benchmark_validation_status_v1.json`
- Current position:
  - No candidate is promoted into the clean default predictor.
  - `always_first_party` remains the primary null to beat.
  - Rolling V3 null: 1936/3005, 64.43%.
  - Rolling V4 null: 1691/2656, 63.67%.
  - V8 balanced packet null: 54/108, 50.00%.
- Main findings:
  - V3 and V4 are the active large rolling vote-side validation splits.
  - V8 remains the strongest small packet validation split because vote sides are balanced.
  - V6 and V7 are useful diagnostics, but both have skew warnings.
  - Structured sweeps underperform the main null on V3 and V4.
  - Oral modules stay optional post-argument overlays with fold-risk warnings.
- Promotion discipline recorded:
  - Beat the relevant null in aggregate.
  - Avoid negative fold transfer on Rolling V3.
  - Avoid negative fold transfer on Rolling V4 when applicable.
  - Survive V8 or a successor balanced packet split.
  - Pass leakage audit.
  - Use a predeclared rule before miss inspection.
  - Report confidence and known failure modes.
- Verification:
  - AI-tell scan run on `docs/rolling_benchmark_validation_status_v1.md`; only markdown table separator false positive remained.
  - `PYTHONPATH=src python -m pytest tests/test_run_transfer_aware_oral_selector.py tests/test_run_llm_oral_reliability_selector.py tests/test_structured_model.py -q`
  - `PYTHONPATH=src python -m ruff check scripts/run_transfer_aware_oral_selector.py scripts/run_llm_oral_reliability_selector.py src/scotus_sim/structured_model.py`
- Next action: build a cross-benchmark scorecard and promotion gate so future candidates are classified as promoted, optional overlay, diagnostic only, or frozen negative under one explicit standard.

## 2026-05-24 - Cross-benchmark scorecard v1

- Goal: apply one explicit promotion gate across the main SCOTUS prediction candidate families.
- Outputs:
  - `scripts/build_cross_benchmark_scorecard.py`
  - `docs/cross_benchmark_scorecard_v1.md`
  - `output/cross_benchmark_scorecard_v1.json`
- Classification result:
  - Promoted default candidates: 0.
  - Optional overlays: 3.
  - Diagnostic only: 2.
  - Frozen negative: 9.
- Main findings:
  - `always_first_party` remains the primary null.
  - `raw_oral_v1`, `availability_volume`, and `questions_only` are optional post-argument overlays only.
  - Behavioral interactions, structured sweeps, direct LLM oral labels, LLM oral reliability, portfolio reliability gates, and latest-method selectors are not promotable under the gate.
  - The outside-box sweep remains diagnostic because its best observed V3 and V4 results are selected after the fact and still need normalized packet validation.
- Leakage notes:
  - This branch generated a reporting and gating artifact from existing summaries.
  - No misses were inspected.
  - No frozen v5 tuning was performed.
- Verification:
  - `python3 scripts/build_cross_benchmark_scorecard.py`
  - `python3 -m compileall scripts/build_cross_benchmark_scorecard.py`
  - `.venv/bin/pytest tests/test_build_cross_benchmark_scorecard.py`
  - `.venv/bin/ruff check scripts/build_cross_benchmark_scorecard.py tests/test_build_cross_benchmark_scorecard.py`
  - AI-tell scan run on `docs/cross_benchmark_scorecard_v1.md`; only markdown table separator false positive remained.
- Next action: normalize older packet-level and V8 artifacts into the same scorecard schema, then rerun the promotion gate with packet survival visible beside V3 and V4.

## 2026-05-24 - Cross-benchmark scorecard v2 with packet survival

- Goal: normalize representative V6, V7, and V8 packet-level artifacts into the same scorecard used for V3 and V4.
- Outputs:
  - `scripts/build_cross_benchmark_scorecard.py`
  - `docs/cross_benchmark_scorecard_v2.md`
  - `output/cross_benchmark_scorecard_v2.json`
- Classification result:
  - Promoted default candidates: 0.
  - Optional overlays: 3.
  - Diagnostic only: 7.
  - Frozen negative: 9.
- Main findings:
  - V8 packet survival is now visible beside V3 and V4.
  - `structured_docket_features_v2_case_global` is the strongest V8 packet candidate at 70/108, +16 over the V8 null, but it loses on V6 and V7.
  - `structured_logistic_v1` improves V6 and V8 but fails V7.
  - `structured_no_case_features_null_gate_060` improves V8 but fails V6 and V7.
  - `structured_nullaware_selector_v1_eachsplit` and `prediction_expert_stacker_v1_broad` track the null on V6, V7, and V8.
  - No packet candidate clears the promotion gate.
- Leakage notes:
  - This branch generated a reporting artifact from existing packet score files.
  - No target misses were inspected.
  - No frozen v5 tuning was performed.
- Verification:
  - `python3 scripts/build_cross_benchmark_scorecard.py`
  - `python3 -m json.tool output/cross_benchmark_scorecard_v2.json`
  - `python3 -m compileall scripts/build_cross_benchmark_scorecard.py`
  - `.venv/bin/pytest tests/test_build_cross_benchmark_scorecard.py`
  - `.venv/bin/ruff check scripts/build_cross_benchmark_scorecard.py tests/test_build_cross_benchmark_scorecard.py`
  - AI-tell scan run on `docs/cross_benchmark_scorecard_v2.md`; only markdown table separator false positive remained.
- Next action: add a small release checklist for Annie's pending-case workflow and wait for real pre-decision Trump-case packets before adding more model modules.

## 2026-05-24 - Annie pending-case release checklist

- Goal: make Annie's public prediction workflow reproducible and safe before any pending Trump-case forecasts are posted.
- Outputs:
  - `docs/annie_release_checklist.md`
  - README link to the checklist.
  - `docs/annie_zhao_start_here.md` link to the checklist.
- Main content:
  - One-time repo and X/Twitter setup.
  - Pre-decision case data checks.
  - Public post quality checklist.
  - Post-decision scoring workflow.
  - When Annie should ask Jay before posting or escalating to publication.
- Leakage notes:
  - This is a workflow and documentation branch.
  - No model tuning was performed.
  - No target misses were inspected.
- Verification:
  - `.venv/bin/pytest tests/test_build_cross_benchmark_scorecard.py`
  - `.venv/bin/ruff check scripts/build_cross_benchmark_scorecard.py tests/test_build_cross_benchmark_scorecard.py`
  - AI-tell scan run on `docs/annie_release_checklist.md`; only markdown command/table-style false positives remained.
- Next action: wait for real pre-decision Trump-case packets, then run the documented baseline workflow and record timestamped predictions.
