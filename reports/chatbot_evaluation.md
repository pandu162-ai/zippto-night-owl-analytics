# Ask the data | Evaluation

Run `python -m chatbot.evaluate` from the project root. The seven examples below use deterministic fallback with the local model disabled. The check verifies the expected query, mode and result size. Values come from the published aggregates.

The optional Ollama integration is tested with simulated API responses only. Live model accuracy has not been measured. The assistant supports seven reviewed queries. The first forecast week is relative to the end of the study.

## 1. Which city has the highest night contribution margin?

Bengaluru had the highest total night contribution at INR -47,252.86.

**Passed** · Deterministic fallback · 1 result row(s)

```sql
SELECT city, cm FROM cities ORDER BY cm DESC LIMIT 1
```

## 2. Which city is losing the most money?

Gurugram had the lowest total night contribution at INR -280,221.90.

**Passed** · Deterministic fallback · 1 result row(s)

```sql
SELECT city, cm FROM cities ORDER BY cm ASC LIMIT 1
```

## 3. Is free delivery profitable?

Free delivery changed variable contribution by INR -12.73 per assigned user (95% interval -14.35 to -11.12). This excludes shared store costs.

**Passed** · Deterministic fallback · 1 result row(s)

```sql
SELECT treatment, control, difference, low, high FROM effects WHERE metric = 'incremental'
```

## 4. Which hours generate the highest losses?

The hour starting at 00:00 IST had the lowest contribution (INR -296,821.37). Avoidable costs determine whether closing saves money.

**Passed** · Deterministic fallback · 4 result row(s)

```sql
SELECT hr, cm FROM hours ORDER BY cm ASC LIMIT 4
```

## 5. What is the expected night demand next week?

The first forecast week starts 2026-11-23. Expect 3,567 night deliveries (approximate 95% range 3,380 to 3,631) if service stays unchanged.

**Passed** · Deterministic fallback · 1 result row(s)

```sql
SELECT week, forecast, low, high FROM demand WHERE city = 'Overall' ORDER BY week LIMIT 1
```

## 6. Do night customers purchase more during the day?

Among night buyers, daytime orders per user changed by -0.042 in control and +0.011 with free delivery. Customers chose whether to adopt, so these changes cannot establish causality.

**Passed** · Deterministic fallback · 4 result row(s)

```sql
SELECT conversion, experiment_group, pre, post FROM habits
```

## 7. Should Zippto continue midnight delivery?

Night contribution after store costs was INR -714,893.05. Test a smaller paid pilot before expanding.

**Passed** · Deterministic fallback · 1 result row(s)

```sql
SELECT SUM(cm) AS total_cm FROM cities
```
