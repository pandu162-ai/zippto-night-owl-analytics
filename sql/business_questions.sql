-- Independent analysis for notebook 04. The notebook registers the published
-- store_profitability.csv as stores. Hold variable contribution per order fixed.
WITH gaps AS (
    SELECT city, store_id, orders,
           CAST(CEIL(fixed_cost * orders / NULLIF(variable_cm, 0)) AS BIGINT) AS target
    FROM stores
    WHERE variable_cm > 0 AND cm < 0
)
SELECT city, store_id, orders, target, target - orders AS extra_orders,
       ROUND(100.0 * (target - orders) / orders, 1) AS growth_pct
FROM gaps
ORDER BY extra_orders, store_id
LIMIT 4
