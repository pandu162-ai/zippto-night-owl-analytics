"""Graphical summaries for the report. Standalone PNGs pair each chart with aggregate evidence."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.transforms import Bbox


dest = Path("looker_studio/panels")
navy = "#0B142C"
fg = "#F5F8FF"
subdued = "#B2C4E1"
cyan = "#69BBFF"
purple = "#BEA3FF"
red = "#FF8291"
mint = "#58DDB1"


def load(s):
    return pd.read_csv("reports/" + s + ".csv")


def label(x, y, s, size=12, c=fg, b=False, align="left"):
    fig.text(
        x, y, s, fontsize=size, color=c, weight="bold" if b else "normal", ha=align, va="center"
    )


def start(i, title, detail, metrics, legend):
    global fig, ax
    fig = plt.figure(figsize=(14, 7.5), facecolor="white")
    fig.add_artist(
        plt.Rectangle((0, 0.565), 1, 0.435, color=navy, zorder=-5, transform=fig.transFigure)
    )
    label(0.033, 0.947, "Z I P P T O    /    NIGHT OWL      •      0" + str(i), 10, purple, True)
    label(0.033, 0.873, title, 19, fg, True)
    for k, (name, value, color) in enumerate(metrics):
        x = 0.033 + 0.185 * (k % 2)
        y = 0.779 - 0.115 * (k // 2)
        label(x, y, name, 10, subdued)
        label(x, y - 0.047, value, 17, color, True)
    label(0.455, 0.947, legend, 11, fg, True)
    ax = fig.add_axes([0.486, 0.643, 0.473, 0.245], facecolor=navy)
    ax.tick_params(colors=subdued, labelsize=10, length=0, pad=6)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#233453", lw=0.8)
    ax.set_axisbelow(True)
    label(0.04, 0.523, detail, 14, navy, True)
    label(
        0.958,
        0.523,
        {
            5: "FORECAST     /     23 NOV - 20 DEC 2026",
            6: "ALL RECORDS     /     03 AUG - 22 NOV 2026",
        }.get(i, "TRIAL     /     28 SEP - 22 NOV 2026"),
        10,
        "#526688",
        True,
        "right",
    )


def detail_table(headers, rows, note):
    """Lay out a compact evidence table in the lower half of the figure."""
    table_ax = fig.add_axes([0.035, 0.102, 0.93, 0.355])
    table_ax.axis("off")
    table = table_ax.table(
        cellText=rows, colLabels=headers, cellLoc="right", colLoc="right", bbox=[0, 0, 1, 1]
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11 if len(rows) > 5 else 12)
    for (row, col), cell in table.get_celld().items():
        cell.set_linewidth(0)
        cell.set_facecolor("#E4EBF7" if row == 0 else ("#F3F6FB" if row % 2 else "#FAFBFE"))
        cell.set_text_props(
            color=navy if row == 0 or col == 0 else "#304467",
            weight="bold" if row == 0 or col == 0 else "normal",
            ha="left" if col == 0 else "right",
        )
    label(0.04, 0.05, note, 11, "#445778")


def end(i, headers, rows, note):
    bounds = Bbox.from_extents(0, 7.5 * 0.565, 14, 7.5)
    if i < 7:
        fig.savefig(dest / f"Summary0{i}.png", dpi=120, bbox_inches=bounds)
    detail_table(headers, rows, note)
    fig.savefig(dest / f"Graph0{i}.png", dpi=150)
    plt.close(fig)


def economics(data, field):
    return [
        [
            r.city if field == "city" else f"{r.hr:02d}:00",
            f"{r.orders:,}",
            f"{r.on_time / r.orders:.1%}",
            f"{r.variable_cm:,.0f}",
            f"{r.fixed_cost:,.0f}",
            f"{r.cm:,.0f}",
            f"{r.cm_per_order:.2f}",
        ]
        for r in data.itertuples()
    ]


money = ["Orders", "On time", "Before cost", "Store cost", "Net CM", "CM / order"]
c = load("city_profitability").sort_values("cm")
s = c.sum(numeric_only=True)
w = load("weekly").query("band=='Night'")
start(
    1,
    "Night orders lost ₹24.36 each",
    "Orders and contribution by city",
    [
        ("Night deliveries", f"{s.orders:,.0f}", fg),
        ("Contribution", f"−₹{abs(s.cm) / 1e5:.2f} lakh", red),
        ("On time", f"{s.on_time / s.orders:.1%}", mint),
        ("Trial length", "8 weeks", cyan),
    ],
    "Weekly night contribution   /   ₹ thousands",
)
ax.bar(w.week_no, w.cm / 1000, color=red, width=0.59)
ax.set_ylim(-115, 0)
ax.set_xticks(range(1, 9), ["W" + str(i) for i in range(1, 9)])
for x, v in zip(w.week_no, w.cm / 1000):
    ax.text(x, v - 4, f"{v:.1f}", color=fg, ha="center", va="top", fontsize=10)
end(
    1,
    ["City", *money],
    economics(c.sort_values("cm", ascending=False), "city"),
    "Amounts in INR. Contribution margin (CM) deducts rider, packaging and allocated store costs from net revenue.",
)
hr = load("hourly_profitability")
start(
    2,
    "Store costs erased the margin",
    "Hourly economics  /  IST",
    [
        ("Net revenue", f"₹{s.revenue / 1e5:.2f} lakh", fg),
        ("Before store costs", f"₹{s.variable_cm / 1e5:.2f} lakh", mint),
        ("Store costs", f"₹{s.fixed_cost / 1e5:.2f} lakh", red),
        ("Break-even orders", f"{np.ceil(s.fixed_cost * s.orders / s.variable_cm):,.0f}", cyan),
    ],
    "Hourly contribution   /   ₹ thousands",
)
ax.bar(hr.hr - 0.18, hr.variable_cm / 1000, width=0.35, color=mint, label="Before store costs")
ax.bar(hr.hr + 0.18, hr.cm / 1000, width=0.35, color=red, label="After store costs")
ax.axhline(0, color=subdued, lw=0.7)
ax.set_xticks(range(4), ["00:00", "01:00", "02:00", "03:00"])
ax.legend(frameon=False, labelcolor=fg, fontsize=9, loc="upper right")
end(
    2,
    ["Hour IST", *money],
    economics(hr, "hr"),
    "Amounts in INR. Each hour contributes before store costs. Shorter hours save money only if the store cost falls.",
)
e = load("experiment_results").set_index("metric")
w = load("weekly_experiment_results").query("metric=='orders'")
start(
    3,
    "The fee waiver effect faded",
    "Experiment results  /  all assigned users",
    [
        ("Assigned users", "42,000", fg),
        ("Order frequency", f"{e.loc['orders', 'lift_pct']:+.1f}%", mint),
        ("Conversion change", f"{100 * e.loc['conversion', 'difference']:+.2f} pp", cyan),
        ("Variable CM per user", f"−₹{abs(e.loc['incremental', 'difference']):.2f}", red),
    ],
    "Night orders per 100 assigned users   /   weekly",
)
for offset, col, color, name in [
    (-0.18, "treatment", purple, "Fee waiver"),
    (0.18, "control", cyan, "Control"),
]:
    ax.bar(w.week + offset, w[col] * 100, color=color, width=0.34, label=name)
ax.set_xticks(range(1, 9), ["W" + str(i) for i in range(1, 9)])
ax.set_ylim(0, 15)
ax.legend(loc="upper right", ncol=2, frameon=False, labelcolor=fg, fontsize=10)
trial_rows = []
for key, name, scale in [
    ("conversion", "Conversion (%)", 100),
    ("orders", "Orders per user", 1),
    ("repeat", "Repeat (%)", 100),
    ("incremental", "Variable CM (INR)", 1),
    ("margin", "Net CM (INR)", 1),
]:
    row = e.loc[key]
    trial_rows.append(
        [
            name,
            *[f"{scale * row[x]:.3f}" for x in ["treatment", "control", "difference"]],
            f"{scale * row.low:.3f} to {scale * row.high:.3f}",
            "<0.001" if row.p < 0.001 else f"{row.p:.3f}",
        ]
    )
end(
    3,
    ["Measure", "Fee waiver", "Control", "Difference", "95% interval", "p-value"],
    trial_rows,
    "Differences are fee waiver minus control per assigned user. Rate differences are in percentage points.",
)
co = load("cohorts").query("cohort>0")
start(
    4,
    "Repeat by adoption week",
    "Customer cohorts  /  later cohorts had less time to repeat",
    [
        ("Night adopters", f"{co.customers.sum():,}", fg),
        ("Repeat rate", f"{np.average(co.repeat, weights=co.customers):.1%}", cyan),
        ("Day order effect", f"{e.loc['change', 'difference']:+.3f}", purple),
        ("Effect p-value", f"{e.loc['change', 'p']:.3f}", fg),
    ],
    "Repeat purchase rate by first night order week   /   %",
)
ax.bar(co.cohort, 100 * co.repeat, color=purple, width=0.59)
for x, v in zip(co.cohort, co.repeat * 100):
    ax.text(x, v + 3, f"{v:.0f}%", color=fg, ha="center", fontsize=10)
ax.set_ylim(0, 115)
ax.set_xticks(range(1, 9), ["W" + str(i) for i in range(1, 9)])
end(
    4,
    ["First night", "Buyers", "Repeat", "Day orders pre", "Day orders post", "Change"],
    [
        [
            f"Week {int(r.cohort)}",
            f"{r.customers:,}",
            f"{r.repeat:.1%}",
            f"{r.pre:.3f}",
            f"{r.post:.3f}",
            f"{r.change:+.3f}",
        ]
        for r in co.itertuples()
    ],
    "Day orders are averages per buyer over each eight-week period. Later adopters have less time to place a second night order.",
)
h = load("history").iloc[:, 1:].sum(axis=1)
f = load("demand_forecast").query("city=='Overall'")
city = (
    load("forecast_weekly")
    .query("city!='Overall'")
    .groupby("city")
    .forecast.sum()
    .sort_values(ascending=False)
)
start(
    5,
    f"{f.forecast.sum():,.0f} expected night orders",
    "Daily demand  /  23 Nov – 20 Dec 2026 forecast",
    [(k, f"{v:,.0f}", cyan) for k, v in city.items()],
    "Daily night orders   /   shaded 95% forecast interval",
)
ax.plot(range(56), h, color=cyan, lw=2, label="Observed")
ax.fill_between(range(56, 84), f.low, f.high, color=purple, alpha=0.23)
ax.plot(range(56, 84), f.forecast, color=purple, lw=2, label="Forecast")
ax.axvline(55.5, color=subdued, lw=1, ls="--")
ax.set_xticks(
    range(0, 84, 14), pd.date_range("2026-09-28", periods=6, freq="14D").strftime("%d %b")
)
ax.legend(loc="upper right", frameon=False, labelcolor=fg, ncol=2, fontsize=9)
plan = load("forecast_weekly").query("city=='Overall'")
end(
    5,
    ["Week starting", "Expected orders", "Lower 95%", "Upper 95%"],
    [
        [
            pd.Timestamp(r.week).strftime("%d %b %Y"),
            f"{r.forecast:,.1f}",
            f"{r.low:,.0f}",
            f"{r.high:,.0f}",
        ]
        for r in plan.itertuples()
    ],
    "The forecast repeats a weekday pattern at current prices and coverage. Weekly intervals use simulated weekly totals.",
)
q = load("data_quality_audit")
start(
    6,
    "From records to deliveries",
    "Audit findings  /  affected records",
    [
        ("Raw transactions", f"{q.original.max():,}", fg),
        ("Delivered orders", f"{q.final.max():,}", mint),
        ("Records removed", f"{q.original.max() - q.final.max():,}", red),
        ("Retained", f"{q.final.max() / q.original.max():.1%}", cyan),
    ],
    "Why 23,268 rows were excluded from the delivery count",
)
a = q.set_index("issue").loc[
    ["Refunds", "Cancellations", "Duplicate IDs", "Test records"], "affected"
]
ax.bar(range(4), a, color=[cyan, purple, red, mint], width=0.61)
ax.set_xticks(range(4), ["Refund rows", "Cancelled", "Duplicate IDs", "Test orders"])
ax.set_ylim(0, 12000)
for j, v in enumerate(a):
    ax.text(j, v + 400, f"{v:,}", color=fg, ha="center", fontsize=10)
remaining = q.original.max()
bridge = []
for key, action in [
    ("Duplicate IDs", "Keep one record"),
    ("Test records", "Exclude flagged tests"),
    ("Cancellations", "Exclude from deliveries"),
    ("Refunds", "Adjust original basket"),
]:
    remaining -= a[key]
    bridge.append([key, f"{a[key]:,}", f"{remaining:,}", action])
end(
    6,
    ["Processing step", "Rows removed", "Rows remaining", "Treatment"],
    bridge,
    "Exact repeats are included in duplicate IDs. Time-zone and city corrections preserve the number of rows.",
)
stores = load("store_profitability").sort_values(["cm", "store_id"], ascending=[False, True])
stores["gap"] = stores.break_even_orders - stores.orders
best = stores.sort_values("gap").iloc[0]
start(
    7,
    "Store performance",
    "Eight stores closest to break-even by order gap",
    [
        ("Night stores", str(len(stores)), fg),
        ("Profitable stores", str((stores.cm > 0).sum()), red),
        ("Smallest order gap", best.store_id, cyan),
        ("Extra orders needed", f"{best.gap:,.0f}", mint),
    ],
    "Night loss by city   /   INR thousands",
)
ax.set_position([0.53, 0.625, 0.43, 0.275])
ax.barh(c.city, -c.cm / 1000, color=red, height=0.55)
ax.set_xlim(0, 335)
ax.set_xticks([])
ax.grid(False)
for j, v in enumerate(-c.cm / 1000):
    ax.text(v + 6, j, f"{v:.1f}", va="center", color=fg, fontsize=10)
end(
    7,
    ["Store", "City", "Orders", "Net CM (INR)", "Break-even", "Extra orders"],
    [
        [
            r.store_id,
            r.city,
            f"{r.orders:,}",
            f"{r.cm:,.0f}",
            f"{r.break_even_orders:,.0f}",
            f"{r.gap:,.0f}",
        ]
        for r in stores.nsmallest(8, "gap").itertuples()
    ],
    "The order gap holds contribution per delivery before store costs constant. Reassess after changing delivery fees.",
)
