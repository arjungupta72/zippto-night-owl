# Did night orders replace daytime orders?

Compare 2026-08-03 through 2026-09-27 with 2026-09-28 through 2026-11-22. Both windows cover eight weeks. Daytime includes orders placed from 04:00 until midnight IST. Count cleaned, delivered orders and retain all 42,000 assigned users, including those with zero orders.

## Daytime orders per user by subsequent behavior

| Post-launch cohort | Users | Before | After | Change | Night orders after launch |
|---|---:|---:|---:|---:|---:|
| Night buyers | 8,968 | 3.4539 | 3.4391 | -0.0148 | 3.2720 |
| No night orders | 33,032 | 3.3991 | 3.4373 | +0.0382 | 0.0000 |

The change for night buyers minus the change for other users was -0.0530 daytime orders per user. Night buyers selected themselves after launch. Baseline demand, changing habits and the waiver itself can influence who enters that group. This comparison cannot identify how many orders moved to night.

## Randomized check for spillover from the waiver

Each row compares assigned groups, including non-buyers. Differences are waiver minus control. The 95% intervals and two-sided p-values use independent arm means and user-level sample variances. These exploratory tests have no multiplicity adjustment.

| Outcome per assigned user | Control | Waiver | Difference | 95% CI | p |
|---|---:|---:|---:|---:|---:|
| Daytime before launch | 3.4141 | 3.4076 | -0.0065 | [-0.0648, 0.0517] | 0.8257 |
| Daytime after launch | 3.4213 | 3.4539 | 0.0326 | [-0.0260, 0.0912] | 0.2752 |
| Daytime change | 0.0072 | 0.0464 | 0.0392 | [-0.0109, 0.0893] | 0.1252 |
| Night after launch | 0.6501 | 0.7467 | 0.0966 | [0.0670, 0.1262] | < 0.0001 |
| All orders after launch | 4.0714 | 4.2006 | 0.1292 | [0.0635, 0.1949] | 0.0001 |
| All-hours variable contribution after launch (INR) | 371.8357 | 364.3706 | -7.4650 | [-13.7720, -1.1580] | 0.0203 |

The daytime estimate is inconclusive. Some displacement remains possible. Across all hours the estimated waiver effect was +0.1292 orders and INR -7.47 in contribution per assigned user before shared store costs.

Both groups could order at night. To isolate the effect of opening at midnight, randomize opening dates across comparable store catchments and track all-hours contribution including fixed costs. Monitor neighboring stores for displaced demand.
