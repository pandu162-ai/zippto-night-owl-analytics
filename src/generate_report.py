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
    start("Should Zippto keep delivering at night?", "DECISION REPORT")
    text(44, 643, "A busy night can still lose money", 26, red, True)
    block(
        587,
        "What 29,343 deliveries taught us",
        "Customers came back. Of the 8,968 people who tried night delivery, 7,687 ordered again. Yet every city lost money. Keeping 16 stores open overnight cost INR 7.15 lakh more than the orders contributed over eight weeks. That works out to a loss of INR 24.36 per delivery.",
    )
    chart("cm", 271)
    block(
        207,
        "Where I would test paid delivery",
        "Start in Bengaluru, where the average loss was INR 4.69 per order, then test a smaller service area in Mumbai. Gurugram and Hyderabad together account for 78% of the loss. Check whether nearby stores can cover those customers without slowing deliveries before closing any site.",
    )
    text(
        44,
        78,
        "Pandu Golla     /     Pilot review     /     28 September to 22 November 2026     /     All amounts in INR",
        10,
        indigo,
        True,
    )
    c.showPage()
    page(
        "The cost of opening overnight",
        "UNIT ECONOMICS",
        "bridge",
        "break_even_orders",
        (
            "What it would take to break even",
            "After discounts and refunds, Zippto earns 22% of the goods value plus the delivery fee. Each night delivery costs INR 58 for the rider and INR 7 for packaging. That left INR 13.46 lakh to pay a store bill of INR 20.61 lakh. At the same mix, covering that bill would take 44,929 orders, 53% more than the pilot delivered.",
        ),
    )
    page(
        "Every week finished below zero",
        "TIME PATTERNS",
        "weekly",
        "heat",
        (
            "Would closing earlier save money?",
            "Midnight to 1 AM looks expensive because it handles the most orders. It lost INR 296,821 after its share of store costs, yet contributed INR 563,983 before them. The 3 AM hour lost the most per order at INR 25.10. Before cutting either hour, ask what share of the INR 2,300 nightly store bill would actually disappear.",
        ),
    )
    start("What did free delivery buy?", "EXPERIMENT")
    block(
        665,
        "More orders from the same audience",
        "With free delivery, customers placed 14.85% more night orders per assigned user. The extra orders still left Zippto INR 12.73 worse off per user before store costs. I included all 21,098 people offered free delivery and all 20,902 controls, even those who never ordered.",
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
        "The early lift faded",
        "In the first four weeks, the free group placed 0.072 more orders per user than the paid group. In the last four, the gap was just 0.024. The decline was 0.048 orders per user (95% interval 0.032 to 0.064). A follow-up after the offer ends would show how much of that demand lasts.",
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
            "Did the habit carry over into daytime?",
            "Night buyers already ordered slightly more during the day before launch. Their daytime orders fell from 3.454 to 3.439 per person. The randomized comparison also gives little evidence of a daytime benefit (+0.039 orders, p = 0.125). Plan for about 14,269 night deliveries over four weeks only if prices and coverage stay the same.",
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
        "The baseline starts on 3 August 2026. The trial runs from 28 September to 22 November. I converted 102,224 UTC rows to IST and kept app times local. Of the deliveries between midnight and 4 AM, 23,566 met their promised time. Cancellation costs were unavailable.",
    )
    block(
        405,
        "AI judgment",
        "AI drafted the SQL, statistical routines and narrative. Its first join check wrongly required customer matches for tests. Profiling isolated 917 raw test rows. Validation now rejects unmatched real customers while auditing tests separately. Independent Pandas totals agree with DuckDB across all four cities.",
    )
    block(
        274,
        "Ask the data",
        "The assistant can use Ollama to select a reviewed query. DuckDB reads aggregate tables with external access disabled. All seven offline questions returned the expected queries and results. The model connection was tested with simulated responses only.",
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
    start("How much can we trust the result?", "METHODS")
    block(
        668,
        "From original records to published results",
        "Seven source files feed the analysis. Pandas checks keys, fixes time zones and matches refunds. DuckDB builds one row per delivery and one row per assigned user. Only aggregate tables feed the public charts, report and local assistant.",
    )
    block(
        545,
        "Were the two groups comparable?",
        "The assignment split (p = 0.339), city mix (p = 0.492) and baseline order counts (p = 0.826) showed no clear imbalance. Two-proportion tests found little evidence of a conversion gain (p = 0.377). Repeat purchases rose 1.34 percentage points across all assigned users (p < 0.001).",
    )
    block(
        415,
        "Why the repeat rate needs context",
        "The 85.72% repeat rate counts only night buyers. Those customers chose to try the service. Before launch, their weekly daytime orders averaged 0.431 in the first four weeks and 0.432 in the next four. Other customers averaged about 0.425 in both periods. Similar trends cannot rule out differences in customer needs.",
    )
    block(
        280,
        "What the forecast can tell us",
        "With only eight weeks of data, I tested three simple weekday models on four successive weeks using only earlier orders. The weighted weekday average had the smallest mean absolute error in each city. The first forecast week starts 23 November with 3,567 expected orders and an approximate 95% range of 3,380 to 3,631.",
    )
    block(
        144,
        "What would change the recommendation?",
        "Run a four-week paid pilot. Keep a comparison group, monitor delivery promises and track each store's actual costs. Expand only where paid orders cover the night shift and customers still return.",
    )
    c.showPage()
    start("Explore the pilot results", "DASHBOARD")
    url = Path("looker_studio/dashboard_url.txt").read_text().strip()
    text(44, 685, "Open the public seven-page dashboard", 12, indigo, True)
    c.linkURL(url, (44, 680, 315, 700), relative=0)
    c.drawImage("looker_studio/screenshots/report1.png", 44, 312, width=507, height=353)
    block(
        278,
        "Why the two order counts differ",
        "The top chart covers the eight-week night pilot. The live totals below it start with all 316,981 deliveries across both periods. Choose Night under Service to see the 29,343 overnight deliveries. The upper chart stays fixed when you change the filters.",
    )
    block(
        147,
        "Check the evidence",
        "Use the city table to compare sites, then open Unit economics to inspect individual hours. The next link opens the SQL, assumptions and checks for all twelve questions.",
    )
    text(44, 69, "Read the twelve answers and their SQL", 11, indigo, True)
    c.linkURL(
        "https://github.com/pandu162-ai/zippto-night-owl-analytics/blob/main/reports/answer_table.md",
        (44, 65, 305, 82),
        relative=0,
    )
    c.showPage()
    start("What an hour costs", "DASHBOARD")
    c.drawImage("looker_studio/screenshots/report2.png", 44, 328, width=507, height=353)
    block(
        290,
        "Read the bars in pairs",
        "The green bars show what each hour earned after paying riders and packaging. The red bars include its share of keeping stores open. The gap matters when deciding whether to shorten a shift or close a location.",
    )
    block(
        168,
        "The decision",
        "Restore the fee in a smaller test. Bengaluru is closest to breaking even, and Mumbai is the next place to test. Before changing coverage in Gurugram or Hyderabad, verify which costs would actually fall and whether nearby stores can meet the same delivery promises.",
    )
    text(
        44,
        65,
        "Public Looker Studio screenshots   /   Executive overview and Unit economics",
        9,
        indigo,
        True,
    )
    c.showPage()
    c.save()
    sheet = Image.new("RGB", (900, 1700), "#dddddd")
    i = 0
    for name in ["cfo_memo", "final_report"]:
        doc = pdf.PdfDocument(str(out / (name + ".pdf")))
        assert len(doc) == (1 if name == "cfo_memo" else 11)
        for p in doc:
            sheet.paste(p.render(scale=0.5).to_pil(), (300 * (i % 3), 425 * (i // 3)))
            i += 1
    sheet.save(out / "proof.png")


if __name__ == "__main__":
    generate()
