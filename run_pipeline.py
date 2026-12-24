from pathlib import Path

import numpy as np
import pandas as pd

from src.inspect_data import inspect, reports
from src.preprocessing import clean


def main():
    tables = inspect()
    normalized = clean(tables)
    import duckdb

    Path("data/processed").mkdir(exist_ok=True)
    db = duckdb.connect("data/processed/zippto.duckdb")
    db.execute("SET threads=3")

    def register(name, frame):
        db.register(name, frame.astype({k: object for k in frame.select_dtypes(include="string")}))

    register("normalized", normalized)
    for alias, name in [
        ("assignments", "experiment_assignment"),
        ("rates", "cost_rider_by_hour"),
        ("costs", "cost_sheet"),
        ("customers", "customers"),
    ]:
        register(alias, tables[name])
    for file in ["data_cleaning", "unit_economics", "experiment_analysis"]:
        db.execute(Path("sql", file + ".sql").read_text())
    f = db.table("fact").df()
    u = db.table("users").df()
    assert f.order_id.is_unique and len(f) == normalized.status.eq("DELIVERED").sum()
    assert len(u) == len(tables["experiment_assignment"])
    cost = tables["cost_sheet"].iloc[0]
    night = f[f.night]
    stores = tables["stores"].query("night_enabled").store_id
    launch = pd.Timestamp(tables["experiment_assignment"].assigned_at.unique().item())
    dates = pd.date_range(launch, periods=56)
    grid = pd.MultiIndex.from_product([stores, dates], names=["store_id", "service_date"])
    counts = night.groupby(["store_id", "service_date"]).size().reindex(grid, fill_value=0)
    print("empty nights", counts.eq(0).sum(), "orders", len(night), flush=True)
    counts.to_csv(reports / "store_nights.csv")
    assert counts.sum() == len(night) and counts.min() > 0
    assert f.week_no.between(-7, 8).all()
    expected = (
        (f.gmv - f.discount - f.refunds) * cost.gross_margin_on_goods
        + f.delivery_fee
        - f.hr.map(tables["cost_rider_by_hour"].set_index("hour").rider_cost_per_order)
        - cost.packaging_cost_per_order
    )
    np.testing.assert_allclose(expected, f.variable_cm, atol=1e-8)
    np.testing.assert_allclose(
        night.groupby(["store_id", "service_date"]).fixed_cost.sum(),
        cost.night_store_cost_per_store_per_night_inr,
    )
    np.testing.assert_allclose(
        f.cm.sum(), expected.sum() - len(grid) * cost.night_store_cost_per_store_per_night_inr
    )
    np.testing.assert_allclose(u.margin.sum(), night.cm.sum())
    assert u.orders.sum() == len(night)
    f["band"] = np.where(f.night, "Night", "Day")
    f["phase"] = np.where(f.week_no > 0, "Post", "Pre")
    for name, keys in dict(
        unit_economics="phase band",
        city_profitability="city",
        hourly_profitability="hr",
        store_profitability="city store_id",
        weekly="week_no band",
        arms="experiment_group",
        heatmap="city hr",
        dashboard="service_date week_no city store_id hr band experiment_group",
    ).items():
        g = (f if name in ["unit_economics", "dashboard", "weekly"] else night).groupby(
            keys.split()
        )
        a = g[
            "gmv discount refunds delivery_fee revenue rider packaging fixed_cost variable_cm cm on_time".split()
        ].sum()
        a["orders"] = g.size()
        a["cm_per_order"] = a.cm / a.orders
        a["margin_pct"] = 100 * a.cm / a.revenue.replace(0, np.nan)
        a["break_even_orders"] = np.ceil(
            a.fixed_cost * a.orders / a.variable_cm.where(a.variable_cm > 0)
        )
        a.to_csv(reports / (name + ".csv"))
        if name in ["city_profitability", "hourly_profitability", "arms"]:
            print(
                a[["orders", "variable_cm", "fixed_cost", "cm", "cm_per_order"]].to_string(),
                flush=True,
            )
    from src.business_questions import build_answers

    build_answers(db, tables, normalized)
    db.close()
    from src.analysis import analyze

    analyze(f, u)
    from src.experiment_checks import export_checks

    export_checks()
    from src.forecast import forecast

    forecast(night)
    from src.export_dashboard_data import export

    export()


if __name__ == "__main__":
    main()
