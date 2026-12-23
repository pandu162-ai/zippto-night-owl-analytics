CREATE OR REPLACE TABLE users AS
SELECT a.customer_id,a.experiment_group,c.city,
 count(*) FILTER(WHERE night) AS orders,
 coalesce(sum(gmv) FILTER(WHERE night),0) AS basket,
 coalesce(sum(cm) FILTER(WHERE night),0) AS margin,
 coalesce(sum(variable_cm) FILTER(WHERE night),0) AS incremental,
 count(*) FILTER(WHERE week_no<=0 AND NOT night) AS pre,
 count(*) FILTER(WHERE week_no>0 AND NOT night) AS post
FROM assignments a JOIN customers c USING(customer_id)
LEFT JOIN fact f USING(customer_id)
GROUP BY 1,2,3;
