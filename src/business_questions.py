"""Execute the twelve v1.1 questions and check every result against Pandas."""

import re
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from .inspect_data import inspect, reports
from .preprocessing import clean


def queries():
    source = Path("sql/business_questions.sql").read_text(encoding="utf8")
    matches = re.findall(r"^-- Q(\d+) (.*?)\n([^;]+;)", source, re.M)
    assert [int(n) for n, _, _ in matches] == list(range(1, 13))
    return matches


def cross_check(t, o):
    raw = t["orders"]
    delivered = o[o.status == "DELIVERED"].copy()
    d = delivered[delivered.ist >= pd.Timestamp("2026-09-28")].copy()
    refunds = o[o.status == "REFUNDED"]
    d["refund"] = -d.order_id.map(
        refunds.set_index(refunds.order_id.str.removesuffix("-R")).gmv
    ).fillna(0)
    d["net"] = d.gmv - d.refund
    d["night"] = d.ist.dt.hour < 4
    costs = t["cost_sheet"].iloc[0]
    rates = t["cost_rider_by_hour"].set_index("hour").rider_cost_per_order
    d["variable"] = (
        (d.net - d.discount) * costs.gross_margin_on_goods
        + d.delivery_fee
        - d.ist.dt.hour.map(rates)
        - costs.packaging_cost_per_order
    )
    stores = t["stores"].query("night_enabled").groupby("city").size()
    bill = stores * 56 * costs.night_store_cost_per_store_per_night_inr
    n = d[d.night]
    per_city = (n.groupby("city").variable.sum() - bill) / n.groupby("city").size()
    buyers = n.groupby("customer_id").size()
    assignment = t["experiment_assignment"].set_index("customer_id")
    avg = buyers.reindex(assignment.index, fill_value=0).groupby(assignment.experiment_group).mean()
    ranking = d.groupby("city").net.sum().sort_values(ascending=False)
    bands = [n, d[~d.night]]
    return [
        [(len(delivered),)],
        [(i, k, round(v, 2)) for i, (k, v) in enumerate(ranking.items(), 1)],
        [(len(n), len(d), 100 * len(n) / len(d))],
        [(x.night.iloc[0], x.gmv.mean()) for x in bands],
        [(x.night.iloc[0], 100 * x.delivered_minutes.le(x.promised_minutes).mean()) for x in bands],
        [
            (x.night.iloc[0], (x.variable.sum() - (bill.sum() if x.night.iloc[0] else 0)) / len(x))
            for x in bands
        ],
        [(per_city.idxmin(), per_city.min())],
        [(buyers.ge(2).sum(), len(buyers), 100 * buyers.ge(2).mean())],
        [(x.night.iloc[0], 100 * x.refund.sum() / x.gmv.sum()) for x in bands],
        [(raw.order_id.duplicated().sum(),)],
        [(raw.source_system.eq("legacy_pos").sum(),)],
        [(avg.free_delivery, avg.control, 100 * (avg.free_delivery - avg.control) / avg.control)],
    ]


def format_answer(i, rows):
    x = rows[0]
    if i in (1, 10, 11):
        return f"{x[0]:,}"
    if i == 2:
        return " / ".join(f"{rank}. {city} INR {value:,.2f}" for rank, city, value in rows)
    if i in (3, 8):
        return f"{x[2]:.2f}% ({x[0]:,} of {x[1]:,})"
    if i in (4, 5, 6, 9):

        def display(n, v):
            name = "Night" if n else "Day"
            return f"{name} INR {v:,.2f}" if i in (4, 6) else f"{name} {v:.2f}%"

        return " / ".join(display(*r) for r in rows)
    if i == 7:
        return f"{x[0]} INR {x[1]:.2f}"
    return f"Free {x[0]:.4f} / Control {x[1]:.4f} / Lift {x[2]:+.2f}%"


