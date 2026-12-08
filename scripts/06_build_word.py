"""Build 01_Project_Charter/Project_Charter.docx and 02_BRD_FRD/BRD_FRD.docx."""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Inches, Cm
from content import ROOT, COMPANY, PROJECT, STAKEHOLDERS, STORIES, F, K, inr_l, inr_cr

NAVY = RGBColor(0x1F, 0x38, 0x64)
A = ROOT / "assets"


def new_doc(doc_title, subtitle, version_rows):
    d = Document()
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    for lvl, size in ((1, 15), (2, 12.5), (3, 11)):
        h = d.styles[f"Heading {lvl}"]; h.font.name = "Calibri"; h.font.size = Pt(size); h.font.color.rgb = NAVY; h.font.bold = True
    p = d.add_paragraph(); r = p.add_run(f"{COMPANY} (fictional retailer)"); r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    p = d.add_paragraph(); r = p.add_run(doc_title); r.font.size = Pt(24); r.bold = True; r.font.color.rgb = NAVY
    p = d.add_paragraph(); r = p.add_run(subtitle); r.font.size = Pt(13); r.font.color.rgb = RGBColor(0x40, 0x40, 0x40)
    grid(d, ["Field", "Value"], version_rows, widths=(1.8, 4.6))
    return d


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_fill); tcPr.append(sh)


def grid(d, headers, rows, widths=None, font=9.5):
    t = d.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        c = t.rows[0].cells[j]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(font); r.font.color.rgb = RGBColor(255, 255, 255)
        shade(c, "1F3864")
    for row in rows:
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = ""; r = cells[j].paragraphs[0].add_run(str(v)); r.font.size = Pt(font)
    if widths:
        for row in t.rows:
            for j, w in enumerate(widths):
                row.cells[j].width = Inches(w)
    d.add_paragraph()
    return t


def bullets(d, items, style="List Bullet"):
    for it in items:
        p = d.add_paragraph(style=style)
        if isinstance(it, tuple):
            p.add_run(it[0]).bold = True; p.add_run(it[1])
        else:
            p.add_run(it)


def para(d, text, bold_lead=None):
    p = d.add_paragraph()
    if bold_lead:
        p.add_run(bold_lead).bold = True
    p.add_run(text)
    return p


pre, post, rep = F["pre"], F["post"], F["repeat_90d"]

# ======================= PROJECT CHARTER =======================
d = new_doc("Project Charter", PROJECT, [
    ("Project ID", "BA-PRJ-02"), ("Sponsor", "Head of Customer Experience"), ("Prepared by", "Business Analyst"),
    ("Version / Date", "1.0 / 01-Jul-2025"), ("Status", "Approved for execution")])

d.add_heading("1. Background", 1)
para(d, f"{COMPANY} is a mid-size online fashion and lifestyle retailer selling Apparel, Footwear, Electronics, Home & Kitchen, Beauty and "
        f"Accessories across India. Between Jan 2024 and Jun 2025 it processed {K['total_orders']:,.0f} orders from {K['active_customers']:,.0f} customers "
        f"worth {inr_cr(K['net_sales'])} in net sales. Since Q4 2024 leadership has seen two worrying signals: more products are coming back, "
        "and fewer new customers are buying a second time.")

d.add_heading("2. Problem statement", 1)
para(d, f"The item return rate rose from {pre['item_return_rate']}% (Jan-Sep 2024) to {post['item_return_rate']}% (Oct 2024-Jun 2025), while the "
        f"90-day repeat purchase rate of new customers fell from {rep['pre_avg']}% to {rep['q4_2024']}% for the Q4-2024 cohort. Refunds and reverse "
        f"logistics cost the business {inr_cr(F['total_leakage'])} over the period. The root causes are not understood, so teams are reacting "
        "with blanket fixes (e.g., tightening the return window) that risk hurting customer experience further.")

d.add_heading("3. Objectives (SMART)", 1)
bullets(d, [
    ("Diagnose: ", "Identify and quantify the top root causes of returns and of lower repeat purchase within 6 weeks, using Pareto, 5 Whys and cohort analysis."),
    ("Monitor: ", "Deliver a Power BI dashboard that tracks return rate, repeat purchase rate, revenue after refunds and delivery performance, refreshed daily."),
    ("Improve: ", f"Recommend actions that bring item return rate back below 14% and lift 90-day repeat rate above 40% within two quarters of implementation."),
    ("Prove: ", "Size the financial impact of each recommendation so the sponsor can prioritise investment."),
])

