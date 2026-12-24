# Review guide

**Pandu Golla** · Data Analyst (Gen AI) · [Repository](https://github.com/pandu162-ai/zippto-night-owl-analytics)

1. [Public GitHub repository](https://github.com/pandu162-ai/zippto-night-owl-analytics)
2. [Open the full PDF report](https://github.com/pandu162-ai/zippto-night-owl-analytics/blob/main/reports/final_report.pdf)
3. [Explore the live Looker Studio dashboard](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/ZxwFG)

| Review step | Evidence |
| --- | --- |
| Read the recommendation | [CFO memo on page 1 of the report](reports/final_report.pdf) |
| Check the economics and inference | [Analysis report](reports/final_report.pdf) |
| Explore the data | [Looker Studio dashboard](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/ZxwFG) · [Page guide](looker_studio/dashboard_layout.md) |
| Check all 12 official answers | [Answer table](reports/answer_table.md) · [CSV](reports/answer_table.csv) · [DuckDB queries](sql/business_questions.sql) |
| Trace the calculations | [SQL](sql) · [Python](src) · [Notebooks](notebooks) |
| Assess reliability | [Automated tests](tests) · [Validation](reports/validation_report.md) |
| Verify cleaning and inference | [Audit](reports/data_quality_audit.csv) · [Experiment](reports/experiment_results.csv) · [Proportion tests](reports/proportion_checks.csv) |
| Review the three bonus analyses | [Daytime behaviour](reports/daytime_comparison.csv) · [Forecast](reports/demand_forecast.csv) · [Local chatbot evaluation](reports/chatbot_evaluation.md) |
| See the public dashboard | [Executive overview](looker_studio/screenshots/report1.png) · [Unit economics](looker_studio/screenshots/report2.png) · [All seven pages](looker_studio/screenshots/README.md) |
| Review AI use | [Development log](reports/ai_development_log.md) · [Judgment and corrections](reports/ai_judgment.md) |

The public dashboard keeps full-trial graphs fixed and lets viewers filter live operational results. Page seven contains a store explorer. Pages 8 and 9 of the PDF report cover the official v1.1 questions. The [notebook](notebooks/04_business_questions.ipynb) also includes a separate store scenario.
