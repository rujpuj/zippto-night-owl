"""Build the executive report and CFO memo for Zippto Night Owl."""
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)

OUT = Path("outputs")
NAVY = colors.HexColor("#101C2B")
NAVY2 = colors.HexColor("#1B2A3D")
CORAL = colors.HexColor("#F17467")
GOLD = colors.HexColor("#D6A84F")
CYAN = colors.HexColor("#45B8C5")
GREEN = colors.HexColor("#3E9872")
INK = colors.HexColor("#172536")
MUTED = colors.HexColor("#617184")
PALE = colors.HexColor("#F3F6F8")
LINE = colors.HexColor("#DCE3E9")
WHITE = colors.white
PAGE_W, PAGE_H = A4
LEFT = RIGHT = 18 * mm

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Kicker", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8, leading=11, textColor=CORAL, spaceAfter=5, tracking=1.2))
styles.add(ParagraphStyle(name="Hero", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=27, leading=31, textColor=WHITE, spaceAfter=8))
styles.add(ParagraphStyle(name="HeroSub", parent=styles["Normal"], fontSize=10, leading=15, textColor=colors.HexColor("#D8E3ED")))
styles.add(ParagraphStyle(name="Section", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=19, leading=23, textColor=NAVY, spaceBefore=3, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name="Subhead", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=NAVY2, spaceBefore=8, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="Copy", parent=styles["BodyText"], fontName="Helvetica", fontSize=9, leading=13, textColor=INK, spaceAfter=5))
styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=7.4, leading=10, textColor=MUTED, spaceAfter=3))
styles.add(ParagraphStyle(name="TableHead", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.2, leading=9, textColor=WHITE))
styles.add(ParagraphStyle(name="CardLabel", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.1, leading=9, textColor=MUTED))
styles.add(ParagraphStyle(name="CardValue", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=19, leading=22, textColor=NAVY))
styles.add(ParagraphStyle(name="CardNote", parent=styles["Normal"], fontSize=7, leading=9, textColor=MUTED))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontName="Helvetica", fontSize=10, leading=15, textColor=INK, spaceAfter=0))
styles.add(ParagraphStyle(name="QTitle", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.8, leading=11.5, textColor=NAVY))
styles.add(ParagraphStyle(name="QAnswer", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.2, leading=12.3, textColor=CORAL))
styles.add(ParagraphStyle(name="CodeSmall", fontName="Courier", fontSize=6.5, leading=8.5, textColor=INK))

def para(text, style="Copy"):
    return Paragraph(text, styles[style])

def csv(name):
    return pd.read_csv(OUT / f"{name}.csv")

def money(value, digits=2):
    return f"Rs {value:,.{digits}f}"

def card(label, value, note="", accent=CORAL, width=40*mm):
    body = [para(label.upper(), "CardLabel"), Spacer(1, 3), para(value, "CardValue")]
    if note:
        body += [Spacer(1, 2), para(note, "CardNote")]
    t = Table([[body]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), WHITE),
        ("BOX", (0,0), (-1,-1), .55, LINE),
        ("LINEBEFORE", (0,0), (0,0), 3, accent),
        ("LEFTPADDING", (0,0), (-1,-1), 9), ("RIGHTPADDING", (0,0), (-1,-1), 7),
        ("TOPPADDING", (0,0), (-1,-1), 8), ("BOTTOMPADDING", (0,0), (-1,-1), 8),
    ]))
    return t