d.add_heading("4. Scope", 1)
grid(d, ["In scope", "Out of scope"], [
    ("Orders, order items, returns, customers, products - Jan 2024 to Jun 2025", "Marketplace / third-party seller orders"),
    ("Data cleaning, validation and a documented data model", "Changes to source systems (ERP, OMS) - logged as recommendations"),
    ("Return-reason, category, brand, courier and warehouse analysis", "Pricing strategy and competitor benchmarking"),
    ("Cohort retention, repeat purchase and customer segmentation", "Building the ML-based fit/size recommender (Phase 2)"),
    ("Power BI dashboard, BRD/FRD, user stories, UAT", "Courier contract renegotiation (owned by Logistics)"),
    ("Final recommendations with business case", "Offline / store returns"),
], widths=(3.2, 3.2))

d.add_heading("5. Stakeholders", 1)
grid(d, ["Stakeholder", "Role", "Interest / responsibility", "Influence / Impact"], STAKEHOLDERS, widths=(1.9, 1.1, 2.4, 1.1))
para(d, "RACI: Sponsor = Accountable for sign-off; BA = Responsible for analysis, documentation and UAT; Category, Logistics and CRM managers = Consulted on "
        "root causes and Responsible for actions; Finance = Consulted on numbers; Data Engineering = Informed / supports data access.")

d.add_heading("6. Deliverables", 1)
grid(d, ["#", "Deliverable", "Tool", "Owner"], [
    (1, "Project charter (this document)", "Word", "BA"), (2, "BRD / FRD", "Word", "BA"),
    (3, "AS-IS and TO-BE returns process flows", "draw.io", "BA"), (4, "Cleaned dataset + cleaning log", "Excel / Python", "BA"),
    (5, "SQL data model and analysis queries", "SQL", "BA"), (6, "Interactive dashboard (5 pages)", "Power BI", "BA"),
    (7, "User stories with acceptance criteria", "Jira", "BA / Product Owner"), (8, "UAT test cases, defect log, sign-off", "Excel", "BA / Business users"),
    (9, "Final recommendation deck", "PowerPoint", "BA / Sponsor"),
], widths=(0.4, 3.4, 1.3, 1.4))

d.add_heading("7. Milestones", 1)
grid(d, ["Week", "Milestone", "Exit criterion"], [
    ("1", "Kick-off, stakeholder interviews, charter sign-off", "Charter approved"),
    ("2", "Data extraction, profiling and cleaning", "Validation checks = 0 issues"),
    ("3", "BRD / FRD and process mapping", "BRD signed by sponsor"),
    ("3-4", "SQL analysis: Pareto, cohort, segmentation, 5 Whys", "Findings reviewed with category & logistics leads"),
    ("4-5", "Power BI dashboard build (2 sprints)", "Stories RRA-1..RRA-9 accepted"),
    ("5", "UAT and defect fixing", "All High-severity cases passed"),
    ("6", "Recommendation readout to leadership", "Actions and owners agreed"),
], widths=(0.6, 3.4, 2.5))

d.add_heading("8. Success metrics", 1)
grid(d, ["KPI", "Baseline (Oct-24 to Jun-25)", "Target (2 quarters post-launch)"], [
    ("Item return rate", f"{post['item_return_rate']}%", "< 14%"),
    ("90-day repeat purchase rate (new customers)", f"{rep['q4_2024']}% - {rep['q1_2025']}%", "> 40%"),
    ("On-time delivery", f"{post['on_time']}%", ">= 90% (SLA)"),
    ("Refunds as % of net sales", f"{post['value_return_rate']}%", "< 11%"),
    ("Revenue after refunds", "Tracked monthly", "+3% vs baseline run-rate"),
], widths=(2.6, 1.9, 1.9))

