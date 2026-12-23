# Zippto Night Owl | Dashboard guide

[Open the seven-page report](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/ZxwFG) · [Read the CFO memo](../reports/cfo_memo.pdf) · [Download the analysis](../reports/final_report.pdf)

**Should Zippto expand overnight delivery?** Hold expansion. Across 56 nights, deliveries contributed ₹13.46 lakh before store costs. Staffing and operating the stores cost ₹20.61 lakh, leaving a **₹7.15 lakh loss**. Test paid delivery in Bengaluru and Mumbai before expanding coverage.

The figures below pair each chart with a supporting table from the published aggregates. Use the live report for filters and sorting.

## Start here

The report opens with **316,981 deliveries** across 16 weeks. To reproduce the pilot, choose **Service → Night** and leave the other filters at All. The result should be **29,343 deliveries** and **−₹714,893.05** in contribution. Use **Reset** before comparing another segment.

| Report area | How to read it |
| --- | --- |
| Navy summary | A fixed chart for the period and population named on that page. |
| Detail table | Click a heading to sort. Hover over bars for values. The rows below each chart in this guide are selected results from the linked exports. |
| Filters and totals | Controls update live order totals. On pages 1, 2 and 7 they also filter the operational table. Pages 3–6 use separate analysis tables with their own populations. |

The baseline covers 3 August–27 September 2026. The trial covers 28 September–22 November 2026. Night runs from midnight up to 04:00 IST. Monetary values are in Indian rupees. Each linked heading opens the corresponding live page.

## 1. [Executive overview](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/ZxwFG)

![Night contribution was negative in all eight trial weeks](panels/Graph01.png)

**Where is the loss concentrated?** Gurugram and Hyderabad account for about 78% of the loss. Bengaluru has the smallest loss per delivery.

| City | Night orders | Net revenue | Contribution | Per delivery |
| --- | ---: | ---: | ---: | ---: |
| Bengaluru | 10,070 | ₹1,122,497 | −₹47,253 | −₹4.69 |
| Mumbai | 8,973 | ₹987,727 | −₹110,718 | −₹12.34 |
| Gurugram | 5,239 | ₹575,513 | −₹280,222 | −₹53.49 |
| Hyderabad | 5,061 | ₹567,465 | −₹276,700 | −₹54.67 |

Choose **City → Bengaluru** with Night selected to check 10,070 deliveries. The four live totals show orders, gross merchandise value (GMV), net revenue and contribution. The on-time column counts deliveries within promise. Across all nights, 23,566 of 29,343 met that standard.

[City results](../reports/city_profitability.csv) · [Weekly results](../reports/weekly.csv)

## 2. [Unit economics](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/p_oaebf3jhae)

![Hourly contribution before and after store costs](panels/Graph02.png)

**Would shorter hours solve the loss?** Every hour earned a positive contribution before the store charge. Closing early improves the result only if the avoidable costs exceed the contribution lost.

| Hour starting in IST | Orders | Before store costs | After allocation | Per order |
| --- | ---: | ---: | ---: | ---: |
| 00:00 | 12,281 | ₹563,983 | −₹296,821 | −₹24.17 |
| 01:00 | 8,796 | ₹401,327 | −₹214,735 | −₹24.41 |
| 02:00 | 5,303 | ₹244,826 | −₹128,960 | −₹24.32 |
| 03:00 | 2,963 | ₹135,772 | −₹74,377 | −₹25.10 |

Choose **Service → Night**, then select a **Store** or **Week**. The model distributes ₹2,300 per enabled store-night across its deliveries. At the observed order mix, 896 store-nights would need **44,929 orders** to break even.

[Hourly results](../reports/hourly_profitability.csv) · [Cost calculations](../sql/unit_economics.sql)

## 3. [A/B experiment](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/p_59nnh4jhae)

![Weekly orders per 100 assigned customers by trial arm](panels/Graph03.png)

**Did free delivery pay for itself?** The fee waiver increased orders per assigned user by 14.85%, but reduced variable contribution by ₹12.73 per user. The frequency advantage narrowed over the trial.

| Outcome | Free delivery | Control | Difference and 95% interval | p-value |
| --- | ---: | ---: | --- | ---: |
| Conversion | 21.53% | 21.18% | +0.35 pp [−0.43, +1.14] | 0.377 |
| Orders per user | 0.747 | 0.650 | +0.097 [+0.067, +0.126] | <0.001 |
| Repeat purchase | 18.97% | 17.63% | +1.34 pp [+0.60, +2.08] | <0.001 |
| Basket value | ₹475.54 | ₹474.54 | +₹0.99 [−4.21, +6.19] | 0.708 |
| Variable contribution per user | ₹25.71 | ₹38.44 | −₹12.73 [−14.35, −11.12] | <0.001 |

Difference means free delivery minus control. **pp** means percentage points. The experiment includes all 21,098 treatment and 20,902 control users, including non-buyers. Conversion means at least one night order and repeat means at least two. Use **Assignment** to explore transaction totals separately. Sorting by **difference** helps locate an outcome, but the units differ across rows.

[Trial estimates](../reports/experiment_results.csv) · [Weekly estimates](../reports/weekly_experiment_results.csv) · [Assignment checks](../reports/randomization.csv)

## 4. [Customer behaviour](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/p_ruu9b5jhae)

![Repeat purchase rate by first night order week](panels/Graph04.png)

