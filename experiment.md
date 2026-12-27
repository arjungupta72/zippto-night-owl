# Night delivery fee experiment

Control has 20,902 assigned users and the waiver has 21,098. The 50/50 allocation check gives p = 0.3389 (Pearson chi-square, 1 df). No detectable count imbalance. Pre-launch differences below check baseline behavior. Neither check proves random assignment.

| City | Control | Waiver | Control mix | Waiver mix |
|---|---:|---:|---:|---:|
| Bengaluru | 7,119 | 7,255 | 34.06% | 34.39% |
| Gurugram | 3,798 | 3,729 | 18.17% | 17.67% |
| Hyderabad | 3,731 | 3,727 | 17.85% | 17.67% |
| Mumbai | 6,254 | 6,387 | 29.92% | 30.27% |

From 2026-09-28 through 2026-11-22, count delivered orders placed from midnight to before 04:00 IST. Keep every assigned user, including non-buyers. Conversion and repeat are proportions of assigned users with at least one and at least two orders, respectively. AOV and margin per order describe the realized order mix. Margin here uses variable contribution before shared store costs, which do not vary by a user's assignment.

Differences equal waiver minus control. Intervals and two-sided p-values use large-sample user-level standard errors, with the delta method for ratios. A dash marks an undefined value or a test without estimable variation. Relative lift requires a positive control baseline.

**Orders / assigned user** changed by 0.0966 (95% CI 0.0670 to 0.1262, p < 0.0001). The difference is statistically significant at 5%.

**Margin / assigned user (INR)** changed by -12.4774 (95% CI -14.1554 to -10.7993, p < 0.0001). The difference is statistically significant at 5%.

## Balance and outcomes

| Period or outcome | Control | Waiver | Difference | 95% CI | Lift (%) | p |
|---|---:|---:|---:|---:|---:|---:|
| Pre-launch, all hours / Orders / assigned user | 3.4141 | 3.4076 | -0.0065 | [-0.0648, 0.0517] | -0.1918 | 0.8257 |
| Pre-launch, all hours / GMV / assigned user (INR) | 1,972.9106 | 1,961.7794 | -11.1312 | [-46.1879, 23.9255] | -0.5642 | 0.5337 |
| Orders / assigned user | 0.6501 | 0.7467 | 0.0966 | [0.0670, 0.1262] | 14.8550 | < 0.0001 |
| Conversion | 0.2118 | 0.2153 | 0.0035 | [-0.0043, 0.0114] | 1.6675 | 0.3773 |
| Orders / buyer | 3.0703 | 3.4685 | 0.3982 | [0.3292, 0.4673] | 12.9712 | < 0.0001 |
| AOV (INR) | 474.5427 | 475.5359 | 0.9932 | [-4.2066, 6.1930] | 0.2093 | 0.7081 |
| Margin / assigned user (INR) | 40.2984 | 27.8211 | -12.4774 | [-14.1554, -10.7993] | -30.9625 | < 0.0001 |
| Margin / order (INR) | 61.9853 | 37.2584 | -24.7269 | [-25.8681, -23.5857] | -39.8916 | < 0.0001 |
| 2+ orders / assigned user | 0.1763 | 0.1897 | 0.0134 | [0.0060, 0.0208] | 7.5935 | 0.0004 |

## Weekly orders per assigned user

| Period or outcome | Control | Waiver | Difference | 95% CI | Lift (%) | p |
|---|---:|---:|---:|---:|---:|---:|
| 2026-09-28 | 0.0794 | 0.1084 | 0.0290 | [0.0222, 0.0358] | 36.5735 | < 0.0001 |
| 2026-10-05 | 0.0789 | 0.1003 | 0.0214 | [0.0149, 0.0280] | 27.1882 | < 0.0001 |
| 2026-10-12 | 0.0851 | 0.0954 | 0.0103 | [0.0037, 0.0169] | 12.0466 | 0.0023 |
| 2026-10-19 | 0.0790 | 0.0904 | 0.0114 | [0.0051, 0.0177] | 14.4234 | 0.0004 |
| 2026-10-26 | 0.0801 | 0.0883 | 0.0082 | [0.0019, 0.0145] | 10.1906 | 0.0112 |
| 2026-11-02 | 0.0815 | 0.0917 | 0.0102 | [0.0038, 0.0166] | 12.5093 | 0.0017 |
| 2026-11-09 | 0.0819 | 0.0880 | 0.0061 | [-0.0003, 0.0125] | 7.4668 | 0.0619 |
| 2026-11-16 | 0.0843 | 0.0842 | -2.4e-05 | [-0.0063, 0.0063] | -0.0289 | 0.9940 |

The gap changed from 0.0290 orders per assigned user in the first full week to -2.4e-05 in the last. Weekly comparisons are exploratory and unadjusted for multiple tests. Demand during a waiver cannot establish retention after fees return.
