"""Reconcile saved results against source data without updating the evidence."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.inspect_data import inspect
from src.preprocessing import clean


def verify():
    t = inspect(write_reports=False)
    costs = t["cost_sheet"].iloc[0]
    o = clean(t, write_reports=False)
    r = o[o.status == "REFUNDED"]
    d = o[o.status == "DELIVERED"].copy()
    d["service_date"] = d.ist.dt.normalize()
    d["hr"] = d.ist.dt.hour
    d["experiment_group"] = d.customer_id.map(
        t["experiment_assignment"].set_index("customer_id").experiment_group
    )
    d["week_no"] = (
        (
            d.service_date - pd.Timestamp(t["experiment_assignment"].assigned_at.unique().item())
        ).dt.days
        // 7
    ) + 1
    d["refunds"] = -d.order_id.map(r.set_index(r.order_id.str[:-2]).gmv).fillna(0)
    d["revenue"] = (d.gmv - d.discount - d.refunds) * costs.gross_margin_on_goods + d.delivery_fee
    d["variable_cm"] = (
        d.revenue
        - costs.packaging_cost_per_order
        - d.hr.map(t["cost_rider_by_hour"].set_index("hour").rider_cost_per_order)
    )
    n = d[d.hr < 4].copy()
    n["cm"] = n.variable_cm - costs.night_store_cost_per_store_per_night_inr / n.groupby(
        ["store_id", "service_date"]
    ).gmv.transform("size")

    reports = Path("reports")
    saved = pd.read_csv(reports / "city_profitability.csv", index_col="city").sort_index()
    actual = n.groupby("city").agg(
        orders=("cm", "size"),
        cm=("cm", "sum"),
        variable_cm=("variable_cm", "sum"),
        revenue=("revenue", "sum"),
    )
    pd.testing.assert_frame_equal(
        actual, saved[actual.columns], check_dtype=False, rtol=0, atol=0.01
    )
    history = pd.read_csv(reports / "history.csv", index_col="service_date", parse_dates=True)
    daily = n.groupby(["service_date", "city"]).size().unstack(fill_value=0)
    pd.testing.assert_frame_equal(daily, history, check_names=False, check_dtype=False)
    points = pd.read_csv(reports / "demand_forecast.csv", parse_dates=["date"])
    start = history.index.max() + pd.Timedelta(days=1)
    dates = pd.date_range(start, periods=28)
    wide = points.pivot(index="date", columns="city", values="forecast")
    assert wide.index.equals(dates)
    total = wide.pop("Overall")
    pd.testing.assert_index_equal(wide.columns, history.columns, check_names=False)
    assert wide.notna().all().all()
    np.testing.assert_allclose(total, wide.sum(axis=1))
    points["week"] = start + pd.to_timedelta((points.date - start).dt.days // 7 * 7, unit="D")
    weekly = pd.read_csv(reports / "forecast_weekly.csv", parse_dates=["week"])
    pd.testing.assert_series_equal(
        points.groupby(["city", "week"]).forecast.sum(),
        weekly.set_index(["city", "week"]).forecast.sort_index(),
    )
    print(
        f"City economics, daily history and forecast totals agree. Night contribution INR {n.cm.sum():,.2f}"
    )
    return n


if __name__ == "__main__":
    verify()
