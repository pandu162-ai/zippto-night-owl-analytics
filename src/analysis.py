import numpy as np
import pandas as pd
from scipy import stats

from .inspect_data import reports


def compare(u, metric, den=None):
    values = []
    for group in ["free_delivery", "control"]:
        s = u.loc[u.experiment_group == group]
        x = s[metric].to_numpy(float)
        y = s[den].to_numpy(float) if den else np.ones(len(s))
        m = x.sum() / y.sum()
        influence = (x - m * y) / y.mean()
        values.append((m, len(x), influence.var(ddof=1) / len(x)))
    (a, n, v), (b, k, w) = values
    delta = a - b
    se = np.sqrt(v + w)
    df = (v + w) ** 2 / (v * v / (n - 1) + w * w / (k - 1))
    p = 2 * stats.t.sf(abs(delta / se), df)
    width = stats.t.ppf(0.975, df) * se
    return dict(
        metric=metric + ("_per_" + den if den else ""),
        treatment=a,
        control=b,
        n_t=n,
        n_c=k,
        difference=delta,
        lift_pct=100 * delta / b if b else None,
        p=p,
        low=delta - width,
        high=delta + width,
        significant=p < 0.05,
    )


def analyze(f, u):
    rng = np.random.default_rng(716)
    u["conversion"] = u.orders.gt(0)
    u["repeat"] = u.orders.ge(2)
    u["change"] = u.post - u.pre
    n = f[f.night]
    assert set(u.experiment_group) == {"control", "free_delivery"}
    tab = pd.crosstab(u.city, u.experiment_group)
    tab.to_csv(reports / "city_balance.csv")
    print(tab)
    print(n.groupby("experiment_group").delivery_fee.describe())
    checks = [
        ["SRM", stats.chisquare(tab.sum()).pvalue],
        ["city", stats.chi2_contingency(tab).pvalue],
    ]
    pd.DataFrame(checks, columns=["check", "p"]).to_csv(reports / "randomization.csv", index=False)
    results = [
        compare(u, k)
        for k in [
            "conversion",
            "orders",
            "repeat",
            "margin",
            "incremental",
            "pre",
            "post",
            "change",
        ]
    ]
    results.extend(compare(u, k, "orders") for k in ["basket", "margin"])
    weekly = []
    for w in range(1, 9):
        s = (
            n[n.week_no == w]
            .groupby("customer_id")
            .agg(orders=("gmv", "size"), margin=("cm", "sum"), basket=("gmv", "sum"))
        )
        z = u[["customer_id", "experiment_group"]].join(s, on="customer_id").fillna(0)
        z["conversion"] = z.orders.gt(0)
        for k in ["orders", "conversion", "margin", "basket"]:
            weekly.append(dict(week=w, **compare(z, k, "orders" if k == "basket" else None)))
        u[f"w{w}"] = z.orders
    u["late_minus_early"] = u[[f"w{i}" for i in range(5, 9)]].sum(axis=1) - u[
        [f"w{i}" for i in range(1, 5)]
    ].sum(axis=1)
    results.append(compare(u, "late_minus_early"))
    e = pd.DataFrame(results)
    print(e[["metric", "treatment", "control", "p", "low", "high"]].to_string())
    e.to_csv(reports / "experiment_results.csv", index=False)
    pd.DataFrame(weekly).to_csv(reports / "weekly_experiment_results.csv", index=False)
    boot = []
    for _, s in u.groupby("experiment_group", sort=True):
        x = s[["orders", "margin", "basket"]].to_numpy()
        b = np.array([x[rng.integers(len(x), size=len(x))].mean(axis=0) for i in range(500)])
        boot.append(np.column_stack([b[:, :2], b[:, 2] / b[:, 0]]))
    pd.DataFrame(
        np.quantile(boot[1] - boot[0], [0.025, 0.975], axis=0),
        columns=["frequency", "margin", "aov"],
    ).to_csv(reports / "bootstrap.csv", index=False)
    d = f[~f.night]
    for phase in ["Pre", "Post"]:
        for metric in ["revenue", "cm"]:
            u[phase + metric] = u.customer_id.map(
                d[d.phase == phase].groupby("customer_id")[metric].sum()
            ).fillna(0)
    u["retained"] = (u.post > 0).where(u.pre > 0)
    u["cohort"] = u.customer_id.map(n.groupby("customer_id").week_no.min()).fillna(0)
    for name, keys in [
        ("customer_habit_analysis", ["conversion", "experiment_group"]),
        ("cohorts", ["cohort"]),
    ]:
        u.groupby(keys).agg(
            customers=("pre", "size"),
            pre=("pre", "mean"),
            post=("post", "mean"),
            change=("change", "mean"),
            retention=("retained", "mean"),
            repeat=("repeat", "mean"),
            pre_revenue=("Prerevenue", "mean"),
            post_revenue=("Postrevenue", "mean"),
            pre_cm=("Precm", "mean"),
            post_cm=("Postcm", "mean"),
        ).to_csv(reports / (name + ".csv"))
    d.assign(adopted=d.customer_id.isin(n.customer_id)).groupby(["adopted", "week_no"]).size().div(
        u.groupby("conversion").size().rename_axis("adopted"), level="adopted"
    ).rename("day_orders_per_customer").to_csv(reports / "day_trends.csv")
