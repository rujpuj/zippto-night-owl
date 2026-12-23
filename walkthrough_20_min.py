"""Create a timed, presenter-ready 20-minute technical walkthrough."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
NAVY = colors.HexColor("#101C2B")
NAVY2 = colors.HexColor("#1B2A3D")
CORAL = colors.HexColor("#F17467")
CYAN = colors.HexColor("#45B8C5")
GOLD = colors.HexColor("#D6A84F")
INK = colors.HexColor("#172536")
MUTED = colors.HexColor("#617184")
PALE = colors.HexColor("#F3F6F8")
LINE = colors.HexColor("#DCE3E9")
WHITE = colors.white
PAGE_W, PAGE_H = A4
M = 18*mm

sections = [
    ("00:00-01:30", "Open with the decision", [
        "<b>Say:</b> This project answers one practical question: after the 10-minute grocery app Zippto opened 00:00-04:00 delivery in four cities and made delivery free for a random half of users, did those night orders create a durable, profitable habit?",
        "My short answer is: the offer created more night orders, but the night operation lost money. Night contribution was <b>-Rs 21.52 per delivered order</b> before refunds and <b>-Rs 34.44</b> when refunded GMV is fully charged. The free-delivery group made 14.9% more night orders per assigned user, yet its total variable contribution per user was Rs 7.47 lower. So I recommend stopping the current subsidy, exiting the two most negative cities, and testing a paid version in the healthier cities with a break-even gate.",
        "The data covers 16 weeks and roughly 340 thousand raw order rows. The launch cutoff is 28 September 2026 at midnight IST. I will show how the raw files become a trusted order table, how each rupee of contribution is built, and why the experiment does not support paying for growth at any cost.",
    ], "Cue: show the report cover and point at the four KPI cards."),
    ("01:30-03:30", "Repository and data flow", [
        "<b>Say:</b> The project has three main layers. First, the source CSVs in data: orders, customers, stores, experiment assignment, and the rider cost sheet by hour. Second, sql/01_clean.sql builds a clean analytical table using DuckDB. Third, analysis.py runs the question queries and the additional economics, experiment, forecast and scenario calculations, then writes reusable CSVs and a clean Parquet file. The dashboard in app.py reads that Parquet file and the analysis outputs; report.py turns the outputs into the PDF report and CFO memo.",
        "The central fact table is orders: one delivered order per row. Its keys link to stores by store_id and to customers and experiment assignment by customer_id. Rider cost joins by the local order hour. Refunds are aggregated by parent order_id before they are joined. That order matters: if I joined the raw refund rows directly, I could duplicate the delivered order and inflate order counts or revenue.",
        "The clean table carries the timestamp in IST, city, GMV, discount, delivery fee, rider cost, packaging, night-store cost, refund amount, experiment group, night flag, launch flag, hour band, week and contribution margin. The CSV answer ledger preserves each answer beside the SQL that generated it, so results are reproducible and inspectable.",
    ], "Cue: trace source files -> DuckDB clean tables -> orders fact -> analysis outputs -> dashboard / PDF."),
    ("03:30-06:30", "Cleaning: the midnight boundary is the hard part", [
        "<b>Say:</b> I clean timestamps before applying any time window. Legacy rows ending in Z are parsed as UTC and shifted forward 330 minutes to IST. Other rows are parsed as local IST. This is essential because an order at 19:00 UTC is already after midnight in India. If I classified night before conversion, I would put orders on the wrong side of midnight and potentially the wrong launch date.",
        "Next, I deduplicate by order_id and status, keeping one canonical source row using the source_system ordering. That removes <b>3,702 rows</b>. A full-row exact-match check only finds 1,133, so matching every column would miss many duplicated business events. I remove test orders using the is_test flag: 917 raw rows, or 900 after deduplication. After these steps, the sequence is 340,249 raw rows, 336,547 after deduplication, and 335,647 after test removal.",
        "City strings are not trusted as a dimension. I use store_id to join the store master, resolving 102,359 noncanonical city strings. Refund rows have an order suffix and negative GMV. I remove the refund suffix, aggregate those rows to a positive refunded amount, and attach that amount to the original delivered order. Their event timestamp is six hours later, so using that timestamp for the night flag would misclassify some refunds. Cancelled rows are excluded. The final delivered table has <b>316,981 orders</b>.",
        "A key limitation to say clearly: store cost is allocated across order rows for each enabled store-night. The brief calls for charging store-nights with no orders; in this dataset all 896 enabled store-nights had orders, so the full fixed cost is represented. If a future period has zero-order store-nights, the pipeline must build an explicit store-by-date grid to retain those costs.",
    ], "Cue: show the quality audit and read the raw-to-delivered row counts."),
    ("06:30-09:00", "How contribution is built", [
        "<b>Say:</b> The headline margin is not GMV minus a single delivery charge. I calculate net revenue as 22% of GMV after discount, plus delivery fee. Then I subtract the rider cost for that order's hour, Rs 7 packaging, and an allocated Rs 2,300 cost for an enabled store-night. The formula is: <b>CM = 0.22 x (GMV - discount) + delivery fee - rider - packaging - store cost.</b>",
        "The rider cost changes by hour, which is why the cost sheet joins on hour. The store-night cost is shared among that store's orders on that night. There are 16 enabled stores across 56 launch nights, or 896 store-nights; total cost is Rs 2,060,800. Dividing by the night orders gives Rs 70.23 store cost per night order on average.",
        "Night AOV is Rs 475.08 versus Rs 575.30 by day. Night contribution is -Rs 21.52 per order; day contribution is +Rs 97.17. If we conservatively subtract the full refunded GMV, those become -Rs 34.44 and +Rs 86.76. The city ranking shows Hyderabad at -Rs 52.14 per night order and Gurugram at -Rs 50.65. Mumbai is -Rs 9.41 and Bengaluru -Rs 1.77 before refunds.",
        "The chart on the report cover is deliberately a before-and-after-refunds comparison. It makes the sign of the economics visible at a glance. Night orders have positive contribution before store cost, but the allocated store cost changes the result to a loss. The all-city night loss is about Rs 6.3 lakh across eight weeks before refunds.",
    ], "Cue: show the margin build table and city ranking; explain why store cost changes the sign."),
    ("09:00-11:00", "The 12 business answers", [
        "<b>Say:</b> sql/02_questions.sql contains one SELECT for each requested question. Q1 counts delivered rows after cleaning. Q2 sums GMV less refunds by city since launch. Q3 uses the night flag to calculate the share of launch-period orders in the 00:00-04:00 window. Q4 averages GMV separately for night and day. Q5 tests delivered_minutes less than or equal to promised_minutes. Q6 averages the contribution field after all 896 store-night costs are allocated.",
        "Q7 groups night margin by city and sorts from most negative. Q8 groups night orders by customer and measures the share with two or more. Q9 sums attached refunded GMV over GMV. Q10 compares raw and deduplicated row counts. Q11 counts the raw timestamps ending in Z. Q12 left-joins all assigned users to night orders and divides order count by assigned users, including people with zero orders. That last denominator is what makes it an intention-to-treat frequency measure rather than a per-converter average.",
        "The report ledger shows the result and SQL together. For example, night repeat rate is 85.72% under the project's definition: among customers with a night order, the percentage with two or more night orders. This is a conditional repeat measure, not the share of all assigned users who repeated.",
    ], "Cue: briefly show answer-ledger pages 4-5; point out question, value, and SQL pairing."),
    ("11:00-14:30", "Experiment: more orders, worse contribution", [
        "<b>Say:</b> For the experiment, I begin from the assignment table, not from people who ordered. There are 21,098 free-delivery users and 20,902 control users. I aggregate outcomes to one row per assigned customer and fill missing order outcomes with zero. That preserves random assignment and includes non-converters.",
        "I check balance before interpreting effects. The sample-ratio check is p=0.34; city mix p=0.49; pre-launch orders p=0.83; pre-launch GMV p=0.53. One imbalance remains: free-group users signed up about three days later on average, p=0.009. Because signup date can affect experience length, I report both unadjusted and covariate-adjusted estimates. The adjusted model controls for signup date, city and pre-launch order count, with robust standard errors.",
        "Night conversion is 21.53% versus 21.18%, a +0.35 percentage-point difference. Its 95% confidence interval runs from -0.43 to +1.14 points, so conversion is inconclusive. Night orders per assigned user are 0.747 versus 0.650, a +0.097 difference, or +14.9%. The adjusted lift is about +0.097 with a 95% interval of +0.067 to +0.127. This says the perk increased order frequency in this sample.",
        "But frequency is not the same as value. Total variable contribution per assigned user is Rs 364.37 in free delivery versus Rs 371.84 in control: a -Rs 7.47 effect, with 95% interval -Rs 13.77 to -Rs 1.16. The adjusted estimate is -Rs 7.12, interval -Rs 12.29 to -Rs 1.95. Night AOV barely moves, about +Rs 0.99 with an interval spanning zero. So the evidence is more orders, not better economics.",
        "For weekly novelty, I count each user's night orders in each study week, compare arm means, and plot the difference with 95% intervals. It declines toward zero by week eight; the slope test is p<0.001. That pattern is consistent with novelty, but a short eight-week window cannot rule out seasonality or other week effects. These are multiple metrics, so I show intervals and avoid claiming each comparison is a definitive causal win or loss.",
    ], "Cue: show experiment table and novelty chart; emphasize per-assigned-user denominator and CI crossing zero for conversion."),
    ("14:30-16:30", "Dashboard and chart logic", [
        "<b>Say:</b> The Streamlit app loads the clean Parquet once through a cached loader. Sidebar filters create a filtered copy for the overview: launch period, city, hour band, week and experiment group. The overview KPIs are recalculated from those selected rows: order count, summed GMV, GMV per order, average contribution, on-time percentage and repeat rate. The weekly chart groups those rows by study week and day/night; the city table and order-level drill-down use the same selected slice.",
        "There are two intentional exceptions. The experiment tab uses the full assigned-user experiment outputs rather than the sidebar-filtered order set, because filtering to observed orders or one city can break the assignment-level comparison. The forecast and scenario tabs read precomputed files made by analysis.py, so the live dashboard does not rerun the full statistical pipeline on every interaction.",
        "The visuals answer different questions. The overview trend shows operational volume or value over time. The experiment chart shows treatment-control lift with an uncertainty band. The forecast chart gives daily city-level demand for four weeks. The scenario chart compares eight-week contribution under fee and footprint choices. The CFO memo compresses the decision into one page; the long report keeps the audit trail and queries.",
    ], "Cue: demo overview filters, then experiment tab, then forecast/scenarios. Point out experiment is unfiltered by the sidebar."),
    ("16:30-18:00", "Forecast and scenarios", [
        "<b>Say:</b> The forecast starts with daily night orders by city. A flat baseline uses the historical average for each weekday. The trend candidates add either a linear trend or a log trend to seven weekday indicators. They fit on log orders and convert predictions back with the exponential function. I backtest using the final 14 and 28 days, calculate WAPE as total absolute error divided by total actual orders, and select the model with the lowest average WAPE across those holdouts. Then I predict 28 days and roll the daily outputs into four weekly totals.",
        "The reported WAPE is 7.8% at 14 days and 8.3% at 28 days. This is not a guarantee: the same holdout windows helped select the model, which makes the error optimistic. There are no holiday, New Year, price-change or store-closure features, and the forecast assumes the current policy continues.",
        "Scenarios scale control-like variable contribution to all users for the fee cases and subtract store costs for the chosen city footprint. As-is is about -Rs 6.3 lakh over eight weeks. A Rs 25 fee in Bengaluru and Mumbai only is about +Rs 0.64 lakh before refunds, but that assumes demand behaves like control. The three-store-per-city sensitivity falls to around zero after refunds if 90% of demand remains. It is a decision scenario, not a causal forecast of what a fee change will do.",
    ], "Cue: point to forecast table and scenario chart; say exactly why WAPE may be optimistic."),
    ("18:00-19:20", "AI panel and safety", [
        "<b>Say:</b> Ask the data is an optional natural-language interface. The app sends the question and the cleaned orders schema to the chosen model, asking it to return one DuckDB SELECT. It strips code fences, opens an in-memory DuckDB connection with external file access disabled, registers the cleaned dataframe as orders, parses the result, and accepts only one statement whose type is SELECT. It then displays the SQL and the result table.",
        "The model does not replace the answer ledger or the experiment analysis. Generated SQL can still be logically wrong even when it passes the read-only check, so I inspect the SQL and compare important answers with known definitions. The Google Gemini option uses a free-tier API key where available; quotas and account eligibility vary. The Anthropic option may require paid API credits. Neither key belongs in source control.",
        "AI helped draft analysis code, SQL, charts and narrative. I checked the five headline figures in verify.py using a separate pandas path. One mistake I caught was a lift formula dividing by a negative control margin: worsening economics looked like a large positive lift. I corrected the denominator to its absolute value for descriptive magnitude and report the negative contribution difference directly.",
    ], "Cue: show Ask the data code path; point at SELECT-only check and external access disabled."),
    ("19:20-20:00", "Close with the decision and limits", [
        "<b>Say:</b> My decision is to stop the current free-delivery night model, close Hyderabad and Gurugram for night operations, and run an eight-week paid test in Bengaluru and Mumbai only if the business can measure contribution after refunds and hold service to a pre-agreed target. The test should protect a control group and judge total contribution, not order lift alone.",
        "The biggest uncertainty is long-term habit value: eight weeks cannot tell us whether night customers later become more valuable daytime customers. We also do not observe behavior after a real fee withdrawal, and store cost avoidability is an assumption. Those are the reasons for a capped experiment, not reasons to call the current model profitable. Thank you - I am happy to open the cleaning SQL or the experiment table for questions.",
    ], "Cue: finish on the one-page CFO memo. Invite questions on UTC cleanup, margin build, or randomization."),
]

flow = [
    ["RAW INPUTS", "CLEAN + JOIN", "ANALYZE", "DELIVER"],
    ["orders.csv\ncustomers.csv\nstores.csv\nassignment + costs", "DuckDB SQL\nIST conversion\ndedup + tests\nrefund + store joins", "Pandas + DuckDB\n12 answers\nunit economics\nexperiment + forecast", "Parquet + CSV\nStreamlit dashboard\nPDF report + memo"],
]

def markdown_escape(text):
    return text.replace("<b>", "**").replace("</b>", "**")

md = ["# Zippto Night Owl: 20-minute project walkthrough", "", "A presenter-ready script covering the data model, cleaning logic, economics, experiment, dashboard, charts and AI panel.", "", "## Data flow", "", "```text", "Raw CSVs -> DuckDB cleaning SQL -> delivered-order fact table -> analysis outputs -> dashboard and PDFs", "```", "", "## Run of show", ""]
for time, title, _, cue in sections:
    md.append(f"- **{time}** {title} - {cue.removeprefix('Cue: ')}")
md += ["", "## Speaker script", ""]
for time, title, paragraphs, cue in sections:
    md += [f"### {time} | {title}", ""]
    md += [markdown_escape(p) for p in paragraphs]
    md += ["", f"> **Demo cue:** {cue.removeprefix('Cue: ')}", ""]
md += ["## Walkthrough checklist", "", "- Open the report cover and the economics page.", "- Trace `sql/01_clean.sql` from timestamp conversion through `orders` and `cm`.", "- Show `sql/02_questions.sql` and the answer ledger.", "- Show experiment table, confidence intervals and novelty chart.", "- Demonstrate overview filters, the intentionally unfiltered experiment tab, then forecast/scenarios.", "- Finish with the read-only Ask the data guard and one concrete limitation.", ""]
md += ["## Backup questions for the discussion", "", "**Why use order_id plus status for deduplication?** It matches repeated versions of the same business event while preserving different lifecycle states. A full-row duplicate check would miss records whose source or fields differ.", "", "**How do you know the experiment was randomized?** The assigned groups are close on sample ratio, city and pre-period behavior. Signup timing is imbalanced, so the report includes covariate-adjusted effects. Balance checks support the design but cannot prove it was implemented perfectly.", "", "**Why show two contribution numbers?** The official build follows the cost sheet and attaches a refund rate separately. The second subtracts refunded GMV in full as a conservative sensitivity; the business should confirm the accounting treatment before a live decision.", "", "**What is the biggest reason your conclusion could be wrong?** Eight weeks may miss longer-term habit value, and the experiment does not measure behavior after a real fee withdrawal. That is why the next step is a capped paid test with a control and break-even gate.", ""]
(ROOT / "walkthrough_20_min.md").write_text("\n".join(md), encoding="utf-8")

S = getSampleStyleSheet()
S.add(ParagraphStyle(name="Kicker2", parent=S["Normal"], fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=CORAL, spaceAfter=4))
S.add(ParagraphStyle(name="Hero2", parent=S["Title"], fontName="Helvetica-Bold", fontSize=25, leading=30, textColor=colors.white, alignment=TA_LEFT, spaceAfter=8))
S.add(ParagraphStyle(name="Sub2", parent=S["Normal"], fontSize=10, leading=15, textColor=colors.HexColor("#D8E3ED")))
S.add(ParagraphStyle(name="Sec2", parent=S["Heading1"], fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=NAVY, spaceBefore=2, spaceAfter=7, keepWithNext=True))
S.add(ParagraphStyle(name="Body2", parent=S["BodyText"], fontName="Helvetica", fontSize=9.15, leading=13.3, textColor=INK, spaceAfter=7))
S.add(ParagraphStyle(name="Cue2", parent=S["BodyText"], fontName="Helvetica-Bold", fontSize=8.2, leading=11, textColor=NAVY2, backColor=colors.HexColor("#EEF6F4"), borderColor=colors.HexColor("#BBD9CC"), borderWidth=.5, borderPadding=7, spaceBefore=3, spaceAfter=12))
S.add(ParagraphStyle(name="HeadCell", parent=S["Normal"], fontName="Helvetica-Bold", fontSize=7.3, leading=9, textColor=colors.white))
S.add(ParagraphStyle(name="Cell", parent=S["Normal"], fontSize=7.1, leading=9, textColor=INK))

def chrome(c, doc):
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, PAGE_H-4, PAGE_W, 4, fill=1, stroke=0)
    c.setFillColor(CORAL); c.rect(0, PAGE_H-4, 34*mm, 4, fill=1, stroke=0)
    c.setStrokeColor(LINE); c.line(M, 14*mm, PAGE_W-M, 14*mm)
    c.setFont("Helvetica-Bold", 7); c.setFillColor(MUTED)
    c.drawString(M, 9*mm, "ZIPPTO / NIGHT OWL / PRESENTER WALKTHROUGH")
    c.drawRightString(PAGE_W-M, 9*mm, f"{doc.page:02d}")
    c.restoreState()

def cover(c, doc):
    chrome(c, doc)
    c.saveState(); c.setFillColor(NAVY); c.rect(0, PAGE_H-78*mm, PAGE_W, 78*mm, fill=1, stroke=0)
    c.setFillColor(NAVY2); c.circle(PAGE_W-20*mm, PAGE_H-17*mm, 34*mm, fill=1, stroke=0)
    c.setFillColor(CORAL); c.circle(PAGE_W-29*mm, PAGE_H-27*mm, 2*mm, fill=1, stroke=0)
    c.restoreState()

story = [
    Paragraph("THE PRESENTER EDITION  /  20 MINUTES", S["Kicker2"]),
    Paragraph("Walk through the logic.<br/>Defend the decision.", S["Hero2"]),
    Paragraph("Zippto Night Owl - a timed technical story of the data, database, code, charts and business conclusion.", S["Sub2"]),
    Spacer(1, 6*mm),
]
flow_data = [[Paragraph(x, S["HeadCell"]) for x in flow[0]], [Paragraph(x.replace("\n", "<br/>"), S["Cell"]) for x in flow[1]]]
ft = Table(flow_data, colWidths=[43.5*mm]*4)
ft.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),NAVY2),("BACKGROUND",(0,1),(-1,1),PALE),("GRID",(0,0),(-1,-1),.45,LINE),("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),7),("RIGHTPADDING",(0,0),(-1,-1),7),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
story += [ft, Spacer(1, 6*mm), Paragraph("20-minute run of show", S["Sec2"])]
run_rows = [[Paragraph("TIME", S["HeadCell"]), Paragraph("SECTION", S["HeadCell"]), Paragraph("PRESENTER CUE", S["HeadCell"])]]
for time, title, _, cue in sections:
    run_rows.append([Paragraph(time, S["Cell"]), Paragraph(escape(title), S["Cell"]), Paragraph(escape(cue.removeprefix("Cue: ")), S["Cell"])])
rt = Table(run_rows, colWidths=[24*mm,57*mm,93*mm], repeatRows=1)
rt.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),NAVY2),("GRID",(0,0),(-1,-1),.35,LINE),("VALIGN",(0,0),(-1,-1),"TOP"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,PALE]),("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
story += [rt, PageBreak(), Paragraph("SPEAKER SCRIPT  /  PART 1", S["Kicker2"])]
for ix, (time, title, paragraphs, cue) in enumerate(sections):
    if ix == 6:
        story.append(PageBreak())
    story.append(Paragraph(f"{time}  |  {escape(title)}", S["Sec2"]))
    for raw in paragraphs:
        story.append(Paragraph(raw, S["Body2"]))
    story.append(Paragraph(f"DEMO CUE  /  {escape(cue.removeprefix('Cue: '))}", S["Cue2"]))

story += [Spacer(1, 3*mm), Paragraph("BACKUP  /  QUESTIONS AFTER THE 20-MINUTE WALKTHROUGH", S["Kicker2"])]
backup = [
    ("Why deduplicate by order_id plus status?", "It removes repeated versions of the same business event while preserving separate lifecycle states. A full-row match would miss rows that differ in source or other fields."),
    ("How do you know the experiment was randomized?", "Assignment groups are close on sample ratio, city and pre-period behavior. Signup timing is imbalanced, so I show adjusted effects. Balance checks support the design but do not prove implementation was perfect."),
    ("Why show two contribution numbers?", "The official build follows the cost sheet and reports refunds separately. The conservative sensitivity subtracts all refunded GMV; finance should confirm the correct treatment before a live decision."),
    ("What could make the conclusion wrong?", "Eight weeks may miss longer-term habit value, and the test does not observe behavior after a real fee withdrawal. That is why the next step is a capped paid test with a control and break-even gate."),
]
qa_data = [[Paragraph("LIKELY QUESTION", S["HeadCell"]), Paragraph("SHORT DEFENSE", S["HeadCell"])]]
for q, a in backup:
    qa_data.append([Paragraph(escape(q), S["Cell"]), Paragraph(escape(a), S["Cell"])])
qa = Table(qa_data, colWidths=[56*mm,118*mm], repeatRows=1)
qa.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),NAVY2),("GRID",(0,0),(-1,-1),.4,LINE),("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE,PALE]),("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),7),("RIGHTPADDING",(0,0),(-1,-1),7),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
story.append(qa)

doc = SimpleDocTemplate(str(OUT/"20_minute_walkthrough.pdf"), pagesize=A4, topMargin=17*mm, bottomMargin=19*mm, leftMargin=M, rightMargin=M, title="Zippto Night Owl | 20-minute walkthrough", author="Zippto Night Owl analysis")
doc.build(story, onFirstPage=cover, onLaterPages=chrome)
print("Built walkthrough_20_min.md and outputs/20_minute_walkthrough.pdf")