def grid_table(rows, widths=None, header=True, font=7.4, aligns=None):
    wrapped = []
    for ri, row in enumerate(rows):
        wrapped.append([para(str(v), "TableHead" if header and ri == 0 else "Small") if isinstance(v, str) else v for v in row])
    t = Table(wrapped, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    cmds = [
        ("GRID", (0,0), (-1,-1), .35, LINE),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]
    if header:
        cmds += [("BACKGROUND", (0,0), (-1,0), NAVY2), ("TEXTCOLOR", (0,0), (-1,0), WHITE), ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold")]
        for r in range(1, len(rows)):
            cmds.append(("BACKGROUND", (0,r), (-1,r), PALE if r % 2 else WHITE))
    t.setStyle(TableStyle(cmds))
    return t

def chrome(c, doc):
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, PAGE_H-4, PAGE_W, 4, fill=1, stroke=0)
    c.setFillColor(CORAL); c.rect(0, PAGE_H-4, 35*mm, 4, fill=1, stroke=0)
    c.setStrokeColor(LINE); c.setLineWidth(.45); c.line(LEFT, 14*mm, PAGE_W-RIGHT, 14*mm)
    c.setFont("Helvetica-Bold", 7); c.setFillColor(MUTED)
    c.drawString(LEFT, 9.2*mm, "ZIPPTO  /  NIGHT OWL  /  DECISION REPORT")
    c.drawRightString(PAGE_W-RIGHT, 9.2*mm, f"{doc.page:02d}")
    c.restoreState()

def hero(c, doc):
    chrome(c, doc)
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, PAGE_H-86*mm, PAGE_W, 86*mm, fill=1, stroke=0)
    c.setFillColor(NAVY2); c.circle(PAGE_W-19*mm, PAGE_H-17*mm, 38*mm, fill=1, stroke=0)
    c.setFillColor(CORAL); c.circle(PAGE_W-29*mm, PAGE_H-27*mm, 2.2*mm, fill=1, stroke=0)
    c.setFillColor(GOLD); c.circle(PAGE_W-10*mm, PAGE_H-48*mm, 1.1*mm, fill=1, stroke=0)
    c.restoreState()

def save_chart(fig, name, width=174*mm, height=65*mm):
    path = OUT / f"{name}.png"
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return Image(str(path), width=width, height=height)

def theme(ax):
    ax.set_facecolor("#F6F8FA")
    ax.grid(axis="y", color="#E0E6EC", linewidth=.7)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#CBD5DF")
    ax.tick_params(axis="both", labelsize=8, colors="#4D5E72")

