# Rolling Benchmark Text Coverage Audit

Coverage audit for local official SCOTUS docket and brief text against rolling evaluation benchmarks.
Matching uses normalized docket number and excludes text rows dated on or after each case decision date.

## rolling_v3_2018_2024

- Cases: 439
- Matched cases: 367 (83.60%)
- Cases with any merits brief: 353
- Cases with both merits briefs: 330
- Cases with amicus text: 356
- Cases needing text collection: 72
- Matched cases still needing both merits sides: 37
- Total predecision text chars: 613099613
- Role counts: {"amicus_brief": 6087, "case_document": 1102, "cert_petition": 779, "joint_appendix": 461, "merits_brief_petitioner": 457, "merits_brief_respondent": 857, "reply_brief": 800}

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