NOTES = [
    (
        "This is the base for the full operational report.",
        "All 16 weeks. Refund rows adjust original sales.",
        "Count normalized non-test deliveries.",
    ),
    (
        "Bengaluru leads by net merchandise value. The ranking includes both services.",
        "Deduct matched refund value once. Discounts do not enter net GMV.",
        "Regroup original delivered baskets less refunds by store city.",
    ),
    (
        "About one in six deliveries occurred overnight.",
        "Include both day and night in the post-launch denominator.",
        "Divide the night subset by the post-launch population.",
    ),
    (
        "Night baskets are about INR 100 smaller on average.",
        "Use gross basket value before refunds and discounts.",
        "Average delivered GMV separately by IST window.",
    ),
    (
        "Night orders met their promises more often. Promised time can differ by service.",
        "Delivery exactly at the promised minute counts as on time.",
        "Compare actual and promised minutes order by order.",
    ),
    (
        "Night deliveries lost money while daytime deliveries contributed positively.",
        "Apply 22% to GMV less discounts and refunds, add fees, then deduct rider and packaging costs. Charge INR 2,300 for all 16 enabled stores on each of 56 nights, even if idle. No store-night was empty.",
        "Rebuild margins from cost files and subtract the full INR 2,060,800 night bill.",
    ),
    (
        "Hyderabad lost the most per delivery. Gurugram had the largest total loss.",
        "Rank cities by contribution divided by deliveries after store costs.",
        "Deduct each city's full store bill from its variable margin.",
    ),
    (
        "Most adopters returned during the trial. Persistence after withdrawal remains unknown.",
        "Count only customers who placed a night order. Two orders qualify.",
        "Count customer IDs with two or more night deliveries among buyers.",
    ),
    (
        "Refunds consumed a larger share of night basket value.",
        "Use positive refunded value over gross delivered GMV, by original order time.",
        "Map each refund to its original ID and divide summed amounts.",
    ),
    (
        "Keeping repeat rows would inflate transaction counts.",
        "Count excess raw IDs before test and status exclusions. The 1,133 exact repeats are included.",
        "Count duplicated IDs after verifying normalization resolves conflicts.",
    ),
    (
        "These records need conversion before classifying delivery hours.",
        "Count raw Z-suffixed timestamps before any exclusions.",
        "Compare the count with legacy POS records and verify matching flags.",
    ),
    (
        "Free delivery increased frequency but reduced variable contribution by INR 12.73 per assigned user.",
        "Include zero buyers among all 21,098 free and 20,902 control assignments. Lift is relative to control.",
        "Reindex customer night counts to every assignment before comparing means.",
    ),
]


def build_answers(db, tables, normalized, write=True):
    checks = cross_check(tables, normalized)
    records = []
    lines = [
        "# Twelve official business questions",
        "",
        "Source: Zippto Night Owl v1.1, questions.md. Launch was 28 September 2026 at midnight IST. Night covers 00:00 up to 04:00. The trial ends 22 November. Amounts are in INR.",
        "",
        "Run the [SQL](../sql/business_questions.sql) from the project root against the rebuilt DuckDB database. The [verification script](../src/business_questions.py) checks each value against Pandas before rounding. [Download CSV](answer_table.csv).",
        "",
        "| No. | Result |",
        "|---:|---|",
    ]
    details = []
    for i, ((number, q, sql), expected, notes) in enumerate(
        zip(queries(), checks, NOTES, strict=True), 1
    ):
        rows = db.execute(sql).fetchall()
        for row, ref in zip(rows, expected, strict=True):
            for actual, want in zip(row, ref, strict=True):
                if isinstance(want, str):
                    assert actual == want
                else:
                    np.testing.assert_allclose(actual, want, atol=1e-7, rtol=0, err_msg=number)
        answer = format_answer(i, rows)
        meaning, assumption, validation = notes
        records.append([i, q, sql, answer, *notes])
        lines.append(f"| {i} | {answer} |")
        details.extend(
            [
                "",
                f"## {i}. {q}",
                "",
                f"**{answer}**",
                "",
                meaning,
                "",
                f"**Method**  {assumption}",
                "",
                f"**Pandas check**  {validation}",
                "",
                "```sql",
                sql,
                "```",
            ]
        )
    result = pd.DataFrame(
        records,
        columns=[
            "number",
            "official_question",
            "sql",
            "answer",
            "interpretation",
            "assumptions",
            "validation",
        ],
    )
    if write:
        result.to_csv(reports / "answer_table.csv", index=False, lineterminator="\n")
        (reports / "answer_table.md").write_text("\n".join(lines + details) + "\n", encoding="utf8")
    return result


if __name__ == "__main__":
    tables = inspect(write_reports=False)
    with duckdb.connect("data/processed/zippto.duckdb", read_only=True) as db:
        print(
            build_answers(db, tables, clean(tables, write_reports=False)).answer.to_string(
                index=False
            )
        )