def charts():
    econ = csv("econ_night_day")
    labels = ["Day", "Night"]
    fig, ax = plt.subplots(figsize=(8.0, 2.9))
    theme(ax)
    x = [0, 1]; w = .31
    for j, col, name, color in [(0, "cm", "Before refunds", "#45B8C5"), (1, "cm_after_refunds", "After refunds", "#F17467")]:
        vals = [float(econ.loc[econ.is_night == (i == 1), col].iloc[0]) for i in x]
        ax.bar([i + (j-.5)*w for i in x], vals, width=w*.92, color=color, label=name, zorder=3)
        for i, v in zip(x, vals):
            ax.text(i + (j-.5)*w, v + (4 if v >= 0 else -7), f"{v:+.0f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=8, fontweight="bold", color="#203044")
    ax.axhline(0, color="#203044", lw=.8)
    ax.set_xticks(x, labels); ax.set_ylabel("Contribution per order (Rs)", fontsize=8, color="#4D5E72")
    ax.set_title("The night shift is loss-making before refunds and worse after", loc="left", fontsize=11, fontweight="bold", color="#101C2B", pad=12)
    ax.legend(frameon=False, ncol=2, loc="upper right", fontsize=8)
    economics = save_chart(fig, "report_economics")

    nv = csv("novelty")
    fig, ax = plt.subplots(figsize=(8.0, 2.6)); theme(ax)
    weeks = range(1, len(nv)+1)
    ax.fill_between(weeks, nv.lo, nv.hi, color="#F17467", alpha=.15)
    ax.plot(weeks, nv["diff"], color="#F17467", marker="o", markersize=4, linewidth=2)
    ax.axhline(0, color="#4D5E72", linewidth=.8, linestyle="--")
    ax.set_xticks(list(weeks)); ax.set_xlabel("Launch week", fontsize=8, color="#4D5E72")
    ax.set_ylabel("Extra night orders / user", fontsize=8, color="#4D5E72")
    ax.set_title("The free-delivery frequency lift fades by week eight", loc="left", fontsize=11, fontweight="bold", color="#101C2B", pad=10)
    novelty = save_chart(fig, "report_novelty", height=57*mm)

    sc = csv("scenarios").sort_values("night_cm")
    fig, ax = plt.subplots(figsize=(8.0, 2.5)); theme(ax)
    vals = sc.night_cm / 100000
    ax.barh(sc.scenario, vals, color=["#F17467" if v < 0 else "#3E9872" for v in vals], height=.62)
    ax.axvline(0, color="#203044", linewidth=.8)
    ax.set_xlabel("Eight-week contribution (Rs lakh)", fontsize=8, color="#4D5E72")
    ax.set_title("Scenario economics remain sensitive to refunds and demand loss", loc="left", fontsize=10, fontweight="bold", color="#101C2B", pad=9)
    scenario = save_chart(fig, "report_scenarios", height=56*mm)
    return economics, novelty, scenario

economics_chart, novelty_chart, scenario_chart = charts()

# One-page CFO memo: consistent art direction, sharply tiered evidence.
memo_story = [
    para("NIGHT SHIFT  /  CFO DECISION NOTE", "Kicker"),
    para("Keep the learning. Stop buying the loss.", "Section"),
    para("Zippto Night Owl | midnight-4 AM | launch readout, 28 Sep-22 Nov 2026", "Small"),
    Spacer(1, 5*mm),
]
decision = Table([[para("<b>RECOMMENDATION</b><br/><br/>End free night delivery now. Close Hyderabad and Gurugram night operations. Run a tightly capped, fee-paying 8-week test in Bengaluru and Mumbai, with a post-refund break-even gate.", "Callout")]], colWidths=[174*mm])
decision.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#FFF3EF")),("BOX",(0,0),(-1,-1),.5,colors.HexColor("#F4C1B9")),("LINEBEFORE",(0,0),(0,0),4,CORAL),("LEFTPADDING",(0,0),(-1,-1),12),("RIGHTPADDING",(0,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),11),("BOTTOMPADDING",(0,0),(-1,-1),11)]))
memo_story += [decision, Spacer(1, 5*mm)]
memo_cards = Table([[card("Night CM / order", "-Rs 21.52", "-Rs 34.44 after refunds", CORAL, 54*mm), card("Day CM / order", "+Rs 97.17", "+Rs 86.76 after refunds", CYAN, 54*mm), card("Promo effect", "-Rs 7.47", "total variable CM / user", GOLD, 54*mm)]], colWidths=[58*mm]*3)
memo_cards.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),3),("TOPPADDING",(0,0),(-1,-1),0),("BOTTOMPADDING",(0,0),(-1,-1),0)]))
memo_story += [memo_cards, Spacer(1, 4*mm), para("Three facts for the call", "Subhead")]
for title, body in [
    ("The unit economics fail.", "Night orders lose Rs 21.52 each before refunds; day orders earn Rs 97.17. Fully charging refunded GMV takes night contribution to Rs 34.44 below zero."),
    ("The losses cluster in two cities.", "Night contribution is -Rs 52.14 per order in Hyderabad and -Rs 50.65 in Gurugram. Together, those two cities account for roughly Rs 5.3 lakh of the estimated Rs 6.3 lakh eight-week loss."),
    ("More orders did not mean more value.", "Free delivery lifted night orders per assigned user 14.9%, while total variable contribution per user fell Rs 7.47 (95% CI: -Rs 13.77 to -Rs 1.16). The weekly order lift faded toward zero by week eight."),
]:
    memo_story.append(para(f"<b>{title}</b> {body}"))
