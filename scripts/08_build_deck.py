"""Build 09_Recommendation/Final_Recommendation.pptx (16:9)."""
import math
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt
from content import ROOT, F, K, inr_l, inr_cr

NAVY, INK, INK2 = RGBColor(0x1F, 0x38, 0x64), RGBColor(0x19, 0x19, 0x19), RGBColor(0x59, 0x59, 0x59)
RED, GREEN, BLUE_L, GREY_L, WHITE = RGBColor(0xC0, 0x30, 0x30), RGBColor(0x1E, 0x7B, 0x34), RGBColor(0xDD, 0xEB, 0xF7), RGBColor(0xF3, 0xF4, 0xF6), RGBColor(255, 255, 255)
A = ROOT / "assets"
Q = ROOT / "05_SQL" / "query_outputs"
pre, post, rep, opp = F["pre"], F["post"], F["repeat_90d"], F["opportunities"]

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
overflow = []


def tb(slide, x, y, w, h, paras, size=14, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, fill=None, line=None):
    """paras: str | list[str | (text, {opts})]"""
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)) if fill else slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        shp.fill.solid(); shp.fill.fore_color.rgb = fill
        if line:
            shp.line.color.rgb = line
        else:
            shp.line.fill.background()
        shp.shadow.inherit = False
    tf = shp.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    m = 0.12 if fill else 0.04
    tf.margin_left = tf.margin_right = Inches(m); tf.margin_top = tf.margin_bottom = Inches(0.06)
    paras = [paras] if isinstance(paras, str) else paras
    est = 0
    for i, p in enumerate(paras):
        text, o = (p, {}) if isinstance(p, str) else p
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = o.get("align", align)
        r = para.add_run(); r.text = text
        s = o.get("size", size)
        r.font.size = Pt(s); r.font.bold = o.get("bold", bold); r.font.color.rgb = o.get("color", color); r.font.name = "Calibri"
        para.space_after = Pt(o.get("after", 4))
        chars_per_line = max((w - 2 * m) * 72 / (s * 0.5), 1)
        est += math.ceil(max(len(text), 1) / chars_per_line) * s * 1.2 + o.get("after", 4)
    if est > (h - 0.12) * 72 + 2:
        overflow.append((len(prs.slides), paras[0] if isinstance(paras[0], str) else paras[0][0], round(est / 72, 2), h))
    return shp


def header(slide, title, kicker=None):
    tb(slide, 0.6, 0.35, 12.1, 0.9, title, size=23, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    if kicker:
        tb(slide, 0.6, 1.2, 12.1, 0.5, kicker, size=15, color=INK2)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.3), Inches(0.9), Inches(0.06))
    bar.fill.solid(); bar.fill.fore_color.rgb = RED; bar.line.fill.background()
    n = len(prs.slides)
    tb(slide, 11.8, 7.0, 1.0, 0.35, str(n), size=10, color=INK2, align=PP_ALIGN.RIGHT)
    tb(slide, 0.6, 7.0, 8, 0.35, "TrendNest Returns & Retention RCA  |  synthetic data, Jan 2024 - Jun 2025", size=10, color=INK2)


def pic(slide, name, x, y, w=None, h=None):
    slide.shapes.add_picture(str(A / f"{name}.png"), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)


def stat(slide, x, y, w, big, label, color=NAVY):
    tb(slide, x, y, w, 0.85, big, size=34, color=color, bold=True)
    tb(slide, x, y + 0.85, w, 0.75, label, size=12.5, color=INK2)


