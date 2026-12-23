CREATE OR REPLACE TABLE delivered AS
SELECT o.*, r.refund, hour(o.ist) AS hr, cast(o.ist AS DATE) AS service_date,
       hour(o.ist)<4 AS night, a.experiment_group,
       1+floor(date_diff('day',a.assigned_at::date,o.ist::date)/7)::int AS week_no,
       (delivered_minutes<=promised_minutes)::int AS on_time
FROM normalized o
JOIN assignments a USING(customer_id)
LEFT JOIN (SELECT regexp_replace(order_id,'-R$','') order_id,-gmv refund FROM normalized WHERE status='REFUNDED') r USING(order_id)
WHERE o.status='DELIVERED' AND NOT o.is_test;