d.add_heading("9. Assumptions, constraints, risks", 1)
grid(d, ["Type", "Description", "Mitigation"], [
    ("Assumption", "Return reason selected by the customer reflects the real reason", "Validate with QC inspection notes for a sample of returns"),
    ("Assumption", "Courier proof-of-delivery dates are accurate", "Reconcile with customer delivery-confirmation events"),
    ("Constraint", "Read-only access to production data; no PII leaves the analytics environment", "Mask names/emails; use customer_id only"),
    ("Risk", "Free-text reasons are inconsistent and may be misclassified", "Mapping table reviewed by Customer Support Lead"),
    ("Risk", "Recent months under-report returns (returns still in transit)", "Flag Jun-2025 as provisional; use 30-day return window"),
    ("Risk", "Stakeholders disagree on root cause (e.g., brand vs courier)", "Show evidence at brand x courier level; agree in RCA workshop"),
], widths=(1.0, 3.1, 2.4))

d.add_heading("10. Approval", 1)
grid(d, ["Name / Role", "Signature", "Date"], [("Head of Customer Experience (Sponsor)", "", ""), ("Business Analyst", "", "")], widths=(3, 2, 1.4))
d.save(ROOT / "01_Project_Charter" / "Project_Charter.docx")
print("charter saved")

# ======================= BRD / FRD =======================
d = new_doc("Business & Functional Requirements (BRD / FRD)", "Returns & Retention Analytics Dashboard and Process Improvements", [
    ("Document ID", "BRD-FRD-RRA-01"), ("Version / Date", "1.0 / 08-Jul-2025"), ("Author", "Business Analyst"),
    ("Approvers", "Head of CX (Sponsor), Category Manager - Apparel, Logistics Manager, CRM Manager"), ("Related", "Project Charter BA-PRJ-02, Jira epic RRA")])

d.add_heading("Part A - Business Requirements (BRD)", 1)
d.add_heading("A1. Business objective", 2)
para(d, "Give business owners a single, trusted view of why customers return products and why they stop buying, so they can fix the causes at source and "
        "protect revenue after refunds.")
d.add_heading("A2. Current state (AS-IS) pain points", 2)
bullets(d, [
    "Return reasons are free text; Customer Support re-keys them inconsistently ('too small', 'Wrong Size', 'fit not good').",
    "Return rate is reported monthly in Excel at total level only - no view by brand, courier or warehouse.",
    "No one owns repeat-purchase or cohort retention reporting; churn is noticed only in quarterly revenue reviews.",
    "Courier performance is reported by the courier itself; no independent on-time metric vs the promised date.",
    "Promotions are judged on first-order revenue, not on returns or repeat behaviour of the customers they acquire.",
])
d.add_heading("A3. Business requirements", 2)
grid(d, ["ID", "Requirement", "Priority (MoSCoW)", "Stakeholder"], [
    ("BR-01", "Measure item return rate, value return rate and refunds by month, category, sub-category, brand and product", "Must", "Category Managers"),
    ("BR-02", "Identify the vital few return reasons that drive most returns (Pareto) overall and by category", "Must", "Category Managers"),
    ("BR-03", "Measure delivery performance against the promised date by courier and warehouse and link it to returns", "Must", "Logistics"),
    ("BR-04", "Track repeat purchase rate and monthly cohort retention for new customers", "Must", "CRM"),
    ("BR-05", "Segment customers by purchase and return behaviour for targeted journeys", "Should", "CRM"),
    ("BR-06", "Evaluate promotions on returns and repeat purchase, not only first-order revenue", "Should", "Marketing"),
    ("BR-07", "Quantify revenue leakage (refunds + reverse logistics) by root cause", "Must", "Finance"),
    ("BR-08", "Alert owners early when a brand's return rate spikes", "Could", "Category Managers"),
    ("BR-09", "Capture return reasons as structured codes at source", "Should", "Customer Support"),
    ("BR-10", "Restrict commercially sensitive brand data by category", "Should", "Head of CX"),
], widths=(0.6, 3.7, 1.0, 1.2))
d.add_heading("A4. KPI definitions (single source of truth)", 2)
grid(d, ["KPI", "Formula", "Grain / notes"], [
    ("Item Return Rate", "Returned order items / total order items", "Excludes cancelled and test orders"),
    ("Value Return Rate", "Refund amount / net sales", "Refund capped at amount paid"),
    ("Revenue after Refunds", "Net sales - refunds", "Net sales = qty x price x (1 - discount)"),
    ("Repeat Purchase Rate", "Customers with >= 2 orders / customers with >= 1 order", "Customer grain; also 90-day version per cohort"),
    ("Cohort Retention (M+n)", "Customers of cohort ordering in month n / cohort size", "Cohort = month of first valid order"),
    ("On-time Delivery %", "Orders delivered on or before promised date / orders with valid delivery date", "Promise: Standard 5 days, Express 2 days"),
    ("Reverse Logistics Cost", "Pickup + processing cost per return", "From 3PL invoices"),
], widths=(1.5, 2.9, 2.1))
d.add_heading("A5. Assumptions & dependencies", 2)
bullets(d, ["Daily extracts from OMS (orders, items), Returns Management System and CRM available by 06:00 IST.",
            "Power BI Pro licences for report consumers; Power BI Service workspace for alerts and RLS.",
            "Reason-code mapping table owned and maintained by Customer Support Lead."])

