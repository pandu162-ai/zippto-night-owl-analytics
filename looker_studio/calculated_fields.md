# Looker Studio measures

The [connector builder](../src/looker_sources.py) converts the operational export to **Zippto Operations.csv**. Each row groups deliveries by Service date, Week, City, Store, Hour IST, Service and Assignment. Use Service date as a date and the other dimensions as labels.

Sum Orders and On time as counts. Use INR for amounts. Net revenue equals 22% of GMV after Discounts and Refunds, plus Delivery fees. Subtract Rider cost and Packaging to obtain Before store costs. Deduct Store cost to obtain Contribution. Each enabled store-night allocates INR 2,300 across its deliveries.

Recalculate ratios after filtering and format them as percentages where appropriate. Formulas use connector labels.

| Measure | Formula |
|---|---|
| Total orders | SUM(Orders) |
| GMV | SUM(GMV) |
| Average order value | CASE WHEN SUM(Orders)>0 THEN SUM(GMV)/SUM(Orders) END |
| Delivery fees | SUM(Delivery fees) |
| Net revenue | SUM(Net revenue) |
| Discounts | SUM(Discounts) |
| Refunds | SUM(Refunds) |
| Rider cost | SUM(Rider cost) |
| Packaging | SUM(Packaging) |
| Store cost | SUM(Store cost) |
| Contribution | SUM(Contribution) |
| Contribution per order | CASE WHEN SUM(Orders)>0 THEN SUM(Contribution)/SUM(Orders) END |
| Margin percentage | CASE WHEN SUM(Net revenue) != 0 THEN SUM(Contribution)/SUM(Net revenue) END |
| On-time share | CASE WHEN SUM(Orders)>0 THEN SUM(On time)/SUM(Orders) END |
| Night orders | SUM(CASE WHEN Service="Night" THEN Orders ELSE 0 END) |
| Day orders | SUM(CASE WHEN Service="Day" THEN Orders ELSE 0 END) |
| Night contribution | SUM(CASE WHEN Service="Night" THEN Contribution ELSE 0 END) |
| Day contribution | SUM(CASE WHEN Service="Day" THEN Contribution ELSE 0 END) |

Use weekly.csv sorted ascending by week_no for orders with running percent difference from previous row, one band at a time. Leave first week blank.
For repeat among night purchasers use cohorts.csv filtered to cohort > 0 and SUM(repeat * customers)/SUM(customers). Cohort 0 never adopted. Keep the card scoped to the full trial. Experiment repeat includes zero-order users.
