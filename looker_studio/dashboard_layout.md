# Reading the [seven-page dashboard](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/ZxwFG)

Each page pairs a fixed graphical summary with sortable detail and live order totals. Use Reset to return to all available weeks, services and locations.

| Page | What to inspect |
| --- | --- |
| Executive overview | Compare city margins. Choose Night to reconcile the totals with the pilot. |
| Unit economics | Compare contribution before and after store costs by hour. Use Store to isolate one location. |
| A/B experiment | Compare treatment and control across all assigned users. Sort by difference and read the confidence bounds. |
| Customer behaviour | Cohort zero includes non-adopters. Later adopters have shorter repeat windows. |
| Demand forecast | Compare observed orders and city projections by date. A missing value marks a date outside that series. |
| Data quality | Sort by affected rows. Checks can overlap. |
| Business questions | Explore stores by city and hour while the official prompts are pending. |

The source workbook is private. The operations worksheet supplies the live totals. Separate aggregate worksheets hold trial results, cohorts, daily demand and audit checks. Transaction filters do not recompute trial estimates.

## Graphical summaries

These are the report's source graphics. Open the live dashboard for interactive detail.

![Weekly contribution](panels/Graph01.png)

![Hourly economics](panels/Graph02.png)

![Trial comparison](panels/Graph03.png)

![Adoption cohorts](panels/Graph04.png)

![Demand forecast](panels/Graph05.png)

![Quality checks](panels/Graph06.png)

![Store performance](panels/Graph07.png)
