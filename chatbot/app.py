"""Local, aggregate-only assistant. Run with python -m chatbot.app."""

import json
import os
import threading
from urllib.request import Request, urlopen

import duckdb
import pandas as pd
import sqlglot

catalog = {
    "best": (
        "city_profitability",
        "SELECT city, cm FROM cities ORDER BY cm DESC LIMIT 1",
        "cities",
        "Highest city contribution in INR",
    ),
    "worst": (
        "city_profitability",
        "SELECT city, cm FROM cities ORDER BY cm ASC LIMIT 1",
        "cities",
        "Lowest city contribution in INR",
    ),
    "hour": (
        "hourly_profitability",
        "SELECT hr, cm FROM hours ORDER BY cm ASC LIMIT 4",
        "hours",
        "Hours from lowest contribution in INR, IST",
    ),
    "free": (
        "experiment_results",
        "SELECT treatment, control, difference, low, high FROM effects WHERE metric = 'incremental'",
        "effects",
        "Fee waiver effect on variable contribution per assigned customer in INR, with 95% bounds",
    ),
    "week": (
        "forecast_weekly",
        "SELECT week, forecast, low, high FROM demand WHERE city = 'Overall' ORDER BY week LIMIT 1",
        "demand",
        "Next forecast week in orders, with approximate bounds",
    ),
    "habit": (
        "customer_habit_analysis",
        "SELECT conversion, experiment_group, pre, post FROM habits",
        "habits",
        "Day orders per customer before and after launch. Adoption is observational",
    ),
    "decision": (
        "city_profitability",
        "SELECT SUM(cm) AS total_cm FROM cities",
        "cities",
        "Night contribution in INR after store costs",
    ),
}


def validate(sql):
    if sql not in [item[1] for item in catalog.values()]:
        raise ValueError("Outside reviewed catalog")
    assert len(sqlglot.parse(sql, read="duckdb")) == 1
    return sql


def choose(question):
    if os.getenv("OLLAMA_MODEL"):
        try:
            prompt = (
                "Return exactly one SQL string from this approved catalog for the question. "
                + str([(v[1], v[3]) for v in catalog.values()])
                + question
            )
            req = Request(
                "http://127.0.0.1:11434/api/generate",
                json.dumps(
                    dict(model=os.environ["OLLAMA_MODEL"], prompt=prompt, stream=False)
                ).encode(),
                {"Content-Type": "application/json"},
            )
            with urlopen(req, timeout=12) as response:
                query = validate(json.load(response)["response"].strip())
            return next(k for k, v in catalog.items() if v[1] == query), "Ollama"
        except (OSError, ValueError, KeyError, TypeError):
            pass
    for k, words in [
        ("hour", "hour"),
        ("week", "forecast|next week|demand"),
        ("free", "free|waiver"),
        ("habit", "habit|daytime|during the day"),
        ("decision", "continue|overall"),
        ("worst", "losing|lowest|worst"),
        ("best", "highest|best"),
    ]:
        if any(w in question.lower() for w in words.split("|")):
            return k, "Deterministic fallback"
    raise ValueError(
        "Ask about city rankings, hours, fee waiver, habits, demand or overall margin."
    )


def answer(question):
    k, mode = choose(question)
    file, sql, view, label = catalog[k]
    with duckdb.connect(
        config={"enable_external_access": "false", "threads": "1", "memory_limit": "128MB"}
    ) as db:
        frame = pd.read_csv("reports/" + file + ".csv")
        db.register(view, frame.astype({k: object for k in frame.select_dtypes(include="string")}))
        timer = threading.Timer(3, db.interrupt)
        timer.start()
        try:
            rows = db.execute(validate(sql)).fetchmany(20)
        finally:
            timer.cancel()
    if not rows:
        raise ValueError("No results in the selected aggregate.")
    return question, mode, sql, rows, explain(k, rows)


def explain(key, rows):
    """Use only the executed query output for the narrative."""
    row = rows[0]
    if key in ("best", "worst"):
        rank = "highest" if key == "best" else "lowest"
        return f"{row[0]} had the {rank} total night contribution at INR {row[1]:,.2f}."
    if key == "hour":
        return f"The hour starting at {row[0]:02d}:00 IST had the lowest contribution (INR {row[1]:,.2f}). Avoidable costs determine whether closing saves money."
    if key == "free":
        return f"Free delivery changed variable contribution by INR {row[2]:+.2f} per assigned user (95% interval {row[3]:.2f} to {row[4]:.2f}). This excludes shared store costs."
    if key == "week":
        return f"The first forecast week starts {row[0]}. Expect {row[1]:,.0f} night deliveries (approximate 95% range {row[2]:,.0f} to {row[3]:,.0f}) if service stays unchanged."
    if key == "habit":
        changes = {arm: post - pre for adopted, arm, pre, post in rows if adopted}
        return f"Among night buyers, daytime orders per user changed by {changes['control']:+.3f} in control and {changes['free_delivery']:+.3f} with free delivery. Customers chose whether to adopt, so these changes cannot establish causality."
    decision = (
        "Test a smaller paid pilot before expanding."
        if row[0] < 0
        else "Review store performance before expanding."
    )
    return f"Night contribution after store costs was INR {row[0]:,.2f}. {decision}"


if __name__ == "__main__":
    while q := input("Ask Zippto (blank to quit) > "):
        try:
            print(*answer(q), sep="\n")
        except ValueError as error:
            print(error)
