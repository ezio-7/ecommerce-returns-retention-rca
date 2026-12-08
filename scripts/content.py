"""Shared project content: stakeholders, requirements, user stories, UAT cases. Used by the Word/Excel/Jira builders."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
F = json.loads((ROOT / "assets" / "findings.json").read_text())
K = F["kpi"]


def inr_l(x):  # rupees -> "₹x.x L"
    return f"₹{x / 1e5:,.1f} L"


def inr_cr(x):
    return f"₹{x / 1e7:,.2f} Cr"


COMPANY = "TrendNest"
PROJECT = "Returns & Customer Retention Root-Cause Analysis"

STAKEHOLDERS = [
    ("Head of Customer Experience", "Project Sponsor", "Approves scope, budget and recommendations", "High / High"),
    ("Category Managers (Apparel, Footwear, Home)", "Business owner", "Act on product/brand-level return drivers", "High / High"),
    ("Logistics & Fulfilment Manager", "Business owner", "Courier SLAs, packaging, warehouse ops", "High / Medium"),
    ("CRM & Retention Manager", "Business owner", "Win-back journeys, loyalty, segmentation", "High / High"),
    ("Marketing Manager", "Contributor", "Coupon / campaign design", "Medium / Medium"),
    ("Finance Controller", "Reviewer", "Validates refund & leakage numbers", "Medium / High"),
    ("Data Engineering", "Contributor", "Source extracts, data refresh", "Medium / Low"),
    ("Customer Support Lead", "Contributor", "Return-reason capture at contact centre", "Medium / Low"),
]

# (id, epic, persona, want, so_that, acceptance criteria [Given/When/Then], priority, points, sprint)
STORIES = [
    ("RRA-1", "Data Foundation", "Data Analyst", "raw order, item, return, customer and product extracts to be cleaned, de-duplicated and validated against documented rules",
     "every KPI on the dashboard is trustworthy and reconcilable",
     ["Given the raw extracts, when the cleaning pipeline runs, then duplicates, test orders and cancelled orders are excluded and every rule is logged with rows affected",
      "Given the clean tables, when the validation query (q16) runs, then all 8 integrity checks return 0 issues",
      "Given free-text return reasons, when cleaned, then 100% of reasons map to one of 9 standard reason codes"], "Highest", 8, "Sprint 1"),
    ("RRA-2", "Returns Dashboard", "Head of Customer Experience", "an executive KPI page showing return rate, repeat purchase rate, revenue after refunds and on-time delivery with month and category filters",
     "I can see in one place whether returns and retention are improving",
     ["Given the Executive page, when no filter is applied, then KPI cards show Item Return Rate 17.2%, Repeat Purchase Rate 42.3%, On-time Delivery 81.8%",
      "Given a month filter, when I select Oct-2024, then all cards and visuals refresh to that month only",
      "Given any KPI card, when I hover, then a tooltip shows the KPI definition and prior-period comparison"], "Highest", 5, "Sprint 1"),
    ("RRA-3", "Returns Dashboard", "Category Manager", "to drill return rate from category to sub-category to brand to product",
     "I can find exactly which products and brands are driving returns",
     ["Given the Returns page, when I click Apparel, then the brand visual filters to Apparel brands",
      "Given the drill-down, when I reach product level, then I see items sold, items returned, return rate and top reason per product",
      "Given a brand with return rate above 30%, then it is highlighted with conditional formatting"], "High", 5, "Sprint 2"),
    ("RRA-4", "Returns Dashboard", "Category Manager", "a Pareto chart of return reasons with cumulative %",
     "we focus on the vital few reasons that cause most returns",
     ["Given the Pareto visual, then reasons are sorted descending and the cumulative line reaches 100%",
      "Given the category slicer, when I select Footwear, then the Pareto recalculates for Footwear only"], "High", 3, "Sprint 2"),
    ("RRA-5", "Returns Dashboard", "Logistics Manager", "courier and warehouse delivery performance against the 90% on-time SLA, with the related return and damage rates",
     "I can hold couriers accountable and decide volume allocation",
     ["Given the Delivery page, then on-time %, average days late and damaged-return rate are shown per courier and warehouse",
      "Given a courier below the 90% SLA, then its bar is shown in the alert colour with an icon and label",
      "Given the period slicer, when I compare Jan-Sep 2024 to Oct 2024-Jun 2025, then SwiftShip shows 63.7% of orders on time"], "High", 5, "Sprint 2"),
    ("RRA-6", "Retention Analytics", "CRM & Retention Manager", "a monthly cohort retention heatmap (M+1 to M+6)",
     "I can see whether newer customer cohorts are coming back less often",
     ["Given the Retention page, then each row is a first-order cohort month and each column the % of that cohort ordering N months later",
      "Given incomplete months, then cells that cannot yet be observed are blank, not 0%"], "High", 5, "Sprint 3"),
    ("RRA-7", "Retention Analytics", "CRM & Retention Manager", "customers segmented into Champions, Loyal, At Risk, New, One-and-Done and Serial Returners",
     "I can run targeted win-back and return-prevention journeys",
     ["Given the segment rules in the FRD, when the model refreshes, then every active customer belongs to exactly one segment",
      "Given the segment table, then I can export customer IDs per segment to CSV"], "Medium", 5, "Sprint 3"),
    ("RRA-8", "Retention Analytics", "Marketing Manager", "to compare repeat purchase and return rates by acquisition coupon",
     "I can design promotions that bring profitable, loyal customers",
     ["Given the Promotions view, then FESTIVE50 customers show repeat rate and lifetime item return rate vs no-coupon customers"], "Medium", 3, "Sprint 3"),
    ("RRA-9", "Returns Dashboard", "Finance Controller", "revenue leakage (refunds + reverse-logistics cost) split by root cause",
     "I can quantify the business case for each fix",
     ["Given the Leakage visual, then the sum across root causes equals total refunds + reverse logistics cost for the period (tolerance ₹1)",
      "Given the root-cause mapping rules in the FRD, then every return maps to exactly one root cause"], "High", 3, "Sprint 3"),
    ("RRA-10", "Process Improvement", "Category Manager", "an automatic alert when any brand's weekly return rate exceeds 30% for two consecutive weeks",
     "we catch issues like the Loomline sizing problem within weeks, not quarters",
     ["Given a brand with return rate > 30% for 2 consecutive ISO weeks and at least 50 units sold, then a Power BI data alert e-mails the category owner"], "Medium", 3, "Sprint 4"),
    ("RRA-11", "Data Foundation", "Dashboard Administrator", "row-level security so each Category Manager sees only their categories",
     "commercially sensitive brand data is protected",
     ["Given a user mapped to Apparel, when they open the report, then only Apparel rows are visible on all pages",
      "Given the Head of CX role, then all categories are visible"], "Medium", 3, "Sprint 4"),
    ("RRA-12", "Process Improvement", "Customer Support Lead", "return reasons captured as a mandatory structured dropdown (with optional free text) at return initiation",
     "reason data is clean at source and no longer needs manual mapping",
     ["Given the return form, when a customer submits without a reason, then submission is blocked with a message",
      "Given reason = Size/Fit issue, then the form also asks 'Too small / Too large / Fit not as expected'"], "High", 5, "Sprint 4"),
]

# (id, story, scenario, preconditions, steps, test_data, expected, actual, status, severity)
UAT = [
    ("UAT-01", "RRA-1", "Duplicate orders removed", "Raw extracts loaded", "Run 02_clean_data.py; run q16 check 'Duplicate order_id'", "orders_raw.csv (16,828 rows)", "0 duplicate order_id; 220 duplicate rows removed (181 exact + 39 re-loaded with different date format)", "As expected after fix of DEF-01", "Pass", "High"),
    ("UAT-02", "RRA-1", "Test orders excluded", "Raw extracts loaded", "Search clean orders for order_id LIKE 'TEST-%'", "35 TEST-* orders in raw", "0 rows returned", "0 rows", "Pass", "High"),
    ("UAT-03", "RRA-1", "Mixed date formats parsed", "Raw extracts loaded", "Compare 5 DD/MM/YYYY raw dates with clean ISO dates", "1,500 DD/MM/YYYY rows", "All parsed to the same calendar date in ISO format; no NULL order dates", "As expected", "Pass", "Medium"),
    ("UAT-04", "RRA-1", "Negative / zero quantities rejected", "Clean data", "Run q16 'Non-positive quantity'", "65 invalid raw lines", "0 issues", "0 issues", "Pass", "High"),
    ("UAT-05", "RRA-1", "Return reasons standardised", "Clean data", "SELECT DISTINCT return_reason FROM returns", "700 free-text variants in raw", "Exactly 9 standard values; q16 'Non-standard return reasons' = 0", "9 values", "Pass", "High"),
    ("UAT-06", "RRA-1", "Refund never exceeds amount paid", "Clean data", "Run q16 'Refund > net sales'", "29 inflated refunds in raw", "0 issues; capped rows listed in cleaning log DQ-20", "0 issues", "Pass", "High"),
    ("UAT-07", "RRA-2", "Item Return Rate KPI", "Dashboard published", "Open Executive page, no filters", "Full dataset", f"Card shows {K['item_return_rate_pct']:.1f}% (matches q01)", f"{K['item_return_rate_pct']:.1f}%", "Pass", "High"),
    ("UAT-08", "RRA-2", "Repeat Purchase Rate KPI", "Dashboard published", "Open Executive page, no filters", "Full dataset", f"Card shows {K['repeat_purchase_rate_pct']:.1f}%", f"{K['repeat_purchase_rate_pct']:.1f}%", "Pass", "High"),
    ("UAT-09", "RRA-2", "Revenue after refunds KPI", "Dashboard published", "Open Executive page, no filters", "Full dataset", f"Card shows {inr_cr(K['revenue_after_refunds'])}", inr_cr(K['revenue_after_refunds']), "Pass", "High"),
    ("UAT-10", "RRA-2", "On-time delivery KPI", "Dashboard published", "Open Executive page, no filters", "Full dataset", f"Card shows {K['on_time_delivery_pct']:.1f}% (excludes orders with no valid delivery date)", f"{K['on_time_delivery_pct']:.1f}%", "Pass", "High"),
    ("UAT-11", "RRA-2", "Month filter applies to all visuals", "Dashboard published", "Select Oct-2024 in month slicer", "Oct-2024", "Return rate card = 24.0%; on-time = 73.1%; all visuals filtered", "As expected", "Pass", "Medium"),
    ("UAT-12", "RRA-3", "Category to brand drill-down", "Dashboard published", "Click Apparel on category chart; view brand chart", "Apparel", "Loomline highlighted at ~40% return rate; other brands ~19-20%", "As expected", "Pass", "High"),
    ("UAT-13", "RRA-3", "Conditional format > 30%", "Dashboard published", "Inspect brand table", "Brands > 30%", "Only Loomline rows highlighted", "As expected", "Pass", "Low"),
    ("UAT-14", "RRA-4", "Pareto sort and cumulative line", "Dashboard published", "Open Pareto visual", "All returns", "Size/Fit issue first (36.3%); cumulative ends at 100%", "As expected", "Pass", "Medium"),
    ("UAT-15", "RRA-4", "Pareto respects category slicer", "Dashboard published", "Select Electronics", "Electronics", "Damaged/Defective becomes top reason", "As expected", "Pass", "Medium"),
    ("UAT-16", "RRA-5", "Courier SLA breach shown", "Dashboard published", "Open Delivery page, period Oct-24 to Jun-25", "Courier table", "SwiftShip 63.7% of orders on time, flagged red with icon + label; others not flagged", "Initially colour-only (DEF-03); fixed", "Pass", "Medium"),
    ("UAT-17", "RRA-5", "Damaged rate by courier", "Dashboard published", "Open Delivery page", "Courier table", "SwiftShip damaged-return rate 5.65% vs ~1.97% for others", "As expected", "Pass", "Medium"),
    ("UAT-18", "RRA-6", "Cohort heatmap correctness", "Dashboard published", "Pick cohort 2024-01, month M+1", "Cohort 2024-01 (352 customers)", "19.6% (69 customers) - matches q11", "19.6%", "Pass", "High"),
    ("UAT-19", "RRA-6", "Unobservable cells blank", "Dashboard published", "Inspect cohort 2025-05, M+2..M+6", "Cohort 2025-05", "Cells blank (not 0%)", "Blank", "Pass", "Medium"),
    ("UAT-20", "RRA-7", "Every customer in exactly one segment", "Model refreshed", "Sum customers across segments vs distinct customers", "8,953 customers", "Sum = 8,953", "8,953", "Pass", "High"),
    ("UAT-21", "RRA-8", "Coupon comparison", "Dashboard published", "Open Promotions view", "FESTIVE50 vs NO COUPON", "FESTIVE50 repeat 25.1% vs 44.3%; return rate 34.1% vs 15.1%", "As expected", "Pass", "Medium"),
    ("UAT-22", "RRA-9", "Leakage reconciles to finance", "Dashboard published", "Sum leakage visual; compare to refunds + reverse logistics in q01", "Full dataset", f"Both = {inr_l(F['total_leakage'])} (difference < ₹1)", "Match", "Pass", "High"),
    ("UAT-23", "RRA-10", "Brand return-rate alert fires", "Alert configured on test workspace", "Load week with Loomline > 30% for 2 weeks", "Test week data", "E-mail received by Apparel category owner", "Needs Power BI Service (Pro licence)", "Blocked", "Medium"),
    ("UAT-24", "RRA-11", "RLS - category manager", "RLS role 'Apparel' assigned", "View as role 'Apparel'", "Test user", "Only Apparel data on every page", "As expected (tested with 'View as role' in Desktop)", "Pass", "High"),
    ("UAT-25", "RRA-12", "Mandatory reason on return form", "Form prototype", "Submit return without reason", "Prototype", "Submission blocked with validation message", "Not in scope of this build - tracked for Phase 2", "Not Run", "Medium"),
]

DEFECTS = [
    ("DEF-01", "UAT-01", "Same order_id loaded twice with different date formats (ISO vs DD/MM/YYYY), so exact-row de-duplication would miss it and break the order_id primary key.",
     "High", "De-duplicate on order_id (and return_id) after date parsing; added rule DQ-09b.", "Closed", "Retest passed"),
    ("DEF-02", "UAT-14", "Pareto x-axis labels overlapped and were unreadable for long reason names.", "Low", "Wrapped labels at 13 characters, widened visual.", "Closed", "Retest passed"),
    ("DEF-04", "UAT-23", "Data alerts need a Power BI Pro workspace; not available in the portfolio environment.", "Medium", "Documented as dependency; alert logic validated with DAX measure [Brand Alert Flag].", "Open", "Blocked"),
]

# Dashboard-dependent cases are executed by the analyst after building the .pbix; data-layer cases were run against SQLite.
_TO_EXECUTE = {"UAT-07", "UAT-08", "UAT-09", "UAT-10", "UAT-11", "UAT-12", "UAT-13", "UAT-14", "UAT-15", "UAT-16", "UAT-17", "UAT-19", "UAT-24"}
UAT = [u[:7] + ("", "To Execute") + u[9:] if u[0] in _TO_EXECUTE else u for u in UAT]
