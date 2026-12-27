# Four-week night demand forecast

**Plan for 14,280 delivered night orders** from 23 November to 20 December 2026, or 3,570.00 a week. Repeating the slowest or busiest of the last four weeks gives a planning range of 14,152 to 14,548 orders. These are scenarios, not probability bounds.

## Capacity by city

For each city, average the last four full weeks of deliveries placed from 00:00 to before 04:00 IST across both experiment arms. Use that weekly mean for each upcoming week. Fractional estimates preserve additivity.

| City | 23 Nov | 30 Nov | 07 Dec | 14 Dec | Four weeks |
|---|---:|---:|---:|---:|---:|
| Bengaluru | 1,211.00 | 1,211.00 | 1,211.00 | 1,211.00 | 4,844 |
| Gurugram | 641.75 | 641.75 | 641.75 | 641.75 | 2,567 |
| Hyderabad | 612.75 | 612.75 | 612.75 | 612.75 | 2,451 |
| Mumbai | 1,104.50 | 1,104.50 | 1,104.50 | 1,104.50 | 4,418 |
| Network | 3,570.00 | 3,570.00 | 3,570.00 | 3,570.00 | 14,280 |

## Backtest

Freeze the forecast after 25 October. Fit on 28 September through 25 October and predict each of the next four weeks through 22 November without updating. Compare with simply repeating the week of 19 October. MAE is the mean absolute weekly error in orders. WAPE divides summed absolute errors by actual volume. The network row scores combined demand, so city errors can offset each other.

| City | Predicted total | Actual total | MAE | WAPE | Last-week MAE |
|---|---:|---:|---:|---:|---:|
| Bengaluru | 5,226 | 4,844 | 95.50 | 7.89% | 15.50 |
| Gurugram | 2,672 | 2,567 | 26.25 | 4.09% | 17.75 |
| Hyderabad | 2,610 | 2,451 | 39.75 | 6.49% | 16.25 |
| Mumbai | 4,555 | 4,418 | 34.25 | 3.10% | 36.50 |
| Network | 15,063 | 14,280 | 195.75 | 5.48% | 32.00 |

The four-week average overpredicted network demand by 783 orders. Its weekly MAE was higher than the last-week baseline. Use the average to reduce sensitivity to any one week. One holdout cannot establish reliable seasonal effects or interval coverage.

## Limits

This estimates completed deliveries under the observed store footprint and fee mix. It excludes unserved demand. A fee change, store closure or holiday spike could move volume outside the planning range. Reforecast after a policy change using comparable paid-fee weeks. Check actuals each Monday before adjusting shifts.

Reproduce with `python forecast.py` after building the hourly aggregates.