**Did customers form a daytime habit?** The randomized difference in daytime order changes was +0.039 orders per user. Its 95% interval spanned −0.011 to +0.089 (p = 0.125). The trial does not establish a lasting daytime effect.

| First night order | Users | Day orders before | Day orders during trial | Day retention | Night repeat |
| --- | ---: | ---: | ---: | ---: | ---: |
| No night order | 33,032 | 3.40 | 3.44 | 90.3% | N/A |
| Week 1 | 3,191 | 3.42 | 3.43 | 91.0% | 95.2% |
| Week 4 | 870 | 3.54 | 3.60 | 92.0% | 80.8% |
| Week 8 | 175 | 2.85 | 3.04 | 84.0% | 14.9% |

Sort by **cohort**. Cohort 0 contains non-adopters. Retention measures the share of baseline daytime buyers who ordered during the day again. The 85.7% repeat rate uses only the 8,968 night adopters. Later cohorts had fewer days to repeat, so these differences alone cannot establish a decline in loyalty.

[All cohorts](../reports/cohorts.csv) · [Behaviour by trial arm](../reports/customer_habit_analysis.csv)

## 5. [Demand forecast](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/p_dmc7l5jhae)

![Observed night orders and four-week forecast with approximate 95% interval](panels/Graph05.png)

**How much demand should stores plan for?** The model projects **14,269 night orders** from 23 November through 20 December 2026 under unchanged coverage and pricing. Reforecast after a fee change.

| City | Projected orders | Mean absolute error per day | Weighted absolute percentage error |
| --- | ---: | ---: | ---: |
| Bengaluru | 4,855 | 11.96 | 6.92% |
| Mumbai | 4,442 | 12.40 | 7.86% |
| Gurugram | 2,552 | 7.32 | 7.98% |
| Hyderabad | 2,420 | 7.41 | 8.47% |

Sort by **Date** to see the boundary between observed and projected demand. A blank or null outside a series means no observation or prediction applies. The smoothed weekday model had the lowest mean absolute error in each city over four rolling holdout weeks. The shaded interval is approximate. In the CSV, use either the Overall series or the four cities to avoid double counting.

[Daily forecast and bounds](../reports/demand_forecast.csv) · [Model comparison](../reports/forecast_model_comparison.csv) · [Observed history](../reports/history.csv)

## 6. [Data quality](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/p_nw1gv5jhae)

![Breakdown of the 23,268 excluded records](panels/Graph06.png)

**How did 340,249 source rows become 316,981 deliveries?** The four steps below reconcile the delivery count. Refund adjustments still reduce the value of the original order.

| Step | Rows excluded | Rows remaining |
| --- | ---: | ---: |
| Remove duplicate IDs | 3,702 | 336,547 |
| Exclude test records | 900 | 335,647 |
| Exclude cancelled orders | 8,661 | 326,986 |
| Match refund rows to deliveries | 10,005 | 316,981 |

Sort by **affected** to inspect corrections. The 102,359 city variants and 102,224 UTC timestamps needed normalization. They can overlap other checks and do not represent additional exclusions. All 917 unmatched customer records were test rows.

[Audit and remediation](../reports/data_quality_audit.csv) · [Validation record](../reports/validation_report.md)

## 7. [Business questions](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/p_fdnc09jhae)

![Store explorer with night losses by city](panels/Graph07.png)

**Which stores are closest to break-even?** The table shows the store with the highest overnight contribution in each city. Even these four stores recorded a loss.

| City | Store | Orders | Contribution | Break-even orders |
| --- | --- | ---: | ---: | ---: |
| Bengaluru | SBEN01 | 2,588 | −₹6,753 | 2,732 |
| Mumbai | SMUM02 | 2,311 | −₹21,480 | 2,774 |
| Hyderabad | SHYD03 | 1,298 | −₹67,642 | 2,734 |
| Gurugram | SGUR02 | 1,308 | −₹68,146 | 2,778 |

Choose **Night** and a **City**, then sort by **Store** to compare hourly rows. The linked export contains full-trial store totals. The report retains its store explorer. The [12 official answers and SQL](../reports/answer_table.md) are available separately.

[All 16 stores](../reports/store_profitability.csv) · [Question worksheet](../notebooks/04_business_questions.ipynb)

## Data and layout reference

The report uses a 1,200 × 900 canvas. Each of the first six pages places a navy summary above a table, followed by three order controls and four live totals. Page seven uses a shorter summary to make room for store-hour rows. The graphs shown here are generated from the aggregate results and are not screenshots of the interactive controls.

| Private worksheet | One row represents | Used for |
| --- | --- | --- |
| Zippto Operations.csv | Service date, city, store, hour, service and assignment combination | Additive order measures on every page |
| experiment_results | One trial outcome | Treatment, control, difference, interval and p-value |
| cohorts | First adoption week or cohort 0 | Customer counts and behaviour |
| Zippto Demand | One city and date | Actuals, forecasts and bounds |
| data_quality_audit | One quality check | Affected records, percentages and actions |

Keep these sources separate. Joining aggregate trial estimates to delivery rows would count the same estimate many times. Compute rates from filtered totals and use the assigned population for trial outcomes.

[Field definitions](calculated_fields.md) · [Connector preparation](../src/looker_sources.py) · [Chart generation](../src/looker_graphs.py) · [Project README](../README.md)
