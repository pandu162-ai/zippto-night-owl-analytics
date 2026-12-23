# Zippto Night Owl | Data guide

**Source** · India AI Open, Round 2, Data Analyst (Build), dataset v1.1. The release adds README.md and questions.md to v1. All seven underlying data files were compared byte for byte with v1 and match.

[Official questions and answers](../reports/answer_table.md) · [Field dictionary](../reports/data_dictionary.md) · [File inventory](../reports/data_inventory.csv) · [Cleaning audit](../reports/data_quality_audit.csv)

## What the files contain

The data covers four cities from 3 August through 22 November 2026. The eight-week baseline ends on 27 September. Overnight service launched on 28 September at 00:00 IST.

| File | Raw rows | Grain and use |
|---|---:|---|
| orders.csv | 340,249 | Transaction records, including duplicate IDs, tests, cancellations and negative refunds. Use order_id after normalization. |
| customers.csv | 42,000 | One row per customer_id. Supplies customer attributes for the assignment comparison. |
| experiment_assignment.csv | 42,000 | One assignment per customer_id. Keep all 21,098 free_delivery and 20,902 control users, including non-buyers. |
| stores.csv | 28 | One row per store_id. Supplies the canonical city and identifies 16 night-enabled stores. |
| riders.csv | 240 | One row per rider_id. Used to check rider references. |
| cost_rider_by_hour.csv | 24 | One rider rate per IST hour. Join on the local order hour. |
| cost_sheet.json | 1 object | Goods margin, packaging charge and cost of operating one store for one night. |

## Reproduce the results

Install the [project dependencies](../README.md#reproduce-the-analysis) first. Put the authorized **zippto_night_owl_v1.1.zip** in the repository root. A numeric download prefix is accepted for v1.1. The original **zippto_night_owl_v1.zip** also works. If neither is present, the downloader accepts a private ZIPPTO_ARCHIVE_URL environment variable.

Run from the repository root with the Python environment active.

~~~powershell
python -m src.download_data
python run_pipeline.py
python validate.py
python -m pytest -q
~~~

The [loader](../src/download_data.py) checks archive contents, keeps the two Markdown documents out of the raw tables and refuses to overwrite differing inputs. The [pipeline](../run_pipeline.py) builds the local DuckDB database and regenerates the [answer CSV](../reports/answer_table.csv). To refresh only the twelve answers against an existing build, run **python -m src.business_questions**.

## How to read the numbers

- **Cleaning.** Convert UTC timestamps ending in Z to IST and retain app wall time. Use the store dimension for city. Removing 3,702 excess IDs, 900 tests, 8,661 cancellations and 10,005 refund rows leaves 316,981 deliveries. The 1,133 exact repeats are included in the excess IDs.
- **Service.** Night runs from midnight up to 04:00 IST, excluding 04:00. Of 173,726 deliveries since launch, 29,343 were at night. An order is on time when delivered minutes do not exceed promised minutes.
- **Refunds.** Link each negative refund to its original order by removing the trailing -R. Deduct the refunded amount once from the original basket. Net GMV excludes refunds. Average basket value uses gross GMV.
- **Contribution.** All amounts are INR. Take 22% of GMV after discounts and refunds, add delivery fees, then deduct hourly rider cost, INR 7 packaging per delivery and INR 2,300 per enabled store-night. All 896 store-nights were charged, and none were empty.
- **Repeat and frequency.** Repeat uses the 8,968 night buyers as its denominator. The experiment uses all 42,000 assigned customers. See the [queries](../sql/business_questions.sql) for the exact calculations.

## Privacy and storage

Keep the source ZIP, data/raw/, data/processed/zippto.duckdb and detailed local exports private. The database contains order-level and customer-level records. Only reviewed aggregates and documentation belong in the public repository. The [public review instructions](../README.md#public-review) work without the archive.
