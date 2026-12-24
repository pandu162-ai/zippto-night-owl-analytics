# Zippto Night Owl | Should overnight delivery expand?

[Seven-page dashboard](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/ZxwFG) · [12 official answers](reports/answer_table.md) · [CFO memo](reports/cfo_memo.pdf) · [Analysis report](reports/final_report.pdf) · [Seven charts and dashboard guide](looker_studio/dashboard_layout.md) · [Evidence guide](SUBMISSION.md)

Pandu Golla · [pandu162-ai](https://github.com/pandu162-ai) · Data Analyst (Gen AI)

**Restore the delivery fee and test a smaller footprint in Bengaluru and Mumbai.** Across 56 nights, 29,343 deliveries generated ₹13.46 lakh before store costs. Opening 16 stores cost ₹20.61 lakh. The resulting ₹7.15 lakh loss represents ₹24.36 per delivery. The pilot would need 44,929 orders to break even at the observed mix and cost structure.

![Night delivery trial summary and weekly contribution losses](looker_studio/panels/Summary01.png)

[Open the 11-page decision report](https://github.com/pandu162-ai/zippto-night-owl-analytics/raw/refs/heads/main/reports/final_report.pdf) · [Download the one-page memo](reports/cfo_memo.pdf)

## Where should the pilot continue?

| City | Orders | Contribution | Per order | Next step |
|---|---:|---:|---:|---|
| Bengaluru | 10,070 | −₹47,253 | −₹4.69 | Test paid service first |
| Mumbai | 8,973 | −₹110,718 | −₹12.34 | Test a smaller footprint |
| Hyderabad | 5,061 | −₹276,700 | −₹54.67 | Consolidate if coverage permits |
| Gurugram | 5,239 | −₹280,222 | −₹53.49 | Review avoidable costs before reopening sites |

Midnight to 1 AM accounts for the largest allocated loss (₹296,821). The 3 AM hour loses the most per delivery (₹25.10). Each hour contributes before the fixed charge. Cutting hours only saves money if operating costs actually fall.

## Did free delivery build a habit?

All 42,000 assigned users enter the comparison. Free delivery increased frequency by 14.85% and repeat purchase by 1.34 percentage points. Conversion moved from 21.18% to 21.53% (p = .377). Average baskets differed by ₹0.99 (p = .708). Variable contribution per assigned user fell ₹12.73. Fully allocated contribution fell ₹19.43, including redistribution of shared store costs.

The incremental frequency advantage fell from about 0.072 orders per user in the first four weeks to 0.024 in the last four. The between-arm difference in daytime order changes was +0.039 (p = .125). Compare customers again after withdrawing the incentive. Adoption is self-selected and no post-withdrawal period is observed.

## What happens next?

The [28-day forecast](reports/demand_forecast.csv) projects **14,269 night orders** if coverage and pricing stay unchanged. Reforecast after changing the fee. Measure contribution per assigned customer and monitor repeat orders and on-time delivery during the paid pilot.

## Explore the evidence

[![Verify published analysis](https://github.com/pandu162-ai/zippto-night-owl-analytics/actions/workflows/tests.yml/badge.svg)](https://github.com/pandu162-ai/zippto-night-owl-analytics/actions/workflows/tests.yml)

1. Open the dashboard and choose **Night** under **Service** to reproduce the 29,343 deliveries in the eight-week trial. The default includes 316,981 deliveries across both periods and services.
2. Review the [cost model](sql/unit_economics.sql), [experiment estimates](reports/experiment_results.csv) and [forecast backtests](reports/forecast_model_comparison.csv).
3. Check the [data quality audit](reports/data_quality_audit.csv) and [validation notes](reports/validation_report.md). The [AI review](reports/ai_judgment.md) documents a failed assumption and its correction.

### What a reviewer sees in Looker Studio

![Signed-out view of the executive overview with weekly losses, city bars and all-service totals](looker_studio/screenshots/report1.png)

[View the hourly economics screenshot](looker_studio/screenshots/report2.png) · [Explore the live dashboard](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/ZxwFG)

[View all seven signed-out screenshots](looker_studio/screenshots/README.md). The seven chart exports in the page guide pair the same findings with supporting tables for offline review. The navy summaries are fixed. Live controls affect the operational totals and compatible detail tables.

### Supporting checks

- [Two-proportion tests](reports/proportion_checks.csv) compare conversion and repeat purchases across randomized groups.
- [Daytime comparison](reports/daytime_comparison.csv) compares night buyers and other users over both eight-week periods. Night buyers started at 3.454 daytime orders per person and finished at 3.439. Others moved from 3.399 to 3.437. Selection into night use limits causal interpretation.
- [Chatbot evaluation](reports/chatbot_evaluation.md) shows seven example questions, the SQL and the answers. Run `python -m chatbot.evaluate` to reproduce the offline evaluation. A live Ollama model was not available for testing.

### Notebook guide

Each notebook includes its calculated results. Open any notebook on GitHub or run the cells in order with a Python 3.11 kernel.

| Question | Notebook | Supporting evidence |
|---|---|---|
| What did the pilot measure? | [01 Source inventory](notebooks/01_data_exploration.ipynb) | [Field dictionary](reports/data_dictionary.md) |
| How did 340,249 records become 316,981 deliveries? | [02 Reconciliation](notebooks/02_data_cleaning.ipynb) | [Audit](reports/data_quality_audit.csv) |
| What would it take to break even? | [03 Unit economics](notebooks/03_unit_economics.ipynb) | [City results](reports/city_profitability.csv) |
| What are the 12 official answers? | [04 Business questions](notebooks/04_business_questions.ipynb) | [SQL](sql/business_questions.sql) |
| Did the incentive pay for itself? | [05 Experiment](notebooks/05_ab_testing.ipynb) | [Confidence intervals](reports/experiment_results.csv) |
| Who came back? | [06 Customer behaviour](notebooks/06_customer_behaviour.ipynb) | [Cohorts](reports/cohorts.csv) |
| How much demand should operations expect? | [07 Forecast](notebooks/07_demand_forecasting.ipynb) | [Weekly plan](reports/forecast_weekly.csv) |

## Reproduce the analysis

~~~mermaid
flowchart LR
  ZIP[Original archive] --> P[Pandas audit]
  P --> D[DuckDB fact and users]
  D --> E[Economics and inference]
  D --> F[Demand models]
  F --> A[Aggregate exports]
  E --> A
  A --> L[Looker Studio preparation]
  A --> C[Local SQL assistant]
  A --> R[ReportLab PDFs]
~~~

### Public review

Run these commands from the repository root in PowerShell with Python 3.11. Tests cover all seven notebooks and the offline assistant. Private integration checks skip automatically when their inputs are absent.

~~~powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python -m src.looker_graphs
python -m chatbot.app
~~~

Try **forecast** or **highest** and press Enter on a blank line to exit. For interactive notebooks, install JupyterLab with **python -m pip install jupyterlab** and run **jupyter lab notebooks**.

### Full rebuild with authorized data

The [data guide](data/README.md) lists all seven source files, join keys, dates and reconciliation checks.

Place **zippto_night_owl_v1.1.zip** or **zippto_night_owl_v1.zip** in the project root or set **ZIPPTO_ARCHIVE_URL** locally. The pipeline inspects, cleans and exports the data. Validation reads the saved results. These commands generate local files and do not publish changes to Looker Studio.

~~~powershell
python -m src.download_data
python run_pipeline.py
python validate.py
python -m src.looker_sources
python -m pytest -q
python -m src.looker_graphs
python -m src.generate_report
~~~

- **src and sql** normalize source records, join assignment and cost tables, and build fact and users in data/processed/zippto.duckdb. Exports refresh with the pipeline or python -m src.export_dashboard_data.
- **reports and assets/charts** contain local findings, CFO memo, analysis report and charts. PDF narrative is specific to the supplied snapshot. Validate again if the inputs change.
- **notebooks** contain seven review notebooks for the exported tables. Open with a Python Jupyter kernel.
- **looker_studio** contains the dashboard link, graphical summaries, [field definitions](looker_studio/calculated_fields.md) and [page configuration](looker_studio/dashboard_layout.md). Keep the trial statistics independent of delivery filters.
- **tests** includes fixture checks and local integration checks. CI omits private data.
- **chatbot** supports seven approved SQL queries. Set OLLAMA_MODEL to an installed local model to request catalog SQL. Exact matching limits the model to reviewed statements. Offline mode uses keyword routing. Run from the repository root and enter a blank line to quit.

## Methods and limitations

Classify deliveries in [00:00,04:00) IST. Legacy Z values are UTC. App local time agrees with duplicate records after normalization. Match each -R refund against its original delivery and apply its signed GMV to the 22% goods margin base. Retain the original delivery fee. Use the single discount field once. No item-level quantities or cancellation costs are supplied. On-time means delivered within the individual promise, as specified in question 5.

Welch tests compare users, including zeros. Ratio intervals linearize customer-level numerator and denominator totals. Weekly effects are exploratory. Read absolute differences for negative baselines. Forecasts compare three weekday models on four expanding weekly splits. Smoothed weekdays won all cities by mean absolute error. The 28-day forecast of 14,269 assumes unchanged operations and repeats a weekly pattern. Empirical intervals omit policy changes and cross-city shocks.

## Official business questions

Dataset v1.1 includes the 12 M3 questions. Its seven source files match v1 byte for byte. Read the [answers and queries](reports/answer_table.md), [download the CSV](reports/answer_table.csv) or open the [notebook](notebooks/04_business_questions.ipynb). The notebook also includes a separate [store scenario](sql/store_scenario.sql).

The full pipeline generates the answer table. To refresh only these results after a local build, run `python -m src.business_questions`. Each query runs against DuckDB and all results are independently recalculated in Pandas using the same normalized orders. No dashboard update is required.
