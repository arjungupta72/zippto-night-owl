-- Independent reconstruction from delivered orders and the complete store calendar.
-- The cost of an empty store-night is still charged, equally across 00, 01, 02, 03.
WITH RECURSIVE hours(h) AS (
  SELECT 0 UNION ALL SELECT h+1 FROM hours WHERE h<23
), slots AS (
  SELECT DISTINCT city,h FROM fixed CROSS JOIN hours
), sold AS (
  SELECT city,hour,COUNT(*) AS n,SUM(gmv) AS gmv,SUM(margin) AS variable
  FROM orders WHERE date >= '2026-09-28' GROUP BY city,hour
), by_store AS (
  SELECT store_id,date,hour,COUNT(*) AS n
  FROM orders WHERE date >= '2026-09-28' AND hour<4 GROUP BY store_id,date,hour
), calendar AS (
  SELECT f.store_id,f.date,f.city,f.cost,h,COALESCE(b.n,0) AS orders_here,
    SUM(COALESCE(b.n,0)) OVER (PARTITION BY f.store_id,f.date) AS total
  FROM fixed f CROSS JOIN hours
  LEFT JOIN by_store b ON b.store_id=f.store_id AND b.date=f.date AND b.hour=h
  WHERE h<4
), expenses AS (
  SELECT city,h,SUM(CASE WHEN total=0 THEN cost/4.0 ELSE cost*orders_here/total END) AS charge
  FROM calendar GROUP BY city,h
), results AS (
  SELECT s.city,s.h AS hour,COALESCE(o.n,0) AS orders,COALESCE(o.gmv,0) AS gmv,
    COALESCE(o.variable,0) AS variable,COALESCE(e.charge,0) AS fixed_cost
  FROM slots s LEFT JOIN sold o ON s.city=o.city AND s.h=o.hour
  LEFT JOIN expenses e ON s.city=e.city AND s.h=e.h
)
SELECT *,variable-fixed_cost AS contribution,
       (variable-fixed_cost)/NULLIF(orders,0) AS margin_per_order
FROM results ORDER BY city,hour;
