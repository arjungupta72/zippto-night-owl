-- Q1 | Delivered orders after cleaning, all 16 weeks
SELECT COUNT(*) AS orders FROM orders;

-- Q2 | Cities ranked by net GMV since launch
WITH cities AS (
  SELECT city, SUM(gmv - refund) AS net
  FROM orders WHERE date >= '2026-09-28' GROUP BY city
)
SELECT RANK() OVER (ORDER BY net DESC) AS position, city, ROUND(net, 2) AS net_gmv_inr
FROM cities ORDER BY position, city;

-- Q3 | Share of delivered orders placed at night since launch
SELECT ROUND(100.0 * AVG(hour < 4), 4) AS night_pct
FROM orders WHERE date >= '2026-09-28';

-- Q4 | Average order value since launch
SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
       ROUND(AVG(gmv), 2) AS aov_inr
FROM orders WHERE date >= '2026-09-28' GROUP BY period ORDER BY period DESC;

-- Q5 | Delivered within the promised time since launch
SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
       ROUND(100.0 * AVG(on_time), 4) AS on_time_pct
FROM orders WHERE date >= '2026-09-28' GROUP BY period ORDER BY period DESC;

-- Q6 | Contribution per order after full night operating costs since launch
WITH periods AS (
  SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
         SUM(margin) AS variable, COUNT(*) AS n
  FROM orders WHERE date >= '2026-09-28' GROUP BY period
)
SELECT period, ROUND(1.0 * (variable - CASE WHEN period = 'Night'
       THEN (SELECT SUM(cost) FROM fixed WHERE date >= '2026-09-28')
       ELSE 0 END) / NULLIF(n, 0), 2) AS contribution_per_order_inr
FROM periods ORDER BY period DESC;

-- Q7 | Lowest night contribution per order by city since launch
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

-- Q8 | Night customers placing two or more night orders since launch
WITH buyers AS (
  SELECT user_id, COUNT(*) AS n FROM orders
  WHERE date >= '2026-09-28' AND hour < 4 GROUP BY user_id
)
SELECT SUM(n >= 2) AS repeat_buyers, COUNT(*) AS night_buyers,
       ROUND(100.0 * AVG(n >= 2), 4) AS repeat_pct FROM buyers;

-- Q9 | Refunded GMV as a percentage of GMV since launch
SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
       ROUND(100.0 * SUM(refund) / NULLIF(SUM(gmv), 0), 4) AS refund_pct
FROM orders WHERE date >= '2026-09-28' GROUP BY period ORDER BY period DESC;

-- Q10 | Duplicate order rows removed
SELECT value AS duplicates_removed FROM audit WHERE metric = 'duplicates';

-- Q11 | Raw UTC-stamped rows before any exclusions
SELECT value AS raw_utc_rows FROM audit WHERE metric = 'utc';

-- Q12 | Night orders per assigned user and free-delivery lift since launch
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
