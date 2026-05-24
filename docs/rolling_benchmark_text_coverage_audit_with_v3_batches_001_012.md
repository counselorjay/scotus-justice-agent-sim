# Rolling Benchmark Text Coverage Audit

Coverage audit for local official SCOTUS docket and brief text against rolling evaluation benchmarks.
Matching uses normalized docket number and excludes text rows dated on or after each case decision date.

## rolling_v3_2018_2024

- Cases: 439
- Matched cases: 177 (40.32%)
- Cases with any merits brief: 173
- Cases with both merits briefs: 160
- Cases with amicus text: 168
- Cases needing text collection: 262
- Matched cases still needing both merits sides: 17
- Total predecision text chars: 263757517
- Role counts: {"amicus_brief": 2428, "case_document": 516, "cert_petition": 398, "joint_appendix": 225, "merits_brief_petitioner": 221, "merits_brief_respondent": 404, "reply_brief": 361}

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
