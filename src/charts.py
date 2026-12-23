from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .inspect_data import reports


def charts():
    out = Path("assets/charts")
    out.mkdir(parents=True, exist_ok=True)

    def read(file):
        return pd.read_csv(reports / (file + ".csv"))

    def save(name, title):
        plt.title(title, loc="left", pad=15, weight="bold", color="#102343")
        plt.tight_layout()
        plt.savefig(out / (name + ".png"), dpi=160)
        plt.close()

    blue, red, green = "#5366DF", "#D14B61", "#118467"
    plt.rcParams.update(
        {
            "figure.figsize": (8, 3.3),
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "font.size": 10,
        }
    )
    c = read("city_profitability")
    s = c.sum(numeric_only=True)
    v = [s.revenue, -s.rider, -s.packaging, -s.fixed_cost, s.cm]
    plt.bar(
        ["Revenue", "Riders", "Packaging", "Stores", "Contribution"],
        [x / 1e5 for x in v],
        bottom=[0, s.revenue / 1e5, (s.revenue - s.rider) / 1e5, s.variable_cm / 1e5, 0],
        color=[blue, red, red, red, red],
    )
    plt.axhline(0, color="black", lw=0.6)
    save("bridge", "Where the revenue went   /   INR lakh")
    for key, title in [
        ("cm", "Contribution after store costs   /   INR lakh"),
        ("break_even_orders", "Required volume at current mix   /   orders"),
    ]:
        if key == "cm":
            plt.barh(c.city, c.cm / 1e5, color=red)
        else:
            plt.barh(c.city, c[key], color="#C9D3F5", label="Break-even")
            plt.barh(c.city, c.orders, color=blue, label="Actual")
            plt.legend()
        save(key, title)
    plt.bar(
        ["Riders", "Packaging", "Stores"], s[["rider", "packaging", "fixed_cost"]] / 1e5, color=blue
    )
    save("costs", "Operating costs   /   INR lakh")
    h = read("heatmap").pivot(index="city", columns="hr", values="cm") / 1000
    plt.imshow(-h, cmap="Reds", aspect="auto")
    plt.xticks(range(4), ["00", "01", "02", "03"])
    plt.yticks(range(4), h.index)
    for i in range(4):
        for j in range(4):
            plt.text(
                j,
                i,
                f"{h.iloc[i, j]:.1f}",
                ha="center",
                color="white" if -h.iloc[i, j] > -h.min().min() * 0.55 else "black",
            )
    save("heat", "Allocated contribution by start hour   /   INR thousands")
    w = read("weekly").query("band=='Night'")
    plt.bar(w.week_no, w.cm / 1000, color=red)
    save("weekly", "Night contribution by trial week   /   INR thousands")
    for group, d in read("day_trends").groupby("adopted"):
        plt.plot(
            d.week_no, d.iloc[:, -1], marker=".", label="Adopters" if group else "Non-adopters"
        )
    plt.axvline(0.5, ls=":", color=blue)
    plt.legend()
    save("habit", "Day orders per assigned user   /   launch after week 0")
    x = read("history").iloc[:, 1:].sum(axis=1)
    y = read("demand_forecast").query("city=='Overall'")
    plt.plot(range(56), x, color=blue, label="Observed")
    plt.plot(range(56, 84), y.forecast, color=green, label="Forecast")
    plt.fill_between(range(56, 84), y.low, y.high, color=green, alpha=0.17)
    plt.legend()
    save("forecast", "Night orders by day since launch   /   approximate 95% range")
