# Twelve official business questions

Source: Zippto Night Owl v1.1, questions.md. Launch was 28 September 2026 at midnight IST. Night covers 00:00 up to 04:00. The trial ends 22 November. Amounts are in INR.

Run the [SQL](../sql/business_questions.sql) from the project root against the rebuilt DuckDB database. The [verification script](../src/business_questions.py) checks each value against Pandas before rounding. [Download CSV](answer_table.csv).

| No. | Result |
|---:|---|
| 1 | 316,981 |
| 2 | 1. Bengaluru INR 32,123,771.74 / 2. Mumbai INR 29,164,027.49 / 3. Gurugram INR 17,017,372.66 / 4. Hyderabad INR 16,815,852.52 |
| 3 | 16.89% (29,343 of 173,726) |
| 4 | Night INR 475.08 / Day INR 575.30 |
| 5 | Night 80.31% / Day 66.58% |
| 6 | Night INR -24.36 / Day INR 94.88 |
| 7 | Hyderabad INR -54.67 |
| 8 | 85.72% (7,687 of 8,968) |
| 9 | Night 2.72% / Day 1.81% |
| 10 | 3,702 |
| 11 | 102,224 |
| 12 | Free 0.7467 / Control 0.6501 / Lift +14.85% |

## 1. How many delivered orders are there after cleaning (all 16 weeks)?

**316,981**

This is the base for the full operational report.

**Method**  All 16 weeks. Refund rows adjust original sales.

**Pandas check**  Count normalized non-test deliveries.

```sql
SELECT count(*) AS deliveries FROM fact;
```

## 2. What is the net GMV (GMV minus refunds) by city since launch? Rank the cities.

**1. Bengaluru INR 32,123,771.74 / 2. Mumbai INR 29,164,027.49 / 3. Gurugram INR 17,017,372.66 / 4. Hyderabad INR 16,815,852.52**

Bengaluru leads by net merchandise value. The ranking includes both services.

**Method**  Deduct matched refund value once. Discounts do not enter net GMV.

**Pandas check**  Regroup original delivered baskets less refunds by store city.

```sql
SELECT rank() OVER (ORDER BY sum(gmv - refunds) DESC) AS position,
       city, round(sum(gmv - refunds), 2) AS net_gmv
FROM fact WHERE service_date >= DATE '2026-09-28'
GROUP BY city ORDER BY position, city;
```

## 3. What share of orders since launch are night orders (%)?

**16.89% (29,343 of 173,726)**

About one in six deliveries occurred overnight.

**Method**  Include both day and night in the post-launch denominator.

**Pandas check**  Divide the night subset by the post-launch population.

```sql
SELECT count(*) FILTER (WHERE night) AS night_orders, count(*) AS total_orders,
       100.0 * avg(night::INT) AS night_pct
FROM fact WHERE service_date >= DATE '2026-09-28';
```

## 4. What is the average order value (GMV) of night orders and of day orders since launch?

**Night INR 475.08 / Day INR 575.30**

Night baskets are about INR 100 smaller on average.

**Method**  Use gross basket value before refunds and discounts.

**Pandas check**  Average delivered GMV separately by IST window.

```sql
SELECT night, avg(gmv) AS aov
FROM fact WHERE service_date >= DATE '2026-09-28'
GROUP BY night ORDER BY night DESC;
```

## 5. What is the on-time % (delivered within the promised minutes) for night and for day orders since launch?

**Night 80.31% / Day 66.58%**

Night orders met their promises more often. Promised time can differ by service.

**Method**  Delivery exactly at the promised minute counts as on time.

**Pandas check**  Compare actual and promised minutes order by order.

```sql
SELECT night, 100.0 * avg((delivered_minutes <= promised_minutes)::INT) AS on_time_pct
FROM fact WHERE service_date >= DATE '2026-09-28'
GROUP BY night ORDER BY night DESC;
```

## 6. What is the contribution margin per order for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)?

