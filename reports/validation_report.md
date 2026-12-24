# Validation record

Run `python -m pytest -q` to verify the exported figures, seven review notebooks, forecast inputs and offline SQL assistant. [GitHub Actions](https://github.com/pandu162-ai/zippto-night-owl-analytics/actions/workflows/tests.yml) runs public checks on each push. Four database tests and one detailed export test require the authorized local build.

After rebuilding, run `python validate.py` to compare city orders, revenue and contribution with a Pandas reconstruction from raw records. The same command checks daily history and reconciles daily city forecasts with overall and weekly totals. It leaves the published results untouched.

The delivered fact contains 316,981 distinct IDs. All 10,005 refund adjustments link to deliveries. All 896 enabled store-nights carry INR 2,300 each. There were no empty store-nights. An independent Pandas rebuild matched four SQL city totals and the combined loss of INR 714,893.05.

Assignment checks include 33,032 customers with no night delivery. The frequency difference of 0.0966 is inside both the Welch and bootstrap intervals. Forecasts reconcile across cities. Question 5 confirms that deliveries meeting the individual promise count as on time.

The [M3 checks](../tests/test_questions.py) verify the published SQL and numbers. The private test recomputes all 12 results with DuckDB and Pandas. Both use the same cleaned orders. Questions 10 and 11 inspect raw rows. Question 6 charges every enabled store for all 56 nights, including any nights with zero orders.

Seven deterministic query paths returned aggregate results. Guard tests rejected noncatalog SQL. Selecting Night in the public report returned 29,343 orders and a loss of INR 714,893.05. Local Ollama generation was not verified.

## Additional checks

[Two-proportion tests](proportion_checks.csv) give two-sided p-values of 0.377 for conversion and 0.000389 for repeat. The independent [Welch test fixture](../tests/test_assignment.py) checks the implementation against SciPy. Forecast tests recalculate four rolling holdouts for each city and model, limiting each fit to earlier observations.

[Daytime activity](daytime_comparison.csv) is customer-weighted. Pre-launch weekly averages for future night buyers moved from 0.431 to 0.432 across the two four-week blocks. Other users averaged 0.425 in both blocks. Baseline similarity cannot eliminate selection bias. [Retention by group](customer_habit_analysis.csv) uses customers with a pre-launch daytime order as the denominator.

The [chatbot evaluation](chatbot_evaluation.md) reports seven offline cases. Mock API responses check approved SQL and fallback behaviour without asserting live model accuracy.
