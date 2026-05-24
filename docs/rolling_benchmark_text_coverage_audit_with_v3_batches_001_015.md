# Rolling Benchmark Text Coverage Audit

Coverage audit for local official SCOTUS docket and brief text against rolling evaluation benchmarks.
Matching uses normalized docket number and excludes text rows dated on or after each case decision date.

## rolling_v3_2018_2024

- Cases: 439
- Matched cases: 207 (47.15%)
- Cases with any merits brief: 200
- Cases with both merits briefs: 185
- Cases with amicus text: 196
- Cases needing text collection: 232
- Matched cases still needing both merits sides: 22
- Total predecision text chars: 309148520
- Role counts: {"amicus_brief": 2887, "case_document": 607, "cert_petition": 462, "joint_appendix": 258, "merits_brief_petitioner": 257, "merits_brief_respondent": 467, "reply_brief": 423}

## rolling_v4_2010_2017

- Cases: 607
- Matched cases: 0 (0.00%)
- Cases with any merits brief: 0
- Cases with both merits briefs: 0
- Cases with amicus text: 0
- Cases needing text collection: 607
- Matched cases still needing both merits sides: 0
- Total predecision text chars: 0
- Role counts: {}

## Interpretation

- Use this as a data-readiness audit, not a prediction result.
- Benchmarks with low text coverage need collection before LLM or rule-based brief labels can be evaluated fairly.
