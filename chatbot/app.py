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
    if k == "decision":
        label += " — " + (
            "review losses before expanding" if rows[0][0] < 0 else "preserve positive contribution"
        )
    return question, mode, sql, rows, label


if __name__ == "__main__":
    while q := input("Ask Zippto (blank to quit) > "):
        try:
            print(*answer(q), sep="\n")
        except ValueError as error:
            print(error)