def table(slide, x, y, w, rows, col_w, size=12, header_fill=NAVY, row_h=0.42):
    t = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows))).table
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j); c.text = str(v)
            c.margin_left = c.margin_right = Inches(0.08); c.margin_top = c.margin_bottom = Inches(0.04)
            p = c.text_frame.paragraphs[0]; p.font.size = Pt(size); p.font.name = "Calibri"
            if i == 0:
                c.fill.solid(); c.fill.fore_color.rgb = header_fill; p.font.bold = True; p.font.color.rgb = WHITE
            else:
                c.fill.solid(); c.fill.fore_color.rgb = GREY_L if i % 2 == 0 else WHITE; p.font.color.rgb = INK
    return t


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# 1. Title -------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height); bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
tb(s, 0.9, 1.6, 11.5, 0.5, "TRENDNEST  |  BUSINESS ANALYSIS READOUT", size=14, color=RGBColor(0x9D, 0xC8, 0xF7), bold=True)
tb(s, 0.9, 2.2, 11.5, 1.9, "Why customers send products back and stop buying - and how to fix it", size=40, color=WHITE, bold=True)
tb(s, 0.9, 4.4, 11.5, 0.9, f"Root-cause analysis of {K['total_orders']:,.0f} orders and {K['active_customers']:,.0f} customers, Jan 2024 - Jun 2025, "
                            f"with a {inr_l(F['total_return_savings_annual'] + F['retention_upside_annual'])} a year improvement plan", size=18, color=RGBColor(0xDD, 0xEB, 0xF7))
tb(s, 0.9, 6.3, 11.5, 0.5, "Business Analyst  |  Recommendation to the Head of Customer Experience  |  Synthetic dataset for portfolio use", size=12, color=RGBColor(0x9D, 0xC8, 0xF7))

# 2. Executive summary ---------------------------------------------------
s = prs.slides.add_slide(BLANK)
header(s, "Executive summary: three fixable causes explain most of the decline")
stat(s, 0.6, 1.5, 3.9, f"{pre['item_return_rate']}% → {post['item_return_rate']}%", "Item return rate, Jan-Sep 2024 vs Oct 2024-Jun 2025", RED)
stat(s, 4.7, 1.5, 3.9, f"{rep['pre_avg']}% → {rep['q4_2024']}%", "90-day repeat purchase rate, earlier cohorts vs Q4-2024 cohort", RED)
stat(s, 8.8, 1.5, 3.9, inr_cr(F["total_leakage"]), "Lost to refunds + reverse logistics in 18 months", RED)
items = [
    ("1  Sizing. ", f"Private-label brand Loomline (launched Sep-24) is returned at {opp['R1 Loomline size standardisation + fit finder']['current_rate_pct']}%, twice its peers; 68% of those returns are size/fit."),
    ("2  Courier switch. ", f"Moving ~45% of volume to low-cost SwiftShip in Oct-24 cut on-time delivery from {pre['on_time']}% to {post['on_time']}% and nearly tripled damage returns."),
    ("3  Bad first orders kill loyalty. ", "Customers whose first order was late AND returned for a fault repeat at 11% vs 54% after a smooth first order. FESTIVE50 buyers repeat at 25% and return 34% of items."),
]
y = 3.35
for lead, body in items:
    box = tb(s, 0.6, y, 12.1, 0.78, [lead + body], size=14.5, fill=GREY_L)
    box.text_frame.paragraphs[0].runs[0].text = ""
    p = box.text_frame.paragraphs[0]; r1 = p.runs[0]; r1.text = lead; r1.font.bold = True; r1.font.color.rgb = NAVY
    r2 = p.add_run(); r2.text = body; r2.font.size = Pt(14.5); r2.font.color.rgb = INK; r2.font.name = "Calibri"
    y += 0.9
tb(s, 0.6, 6.15, 12.1, 0.7, [("Ask: approve 5 actions (slide 12). Together they are worth about "
                              f"{inr_l(F['total_return_savings_annual'] + F['retention_upside_annual'])} a year and should bring return rate back below 14% within two quarters.", {"bold": True})],
   size=15, color=GREEN)
notes(s, "Lead with the answer. Three causes, all of them started in Q4-2024, all fixable without tightening the return policy.")

