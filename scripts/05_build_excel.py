"""Build 04_Data/Data_Cleaning_Workbook.xlsx and 08_UAT/UAT_Test_Cases.xlsx."""
import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from content import ROOT, UAT, DEFECTS, STORIES, F, K

NAVY, BLUE_L, GREY_L = "1F3864", "DDEBF7", "F2F2F2"
HEAD = PatternFill("solid", fgColor=NAVY)
THIN = Border(*(Side(style="thin", color="BFBFBF"),) * 4)
WRAP = Alignment(wrap_text=True, vertical="top")


def table(ws, df, start_row=1, widths=None, wrap=False):
    for j, col in enumerate(df.columns, 1):
        c = ws.cell(start_row, j, col)
        c.font, c.fill, c.alignment, c.border = Font(bold=True, color="FFFFFF"), HEAD, Alignment(wrap_text=True, vertical="center"), THIN
    for i, row in enumerate(df.itertuples(index=False), start_row + 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(i, j, None if pd.isna(v) else v)
            if wrap:
                c.alignment, c.border = WRAP, THIN
    ws.freeze_panes = ws.cell(start_row + 1, 1)
    ws.auto_filter.ref = f"A{start_row}:{get_column_letter(df.shape[1])}{start_row + len(df)}"
    for j, col in enumerate(df.columns, 1):
        w = (widths or {}).get(col) or min(max(len(str(col)), *(len(str(x)) for x in df[col].head(200))) + 2, 45)
        ws.column_dimensions[get_column_letter(j)].width = w


def title(ws, text, sub=None):
    ws["A1"] = text; ws["A1"].font = Font(bold=True, size=14, color=NAVY)
    if sub:
        ws["A2"] = sub; ws["A2"].font = Font(italic=True, color="666666")


# =============== Data cleaning workbook ===============
clean = ROOT / "04_Data" / "clean"
con = sqlite3.connect(ROOT / "05_SQL" / "returns_rca.db")
wb = Workbook()

ws = wb.active; ws.title = "README"
title(ws, "TrendNest Returns & Retention RCA - Data Cleaning Workbook", "Synthetic dataset modelled on a mid-size Indian e-commerce retailer, Jan 2024 - Jun 2025")
rows = [("Sheet", "Purpose"),
        ("Data_Profile", "Row counts, columns and null cells per table - raw vs clean"),
        ("Cleaning_Log", "Every data-quality rule applied (DQ-01..DQ-22), issue found, action taken, rows affected"),
        ("Data_Dictionary", "Field-level definitions for the 5 clean tables + derived fields"),
        ("Raw_Returns_Sample", "First 300 raw return rows - shows the free-text reasons and defects before cleaning"),
        ("Item_Fact", "Clean, analysis-ready line-item table (one row per order item, enriched with category, courier, return flag)"),
        ("KPI_Analysis", "Live Excel formulas (COUNTIFS / SUMIFS) over Item_Fact - return rate by category, courier, month"),
        ("Validation", "Post-load integrity checks from SQL (q16) - all must be 0"),
        ("", ""),
        ("Source files", "04_Data/raw/*_raw.csv  ->  scripts/02_clean_data.py  ->  04_Data/clean/*.csv  ->  05_SQL/returns_rca.db")]
for i, (a, b) in enumerate(rows, 4):
    ws.cell(i, 1, a).font = Font(bold=(i == 4)); ws.cell(i, 2, b)
ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 22, 110

ws = wb.create_sheet("Data_Profile")
prof = pd.read_csv(clean / "_profile.csv")
prof["rows_removed"] = prof.raw_rows - prof.clean_rows
prof["pct_removed"] = (prof.rows_removed / prof.raw_rows).round(4)
table(ws, prof)
for r in range(2, len(prof) + 2):
    ws.cell(r, 7).number_format = "0.0%"

ws = wb.create_sheet("Cleaning_Log")
table(ws, pd.read_csv(clean / "_cleaning_log.csv"), widths={"issue": 55, "action": 55}, wrap=True)

ws = wb.create_sheet("Data_Dictionary")
dd = [
    ("customers", "customer_id", "Text (PK)", "Unique customer key", "C100000"),
    ("customers", "region / state / city", "Text", "Delivery geography; state abbreviations expanded during cleaning", "West / Maharashtra / Pune"),
    ("customers", "acquisition_channel", "Text", "Marketing channel of first visit", "Paid Social"),
    ("customers", "first_order_date", "Date (derived)", "Date of first valid (non-cancelled, non-test) order", "2024-10-14"),
    ("customers", "cohort_month", "Text (derived)", "YYYY-MM of first_order_date - used for cohort retention", "2024-10"),
    ("products", "category / sub_category / brand", "Text", "Merchandise hierarchy", "Apparel / Jeans / Loomline"),
    ("products", "unit_price / unit_cost", "Decimal (₹)", "Catalogue price and landed cost; missing cost imputed (DQ-06)", "1,499 / 640"),
    ("orders", "order_id", "Text (PK)", "Unique order key", "O500123"),
    ("orders", "coupon_code", "Text", "Promotion code used (upper-cased)", "FESTIVE50"),
    ("orders", "courier / warehouse", "Text", "Last-mile partner and fulfilling warehouse", "SwiftShip / WH-KOL"),
    ("orders", "promised_delivery_date", "Date", "Date promised at checkout (Standard 5 days, Express 2 days)", "2024-11-03"),
    ("orders", "actual_delivery_date", "Date", "Proof-of-delivery date; NULL if invalid (DQ-11)", "2024-11-06"),
    ("orders", "days_late / is_late", "Int (derived)", "actual - promised; is_late = 1 if days_late > 0", "3 / 1"),
    ("order_items", "quantity", "Int", "Units in line; must be > 0", "1"),
    ("order_items", "discount_pct", "Decimal", "Coupon discount applied to the line", "0.50"),
    ("order_items", "net_sales", "Decimal (derived)", "quantity x unit_price x (1 - discount_pct)", "749.50"),
    ("returns", "return_reason", "Text", "Standardised to 9 codes (DQ-18/19)", "Size/Fit issue"),
    ("returns", "return_status", "Text", "Refunded / Rejected / In Transit", "Refunded"),
    ("returns", "refund_amount", "Decimal (₹)", "Amount refunded; capped at line net_sales (DQ-20)", "749.50"),
    ("returns", "reverse_logistics_cost", "Decimal (₹)", "Pickup + processing cost borne by TrendNest", "120.00"),
    ("KPI", "Item Return Rate", "Measure", "Returned line items / total line items", f"{K['item_return_rate_pct']}%"),
    ("KPI", "Repeat Purchase Rate", "Measure", "Customers with >= 2 orders / customers with >= 1 order", f"{K['repeat_purchase_rate_pct']}%"),
    ("KPI", "Revenue after Refunds", "Measure", "Net sales - refunds", f"₹{K['revenue_after_refunds']:,.0f}"),
    ("KPI", "On-time Delivery %", "Measure", "Orders delivered on/before promise date / orders with valid delivery date", f"{K['on_time_delivery_pct']}%"),
]
table(ws, pd.DataFrame(dd, columns=["table", "field", "type", "definition / business rule", "example"]), widths={"definition / business rule": 70}, wrap=True)

ws = wb.create_sheet("Raw_Returns_Sample")
table(ws, pd.read_csv(ROOT / "04_Data" / "raw" / "returns_raw.csv").head(300))

fact = pd.read_sql_query("""
    SELECT oi.order_item_id, oi.order_id, o.customer_id, o.order_date, strftime('%Y-%m', o.order_date) AS order_month,
           p.category, p.sub_category, p.brand, o.courier, o.warehouse, COALESCE(o.coupon_code,'') AS coupon_code,
           o.is_late, oi.quantity, oi.net_sales,
           CASE WHEN r.return_id IS NULL THEN 0 ELSE 1 END AS is_returned,
           COALESCE(r.return_reason,'') AS return_reason, COALESCE(r.refund_amount,0) AS refund_amount
    FROM order_items oi JOIN orders o ON o.order_id=oi.order_id JOIN products p ON p.product_id=oi.product_id
    LEFT JOIN returns r ON r.order_item_id=oi.order_item_id ORDER BY o.order_date""", con)
ws = wb.create_sheet("Item_Fact")
table(ws, fact)
n = len(fact) + 1

ws = wb.create_sheet("KPI_Analysis")
title(ws, "KPI analysis with live Excel formulas over Item_Fact", "Change nothing here - formulas recalculate if Item_Fact is refreshed")
ws["A4"], ws["B4"] = "Item return rate (overall)", f"=SUM(Item_Fact!O2:O{n})/COUNTA(Item_Fact!A2:A{n})"
ws["A5"], ws["B5"] = "Refunds (₹)", f"=SUM(Item_Fact!Q2:Q{n})"
ws["A6"], ws["B6"] = "Net sales (₹)", f"=SUM(Item_Fact!N2:N{n})"
ws["A7"], ws["B7"] = "Revenue after refunds (₹)", "=B6-B5"
for r, fmt in [(4, "0.0%"), (5, "₹#,##0"), (6, "₹#,##0"), (7, "₹#,##0")]:
    ws.cell(r, 2).number_format = fmt; ws.cell(r, 1).font = Font(bold=True)


def block(ws, top, label, col_letter, values):
    hdr = [label, "Items sold", "Items returned", "Return rate", "Refunds (₹)"]
    for j, h in enumerate(hdr, 1):
        c = ws.cell(top, j, h); c.font, c.fill = Font(bold=True, color="FFFFFF"), HEAD
    for i, v in enumerate(values, top + 1):
        ws.cell(i, 1, v)
        ws.cell(i, 2, f'=COUNTIFS(Item_Fact!{col_letter}2:{col_letter}{n},A{i})')
        ws.cell(i, 3, f'=COUNTIFS(Item_Fact!{col_letter}2:{col_letter}{n},A{i},Item_Fact!O2:O{n},1)')
        ws.cell(i, 4, f'=IFERROR(C{i}/B{i},0)').number_format = "0.0%"
        ws.cell(i, 5, f'=SUMIFS(Item_Fact!Q2:Q{n},Item_Fact!{col_letter}2:{col_letter}{n},A{i})').number_format = "₹#,##0"
    rng = f"D{top + 1}:D{top + len(values)}"
    ws.conditional_formatting.add(rng, CellIsRule(operator="greaterThan", formula=["0.2"], fill=PatternFill("solid", fgColor="F8CBAD"), font=Font(bold=True)))
    return top + len(values) + 2


r = block(ws, 9, "Category", "F", sorted(fact.category.unique()))
r = block(ws, r, "Courier", "I", sorted(fact.courier.unique()))
r = block(ws, r, "Brand", "H", sorted(fact[fact.category.isin(["Apparel", "Footwear"])].brand.unique()))
r = block(ws, r, "Order month", "E", sorted(fact.order_month.unique()))
for col, w in zip("ABCDE", (28, 12, 15, 12, 16)):
    ws.column_dimensions[col].width = w

ws = wb.create_sheet("Validation")
table(ws, pd.read_csv(ROOT / "05_SQL" / "query_outputs" / "q16_data_validation_checks.csv"))
ws.column_dimensions["A"].width = 36
wb.save(ROOT / "04_Data" / "Data_Cleaning_Workbook.xlsx")
print("cleaning workbook saved")

# =============== UAT workbook ===============
wb = Workbook()
ws = wb.active; ws.title = "UAT_Summary"
title(ws, "UAT - TrendNest Returns & Retention Dashboard", "Version 1.0 | Environment: Power BI Desktop + SQLite source | Scope: user stories RRA-1 .. RRA-12")
summary = [("Status", "Count"), ("Pass", None), ("Fail", None), ("To Execute", None), ("Blocked", None), ("Not Run", None), ("Total", None)]
for i, (a, _) in enumerate(summary, 4):
    ws.cell(i, 1, a)
    if i == 4:
        ws.cell(i, 2, "Count")
        for c in (1, 2):
            ws.cell(i, c).font, ws.cell(i, c).fill = Font(bold=True, color="FFFFFF"), HEAD
    elif a == "Total":
        ws.cell(i, 2, "=SUM(B5:B9)"); ws.cell(i, 1).font = Font(bold=True)
    else:
        ws.cell(i, 2, f'=COUNTIF(Test_Cases!J:J,A{i})')
ws["A12"], ws["B12"] = "Pass rate (executed)", '=IFERROR(B5/(B5+B6),0)'; ws["B12"].number_format = "0%"
ws["A14"] = "Entry criteria"; ws["A14"].font = Font(bold=True)
ws["A15"] = "Data validation checks (q16) all 0; dashboard published to test workspace; test users and RLS roles configured."
ws["A17"] = "Exit criteria"; ws["A17"].font = Font(bold=True)
ws["A18"] = "100% of High-severity cases passed; no open High defects; sponsor sign-off recorded on Sign_Off sheet."
ws["A20"] = "How to use"; ws["A20"].font = Font(bold=True)
ws["A21"] = "Data-layer cases were executed against the SQL database. Dashboard cases are 'To Execute': run them after building the .pbix and record Actual Result + Status."
ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 28, 12

ws = wb.create_sheet("Test_Cases")
uat = pd.DataFrame(UAT, columns=["Test ID", "User Story", "Scenario", "Preconditions", "Test Steps", "Test Data", "Expected Result", "Actual Result", "Status", "Severity"])
uat = uat[["Test ID", "User Story", "Scenario", "Preconditions", "Test Steps", "Test Data", "Expected Result", "Actual Result", "Severity", "Status"]]
uat["Tester"] = ["Business Analyst"] * len(uat)
uat["Execution Date"] = ["2025-07-0" + str(1 + k // 7) if s in ("Pass", "Blocked") else "" for k, s in enumerate(uat.Status)]
table(ws, uat, widths={"Scenario": 30, "Preconditions": 22, "Test Steps": 38, "Test Data": 24, "Expected Result": 45, "Actual Result": 30}, wrap=True)
dv = DataValidation(type="list", formula1='"Pass,Fail,To Execute,Blocked,Not Run"', allow_blank=True)
ws.add_data_validation(dv); dv.add(f"J2:J{len(uat) + 1}")
for val, color in [("Pass", "C6EFCE"), ("Fail", "FFC7CE"), ("Blocked", "FFEB9C"), ("To Execute", "DDEBF7")]:
    ws.conditional_formatting.add(f"J2:J{len(uat) + 1}", FormulaRule(formula=[f'$J2="{val}"'], fill=PatternFill("solid", fgColor=color)))

ws = wb.create_sheet("Defect_Log")
table(ws, pd.DataFrame(DEFECTS, columns=["Defect ID", "Test ID", "Description", "Severity", "Resolution", "Status", "Retest"]),
      widths={"Description": 60, "Resolution": 50}, wrap=True)

ws = wb.create_sheet("Traceability")
title(ws, "Requirements traceability matrix (story -> UAT cases)")
rtm = [(s[0], s[1], f"As a {s[2]}, I want {s[3]}", ", ".join(u[0] for u in UAT if u[1] == s[0])) for s in STORIES]
table(ws, pd.DataFrame(rtm, columns=["Story", "Epic", "Story summary", "UAT cases"]), start_row=3, widths={"Story summary": 90, "UAT cases": 30}, wrap=True)

ws = wb.create_sheet("Sign_Off")
title(ws, "UAT sign-off")
for i, (a, b) in enumerate([("Role", "Name / Signature / Date"), ("Project Sponsor - Head of CX", ""), ("Category Manager - Apparel", ""),
                            ("Logistics Manager", ""), ("CRM & Retention Manager", ""), ("Business Analyst", "")], 3):
    ws.cell(i, 1, a).border = THIN; ws.cell(i, 2, b).border = THIN
    if i == 3:
        for c in (1, 2):
            ws.cell(i, c).font, ws.cell(i, c).fill = Font(bold=True, color="FFFFFF"), HEAD
ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 34, 50
wb.save(ROOT / "08_UAT" / "UAT_Test_Cases.xlsx")
print("UAT workbook saved")
