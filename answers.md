# Night Owl | 12 business answers

All hours use IST. Night covers 00:00 up to 04:00, excluding 04:00. Launch was 28 September 2026. Order metrics use cleaned deliveries. Refund amounts are positive deductions linked to the original order. The margin column excludes fixed costs, so Q6 and Q7 subtract them once using every eligible store-night, including idle nights.

These SQLite queries run against the private analysis database. Percentages are in percentage units. A dash indicates an undefined ratio.

## Q1 · Delivered orders after cleaning, all 16 weeks

| orders |
| --- |
| 316,981 |

```sql
SELECT COUNT(*) AS orders FROM orders;
```

## Q2 · Cities ranked by net GMV since launch

| position | city | net gmv inr |
| --- | --- | --- |
| 1 | Bengaluru | 32,123,771.74 |
| 2 | Mumbai | 29,164,027.49 |
| 3 | Gurugram | 17,017,372.66 |
| 4 | Hyderabad | 16,815,852.52 |

```sql
WITH cities AS (
  SELECT city, SUM(gmv - refund) AS net
  FROM orders WHERE date >= '2026-09-28' GROUP BY city
)
SELECT RANK() OVER (ORDER BY net DESC) AS position, city, ROUND(net, 2) AS net_gmv_inr
FROM cities ORDER BY position, city;
```

## Q3 · Share of delivered orders placed at night since launch

| night pct |
| --- |
| 16.8904 |

```sql
SELECT ROUND(100.0 * AVG(hour < 4), 4) AS night_pct
FROM orders WHERE date >= '2026-09-28';
```

## Q4 · Average order value since launch

| period | aov inr |
| --- | --- |
| Night | 475.08 |
| Day | 575.3 |

```sql
SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
       ROUND(AVG(gmv), 2) AS aov_inr
FROM orders WHERE date >= '2026-09-28' GROUP BY period ORDER BY period DESC;
```

## Q5 · Delivered within the promised time since launch

| period | on time pct |
| --- | --- |
| Night | 80.3122 |
| Day | 66.584 |

```sql
SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
       ROUND(100.0 * AVG(on_time), 4) AS on_time_pct
FROM orders WHERE date >= '2026-09-28' GROUP BY period ORDER BY period DESC;
```

## Q6 · Contribution per order after full night operating costs since launch

| period | contribution per order inr |
| --- | --- |
| Night | -21.52 |
| Day | 97.17 |

```sql
WITH periods AS (
  SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
         SUM(margin) AS variable, COUNT(*) AS n
  FROM orders WHERE date >= '2026-09-28' GROUP BY period
)
SELECT period, ROUND(1.0 * (variable - CASE WHEN period = 'Night'
       THEN (SELECT SUM(cost) FROM fixed WHERE date >= '2026-09-28')
       ELSE 0 END) / NULLIF(n, 0), 2) AS contribution_per_order_inr
FROM periods ORDER BY period DESC;
```

## Q7 · Lowest night contribution per order by city since launch

| city | night contribution per order inr |
| --- | --- |
| Hyderabad | -52.14 |

```sql
WITH sales AS (
  SELECT city, SUM(margin) AS variable, COUNT(*) AS n
  FROM orders WHERE date >= '2026-09-28' AND hour < 4 GROUP BY city
), costs AS (
  SELECT city, SUM(cost) AS spend FROM fixed WHERE date >= '2026-09-28' GROUP BY city
), cities AS (
  SELECT city, 1.0 * (variable - spend) / NULLIF(n, 0) AS contribution
  FROM costs JOIN sales USING (city)
)
SELECT city, ROUND(contribution, 2) AS night_contribution_per_order_inr
FROM cities WHERE contribution = (SELECT MIN(contribution) FROM cities);
```

## Q8 · Night customers placing two or more night orders since launch

| repeat buyers | night buyers | repeat pct |
| --- | --- | --- |
| 7,687 | 8,968 | 85.7159 |

```sql
WITH buyers AS (
  SELECT user_id, COUNT(*) AS n FROM orders
  WHERE date >= '2026-09-28' AND hour < 4 GROUP BY user_id
)
SELECT SUM(n >= 2) AS repeat_buyers, COUNT(*) AS night_buyers,
       ROUND(100.0 * AVG(n >= 2), 4) AS repeat_pct FROM buyers;
```

## Q9 · Refunded GMV as a percentage of GMV since launch

| period | refund pct |
| --- | --- |
| Night | 2.7188 |
| Day | 1.8104 |

```sql
SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
       ROUND(100.0 * SUM(refund) / NULLIF(SUM(gmv), 0), 4) AS refund_pct
FROM orders WHERE date >= '2026-09-28' GROUP BY period ORDER BY period DESC;
```

## Q10 · Duplicate order rows removed

| duplicates removed |
| --- |
| 3,702 |

```sql
SELECT value AS duplicates_removed FROM audit WHERE metric = 'duplicates';
```

## Q11 · Raw UTC-stamped rows before any exclusions

| raw utc rows |
| --- |
| 102,224 |

```sql
SELECT value AS raw_utc_rows FROM audit WHERE metric = 'utc';
```

## Q12 · Night orders per assigned user and free-delivery lift since launch

| free delivery | control | lift pct |
| --- | --- | --- |
| 0.746706 | 0.650129 | 14.855 |

```sql
WITH counts AS (
  SELECT user_id, COUNT(*) AS n FROM orders
  WHERE date >= '2026-09-28' AND hour < 4 GROUP BY user_id
), means AS (
  SELECT arm, AVG(COALESCE(n, 0)) AS frequency
  FROM assignments LEFT JOIN counts USING (user_id) GROUP BY arm
), comparison AS (
  SELECT MAX(CASE WHEN arm = 'treatment' THEN frequency END) AS waived,
         MAX(CASE WHEN arm = 'control' THEN frequency END) AS paid FROM means
)
SELECT ROUND(waived, 6) AS free_delivery, ROUND(paid, 6) AS control,
       ROUND(100.0 * (waived / NULLIF(paid, 0) - 1), 4) AS lift_pct
FROM comparison;
```
