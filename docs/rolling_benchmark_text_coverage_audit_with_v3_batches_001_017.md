# Rolling Benchmark Text Coverage Audit

Coverage audit for local official SCOTUS docket and brief text against rolling evaluation benchmarks.
Matching uses normalized docket number and excludes text rows dated on or after each case decision date.

## rolling_v3_2018_2024

- Cases: 439
- Matched cases: 227 (51.71%)
- Cases with any merits brief: 220
- Cases with both merits briefs: 204
- Cases with amicus text: 216
- Cases needing text collection: 212
- Matched cases still needing both merits sides: 23
- Total predecision text chars: 348915249
- Role counts: {"amicus_brief": 3323, "case_document": 676, "cert_petition": 507, "joint_appendix": 284, "merits_brief_petitioner": 284, "merits_brief_respondent": 517, "reply_brief": 471}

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