**Night INR -24.36 / Day INR 94.88**

Night deliveries lost money while daytime deliveries contributed positively.

**Method**  Apply 22% to GMV less discounts and refunds, add fees, then deduct rider and packaging costs. Charge INR 2,300 for all 16 enabled stores on each of 56 nights, even if idle. No store-night was empty.

**Pandas check**  Rebuild margins from cost files and subtract the full INR 2,060,800 night bill.

```sql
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
```

## 7. Which city has the most negative contribution margin per night order?

**Hyderabad INR -54.67**

Hyderabad lost the most per delivery. Gurugram had the largest total loss.

**Method**  Rank cities by contribution divided by deliveries after store costs.

**Pandas check**  Deduct each city's full store bill from its variable margin.

```sql
SELECT city, avg(cm) AS cm_per_order
FROM fact WHERE service_date >= DATE '2026-09-28' AND night
GROUP BY city ORDER BY cm_per_order, city LIMIT 1;
```

## 8. What is the night repeat rate: of customers with at least one night order since launch, what % placed 2 or more?

**85.72% (7,687 of 8,968)**

Most adopters returned during the trial. Persistence after withdrawal remains unknown.

**Method**  Count only customers who placed a night order. Two orders qualify.

**Pandas check**  Count customer IDs with two or more night deliveries among buyers.

```sql
WITH buyers AS (
    SELECT customer_id, count(*) AS orders
    FROM fact WHERE service_date >= DATE '2026-09-28' AND night
    GROUP BY customer_id
)
SELECT count(*) FILTER (WHERE orders >= 2) AS repeaters,
       count(*) AS buyers, 100.0 * avg((orders >= 2)::INT) AS repeat_pct
FROM buyers;
```

## 9. What is the refund rate (refunded GMV as % of GMV) for night and for day orders since launch?

**Night 2.72% / Day 1.81%**

Refunds consumed a larger share of night basket value.

**Method**  Use positive refunded value over gross delivered GMV, by original order time.

**Pandas check**  Map each refund to its original ID and divide summed amounts.

```sql
SELECT night, 100.0 * sum(refunds) / sum(gmv) AS refund_pct
FROM fact WHERE service_date >= DATE '2026-09-28'
GROUP BY night ORDER BY night DESC;
```

## 10. How many duplicate order rows did you remove?

**3,702**

Keeping repeat rows would inflate transaction counts.

**Method**  Count excess raw IDs before test and status exclusions. The 1,133 exact repeats are included.

**Pandas check**  Count duplicated IDs after verifying normalization resolves conflicts.

```sql
SELECT count(*) - count(DISTINCT order_id) AS duplicates
FROM read_csv_auto('data/raw/orders.csv');
```

## 11. How many raw rows have timestamps stamped in UTC?

**102,224**

These records need conversion before classifying delivery hours.

**Method**  Count raw Z-suffixed timestamps before any exclusions.

**Pandas check**  Compare the count with legacy POS records and verify matching flags.

```sql
SELECT count(*) AS utc_rows
FROM read_csv_auto('data/raw/orders.csv', all_varchar = true)
WHERE ends_with(created_at, 'Z');
```

## 12. Experiment: how many night orders per assigned user did the free-delivery group and the control group place since launch, and what is the % lift?

**Free 0.7467 / Control 0.6501 / Lift +14.85%**

Free delivery increased frequency but reduced variable contribution by INR 12.73 per assigned user.

**Method**  Include zero buyers among all 21,098 free and 20,902 control assignments. Lift is relative to control.

**Pandas check**  Reindex customer night counts to every assignment before comparing means.

```sql
WITH rates AS (
    SELECT avg(orders) FILTER (WHERE experiment_group = 'free_delivery') AS free_rate,
           avg(orders) FILTER (WHERE experiment_group = 'control') AS control_rate
    FROM users
)
SELECT free_rate, control_rate, 100.0 * (free_rate / control_rate - 1) AS lift_pct
FROM rates;
```