# 3. The problem ---------------------------------------------------------
s = prs.slides.add_slide(BLANK)
header(s, "Returns jumped and delivery slipped in the same month: October 2024", "Both lines broke at once, which points to changes made in Q4-2024 rather than a gradual trend")
pic(s, "c01_return_rate_trend", 0.5, 1.85, w=6.2)
pic(s, "c02_on_time_trend", 6.75, 1.85, w=6.2)
tb(s, 0.6, 4.75, 12.1, 2.0, [
    "What changed in Oct-2024 (from stakeholder interviews):",
    "•  Logistics moved ~45% of volume (65% in the East) to SwiftShip to save on shipping cost",
    "•  Marketing ran the FESTIVE50 (50% off) acquisition campaign; new-customer volume doubled in Oct-Nov",
    "•  Private-label brand Loomline got top placement in Apparel and Footwear from Sep-24",
    "Note: Jun-2025 refunds are provisional because some returns are still in transit.",
], size=13.5)

# 4. Approach -------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
header(s, "Approach: from messy extracts to root causes in six weeks")
steps = [("Clean", "5 raw extracts, 22 data-quality rules; 1,500 date fixes, 700 reason codes standardised"),
         ("Model", "Star schema in SQL: orders, items, returns, customers, products"),
         ("Analyse", "16 SQL queries: KPIs, Pareto, drill-downs, cohorts, segments"),
         ("Diagnose", "Pareto + 5 Whys + fishbone, validated with category and logistics leads"),
         ("Visualise", "5-page Power BI dashboard; UAT with 25 test cases"),
         ("Recommend", "Actions sized in ₹, with owners, KPIs and a 90-day roadmap")]