memo_story += [para("Decision guardrails", "Subhead"), para("Keep the two-city pilot only if contribution after refunds reaches break-even. Start with three stores per city, cap exposure, and monitor service times. The fee case is an extrapolation: customers may react differently when a perk is withdrawn. Eight weeks cannot measure lifetime value, and closing stores may affect brand or daytime retention.", "Copy")]
SimpleDocTemplate(str(OUT/"cfo_memo.pdf"), pagesize=A4, topMargin=17*mm, bottomMargin=19*mm, leftMargin=18*mm, rightMargin=18*mm, title="CFO decision note | Zippto Night Owl").build(memo_story, onFirstPage=chrome, onLaterPages=chrome)

# Main report: narrative-first, with all 12 answers and their SQL included.
story = [
    para("ZIP P T O   /   NIGHT OWL   /   FIELD REPORT 01", "Kicker"),
    para("Are late-night orders<br/>making or losing money?", "Hero"),
    para("A decision-led readout of the 00:00-04:00 launch across four cities, including the delivery-fee experiment, store economics and a four-week demand outlook.", "HeroSub"),
    Spacer(1, 5*mm),
    Table([[card("Coverage", "16 weeks", "4 cities · 300k+ raw rows", CORAL, 40*mm), card("Delivered", "316,981", "after cleaning", CYAN, 40*mm), card("Night orders", "16.89%", "since launch", GOLD, 40*mm), card("Night margin", "-Rs 21.52", "per order, before refunds", CORAL, 45*mm)]], colWidths=[43*mm,43*mm,43*mm,45*mm], style=TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),2),("TOPPADDING",(0,0),(-1,-1),0),("BOTTOMPADDING",(0,0),(-1,-1),0)])),
    Spacer(1, 6*mm),
    Table([[para("THE CALL", "Kicker"), para("<b>Do not continue the current night model.</b> Stop subsidising delivery, exit the two deeply negative cities, and make any continuation a capped, fee-paying test with a post-refund break-even gate.", "Callout")]], colWidths=[29*mm,145*mm], style=TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#FFF3EF")),("BOX",(0,0),(-1,-1),.5,colors.HexColor("#F4C1B9")),("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),9),("RIGHTPADDING",(0,0),(-1,-1),9),("TOPPADDING",(0,0),(-1,-1),9),("BOTTOMPADDING",(0,0),(-1,-1),9)])),
    Spacer(1, 4*mm), economics_chart,
    para("Decision in three numbers", "Subhead"),
    para("<b>-Rs 6.3 lakh</b> estimated night contribution over eight weeks before refunds. <b>-Rs 5.3 lakh</b> of that sits in Hyderabad and Gurugram. Free delivery buys <b>14.9% more night orders per user</b>, but reduces total variable contribution per user by <b>Rs 7.47</b>.", "Copy"),
    para("Read this as a short decision report, then use the answer ledger for definitions and executable SQL. Amounts are in Indian rupees. Night means orders placed from midnight to 04:00 IST; launch begins 28 September 2026.", "Small"),
    PageBreak(),
    para("01  /  ECONOMICS", "Kicker"), para("The night shift has a structural cost gap", "Section"),
    para("Contribution is net revenue after discounts and delivery fee, less rider, packaging and allocated night-store costs. All 896 store-nights are included, including nights with no orders. The cost sheet’s headline margin excludes refunds; the second figure conservatively subtracts refunded GMV in full.", "Copy"),
]

econ = csv("econ_night_day")
econ_rows = [["Period", "Orders", "AOV", "Net revenue", "Rider", "Packaging", "Store cost", "CM / order", "After refunds"]]
for _, r in econ.iterrows():
    name = "Night · 00-04" if bool(r.is_night) else "Day · all other hours"
    econ_rows.append([name, f"{int(r.orders):,}", money(r.gmv), money(r.net_revenue), money(r.rider_cost), money(r.packaging), money(r.store_cost), money(r.cm), money(r.cm_after_refunds)])
