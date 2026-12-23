from pathlib import Path

import pandas as pd
import pypdfium2 as pdf
from PIL import Image
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

from .charts import charts

navy = "#112344"
indigo = "#514DC6"
ink = "#344764"
red = "#AE324F"
out = Path("reports")


def text(x, y, t, size=11, color=ink, bold=False):
    c.setFillColor(color)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    c.drawString(x, y, t)


def block(y, title, body):
    text(44, y, title, 14, navy, True)
    for i, line in enumerate(simpleSplit(body, "Helvetica", 11, 502)):
        text(44, y - 22 - 16 * i, line)
    assert y - 22 - 16 * i > 48


def start(title, section):
    c.setFillColor(navy)
    c.rect(0, 715, 595, 127, fill=1, stroke=0)
    c.setAuthor("Pandu Golla")
    c.setTitle("Zippto Night Owl | Delivery economics and demand")
    text(44, 801, "ZIPPTO   /   NIGHT OWL", 11, "#A8CCFF", True)
    text(430, 801, section, 9, "#C2CEFB", True)
    text(44, 754, title, 24, "#FFFFFF", True)
    text(44, 27, "Pandu Golla     /     Data Analyst (Gen AI)     /     Zippto Night Owl", 9)
    text(505, 27, f"{c.getPageNumber():02d}", 10, indigo, True)


def chart(name, y):
    c.drawImage("assets/charts/" + name + ".png", 40, y, width=515, height=212)


def page(title, section, a, b, detail):
    start(title, section)
    chart(a, 474)
    chart(b, 238)
    block(195, *detail)
    c.showPage()