d.add_heading("Part B - Functional Requirements (FRD)", 1)
d.add_heading("B1. Data requirements & model", 2)
para(d, "Star schema: fact tables ORDER_ITEMS (grain = one product line in an order) and RETURNS (grain = one returned line), header table ORDERS, "
        "dimensions CUSTOMERS, PRODUCTS and a generated DATE table. Relationships: ORDER_ITEMS[order_id] -> ORDERS (many-to-one), "
        "ORDER_ITEMS[product_id] -> PRODUCTS, ORDERS[customer_id] -> CUSTOMERS, RETURNS[order_item_id] -> ORDER_ITEMS (one-to-zero-or-one).")
grid(d, ["ID", "Data quality rule", "Action"], [
    ("DQ-01/07/16", "Duplicate customers, orders, returns", "Keep first record per business key"),
    ("DQ-08/10", "Test orders and cancelled orders", "Exclude from all KPIs"),
    ("DQ-09", "Mixed date formats", "Parse DD/MM/YYYY and ISO to ISO date"),
    ("DQ-11", "Delivery date before order date", "Null the delivery date; exclude from delivery KPIs"),
    ("DQ-14/15", "Quantity <= 0; price > 3x catalogue", "Exclude / replace with catalogue price"),
    ("DQ-18/19", "Free-text or missing return reason", "Map to 9 standard codes / 'Not specified'"),
    ("DQ-20", "Refund > amount paid", "Cap at line net sales and flag to Finance"),
], widths=(1.2, 2.6, 2.7))
para(d, "Full rule list with row counts: 04_Data/Data_Cleaning_Workbook.xlsx > Cleaning_Log.", None)

d.add_heading("B2. Functional requirements", 2)
grid(d, ["FR ID", "Functional requirement", "Traces to", "Jira"], [
    ("FR-01", "Pipeline cleans raw extracts per DQ rules, logs rows affected and loads the star schema; validation query returns 0 issues", "BR-01..07", "RRA-1"),
    ("FR-02", "Executive page: KPI cards (Item Return Rate, Repeat Purchase Rate, Revenue after Refunds, On-time %), monthly trend lines, slicers for month, category, region", "BR-01, BR-03, BR-04", "RRA-2"),
    ("FR-03", "Returns page: return rate by category with drill-through to sub-category, brand, product; brands > 30% highlighted", "BR-01", "RRA-3"),
    ("FR-04", "Pareto visual of return reasons with cumulative % line, filterable by category", "BR-02", "RRA-4"),
    ("FR-05", "Delivery page: on-time %, avg days late and damaged-return rate by courier and warehouse; SLA breach (< 90%) shown with icon + label", "BR-03", "RRA-5"),
    ("FR-06", "Retention page: cohort heatmap M+1..M+6; unobservable cells blank", "BR-04", "RRA-6"),
    ("FR-07", "Segmentation table per rules in B3 with export to CSV", "BR-05", "RRA-7"),
    ("FR-08", "Promotions view: repeat rate and lifetime return rate by acquisition coupon", "BR-06", "RRA-8"),
    ("FR-09", "Leakage visual by root cause; totals reconcile to refunds + reverse logistics", "BR-07", "RRA-9"),
    ("FR-10", "Data alert when brand weekly return rate > 30% for 2 consecutive weeks with >= 50 units", "BR-08", "RRA-10"),
    ("FR-11", "Row-level security by category; Head of CX sees all", "BR-10", "RRA-11"),
    ("FR-12", "Return form: mandatory reason dropdown (9 codes) with size sub-reason", "BR-09", "RRA-12"),
], widths=(0.6, 4.0, 1.0, 0.7))

