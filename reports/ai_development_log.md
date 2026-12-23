# Development log

The assignment requested inspection before schema design. Used Python to inspect seven archive members and profile statuses, keys, timestamps and promotions. The supplied cost schedule defines revenue, hourly rider fees and nightly overhead.

## QA
- Identified test-only orphans after an initial assertion failure. Required successful joins for all real records.
- Reconciled independent Pandas results to DuckDB after normalizing source types.
- Scoped pytest discovery to tests/ after it also collected the downloaded SciPy distribution's own tests.
- Reviewed rendered PDF pages and tested aggregate-only SQL catalog responses.
