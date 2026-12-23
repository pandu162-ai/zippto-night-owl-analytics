# Source dictionary

Orders link to customers, assignments, stores and riders by matching IDs. IST hour joins the rider schedule. Refund IDs append -R. Monetary fields use INR. Blank promotions indicate no code recorded.

## cost_rider_by_hour.csv

Field | Type | Missing | Unique | Range or values
---|---|---:|---:|---
hour | int64 | 0 | 24 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23
rider_cost_per_order | float64 | 0 | 3 | 58.0, 42.0, 34.0

## cost_sheet.json

Field | Type | Missing | Unique | Range or values
---|---|---:|---:|---
gross_margin_on_goods | float64 | 0 | 1 | 0.22
packaging_cost_per_order | float64 | 0 | 1 | 7.0
night_store_cost_per_store_per_night_inr | float64 | 0 | 1 | 2300.0
notes | str | 0 | 1 | Net revenue = 22% of (GMV - discount) + delivery fee. Night store cost applies to night-enabled stores for every night (00:00-04:00 IST) since launch, spread over that store-night's orders.

## customers.csv

Field | Type | Missing | Unique | Range or values
---|---|---:|---:|---
customer_id | str | 0 | 42000 |
city | str | 0 | 4 | Bengaluru, Mumbai, Gurugram, Hyderabad
signup_date | str | 0 | 400 | 2025-06-30 to 2026-08-03

## experiment_assignment.csv

Field | Type | Missing | Unique | Range or values
---|---|---:|---:|---
customer_id | str | 0 | 42000 |
experiment_group | str | 0 | 2 | control, free_delivery
assigned_at | str | 0 | 1 | 2026-09-28

## orders.csv

Field | Type | Missing | Unique | Range or values
---|---|---:|---:|---
order_id | str | 0 | 336547 |
customer_id | str | 0 | 40403 |
store_id | str | 0 | 28 |
rider_id | str | 0 | 240 |
city | str | 0 | 13 | Gurugram, mumbai, Bengaluru, bengaluru , Mumbai, Hyderabad, Bangalore, Bombay, Gurgaon, Hyd, hyderabad , gurugram, BLR
created_at | str | 0 | 333070 | Mixed app local and legacy UTC. See audit for IST dates.
source_system | str | 0 | 2 | legacy_pos, app
status | str | 0 | 3 | DELIVERED, REFUNDED, CANCELLED
gmv | float64 | 0 | 105242 | -3166.67 to 4088.4
discount | float64 | 0 | 5120 | 0.0 to 75.0
delivery_fee | float64 | 0 | 3 | 15.0, 25.0, 0.0
promo_code | str | 280899 | 2 | SAVE15, NIGHT15
promised_minutes | int64 | 0 | 2 | 10, 15
delivered_minutes | float64 | 18921 | 24 | 13.0, 9.0, 10.0, 7.0, 6.0, 8.0, 15.0, 12.0, 11.0, 4.0, 5.0, 17.0, 14.0, 21.0, 19.0, 18.0, 16.0, 20.0, 22.0, 25.0, 23.0, 24.0, 26.0, 27.0
is_test | bool | 0 | 2 | False, True

## riders.csv

Field | Type | Missing | Unique | Range or values
---|---|---:|---:|---
rider_id | str | 0 | 240 |
city | str | 0 | 4 | Bengaluru, Mumbai, Gurugram, Hyderabad

## stores.csv

Field | Type | Missing | Unique | Range or values
---|---|---:|---:|---
store_id | str | 0 | 28 |
city | str | 0 | 4 | Bengaluru, Mumbai, Gurugram, Hyderabad
night_enabled | bool | 0 | 2 | True, False