d.add_heading("B3. Business rules", 2)
grid(d, ["Rule", "Definition"], [
    ("Segment: Serial Returners", "Item return rate >= 50% (evaluated first)"),
    ("Segment: Champions", ">= 3 orders and last order within 90 days"),
    ("Segment: Loyal", ">= 2 orders and last order within 180 days"),
    ("Segment: At Risk", ">= 2 orders and last order > 180 days ago"),
    ("Segment: New - Yet to Repeat", "1 order within the last 90 days"),
    ("Segment: One-and-Done", "1 order more than 90 days ago"),
    ("Root cause mapping", "Size/Fit -> Sizing; Damaged + SwiftShip -> Courier handling; Arrived late -> Late delivery; Not as described -> Listing accuracy; "
                           "Multiple sizes or FESTIVE50 -> Promo bracketing; remaining Damaged/Quality -> Product QC; else Other"),
    ("Late delivery", "actual_delivery_date > promised_delivery_date"),
], widths=(1.9, 4.6))

d.add_heading("B4. Dashboard wireframe (pages)", 2)
grid(d, ["Page", "Primary user", "Key visuals"], [
    ("1. Executive Overview", "Head of CX", "4 KPI cards, return-rate trend, on-time trend, revenue after refunds by month"),
    ("2. Return Drivers", "Category Managers", "Return rate by category -> brand drill, Pareto of reasons, reason x category matrix"),
    ("3. Delivery Performance", "Logistics", "Courier and warehouse scorecard vs SLA, damaged-return rate, days-late distribution"),
    ("4. Customer Retention", "CRM", "Cohort heatmap, 90-day repeat rate by quarter, first-order experience vs repeat, segments"),
    ("5. Revenue Leakage & Promotions", "Finance, Marketing", "Leakage by root cause, coupon impact table"),
], widths=(1.6, 1.3, 3.6))

d.add_heading("B5. Non-functional requirements", 2)
grid(d, ["ID", "Requirement"], [
    ("NFR-01", "Daily scheduled refresh completes by 07:00 IST; refresh failure e-mails the BI admin"),
    ("NFR-02", "Each page renders in < 5 seconds for 1 year of data"),
    ("NFR-03", "No direct PII (name, e-mail, phone) on any page; customer_id only"),
    ("NFR-04", "Colour is never the only signal: status uses icon + label; palette checked for colour-blind safety"),
    ("NFR-05", "All KPI definitions shown in tooltips and in an 'About' page"),
], widths=(0.8, 5.7))

d.add_heading("B6. TO-BE process changes", 2)
bullets(d, [
    ("Return initiation: ", "structured reason codes + size sub-reason; photo mandatory for Damaged/Not as described."),
    ("Fit guidance: ", "brand-specific size charts and a 'fits small/large' badge from return data on PDPs."),
    ("Courier governance: ", "weekly SLA scorecard; volume shifts away from couriers below 85% for 2 consecutive weeks; fragile-item packaging standard."),
    ("Catalogue QA: ", "Home Decor listings require true-colour photos and dimensions before go-live."),
    ("Promotion guardrails: ", "deep-discount codes exclude multi-size baskets; returns netted out of campaign ROI."),
    ("Service recovery: ", "customers whose first order was late or returned for a fault get a proactive apology + next-order incentive within 48 hours."),
])
para(d, "See 03_Process_Flows/returns_process.drawio for the AS-IS and TO-BE swimlane diagrams.")

d.add_heading("B7. Acceptance", 2)
para(d, "Acceptance criteria per requirement are written as Given/When/Then in the Jira stories (07_Jira) and verified through the UAT test cases "
        "(08_UAT/UAT_Test_Cases.xlsx > Traceability).")
d.save(ROOT / "02_BRD_FRD" / "BRD_FRD.docx")
print("BRD/FRD saved")