for k, (h, b) in enumerate(steps):
    x = 0.6 + k * 2.07
    tb(s, x, 1.7, 1.9, 0.6, h, size=16, bold=True, color=WHITE, fill=NAVY, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
    tb(s, x, 2.4, 1.9, 1.9, b, size=12.5, fill=GREY_L)
table(s, 0.6, 4.75, 12.1, [
    ["Data in scope", "Raw rows", "Clean rows", "Key metrics"],
    ["Orders / order items", "16,828 / 28,213", f"{K['total_orders']:,.0f} / 28,003", "Return rate, revenue after refunds"],
    ["Returns", "5,001", "4,818", "Reasons, refunds, reverse-logistics cost"],
    ["Customers", "9,140", f"{K['active_customers']:,.0f}", "Repeat rate, cohorts, segments"],
], [3.0, 2.4, 2.4, 4.3], size=12.5)

# 5. Pareto ---------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
header(s, f"Pareto: top 3 reasons cause {F['top3_reasons_share']:.0f}% of returns; size/fit alone is 36%")
pic(s, "c03_pareto_reasons", 0.5, 1.45, w=8.2)
pic(s, "c04_return_rate_by_category", 8.85, 1.55, w=4.1)
tb(s, 8.9, 4.0, 3.9, 2.8, [
    ("What it tells us", {"bold": True, "color": NAVY}),
    "•  Apparel and Footwear sell 46% of items but cause 59% of refund value",
    "•  Size/fit is 57% of Apparel returns",
    "•  Damage leads in Electronics and Beauty, which points to handling and packaging",
], size=13)

# 6. Root cause 1 ---------------------------------------------------------
o1 = opp["R1 Loomline size standardisation + fit finder"]
s = prs.slides.add_slide(BLANK)
header(s, "Root cause 1: Loomline's sizing is off, so customers guess and send it back")
pic(s, "c05_brand_drilldown", 0.5, 1.5, w=6.6)
tb(s, 7.4, 1.6, 5.4, 4.9, [
    ("Evidence", {"bold": True, "color": NAVY}),
    f"•  Loomline is returned at {o1['current_rate_pct']}% vs about 19% for other Apparel/Footwear brands",
    "•  68-70% of Loomline returns are size/fit, vs about 40% for peers",
    "•  Loomline launched Sep-24 and was given 3x listing weight, so the problem scaled fast",
    ("So what", {"bold": True, "color": NAVY}),
    f"•  Bringing Loomline to peer level avoids about {o1['returns_avoided_annual']:,} returns and saves {inr_l(o1['savings_annual_inr'])} a year",
    "•  Fix at source (size spec) plus at the decision point (product page fit guidance)",
], size=14)

# 7. Root cause 2 ---------------------------------------------------------
o2 = opp["R2 Courier SLA & packaging (SwiftShip)"]
s = prs.slides.add_slide(BLANK)
header(s, "Root cause 2: the cheaper courier costs more than it saves")
pic(s, "c06_courier", 0.5, 1.5, w=8.0)
tb(s, 8.75, 1.5, 4.0, 5.2, [
    ("Evidence", {"bold": True, "color": NAVY}),
    "•  SwiftShip: 63% on-time vs 87-90% for the others",
    "•  Damage-return rate 5.7% vs 2.0%",
    "•  East region (65% SwiftShip) has the lowest on-time rate: 73.5%",
    ("So what", {"bold": True, "color": NAVY}),
    f"•  SwiftShip items are returned at {o2['current_rate_pct']}% vs {o2['target_rate_pct']}% on ExpressLane",
    f"•  Closing the gap is worth {inr_l(o2['savings_annual_inr'])} a year in returns alone, before counting the retention damage of late deliveries",
], size=13.5)

# 8. Root cause 3 & 4 -----------------------------------------------------
o3, o4 = opp["R3 Home Decor listing accuracy"], opp["R4 FESTIVE50 redesign / bracketing controls"]
coup = pd.read_csv(Q / "q10_coupon_impact.csv").query("customers > 10")
s = prs.slides.add_slide(BLANK)
header(s, "Root causes 3 & 4: misleading listings and a coupon that attracts returners")
tb(s, 0.6, 1.5, 5.9, 0.5, "Home Decor: 'Not as described'", size=17, bold=True, color=NAVY)
table(s, 0.6, 2.05, 5.9, [["Sub-category", "Return rate", "'Not as described' rate"],
                          ["Home Decor", "19.7%", "10.5%"], ["Other Home & Kitchen", "10.5-10.8%", "2.2-2.8%"]], [2.3, 1.6, 2.0], size=13)
tb(s, 0.6, 3.5, 5.9, 2.6, ["•  Likely cause: listings show styled, colour-edited photos with no dimensions. Confirm with a listing audit of the top 50 Home Decor items",
                           f"•  Fixing listings saves {inr_l(o3['savings_annual_inr'])} a year. The value is small, but it costs little and helps customer trust"], size=13.5)
tb(s, 6.9, 1.5, 5.9, 0.5, "FESTIVE50: 50% off for new customers", size=17, bold=True, color=NAVY)
table(s, 6.9, 2.05, 5.9, [["First-order coupon", "Customers", "Repeat rate", "Return rate"]] +
      [[r.acquisition_coupon, f"{r.customers:,}", f"{r.repeat_purchase_rate_pct}%", f"{r.lifetime_item_return_rate_pct}%"] for r in coup.itertuples()],
      [2.0, 1.3, 1.3, 1.3], size=13)
tb(s, 6.9, 4.05, 5.9, 2.6, ["•  About 35% of FESTIVE50 buyers ordered several sizes and returned the rest (bracketing)",
                           f"•  Guardrails (no multi-size baskets on deep discounts) save {inr_l(o4['savings_annual_inr'])} a year. Judge campaign ROI on revenue after refunds"], size=13.5)

# 9. Retention ------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
header(s, "Retention: a bad first order is the best predictor a customer won't return")
pic(s, "c07_first_experience_repeat", 0.5, 1.5, w=6.3)
pic(s, "c09_repeat_by_quarter", 7.0, 1.5, w=5.8)
tb(s, 0.6, 4.95, 12.1, 1.9, [
    "•  Repeat rate falls from 54% after a smooth first order to 30% after a faulty return, and to 11% after a late delivery plus a return",
    f"•  The Q4-2024 cohort repeats at {rep['q4_2024']}% within 90 days vs {rep['pre_avg']}% before; Q1-2025 has partly recovered to {rep['q1_2025']}% as festive volume normalised",
    f"•  Recovering half of the bad first experiences is worth about {inr_l(F['retention_upside_annual'])} a year in repeat revenue (AOV ₹{F['aov']:,.0f})",
], size=14)

# 10. Cohort + segments ---------------------------------------------------
seg = pd.read_csv(Q / "q13_customer_segments.csv")
s = prs.slides.add_slide(BLANK)
header(s, "Cohorts & segments: festive cohorts churn fastest; 18% are serial returners")
pic(s, "c08_cohort_heatmap", 0.5, 1.4, h=5.45)
table(s, 7.3, 1.55, 5.5, [["Segment", "% cust.", "% sales", "Return %"]] +
      [[r.segment, f"{r.pct_customers}%", f"{r.pct_net_sales}%", f"{r.avg_item_return_rate_pct}%"] for r in seg.itertuples()],
      [2.6, 0.95, 0.95, 0.95], size=12)
tb(s, 7.3, 4.75, 5.5, 2.1, [
    "•  Champions + Loyal are 21% of customers and 38% of sales: protect them first",
    "•  The At Risk group (27% of sales) is the win-back target",
    "•  Serial returners need policy, not discounts",
], size=13)

# 11. 5 Whys --------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
header(s, "5 Whys: tracing the two symptoms back to process gaps")
whys = [["", "Why are returns up?", "Why are fewer customers repeating?"],
        ["Why 1", "Apparel/Footwear returns rose sharply from Sep-24", "More first orders went badly: late, damaged or wrong size"],
        ["Why 2", "One new brand, Loomline, is returned at 2x its peers, mostly for size/fit", "Courier switch and Loomline sizing hit new customers hardest"],
        ["Why 3", "Loomline sizes differ from other brands and the product page gives no fit guidance", "No one follows up after a failed first order"],
        ["Why 4", "Private label launched with no fit testing and no size-chart standard", "Return data is not shared with the CRM team"],
        ["Why 5 (root)", "No quality gate links return data to product launch decisions", "Returns are treated as a cost to process, not a signal to act on"]]
t = table(s, 0.6, 1.5, 12.1, whys, [1.5, 5.3, 5.3], size=13, row_h=0.72)
for i in range(1, 6):
    t.cell(i, 0).text_frame.paragraphs[0].font.bold = True
tb(s, 0.6, 6.05, 12.1, 0.8, [("Fishbone check: People (no fit-testing owner), Process (no reason codes, no RCA forum), Product (sizing, listings), "
                              "Partners (courier SLA), Promotions (bracketing), Platform (no fit guidance).", {"color": INK2})], size=12.5)

# 12. Recommendations -----------------------------------------------------
s = prs.slides.add_slide(BLANK)
header(s, f"Recommendations: 5 actions worth about {inr_l(F['total_return_savings_annual'] + F['retention_upside_annual'])} a year")
rows = [["#", "Action", "Owner", "KPI it moves", "Annual value", "Effort"],
        ["1", "Re-grade Loomline to market size spec; brand size charts + 'fits small' badge + exchange-first for size returns", "Category - Apparel", "Loomline return rate 40% → 20%", inr_l(o1["savings_annual_inr"]), "Medium"],
        ["2", "Courier SLA scorecard; move volume off carriers < 85% on-time; fragile-packaging standard", "Logistics", "On-time 77% → 90%; damage 5.7% → 2%", inr_l(o2["savings_annual_inr"]), "Low"],
        ["3", "Service-recovery journey within 48 h of a late or faulty first order", "CRM", "90-day repeat 32% → 40%+", inr_l(F["retention_upside_annual"]), "Low"],
        ["4", "Deep-discount guardrails: block multi-size baskets, judge ROI after refunds", "Marketing", "Promo return rate 36% → 20%", inr_l(o4["savings_annual_inr"]), "Low"],
        ["5", "Structured return-reason codes + photo; Home Decor listing QA; weekly RCA review on the dashboard", "CX / Catalogue", "Not-as-described 10.5% → 2.5%", inr_l(o3["savings_annual_inr"]), "Medium"]]
table(s, 0.6, 1.5, 12.1, rows, [0.4, 5.0, 1.6, 2.5, 1.4, 1.2], size=12, row_h=0.8)
tb(s, 0.6, 6.3, 12.1, 0.62, [("Values are estimates based on Oct-24 to Jun-25 run-rates, annualised. Actions overlap partly (for example Loomline items shipped by SwiftShip), so the total is an upper bound.",
                             {"color": INK2})], size=11)

# 13. Roadmap -------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
header(s, "Roadmap and how we will know it's working")
cols = [("First 30 days: quick wins", ["Shift East volume off SwiftShip", "Turn on 'fits small' badges for Loomline", "Launch the service-recovery e-mail + coupon",
                                       "Publish the Power BI dashboard; weekly RCA review"]),
        ("Days 31-60: fix the process", ["Mandatory reason codes + photo in the return flow", "FESTIVE-type promo guardrails live",
                                         "Courier SLA clauses + packaging standard", "Home Decor listing QA checklist"]),
        ("Days 61-90: fix at source", ["Loomline re-graded production run", "Exchange-first flow for size returns",
                                       "Brand return-rate alert (> 30%)", "Phase 2 business case: ML fit finder"])]
for k, (h, its) in enumerate(cols):
    x = 0.6 + k * 4.1
    tb(s, x, 1.5, 3.9, 0.6, h, size=16, bold=True, color=WHITE, fill=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, x, 2.15, 3.9, 2.3, ["•  " + i for i in its], size=13.5, fill=GREY_L)
table(s, 0.6, 4.75, 12.1, [["KPI (dashboard page)", "Baseline", "Target, 2 quarters out"],
                           ["Item return rate (Executive)", f"{post['item_return_rate']}%", "< 14%"],
                           ["On-time delivery (Delivery)", f"{post['on_time']}%", ">= 90%"],
                           ["90-day repeat rate (Retention)", f"{rep['q4_2024']}%", "> 40%"],
                           ["Refunds as % of net sales (Leakage)", f"{post['value_return_rate']}%", "< 11%"]], [5.1, 3.0, 4.0], size=12.5, row_h=0.4)

# 14. Appendix ------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
header(s, "Appendix: method, data quality and assumptions")
tb(s, 0.6, 1.5, 6.0, 5.3, [
    ("Data quality (22 rules, all logged)", {"bold": True, "color": NAVY}),
    "•  Removed 140 duplicate customers, 220 duplicate orders and 110 duplicate returns",
    "•  Excluded 35 test orders, 88 cancelled orders and 65 zero or negative quantities",
    "•  Parsed 1,500 mixed-format dates; mapped 700 free-text reasons to 9 codes",
    "•  Capped 29 refunds that exceeded the amount paid (flagged to Finance)",
    "•  Post-load integrity checks: 8 of 8 return zero issues",
], size=13)
tb(s, 6.9, 1.5, 5.9, 5.3, [
    ("Definitions and assumptions", {"bold": True, "color": NAVY}),
    "•  Return rate = returned items / items sold; repeat rate = customers with 2+ orders",
    "•  On-time = delivered on or before the promised date (Standard 5 days, Express 2 days)",
    "•  Savings = avoided returns × average (refund + reverse logistics) per return",
    "•  Retention upside = half of bad-first-order customers moved to the smooth-order repeat rate × AOV × 1.7 orders",
    "•  Dataset is synthetic, built to mirror a mid-size Indian e-commerce retailer",
], size=13)

prs.save(ROOT / "09_Recommendation" / "Final_Recommendation.pptx")
print("deck saved,", len(prs.slides), "slides")
for o in overflow:
    print("POSSIBLE OVERFLOW slide", o)
