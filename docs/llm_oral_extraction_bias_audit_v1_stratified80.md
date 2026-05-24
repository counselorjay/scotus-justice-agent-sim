# LLM Oral Extraction Bias Audit V1

This audit checks whether the scaled LLM oral feature run was biased by transcript excerpt selection before any revised feature map is scored.

## Summary

- Cases audited: 80
- Confidence distribution: {'high': 1, 'low': 19, 'medium': 60}
- Current prompt average coverage: {'petitioner': 0.2126, 'respondent': 0.0145}
- Balanced-window expected coverage: {'petitioner': 0.1254, 'respondent': 0.2735}
- Mean respondent coverage gain if balanced: 0.2589
- Respondent zero-prompt-coverage cases: 74
- Side unclear-field averages: {'petitioner': 0.025, 'respondent': 1.6375}
- Respondent unclear fields by zero coverage: {'false': 1.5, 'true': 1.6486}

## Largest Respondent Coverage Gains

| case_id | gain | respondent unclear fields | case |
| --- | ---: | ---: | --- |
| `scdbj_2014_14_185` | 0.7787 | 3 | MATA v. LYNCH |
| `scdbj_2015_15_7` | 0.5087 | 0 | UNIVERSAL HEALTH SERVICES, INC. v. ESCOBAR, JULIO, ET AL |
| `scdbj_2022_22_227` | 0.4904 | 3 | LAC DU FLAMBEAU BAND OF LAKE SUPERIOR CHIPPEWA INDIANS v. COUGHLIN |
| `scdbj_2015_15_420` | 0.4621 | 3 | UNITED STATES v. BRYANT |
| `scdbj_2021_21_5726` | 0.4591 | 3 | KEMP v. UNITED STATES |
| `scdbj_2024_24_362` | 0.4579 | 3 | MARTIN v. UNITED STATES |
| `scdbj_2024_24_416` | 0.4413 | 3 | COMMISSIONER OF INTERNAL REVENUE v. ZUCH |
| `scdbj_2015_15_375` | 0.4241 | 3 | KIRTSAENG v. JOHN WILEY & SONS, INC. |
| `scdbj_2012_12_246` | 0.3846 | 0 | GENOVEVO SALINAS, PETITIONER v. TEXAS |
| `scdbj_2011_11_166` | 0.3797 | 0 | RADLAX GATEWAY HOTEL, LLC, et al. v. AMALGAMATED BANK |

## Interpretation

The current head/tail excerpt strategy under-samples the respondent side relative to a side-balanced window. A revised LLM extraction pass should use side-balanced transcript excerpts and should be validated for respondent-field missingness before scoring.
