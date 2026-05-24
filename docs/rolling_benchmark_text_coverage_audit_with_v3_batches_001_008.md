# Rolling Benchmark Text Coverage Audit

Coverage audit for local official SCOTUS docket and brief text against rolling evaluation benchmarks.
Matching uses normalized docket number and excludes text rows dated on or after each case decision date.

## rolling_v3_2018_2024

- Cases: 439
- Matched cases: 137 (31.21%)
- Cases with any merits brief: 135
- Cases with both merits briefs: 127
- Cases with amicus text: 131
- Cases needing text collection: 302
- Matched cases still needing both merits sides: 10
- Total predecision text chars: 189763437
- Role counts: {"amicus_brief": 1642, "case_document": 395, "cert_petition": 299, "joint_appendix": 181, "merits_brief_petitioner": 169, "merits_brief_respondent": 308, "reply_brief": 275}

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
