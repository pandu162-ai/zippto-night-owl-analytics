-- Q01 How many delivered orders are there after cleaning (all 16 weeks)?
SELECT count(*) AS deliveries FROM fact;

-- Q02 What is the net GMV (GMV minus refunds) by city since launch? Rank the cities.
SELECT rank() OVER (ORDER BY sum(gmv - refunds) DESC) AS position,
       city, round(sum(gmv - refunds), 2) AS net_gmv
FROM fact WHERE service_date >= DATE '2026-09-28'
GROUP BY city ORDER BY position, city;

-- Q03 What share of orders since launch are night orders (%)?
SELECT count(*) FILTER (WHERE night) AS night_orders, count(*) AS total_orders,
       100.0 * avg(night::INT) AS night_pct
FROM fact WHERE service_date >= DATE '2026-09-28';

-- Q04 What is the average order value (GMV) of night orders and of day orders since launch?
SELECT night, avg(gmv) AS aov
FROM fact WHERE service_date >= DATE '2026-09-28'
GROUP BY night ORDER BY night DESC;

-- Q05 What is the on-time % (delivered within the promised minutes) for night and for day orders since launch?
SELECT night, 100.0 * avg((delivered_minutes <= promised_minutes)::INT) AS on_time_pct
FROM fact WHERE service_date >= DATE '2026-09-28'
GROUP BY night ORDER BY night DESC;

-- Q06 What is the contribution margin per order for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)?
WITH store_bill AS (
    SELECT count(*) * max(night_store_cost_per_store_per_night_inr) AS bill
    FROM read_csv_auto('data/raw/stores.csv')
    CROSS JOIN read_json_auto('data/raw/cost_sheet.json')
    CROSS JOIN generate_series(DATE '2026-09-28', DATE '2026-11-22', INTERVAL 1 DAY)
    WHERE night_enabled
)
SELECT night, (sum(revenue - rider - packaging)
       - CASE WHEN night THEN (SELECT bill FROM store_bill) ELSE 0 END)
       / count(*) AS cm_per_order
FROM fact WHERE service_date >= DATE '2026-09-28'
GROUP BY night ORDER BY night DESC;

-- Q07 Which city has the most negative contribution margin per night order?
SELECT city, avg(cm) AS cm_per_order
FROM fact WHERE service_date >= DATE '2026-09-28' AND night
GROUP BY city ORDER BY cm_per_order, city LIMIT 1;

-- Q08 What is the night repeat rate: of customers with at least one night order since launch, what % placed 2 or more?
WITH buyers AS (
    SELECT customer_id, count(*) AS orders
    FROM fact WHERE service_date >= DATE '2026-09-28' AND night
    GROUP BY customer_id
)
SELECT count(*) FILTER (WHERE orders >= 2) AS repeaters,
       count(*) AS buyers, 100.0 * avg((orders >= 2)::INT) AS repeat_pct
FROM buyers;

-- Q09 What is the refund rate (refunded GMV as % of GMV) for night and for day orders since launch?
SELECT night, 100.0 * sum(refunds) / sum(gmv) AS refund_pct
FROM fact WHERE service_date >= DATE '2026-09-28'
GROUP BY night ORDER BY night DESC;

-- Q10 How many duplicate order rows did you remove?
SELECT count(*) - count(DISTINCT order_id) AS duplicates
FROM read_csv_auto('data/raw/orders.csv');

-- Q11 How many raw rows have timestamps stamped in UTC?
SELECT count(*) AS utc_rows
FROM read_csv_auto('data/raw/orders.csv', all_varchar = true)
WHERE ends_with(created_at, 'Z');

-- Q12 Experiment: how many night orders per assigned user did the free-delivery group and the control group place since launch, and what is the % lift?
WITH rates AS (
    SELECT avg(orders) FILTER (WHERE experiment_group = 'free_delivery') AS free_rate,
           avg(orders) FILTER (WHERE experiment_group = 'control') AS control_rate
    FROM users
)
SELECT free_rate, control_rate, 100.0 * (free_rate / control_rate - 1) AS lift_pct
FROM rates;