story += [grid_table(econ_rows, widths=[30*mm,17*mm,20*mm,22*mm,18*mm,18*mm,19*mm,20*mm,22*mm]), Spacer(1, 3*mm),
          para("Margin build per order", "Subhead"),
          para("Night: 22% x (GMV - discount) + delivery fee - rider - Rs 7 packaging - allocated store cost. Average night-store cost is Rs 70.23 per order, based on Rs 2,060,800 spread over 896 active store-nights. Before store cost, night variable contribution is positive; after fixed store cost, it turns negative.", "Copy"),
          para("City ranking · night contribution per order", "Subhead")]
city = csv("econ_city")
city_rows = [["Rank", "City", "Night orders", "CM / night order"]]
night_city = city[city.is_night].sort_values("cm")
for rank, (_, r) in enumerate(night_city.iterrows(), 1):
    city_rows.append([str(rank), str(r.city), f"{int(r.orders):,}", money(r.cm)])
story += [grid_table(city_rows, widths=[18*mm,60*mm,40*mm,55*mm]), Spacer(1, 2*mm),
          para("City margin is heterogeneous: Bengaluru and Mumbai are close to break-even before refunds, while Hyderabad and Gurugram account for most of the aggregate loss. This makes a targeted test more informative than treating the four-city network as one unit.", "Copy"),
          PageBreak(), para("02  /  DATA TRUST", "Kicker"), para("Clean time first. Then count the night.", "Section"),
          para("The midnight boundary makes timezone handling a business rule, not a cosmetic cleanup. UTC-stamped legacy rows were converted to IST before assigning the night flag or the launch date. City was resolved through the store master to avoid unreliable spellings in the order feed.", "Copy")]

dqrows = [
    ["Issue", "Rows", "Treatment"],
    ["Duplicate order/status rows", "3,702", "Keep one canonical row after IST conversion. Full-row matching alone would catch 1,133."],
    ["UTC timestamps (trailing Z)", "102,224", "Add 05:30 before night/launch filters."],
    ["Noncanonical city strings", "102,359", "Join city from store master by store_id."],
    ["Test orders", "917 raw; 900 after dedup", "Remove test flag, C_TEST_QA and Rs 1 markers."],
    ["Refund rows", "10,005", "Join to parent order as refunded GMV. Refund timestamp is 6 hours later; do not classify by its own time."],
    ["Cancelled orders", "8,661", "Exclude from delivered-order answers."],
]
story += [grid_table(dqrows, widths=[43*mm,34*mm,97*mm]), Spacer(1,4*mm),
          Table([[card("Raw", "340,249", "input rows", NAVY2, 40*mm), card("After dedup", "336,547", "-3,702 duplicates", CYAN, 40*mm), card("After test removal", "335,647", "clean order rows", GOLD, 43*mm), card("Delivered", "316,981", "analysis population", GREEN, 43*mm)]], colWidths=[43*mm,43*mm,46*mm,43*mm], style=TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),2),("TOPPADDING",(0,0),(-1,-1),0),("BOTTOMPADDING",(0,0),(-1,-1),0)])),
          Spacer(1,3*mm), para("Refunds remain attached to their original delivered order for rate and sensitivity analysis. The core contribution definition follows the provided cost sheet; refund-adjusted contribution is shown separately so the decision is not hidden by the accounting convention.", "Small"),
          PageBreak(), para("03  /  ANSWER LEDGER", "Kicker"), para("The 12 questions, with the query behind each", "Section"),
          para("Every answer below is computed on cleaned, delivered orders unless the question explicitly refers to raw rows. SQL is shown so the definitions can be reviewed and rerun.", "Copy")]

