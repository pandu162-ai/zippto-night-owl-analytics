# Looker Studio measures

Use dashboard.csv as a single additive source. Set service_date to Date, week_no and hr to numeric dimensions and store_id to text. Use INR currency, two decimals. Format fractions as percentages. Hide exported row ratios and break-even counts from aggregation.

| Measure | Formula |
|---|---|
| Total orders | SUM(orders) |
| GMV | SUM(gmv) |
| Average order value | CASE WHEN SUM(orders)>0 THEN SUM(gmv)/SUM(orders) END |
| Net revenue | SUM(revenue) |
| Discounts | SUM(discount) |
| Refunds | SUM(refunds) |
| Rider | SUM(rider) |
| Packaging | SUM(packaging) |
| Store | SUM(fixed_cost) |
| Contribution | SUM(cm) |
| Contribution per order | CASE WHEN SUM(orders)>0 THEN SUM(cm)/SUM(orders) END |
| Margin percentage | CASE WHEN SUM(revenue)!=0 THEN SUM(cm)/SUM(revenue) END |
| On time | CASE WHEN SUM(orders)>0 THEN SUM(on_time)/SUM(orders) END |
| Night orders | SUM(CASE WHEN band="Night" THEN orders ELSE 0 END) |
| Day orders | SUM(CASE WHEN band="Day" THEN orders ELSE 0 END) |
| Night contribution | SUM(CASE WHEN band="Night" THEN cm ELSE 0 END) |
| Day contribution | SUM(CASE WHEN band="Day" THEN cm ELSE 0 END) |

Use weekly.csv sorted ascending by week_no for orders with running percent difference from previous row, one band at a time. Leave first week blank.
For repeat among night purchasers use cohorts.csv filtered to cohort > 0 and SUM(repeat * customers)/SUM(customers). Cohort 0 never adopted. Keep the card scoped to the full trial. Experiment repeat includes zero-order users.
