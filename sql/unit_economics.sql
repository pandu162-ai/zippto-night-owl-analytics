CREATE OR REPLACE TABLE fact AS
WITH priced AS (
 SELECT d.* EXCLUDE(refund),coalesce(refund,0) AS refunds,
 (gmv-discount-coalesce(refund,0))*gross_margin_on_goods+delivery_fee AS revenue,
 rider_cost_per_order AS rider, packaging_cost_per_order AS packaging,
 CASE WHEN night THEN night_store_cost_per_store_per_night_inr/count(*) OVER(PARTITION BY store_id, service_date,night) ELSE 0 END AS fixed_cost
 FROM delivered d JOIN rates ON d.hr=rates.hour CROSS JOIN costs
)
SELECT *,revenue-rider-packaging AS variable_cm,variable_cm-fixed_cost AS cm FROM priced;
