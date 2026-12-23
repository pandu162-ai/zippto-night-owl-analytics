"""Build connector extracts with human-readable labels and additive measures."""

from pathlib import Path

import numpy as np
import pandas as pd

base = Path("looker_studio/datasets")


def read(name):
    return pd.read_csv(base / (name + ".csv"))


def build():
    d = read("dashboard").drop(columns=["cm_per_order", "margin_pct", "break_even_orders"])
    d["hr"] = d.hr.map(lambda h: f"{h:02d}:00 - {h + 1:02d}:00")
    d["week_no"] = d.week_no.map(lambda w: f"Trial {w}" if w > 0 else f"Baseline {8 + w}")
    d["experiment_group"] = d.experiment_group.map(
        {"control": "Control", "free_delivery": "Free delivery"}
    )
    d.columns = [
        "Service date",
        "Week",
        "City",
        "Store",
        "Hour IST",
        "Service",
        "Assignment",
        "GMV",
        "Discounts",
        "Refunds",
        "Delivery fees",
        "Net revenue",
        "Rider cost",
        "Packaging",
        "Store cost",
        "Before store costs",
        "Contribution",
        "On time",
        "Orders",
    ]
    d = d[
        [
            "City",
            "Orders",
            "Contribution",
            "Net revenue",
            "GMV",
            "Service date",
            "Week",
            "Store",
            "Hour IST",
            "Service",
            "Assignment",
            "Discounts",
            "Refunds",
            "Delivery fees",
            "Rider cost",
            "Packaging",
            "Store cost",
            "Before store costs",
            "On time",
        ]
    ]
    assert not d.isna().any().any()
    d.to_csv(base / "Zippto Operations.csv", index=False, float_format="%.10f")
    d = pd.read_csv(base / "Zippto Operations.csv")
    n = d[d.Service == "Night"]
    assert d.Orders.sum() == 316981 and n.Orders.sum() == 29343 and n["On time"].sum() == 23566
    np.testing.assert_allclose(
        n.groupby("City").Contribution.sum(),
        read("city_profitability").set_index("city").cm.sort_index(),
        atol=0.001,
    )
    assert (len(d) + 1) * len(d.columns) < 10000000
    print(d.shape, n.Contribution.sum(), n.GMV.sum(), n["Net revenue"].sum())
    h = (
        read("history")
        .melt(id_vars="service_date", var_name="City", value_name="Actual")
        .rename(columns={"service_date": "Date"})
    )
    p = read("demand_forecast").query("city != 'Overall'").drop(columns="model")
    p.columns = ["Date", "City", "Forecast", "Lower bound", "Upper bound"]
    series = pd.concat([h, p], ignore_index=True).sort_values(["City", "Date"])
    assert len(series) == 336 and series.Actual.sum() == 29343
    assert round(series.Forecast.sum()) == 14269
    series.to_csv(base / "Zippto Demand.csv", index=False)
    print("City forecast and history checked")


if __name__ == "__main__":
    build()
