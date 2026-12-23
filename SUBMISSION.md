# Review guide

**Pandu Golla** · Data Analyst (Gen AI) · [Repository](https://github.com/pandu162-ai/zippto-night-owl-analytics)

| Review step | Evidence |
| --- | --- |
| Read the recommendation | [One-page CFO memo](reports/cfo_memo.pdf) |
| Check the economics and inference | [Analysis report](reports/final_report.pdf) |
| Explore the data | [Looker Studio dashboard](https://datastudio.google.com/reporting/7730e4b4-3cfd-40d4-8e81-0f068579bfe1/page/ZxwFG) · [Page guide](looker_studio/dashboard_layout.md) |
| Check all 12 official answers | [Answer table](reports/answer_table.md) · [CSV](reports/answer_table.csv) · [DuckDB queries](sql/business_questions.sql) |
| Trace the calculations | [SQL](sql) · [Python](src) · [Notebooks](notebooks) |
| Assess reliability | [Automated tests](tests) · [Validation](reports/validation_report.md) |
| Review AI use | [Development log](reports/ai_development_log.md) · [Judgment and corrections](reports/ai_judgment.md) |

The public dashboard keeps full-trial graphs fixed and lets viewers filter live operational results. Page seven contains a store explorer. Pages 7 and 8 of the PDF report cover the official v1.1 questions. The [notebook](notebooks/04_business_questions.ipynb) also includes a separate store scenario.