answers_text = (OUT / "answers.md").read_text(encoding="utf-8")
blocks = answers_text.split("\n## ")[1:]
for idx, block in enumerate(blocks):
    match = re.match(r"(.*?)\n```\n(.*?)\n```\n```sql\n(.*?)\n```", block, re.S)
    if not match:
        continue
    title, result, sql = match.groups()
    answer = "<br/>".join(result.strip().splitlines())
    sql = "\n".join(line.rstrip() for line in sql.strip().splitlines())
    mini = Table([[para(title, "QTitle"), para(answer.replace("&", "&amp;"), "QAnswer")], [Preformatted(sql, styles["CodeSmall"], maxLineLength=112)]], colWidths=[128*mm,46*mm])
    mini.setStyle(TableStyle([("SPAN",(0,1),(-1,1)),("BACKGROUND",(0,0),(-1,0),PALE),("BACKGROUND",(0,1),(-1,1),colors.HexColor("#FAFBFC")),("BOX",(0,0),(-1,-1),.4,LINE),("LINEBEFORE",(0,0),(0,-1),2,CORAL),("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),7),("RIGHTPADDING",(0,0),(-1,-1),7),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
    story += [KeepTogether([mini, Spacer(1, 4*mm)])]
    if idx == 5:
        story += [PageBreak(), para("03  /  ANSWER LEDGER  /  CONTINUED", "Kicker"), para("The remaining six questions", "Subhead")]

story += [PageBreak(), para("04  /  THE EXPERIMENT", "Kicker"), para("More night orders. Less contribution.", "Section"),
          para("Users were randomly assigned to free delivery or control. The groups are broadly balanced on city and pre-launch activity, but free-delivery users signed up about three days later on average (p = 0.009); adjusted estimates account for signup date, city and pre-launch orders.", "Copy")]
exp = csv("experiment")
wanted = ["night conversion", "night orders / user", "day orders / user", "all orders / user", "total variable CM / user (Rs)", "night AOV (Rs)"]
exp = exp.set_index("metric").loc[wanted].reset_index()
exp_rows = [["Measure", "Free delivery", "Control", "Difference (95% CI)", "p-value"]]
for _, r in exp.iterrows():
    metric = r.metric
    if "conversion" in metric:
        a,b,d,lo,hi = [100*r[k] for k in ("free","control","diff","lo","hi")]
        vals = [f"{a:.2f}%", f"{b:.2f}%", f"{d:+.2f} pp ({lo:+.2f}, {hi:+.2f})", f"{r.p:.3f}"]
    elif "CM" in metric or "AOV" in metric:
        vals = [money(r.free), money(r.control), f"{money(r['diff'])} ({money(r.lo)}, {money(r.hi)})", f"{r.p:.3g}"]
    else:
        vals = [f"{r.free:.3f}", f"{r.control:.3f}", f"{r['diff']:+.3f} ({r.lo:+.3f}, {r.hi:+.3f})", f"{r.p:.3g}"]
    exp_rows.append([metric, *vals])
story += [grid_table(exp_rows, widths=[37*mm,28*mm,26*mm,62*mm,21*mm]), Spacer(1,3*mm),
          para("Night conversion did not clearly change: +0.35 percentage points (95% CI -0.43 to +1.14). Frequency rose, while night contribution per user and total variable contribution per user declined. The night order lift is real in this sample; it did not pay for itself.", "Copy"), novelty_chart,
          para("The weekly lift declines toward zero by week eight (slope p &lt; 0.001). That pattern is consistent with novelty, but eight weeks cannot distinguish novelty from other time-varying effects. Intervals are 95%; the readout is not adjusted for multiple comparisons. Per-order and per-converter outcomes are conditional and should be treated as descriptive.", "Small"),
          PageBreak(), para("05  /  BONUS ANALYSIS", "Kicker"), para("Habit, spillover and the next four weeks", "Section"),
          para("Do night users also order more by day? No persuasive spillover appears in the observational comparison: difference-in-differences is -0.007 day orders per week (95% CI -0.014 to +0.001). The randomised day-order estimate is +0.033 per assigned user (95% CI -0.026 to +0.091), also inconclusive.", "Copy"),
          para("Demand outlook", "Subhead"),
          para("The four-week forecast uses a day-of-week pattern and log trend, assuming the current policy continues. Reported holdout WAPE is 7.8% at 14 days and 8.3% at 28 days. Since the holdouts helped select the model, the error is likely optimistic; festivals, year-end effects and policy changes are not modeled.", "Copy"),
          para("Forecast orders per night, by city", "Subhead")]
fw = csv("forecast_weekly").reset_index(drop=True)
forecast_rows = [["Week ahead", "Bengaluru", "Gurugram", "Hyderabad", "Mumbai"]]
for i, row in fw.iterrows():
    forecast_rows.append([f"Week {i+1}", *[f"{int(round(row[c])):,}" for c in ["Bengaluru", "Gurugram", "Hyderabad", "Mumbai"]]])
story += [grid_table(forecast_rows, widths=[35*mm,35*mm,35*mm,35*mm,35*mm]),
          scenario_chart]
sc = csv("scenarios")
sc_rows = [["Scenario", "Night orders", "Contribution (Rs)"]]
for _, r in sc.iterrows():
    sc_rows.append([str(r.scenario), f"{int(r.night_orders):,}", money(r.night_cm, 0)])
story += [grid_table(sc_rows, widths=[92*mm,35*mm,47*mm]), Spacer(1,3*mm),
          para("A positive fee scenario is not a forecast of customer response. It assumes control-like behavior and needs a live, capped test. In the two healthier cities, starting with three stores per city gives a more defensible learning setup; the economics still depend on retaining demand and charging refunds correctly.", "Copy"),
          PageBreak(), para("06  /  AI JUDGMENT", "Kicker"), para("Useful acceleration. Human-readable checks.", "Section"),
          para("AI helped draft analysis SQL, statistics, charts, dashboard components and report text. The arithmetic for selected headline answers was independently recomputed in pandas by verify.py, then compared with the SQL outputs. This checks arithmetic, not every assumption; both implementation paths still require review.", "Copy"),
          para("One mistake caught: an early lift formula divided by a signed negative control margin. The resulting positive percentage made a larger loss look like a gain. The formula was corrected to use the absolute control value for descriptive magnitude, and the negative contribution difference is now reported directly with its confidence interval.", "Copy"),
          para("Method notes", "Subhead"),
          para("Launch cutoff: 28 September 2026, 00:00 IST. Night: order timestamp from 00:00 to before 04:00 IST. Contribution uses the provided cost sheet and includes shared cost over all 896 store-nights. Refund-adjusted contribution subtracts refunded GMV in full as a conservative sensitivity, not as the official contribution definition. Experiment analysis is at assigned-user level; the free arm has 21,098 users and control 20,902.", "Small")]

gate_rows = [
    ["Gate", "Measure", "Continue only when"],
    ["Economics", "Contribution after refunds, reviewed weekly", "The capped pilot reaches and sustains break-even."],
    ["Demand", "Paid-order volume and repeat behavior vs. a pre-set control", "Customers keep ordering after the free perk is removed."],
    ["Service", "On-time rate, refunds and customer complaints", "The reduced footprint meets a service target agreed before launch."],
]
story += [para("A cleaner next decision", "Subhead"),
          grid_table(gate_rows, widths=[28*mm,62*mm,84*mm]),
          Spacer(1,3*mm),
          Table([[para("Do not call a higher order count a win unless each incremental order improves contribution and the service promise still holds.", "Callout")]], colWidths=[174*mm], style=TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#EEF6F4")),("BOX",(0,0),(-1,-1),.5,colors.HexColor("#BBD9CC")),("LINEBEFORE",(0,0),(0,0),4,GREEN),("LEFTPADDING",(0,0),(-1,-1),10),("RIGHTPADDING",(0,0),(-1,-1),10),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8)]))]

report = SimpleDocTemplate(str(OUT/"report.pdf"), pagesize=A4, topMargin=17*mm, bottomMargin=19*mm, leftMargin=LEFT, rightMargin=RIGHT, title="Zippto Night Owl | decision report", author="Zippto Night Owl analysis")
report.build(story, onFirstPage=hero, onLaterPages=chrome)
print("Built outputs/report.pdf and outputs/cfo_memo.pdf")
