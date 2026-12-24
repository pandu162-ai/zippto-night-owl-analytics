"""Supplementary checks that require only published aggregates."""

import numpy as np
import pandas as pd
from scipy.stats import norm

from .inspect_data import reports


def checks():
    trial = pd.read_csv(reports / "experiment_results.csv").set_index("metric")
    results = []
    for metric in ("conversion", "repeat"):
        r = trial.loc[metric]
        nt, nc = int(r.n_t), int(r.n_c)
        a, b = round(nt * r.treatment), round(nc * r.control)
        pooled = (a + b) / (nt + nc)
        z = (a / nt - b / nc) / np.sqrt(pooled * (1 - pooled) * (1 / nt + 1 / nc))
        results.append([metric, a, nt, b, nc, z, 2 * norm.sf(abs(z))])
    return pd.DataFrame(
        results,
        columns=[
            "metric",
            "free_events",
            "free_users",
            "control_events",
            "control_users",
            "z",
            "p_two_sided",
        ],
    )


def daytime():
    groups = pd.read_csv(reports / "customer_habit_analysis.csv")
    trends = pd.read_csv(reports / "day_trends.csv").query("week_no <= 0")
    rows = []
    for adopted, g in groups.groupby("conversion"):
        history = trends[trends.adopted == adopted].sort_values("week_no")
        orders = history.day_orders_per_customer
        avgs = [
            np.average(g[k], weights=g.customers)
            for k in ["pre", "post", "change", "pre_revenue", "post_revenue", "pre_cm", "post_cm"]
        ]
        np.testing.assert_allclose(orders.sum(), avgs[0])
        rows.append(
            [adopted, g.customers.sum(), *avgs, orders.iloc[:4].mean(), orders.iloc[4:].mean()]
        )
    return pd.DataFrame(
        rows,
        columns=[
            "night_buyer",
            "users",
            "pre",
            "post",
            "change",
            "pre_revenue",
            "post_revenue",
            "pre_cm",
            "post_cm",
            "weekly_first_four_baseline",
            "weekly_last_four_baseline",
        ],
    )


def export_checks():
    checks().to_csv(reports / "proportion_checks.csv", index=False)
    daytime().to_csv(reports / "daytime_comparison.csv", index=False)


if __name__ == "__main__":
    export_checks()
