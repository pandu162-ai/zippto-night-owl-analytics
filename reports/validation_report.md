# Validation record

All 18 local tests passed. Three tests reconcile published totals, trial populations and city forecasts without the source archive. Tests that require the private database or full exports are skipped in public builds.

The delivered fact contains 316,981 distinct IDs. All 10,005 refund adjustments link to deliveries. All 896 enabled store-nights carry INR 2,300 each. There were no empty store-nights. An independent Pandas rebuild matched four SQL city totals and the combined loss of INR 714,893.05.

Assignment checks include 33,032 customers with no night delivery. The frequency difference of 0.0966 is inside both the Welch and bootstrap intervals. Forecasts reconcile across cities. The on-time indicator is provisional pending confirmation of the individual promise convention.

Seven deterministic query paths returned aggregate results. Guard tests rejected noncatalog SQL. Selecting Night in the public report returned 29,343 orders and a loss of INR 714,893.05. Local Ollama generation was not verified.