def generate(report_only=False):
    global c
    charts()
    totals = pd.read_csv(out / "city_profitability.csv")
    assert abs(totals.cm.sum() + 714893.0512) < 0.01 and totals.orders.sum() == 29343
    from io import BytesIO

    c = Canvas(BytesIO() if report_only else str(out / "cfo_memo.pdf"), pagesize=(595, 842))
    start("CFO Decision Memo – Zippto Night Owl", "28 SEP – 22 NOV 2026")
    text(44, 682, "Prepared by Pandu Golla    /    Eight-week launch review", 10, indigo, True)
    block(
        646,
        "Modify the service and end the blanket fee waiver",
        "Keep a smaller paid pilot in Bengaluru and Mumbai. Test store consolidation in Gurugram and Hyderabad. Pause sites where avoidable overnight costs exceed the contribution at risk.",
    )
    for x, num, label in [
        (44, "29,343", "NIGHT DELIVERIES"),
        (218, "INR 714,893", "NET LOSS"),
        (392, "INR 24.36", "LOSS PER ORDER"),
    ]:
        text(x, 549, num, 20, red if x > 44 else navy, True)
        text(x, 530, label, 9, ink, True)
    block(
        488,
        "01    Store costs exceed the contribution from orders",
        "After riders and packaging, orders contributed INR 1.35 million. The 896 store-nights cost INR 2.06 million. At the same mix, break-even requires 44,929 orders, 53% above actual volume. Every week lost money.",
    )
    block(
        375,
        "02    Two cities account for 78% of the loss",
        "Gurugram lost INR 280,222 and Hyderabad INR 276,700. Mumbai lost INR 110,718 and Bengaluru INR 47,253. Midnight to 1 AM has the largest allocated loss, yet adds INR 563,983 before store costs. Closing that hour alone may leave the nightly bill unchanged.",
    )
    block(
        255,
        "03    More orders did not pay for free delivery",
        "Frequency rose 14.9%, while conversion moved just 0.35 percentage points (95% interval -0.43 to +1.14). Variable contribution fell INR 12.73 per assigned user (95% interval -14.35 to -11.12). The frequency advantage weakened in the second half.",
    )
    block(
        143,
        "Next review",
        "Track paid demand, delivery promises and avoidable costs by store for four weeks. Require positive site contribution before expansion. Confirm refund policy and measure retention after incentives end.",
    )
    c.showPage()
    c.save()
    c = Canvas(str(out / "final_report.pdf"), pagesize=(595, 842))
    start("Are late-night orders paying off?", "DECISION REPORT")
    text(44, 643, "INR 7.15 lakh lost in eight weeks", 26, red, True)
    block(
        587,
        "Decision for the launch team",
        "Narrow overnight coverage and restore the delivery fee. More orders cannot justify a wider rollout unless they cover the overnight store bill. The trial does not establish a lasting daytime habit.",
    )
    chart("cm", 271)
    block(
        207,
        "Study scope",
        "Four cities, 16 enabled stores and 42,000 assigned customers. Eight baseline weeks begin 3 August 2026. The trial runs 28 September through 22 November, midnight to 4 AM IST. The dashboard separates fixed trial summaries from live operational totals.",
    )
    c.showPage()
    page(
        "The cost of opening overnight",
        "UNIT ECONOMICS",
        "bridge",
        "break_even_orders",
        (
            "A positive basket contribution is only the first hurdle",
            "Recognized revenue equals 22% of GMV less discounts and matched refunds inside the calculation, plus fees. Night riders cost INR 58 and packaging INR 7 per delivery. Allocate INR 2,300 per enabled store-night evenly over its deliveries. Break-even holds mix and capacity constant.",
        ),
    )
    page(
        "Every week finished below zero",
        "TIME PATTERNS",
        "weekly",
        "heat",
        (
            "Avoid treating allocated costs as savings",
            "The busiest hour carries the most overhead. From 3 to 4 AM, the loss per order peaks at INR 25.10. All four hours contribute before the fixed charge. Test closures only against costs that actually disappear.",
        ),
    )
    start("The fee waiver buys frequency", "EXPERIMENT")
    block(
        665,
        "Intention to treat",
        "All 21,098 treatment and 20,902 control customers count, including non-buyers. Assignment split p = .339, city mix p = .492 and baseline orders p = .826. Conversion means at least one delivered night order. Repeat means at least two.",
    )
    for i, row in enumerate(
        [
            ("Outcome", "Free", "Control", "95% interval for effect"),
            ("Conversion", "21.53%", "21.18%", "-0.43 to 1.14 pp"),
            ("Orders per user", "0.747", "0.650", "0.067 to 0.126"),
            ("Repeat", "18.97%", "17.63%", "0.60 to 2.08 pp"),
            ("Basket (INR)", "475.54", "474.54", "-4.21 to 6.19"),
            ("Variable CM / user", "25.71", "38.44", "-14.35 to -11.12"),
            ("Allocated CM / user", "-26.69", "-7.26", "-20.81 to -18.05"),
        ]
    ):
        for x, s in zip([44, 218, 305, 390], row):
            text(x, 550 - i * 27, s, 10, navy, i == 0)
    block(
        332,
        "The frequency advantage faded",
        "The treatment effect in weeks 5–8 fell by 0.048 orders per user relative to weeks 1–4 (95% interval -0.064 to -0.032). A randomized holdout after the waiver ends would distinguish habit from promotional demand.",
    )
    block(
        214,
        "Inference",
        "Customer-level Welch comparisons use two-sided 5% tests. Ratio metrics use linearized customer totals. A 500-draw customer bootstrap checks key intervals. Weekly comparisons are exploratory without multiplicity adjustment. Shared fixed allocations depend on other orders, so use variable contribution to evaluate the fee decision.",
    )
    c.showPage()
    page(
        "Daytime habits and future demand",
        "CUSTOMERS",
        "habit",
        "forecast",
        (
            "Treat adoption as a selection effect until tested",
            "The randomized change in daytime orders was +0.039 per user (95% interval -0.011 to 0.089). Adopters self-select. Next month projects 14,269 night orders if the fee mix persists. Smoothed weekdays beat weekly repeats and weekday means on rolling MAE. Four weekly holdouts give limited evidence for longer horizons. Residual draws assume independence.",
        ),
    )
    start("How to verify the findings", "METHODS")
    block(
        664,
        "Data lineage",
        "Six CSVs and one JSON cost sheet feed Pandas normalization, DuckDB facts, customer-level analysis and aggregate dashboard exports. Of 340,249 records, remove 3,702 extra IDs, 900 tests and 8,661 cancellations. Match 10,005 negative adjustments to original deliveries, leaving 316,981 completed orders.",
    )
    block(
        531,
        "Time and service",
        "Convert UTC markers to IST. App wall times align with duplicate UTC events and the 15-minute night promise. Using delivery within the recorded promise, 23,566 of 29,343 night orders were on time. Confirm that definition, cancellation costs and proportional refund accounting before sign-off.",
    )
    block(
        405,
        "AI judgment",
        "AI drafted the SQL, statistical routines and narrative. Its first join check wrongly required customer matches for tests. Profiling isolated 917 raw test rows. Validation now rejects unmatched real customers while auditing tests separately. Independent Pandas totals agree with DuckDB across all four cities.",
    )
    block(
        274,
        "Ask the data",
        "Optional local Ollama selects reviewed SQL over aggregate tables. An exact allowlist, SQL parsing, restricted DuckDB connection and timer constrain execution. Deterministic routing handles known questions without a model.",
    )
    block(
        157,
        "Reproducing the analysis",
        "Run the download module, run_pipeline.py, validate.py and pytest as documented in README. The seven-page dashboard and aggregate tables are linked in the repository. The following pages cover all 12 questions from dataset v1.1. See reports/answer_table.md for SQL, assumptions and independent checks.",
    )
    c.showPage()
    answers = pd.read_csv(out / "answer_table.csv")
    assert answers.number.tolist() == list(range(1, 13))
    for offset, title in [(0, "Orders, service and economics"), (6, "Customers, quality and lift")]:
        start(title, f"M3   /   {offset + 1:02d} - {offset + 6:02d}")
        text(
            44,
            689,
            "Official questions   /   Dataset v1.1     •     Launch 28 September 2026     •     Night 00:00 to 04:00 IST",
            10,
            indigo,
            True,
        )
        y = 658
        for r in answers.iloc[offset : offset + 6].itertuples():
            text(44, y, f"{r.number:02d}", 11, indigo, True)
            for phrase, font, size, color in [
                (r.official_question, "Helvetica-Bold", 11, navy),
                (r.answer, "Helvetica-Bold", 11, indigo),
                (r.interpretation, "Helvetica", 10, ink),
            ]:
                for line in simpleSplit(phrase, font, size, 470):
                    text(75, y, line, size, color, font.endswith("Bold"))
                    y -= 14
                y -= 4
            c.setStrokeColor("#E0E6F3")
            c.line(44, y + 3, 551, y + 3)
            y -= 19
        assert y > 31, y
        c.showPage()
    c.save()
    sheet = Image.new("RGB", (900, 1275), "#dddddd")
    i = 0
    for name in ["cfo_memo", "final_report"]:
        doc = pdf.PdfDocument(str(out / (name + ".pdf")))
        assert len(doc) == (1 if name == "cfo_memo" else 8)
        for p in doc:
            sheet.paste(p.render(scale=0.5).to_pil(), (300 * (i % 3), 425 * (i // 3)))
            i += 1
    sheet.save(out / "proof.png")


if __name__ == "__main__":
    generate()
