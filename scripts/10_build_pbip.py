"""Build a Power BI Project (PBIP) in 06_PowerBI/TrendNest_PBIP/.

Semantic model: TMSL (model.bim) importing the clean CSVs through a DataFolder parameter.
Report: PBIR-Legacy report.json, 5 pages. Open TrendNest.pbip in Power BI Desktop, set the
DataFolder parameter, refresh, then File > Save As .pbix if you want a single file.
"""
import json
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "06_PowerBI" / "TrendNest_PBIP"
NAME = "TrendNest"

# =====================================================================
# Semantic model
# =====================================================================
CSV_TABLES = {  # table -> [(column, M type, model dataType, summarizeBy, formatString)]
    "customers": [("customer_id", "type text", "string"), ("customer_name", "type text", "string"), ("email", "type text", "string"),
                  ("city", "type text", "string"), ("state", "type text", "string"), ("region", "type text", "string"),
                  ("signup_date", "type date", "dateTime"), ("acquisition_channel", "type text", "string"), ("age_band", "type text", "string"),
                  ("first_order_date", "type date", "dateTime"), ("cohort_month", "type text", "string")],
    "products": [("product_id", "type text", "string"), ("product_name", "type text", "string"), ("category", "type text", "string"),
                 ("sub_category", "type text", "string"), ("brand", "type text", "string"), ("unit_price", "type number", "double"),
                 ("unit_cost", "type number", "double"), ("launch_date", "type date", "dateTime")],
    "orders": [("order_id", "type text", "string"), ("customer_id", "type text", "string"), ("order_date", "type date", "dateTime"),
               ("channel", "type text", "string"), ("payment_method", "type text", "string"), ("coupon_code", "type text", "string"),
               ("shipping_method", "type text", "string"), ("warehouse", "type text", "string"), ("courier", "type text", "string"),
               ("promised_delivery_date", "type date", "dateTime"), ("actual_delivery_date", "type date", "dateTime"),
               ("order_status", "type text", "string"), ("days_late", "type number", "double"), ("is_late", "Int64.Type", "int64")],
    "order_items": [("order_item_id", "type text", "string"), ("order_id", "type text", "string"), ("product_id", "type text", "string"),
                    ("quantity", "Int64.Type", "int64"), ("unit_price", "type number", "double"), ("discount_pct", "type number", "double"),
                    ("gross_sales", "type number", "double"), ("net_sales", "type number", "double")],
    "returns": [("return_id", "type text", "string"), ("order_item_id", "type text", "string"), ("order_id", "type text", "string"),
                ("return_request_date", "type date", "dateTime"), ("return_reason", "type text", "string"), ("return_status", "type text", "string"),
                ("refund_amount", "type number", "double"), ("reverse_logistics_cost", "type number", "double")],
}
KEYS = {"customers": "customer_id", "products": "product_id", "orders": "order_id", "order_items": "order_item_id", "returns": "return_id"}


def m_query(table, cols):
    types = ", ".join(f'{{"{c}", {t}}}' for c, t, _ in cols)
    return [
        "let",
        f'    Source = Csv.Document(File.Contents(DataFolder & "{table}.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
        "    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),",
        '    BlanksToNull = Table.TransformColumns(Promoted, {}, each if _ = "" then null else _),',
        f'    Typed = Table.TransformColumnTypes(BlanksToNull, {{{types}}}, "en-US")',
        "in",
        "    Typed",
    ]


def data_col(name, dtype, table):
    c = {"name": name, "dataType": dtype, "sourceColumn": name, "summarizeBy": "none"}
    if dtype == "dateTime":
        c["formatString"] = "yyyy-mm-dd"
    if dtype == "double":
        c["formatString"] = "#,0.00"
    if name == KEYS.get(table):
        c["isKey"] = True
    if name in ("net_sales", "gross_sales", "refund_amount", "reverse_logistics_cost", "quantity"):
        c["summarizeBy"] = "sum"
    return c


def calc_col(name, dtype, expr, fmt=None, hidden=False):
    c = {"type": "calculated", "name": name, "dataType": dtype, "isDataTypeInferred": True, "expression": expr, "summarizeBy": "none"}
    if fmt:
        c["formatString"] = fmt
    if hidden:
        c["isHidden"] = True
    return c


ALLX = "ALLEXCEPT ( customers, customers[customer_id] )"  # avoids circular dependencies between calculated columns

CALC_COLS = {
    "customers": [
        calc_col("order_count", "int64", f"CALCULATE ( COUNTROWS ( orders ), {ALLX} ) + 0"),
        calc_col("cohort_quarter", "string", 'FORMAT ( customers[first_order_date], "yyyy" ) & "-Q" & QUARTER ( customers[first_order_date] )'),
        calc_col("acquisition_coupon", "string", f"""
VAR _first = customers[first_order_date]
VAR _coupon = CALCULATE ( MAX ( orders[coupon_code] ), {ALLX}, orders[order_date] = _first )
RETURN IF ( ISBLANK ( _coupon ), "NO COUPON", _coupon )"""),
        calc_col("repeat_90d", "int64", f"""
VAR _first = customers[first_order_date]
VAR _next = CALCULATE ( MIN ( orders[order_date] ), {ALLX}, orders[order_date] > _first )
RETURN IF ( NOT ISBLANK ( _next ) && DATEDIFF ( _first, _next, DAY ) <= 90, 1, 0 )"""),
        calc_col("first_order_experience", "string", f"""
VAR _first = customers[first_order_date]
VAR _late = CALCULATE ( MAX ( orders[is_late] ), {ALLX}, orders[order_date] = _first )
VAR _faulty =
    CALCULATE (
        COUNTROWS ( returns ),
        {ALLX},
        orders[order_date] = _first,
        NOT returns[return_reason] IN {{ "Changed mind", "Ordered multiple sizes/variants" }}
    )
RETURN
    IF (
        _first > DATE ( 2025, 3, 31 ),
        "5. Too recent to judge",
        SWITCH (
            TRUE (),
            _faulty > 0 && _late = 1, "4. Late AND faulty return",
            _faulty > 0, "3. Faulty return",
            _late = 1, "2. Late delivery only",
            "1. Smooth first order"
        )
    )"""),
        calc_col("segment", "string", f"""
VAR _orders = CALCULATE ( DISTINCTCOUNT ( orders[order_id] ), {ALLX} )
VAR _last = CALCULATE ( MAX ( orders[order_date] ), {ALLX} )
VAR _recency = DATEDIFF ( _last, DATE ( 2025, 6, 30 ), DAY )
VAR _items = CALCULATE ( COUNTROWS ( order_items ), {ALLX} )
VAR _returned = CALCULATE ( COUNTROWS ( returns ), {ALLX} )
VAR _rr = DIVIDE ( _returned, _items )
RETURN
    SWITCH (
        TRUE (),
        _rr >= 0.5, "Serial Returners",
        _orders >= 3 && _recency <= 90, "Champions",
        _orders >= 2 && _recency <= 180, "Loyal",
        _orders >= 2, "At Risk (lapsed repeaters)",
        _recency <= 90, "New - Yet to Repeat",
        "One-and-Done"
    )"""),
    ],
    "returns": [
        calc_col("root_cause", "string", """
VAR _reason = returns[return_reason]
VAR _courier = RELATED ( orders[courier] )
VAR _coupon = RELATED ( orders[coupon_code] )
RETURN
    SWITCH (
        TRUE (),
        _reason = "Size/Fit issue", "A. Sizing & fit information",
        _reason = "Damaged/Defective" && _courier = "SwiftShip", "B. Courier handling (SwiftShip)",
        _reason = "Arrived late / No longer needed", "C. Late delivery",
        _reason = "Not as described", "D. Listing accuracy (images/specs)",
        _reason = "Ordered multiple sizes/variants" || _coupon = "FESTIVE50", "E. Promo-driven bracketing",
        _reason IN { "Damaged/Defective", "Quality not as expected" }, "F. Product quality / QC",
        "G. Other (changed mind, wrong item, n/a)"
    )"""),
    ],
    "orders": [calc_col("period", "string", 'IF ( orders[order_date] < DATE ( 2024, 10, 1 ), "1. Jan-Sep 2024", "2. Oct 2024-Jun 2025" )')],
}

PCT, INR = "0.0%", "\u20b9#,0"
MEASURES = [  # (name, expression, formatString, folder)
    ("Items Sold", "COUNTROWS ( order_items )", "#,0", "Volume"),
    ("Items Returned", "COUNTROWS ( returns )", "#,0", "Volume"),
    ("Orders", "DISTINCTCOUNT ( order_items[order_id] )", "#,0", "Volume"),
    ("Customer Count", "COUNTROWS ( customers )", "#,0", "Volume"),
    ("Net Sales", "SUM ( order_items[net_sales] )", INR, "Revenue"),
    ("Refunds", "SUM ( returns[refund_amount] )", INR, "Revenue"),
    ("Reverse Logistics Cost", "SUM ( returns[reverse_logistics_cost] )", INR, "Revenue"),
    ("Revenue After Refunds", "[Net Sales] - [Refunds]", INR, "Revenue"),
    ("Revenue Leakage", "[Refunds] + [Reverse Logistics Cost]", INR, "Revenue"),
    ("Revenue After Refunds (Cr)", 'FORMAT ( DIVIDE ( [Revenue After Refunds], 10000000 ), "0.00" ) & " Cr"', None, "Revenue"),
    ("Revenue Leakage (Lakh)", "DIVIDE ( [Revenue Leakage], 100000 )", "#,0.0", "Revenue"),
    ("Revenue After Refunds (Lakh)", "DIVIDE ( [Revenue After Refunds], 100000 )", "#,0.0", "Revenue"),
    ("AOV", "DIVIDE ( [Net Sales], [Orders] )", INR, "Revenue"),
    ("Item Return Rate", "DIVIDE ( [Items Returned], [Items Sold] )", PCT, "Returns"),
    ("Value Return Rate", "DIVIDE ( [Refunds], [Net Sales] )", PCT, "Returns"),
    ("Item Return Rate vs Prev Month", """
VAR _cur = [Item Return Rate]
VAR _prev = CALCULATE ( [Item Return Rate], DATEADD ( 'Date'[Date], -1, MONTH ) )
RETURN _cur - _prev""", "+0.0%;-0.0%;0.0%", "Returns"),
    ("Return Share %", "DIVIDE ( [Items Returned], CALCULATE ( [Items Returned], ALLSELECTED ( returns[return_reason] ) ) )", PCT, "Returns"),
    ("Returns Cumulative %", """
VAR _cur = [Items Returned]
VAR _all = CALCULATE ( [Items Returned], ALLSELECTED ( returns[return_reason] ) )
VAR _tbl = ADDCOLUMNS ( ALLSELECTED ( returns[return_reason] ), "@n", [Items Returned] )
RETURN DIVIDE ( SUMX ( FILTER ( _tbl, [@n] >= _cur ), [@n] ), _all )""", PCT, "Returns"),
    ("Damaged Return Rate", 'DIVIDE ( CALCULATE ( [Items Returned], returns[return_reason] = "Damaged/Defective" ), [Items Sold] )', "0.00%", "Returns"),
    ("Size Fit Share of Returns", 'DIVIDE ( CALCULATE ( [Items Returned], returns[return_reason] = "Size/Fit issue" ), [Items Returned] )', PCT, "Returns"),
    ("Brand Alert Flag", "IF ( [Item Return Rate] > 0.30 && [Items Sold] >= 50, 1, 0 )", "0", "Returns"),
    ("Delivered Orders", "CALCULATE ( COUNTROWS ( orders ), NOT ISBLANK ( orders[actual_delivery_date] ) )", "#,0", "Delivery"),
    ("On Time Orders", "CALCULATE ( [Delivered Orders], orders[is_late] = 0 )", "#,0", "Delivery"),
    ("On Time Delivery %", "DIVIDE ( [On Time Orders], [Delivered Orders] )", PCT, "Delivery"),
    ("SLA Target", "0.9", PCT, "Delivery"),
    ("Avg Days Late (when late)", "CALCULATE ( AVERAGE ( orders[days_late] ), orders[is_late] = 1 )", "0.0", "Delivery"),
    ("SLA Status", 'IF ( ISBLANK ( [On Time Delivery %] ), BLANK (), IF ( [On Time Delivery %] < 0.90, "\u26a0 Below SLA", "\u2714 Within SLA" ) )', None, "Delivery"),
    ("Repeat Customers", "CALCULATE ( COUNTROWS ( customers ), customers[order_count] >= 2 )", "#,0", "Retention"),
    ("Repeat Purchase Rate", "DIVIDE ( [Repeat Customers], [Customer Count] )", PCT, "Retention"),
    ("Repeat Within 90 Days %", """
VAR _eligible = FILTER ( customers, customers[first_order_date] <= DATE ( 2025, 3, 31 ) )
RETURN DIVIDE ( SUMX ( _eligible, customers[repeat_90d] ), COUNTROWS ( _eligible ) )""", PCT, "Retention"),
    ("Cohort Size", "CALCULATE ( COUNTROWS ( customers ), REMOVEFILTERS ( 'Cohort Offset' ) )", "#,0", "Retention"),
    ("Cohort Active Customers", """
VAR _n = SELECTEDVALUE ( 'Cohort Offset'[MonthNumber] )
RETURN
    COUNTROWS (
        FILTER (
            VALUES ( customers[customer_id] ),
            VAR _cm = CALCULATE ( MIN ( customers[cohort_month] ) )
            VAR _start = DATE ( VALUE ( LEFT ( _cm, 4 ) ), VALUE ( RIGHT ( _cm, 2 ) ), 1 )
            VAR _from = EDATE ( _start, _n )
            VAR _to = EOMONTH ( _from, 0 )
            RETURN CALCULATE ( COUNTROWS ( orders ), orders[order_date] >= _from, orders[order_date] <= _to ) > 0
        )
    )""", "#,0", "Retention"),
    ("Cohort Retention %", """
VAR _n = SELECTEDVALUE ( 'Cohort Offset'[MonthNumber] )
VAR _cm = MIN ( customers[cohort_month] )
VAR _start = DATE ( VALUE ( LEFT ( _cm, 4 ) ), VALUE ( RIGHT ( _cm, 2 ) ), 1 )
VAR _observable = EOMONTH ( EDATE ( _start, _n ), 0 ) <= DATE ( 2025, 6, 30 )
RETURN IF ( _observable && NOT ISBLANK ( _n ), DIVIDE ( [Cohort Active Customers], [Cohort Size] ) )""", PCT, "Retention"),
    # field-value conditional formatting (colour-blind safe: red only for problems, always paired with a label)
    ("Color Return Rate", 'IF ( [Item Return Rate] > 0.20, "#DC3C3D", "#B9B9B9" )', None, "Formatting"),
    ("Color Brand Alert", 'IF ( [Brand Alert Flag] = 1, "#F8CBAD", "#FFFFFF" )', None, "Formatting"),
    ("Color Experience", 'IF ( SELECTEDVALUE ( customers[first_order_experience] ) = "1. Smooth first order", "#B9B9B9", "#DC3C3D" )', None, "Formatting"),
    ("Color Courier SLA", 'IF ( [On Time Delivery %] < 0.85, "#DC3C3D", "#B9B9B9" )', None, "Formatting"),
    ("Color Quarter", 'IF ( SELECTEDVALUE ( customers[cohort_quarter] ) = "2024-Q4", "#DC3C3D", "#B9B9B9" )', None, "Formatting"),
    ("Color Root Cause", 'IF ( LEFT ( SELECTEDVALUE ( returns[root_cause] ), 1 ) = "G", "#B9B9B9", "#DC3C3D" )', None, "Formatting"),
    ("Cohort Cell Color", """
VAR _v = [Cohort Retention %]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( _v ), BLANK (),
        _v >= 0.20, "#0E3D7E",
        _v >= 0.15, "#1B64BE",
        _v >= 0.10, "#519CED",
        _v >= 0.06, "#9DC8F7",
        "#CCE3FD"
    )""", None, "Formatting"),
    ("Cohort Font Color", 'IF ( [Cohort Retention %] >= 0.15, "#FFFFFF", "#191919" )', None, "Formatting"),
    ("Title Returns", '"Item return rate " & FORMAT ( [Item Return Rate], "0.0%" ) & " | " & FORMAT ( [Items Returned], "#,0" ) & " items returned"', None, "Formatting"),
]

DATE_EXPR = """
ADDCOLUMNS (
    CALENDAR ( DATE ( 2024, 1, 1 ), DATE ( 2025, 6, 30 ) ),
    "Year", YEAR ( [Date] ),
    "MonthStart", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 ),
    "Month", FORMAT ( [Date], "MMM-yy" ),
    "MonthKey", YEAR ( [Date] ) * 100 + MONTH ( [Date] ),
    "Quarter", YEAR ( [Date] ) & "-Q" & QUARTER ( [Date] ),
    "Period", IF ( [Date] < DATE ( 2024, 10, 1 ), "1. Jan-Sep 2024", "2. Oct 2024-Jun 2025" )
)"""


def calc_table_col(name, dtype, fmt=None, **kw):
    c = {"type": "calculatedTableColumn", "name": name, "dataType": dtype, "isNameInferred": True, "isDataTypeInferred": True,
         "sourceColumn": f"[{name}]", "summarizeBy": "none"}
    if fmt:
        c["formatString"] = fmt
    c.update(kw)
    return c


def build_model():
    tables = []
    for t, cols in CSV_TABLES.items():
        tables.append({
            "name": t,
            "columns": [data_col(c, d, t) for c, _, d in cols] + CALC_COLS.get(t, []),
            "partitions": [{"name": t, "mode": "import", "source": {"type": "m", "expression": m_query(t, cols)}}],
            "annotations": [{"name": "PBI_ResultType", "value": "Table"}],
        })
    tables.append({
        "name": "Date", "dataCategory": "Time",
        "columns": [calc_table_col("Date", "dateTime", "yyyy-mm-dd", isKey=True), calc_table_col("Year", "int64"),
                    calc_table_col("MonthStart", "dateTime", "mmm yyyy"), calc_table_col("Month", "string", sortByColumn="MonthKey"),
                    calc_table_col("MonthKey", "int64", isHidden=True), calc_table_col("Quarter", "string"), calc_table_col("Period", "string")],
        "partitions": [{"name": "Date", "mode": "import", "source": {"type": "calculated", "expression": DATE_EXPR}}],
    })
    tables.append({
        "name": "Cohort Offset",
        "columns": [calc_table_col("MonthNumber", "int64", "\"M+\"0")],
        "partitions": [{"name": "Cohort Offset", "mode": "import",
                        "source": {"type": "calculated", "expression": 'SELECTCOLUMNS ( GENERATESERIES ( 1, 6, 1 ), "MonthNumber", [Value] )'}}],
    })
    tables.append({
        "name": "_Measures",
        "columns": [calc_table_col("_", "int64", isHidden=True)],
        "partitions": [{"name": "_Measures", "mode": "import", "source": {"type": "calculated", "expression": 'ROW ( "_", 0 )'}}],
        "measures": [dict(name=n, expression=e.strip(), displayFolder=f, **({"formatString": fs} if fs else {})) for n, e, fs, f in MEASURES],
    })
    rels = [("order_items", "order_id", "orders", "order_id"), ("order_items", "product_id", "products", "product_id"),
            ("orders", "customer_id", "customers", "customer_id"), ("returns", "order_item_id", "order_items", "order_item_id"),
            ("orders", "order_date", "Date", "Date")]
    relationships = [{"name": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{a}.{b}->{c}.{d}")), "fromTable": a, "fromColumn": b, "toTable": c, "toColumn": d}
                     for a, b, c, d in rels]
    param = '"C:\\TrendNest\\04_Data\\clean\\" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]'
    model = {
        "compatibilityLevel": 1567,
        "model": {
            "culture": "en-US",
            "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "sourceQueryCulture": "en-US",
            "tables": tables,
            "relationships": relationships,
            "roles": [
                {"name": "Apparel Manager", "modelPermission": "read",
                 "tablePermissions": [{"name": "products", "filterExpression": 'products[category] = "Apparel"'}]},
                {"name": "Head of CX", "modelPermission": "read"},
            ],
            "expressions": [{"name": "DataFolder", "kind": "m", "expression": param,
                             "annotations": [{"name": "PBI_ResultType", "value": "Text"}]}],
            "annotations": [
                {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"},
                {"name": "PBI_QueryOrder", "value": json.dumps(["DataFolder"] + list(CSV_TABLES))},
                {"name": "PBIDesktopVersion", "value": "2.130.0"},
            ],
        },
    }
    return model


# =====================================================================
# Report (PBIR-Legacy report.json)
# =====================================================================
M = "_Measures"


def col(entity, prop):
    return ("Column", entity, prop)


def mea(prop):
    return ("Measure", M, prop)


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def text_lit(s):
    return lit("'" + s.replace("'", "''") + "'")


def measure_expr(prop):
    return {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": M}}, "Property": prop}}}


class Page:
    def __init__(self, name, display):
        self.name, self.display, self.visuals, self.z = name, display, [], 0

    def add(self, cfg, x, y, w, h):
        self.z += 1000
        cfg["layouts"] = [{"id": 0, "position": {"x": x, "y": y, "z": self.z, "width": w, "height": h, "tabOrder": self.z}}]
        self.visuals.append({"x": x, "y": y, "z": self.z, "width": w, "height": h, "config": json.dumps(cfg), "filters": "[]"})

    def visual(self, vtype, x, y, w, h, roles, title=None, order_by=None, objects=None, vc=None):
        aliases, frm, select, proj = {}, [], [], {}
        for role, fields in roles.items():
            proj[role] = []
            for kind, ent, prop in fields:
                if ent not in aliases:
                    aliases[ent] = f"t{len(aliases)}"
                    frm.append({"Name": aliases[ent], "Entity": ent, "Type": 0})
                ref = f"{ent}.{prop}"
                if ref not in [s["Name"] for s in select]:
                    select.append({kind: {"Expression": {"SourceRef": {"Source": aliases[ent]}}, "Property": prop}, "Name": ref})
                p = {"queryRef": ref}
                if role in ("Category", "Rows") and kind == "Column":
                    p["active"] = True
                proj[role].append(p)
        query = {"Version": 2, "From": frm, "Select": select}
        if order_by:
            kind, ent, prop, direction = order_by
            query["OrderBy"] = [{"Direction": 2 if direction == "desc" else 1,
                                 "Expression": {kind: {"Expression": {"SourceRef": {"Source": aliases[ent]}}, "Property": prop}}}]
        sv = {"visualType": vtype, "projections": proj, "prototypeQuery": query, "drillFilterOtherVisuals": True}
        if objects:
            sv["objects"] = objects
        vco = dict(vc or {})
        if title:
            vco["title"] = [{"properties": {"show": lit("true"), "text": text_lit(title), "fontSize": lit("12D")}}]
        if vco:
            sv["vcObjects"] = vco
        cfg = {"name": uuid.uuid4().hex[:20], "singleVisual": sv}
        self.add(cfg, x, y, w, h)

    def text(self, x, y, w, h, runs):
        """runs: list of paragraphs, each list of (text, style dict)."""
        paras = [{"textRuns": [{"value": t, "textStyle": s} for t, s in p]} for p in runs]
        cfg = {"name": uuid.uuid4().hex[:20],
               "singleVisual": {"visualType": "textbox", "drillFilterOtherVisuals": True, "objects": {"general": [{"properties": {"paragraphs": paras}}]}}}
        self.add(cfg, x, y, w, h)

    def header(self, title, subtitle):
        self.text(20, 8, 900, 62, [[(title, {"fontWeight": "bold", "fontSize": "20pt", "color": "#1F3864"})],
                                   [(subtitle, {"fontSize": "11pt", "color": "#666666"})]])

    def slicer(self, x, y, w, h, field, title, mode="Dropdown"):
        self.visual("slicer", x, y, w, h, {"Values": [field]}, title=title,
                    objects={"data": [{"properties": {"mode": text_lit(mode)}}]})

    def section(self, ordinal):
        return {"name": self.name, "displayName": self.display, "displayOption": 1, "width": 1280, "height": 720,
                "config": json.dumps({"objects": {"background": [{"properties": {"color": {"solid": {"color": text_lit("#F4F6FA")}}, "transparency": lit("0D")}}]}}),
                "filters": "[]", "ordinal": ordinal, "visualContainers": self.visuals}


def fill_by(measure):
    return {"dataPoint": [{"properties": {"fill": {"solid": {"color": measure_expr(measure)}}},
                           "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]}


def cell_colors(back, font, metadata):
    sel = {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": metadata}
    props = {"backColor": {"solid": {"color": measure_expr(back)}}}
    if font:
        props["fontColor"] = {"solid": {"color": measure_expr(font)}}
    return {"values": [{"properties": props, "selector": sel}]}


def labels_on():
    return {"labels": [{"properties": {"show": lit("true")}}]}


def merge(*objs):
    out = {}
    for o in objs:
        for k, v in o.items():
            out.setdefault(k, []).extend(v)
    return out


def build_report():
    pages = []
    slicer_row = lambda p: (p.slicer(940, 10, 160, 58, col("Date", "Period"), "Period"),
                            p.slicer(1105, 10, 160, 58, col("products", "category"), "Category"))

    # 1. Executive overview
    p = Page("ReportSection1", "Executive Overview")
    p.header("Returns & Customer Retention - Executive Overview", "TrendNest (fictional) | synthetic data, Jan 2024 - Jun 2025")
    slicer_row(p)
    for k, (m, t) in enumerate([("Item Return Rate", "Item return rate"), ("Repeat Purchase Rate", "Repeat purchase rate"),
                                ("Revenue After Refunds (Cr)", "Revenue after refunds (INR)"), ("On Time Delivery %", "On-time delivery")]):
        p.visual("card", 20 + k * 312, 80, 300, 110, {"Values": [mea(m)]}, title=t)
    p.visual("lineChart", 20, 200, 615, 250, {"Category": [col("Date", "MonthStart")], "Y": [mea("Item Return Rate")]},
             title="Item return rate by month (jump from Oct-24)", objects=labels_on())
    p.visual("lineChart", 645, 200, 615, 250, {"Category": [col("Date", "MonthStart")], "Y": [mea("On Time Delivery %"), mea("SLA Target")]},
             title="On-time delivery % vs 90% SLA")
    p.visual("clusteredColumnChart", 20, 460, 1240, 245, {"Category": [col("Date", "MonthStart")], "Y": [mea("Revenue After Refunds (Lakh)")]},
             title="Revenue after refunds by month (INR lakh) - Jun-25 refunds provisional", objects=labels_on())
    pages.append(p)

    # 2. Return drivers
    p = Page("ReportSection2", "Return Drivers")
    p.header("Return Drivers", "Top 3 reasons cause 65% of returns; one brand returns at 2x its peers")
    slicer_row(p)
    p.visual("lineClusteredColumnComboChart", 20, 80, 760, 300,
             {"Category": [col("returns", "return_reason")], "Y": [mea("Return Share %")], "Y2": [mea("Returns Cumulative %")]},
             title="Pareto of return reasons (bars = share, line = cumulative)", order_by=("Measure", M, "Return Share %", "desc"), objects=labels_on())
    p.visual("clusteredBarChart", 790, 80, 470, 300, {"Category": [col("products", "category")], "Y": [mea("Item Return Rate")]},
             title="Item return rate by category (red = above 20%)", order_by=("Measure", M, "Item Return Rate", "desc"),
             objects=merge(fill_by("Color Return Rate"), labels_on()))
    p.visual("tableEx", 20, 390, 620, 315,
             {"Values": [col("products", "category"), col("products", "brand"), mea("Items Sold"), mea("Item Return Rate"), mea("Size Fit Share of Returns")]},
             title="Brands - shaded rows exceed 30% return rate", order_by=("Measure", M, "Item Return Rate", "desc"),
             objects=cell_colors("Color Brand Alert", None, f"{M}.Item Return Rate"))
    p.visual("pivotTable", 650, 390, 610, 315,
             {"Rows": [col("returns", "return_reason")], "Columns": [col("products", "category")], "Values": [mea("Items Returned")]},
             title="Returns: reason x category")
    pages.append(p)

    # 3. Delivery performance
    p = Page("ReportSection3", "Delivery Performance")
    p.header("Delivery Performance", "SwiftShip (from Oct-24) misses the 90% SLA and drives damage returns")
    slicer_row(p)
    p.visual("tableEx", 20, 80, 1240, 250,
             {"Values": [col("orders", "period"), col("orders", "courier"), mea("Delivered Orders"), mea("On Time Delivery %"), mea("SLA Status"),
                         mea("Avg Days Late (when late)"), mea("Item Return Rate"), mea("Damaged Return Rate")]},
             title="Courier scorecard - before vs after the Oct-24 switch")
    p.visual("clusteredBarChart", 20, 340, 615, 365, {"Category": [col("orders", "courier")], "Y": [mea("On Time Delivery %")]},
             title="On-time delivery % by courier (red = below 85%)", order_by=("Measure", M, "On Time Delivery %", "asc"),
             objects=merge(fill_by("Color Courier SLA"), labels_on()))
    p.visual("clusteredBarChart", 645, 340, 615, 365, {"Category": [col("orders", "warehouse")], "Y": [mea("On Time Delivery %")]},
             title="On-time delivery % by warehouse", order_by=("Measure", M, "On Time Delivery %", "asc"),
             objects=merge(fill_by("Color Courier SLA"), labels_on()))
    pages.append(p)

    # 4. Customer retention
    p = Page("ReportSection4", "Customer Retention")
    p.header("Customer Retention", "A bad first order is the strongest predictor that a customer will not come back")
    p.visual("pivotTable", 20, 80, 620, 625,
             {"Rows": [col("customers", "cohort_month")], "Columns": [col("Cohort Offset", "MonthNumber")], "Values": [mea("Cohort Retention %")]},
             title="Cohort retention: % of cohort ordering in month M+n",
             objects=cell_colors("Cohort Cell Color", "Cohort Font Color", f"{M}.Cohort Retention %"))
    p.visual("clusteredBarChart", 650, 80, 610, 200, {"Category": [col("customers", "first_order_experience")], "Y": [mea("Repeat Purchase Rate")]},
             title="Repeat purchase rate by first-order experience", objects=merge(fill_by("Color Experience"), labels_on()))
    p.visual("clusteredColumnChart", 650, 290, 610, 200, {"Category": [col("customers", "cohort_quarter")], "Y": [mea("Repeat Within 90 Days %")]},
             title="90-day repeat rate by acquisition quarter", objects=merge(fill_by("Color Quarter"), labels_on()))
    p.visual("tableEx", 650, 500, 610, 205,
             {"Values": [col("customers", "segment"), mea("Customer Count"), mea("Net Sales"), mea("Item Return Rate")]},
             title="Customer segments", order_by=("Measure", M, "Customer Count", "desc"))
    pages.append(p)

    # 5. Leakage & promotions
    p = Page("ReportSection5", "Leakage & Promotions")
    p.header("Revenue Leakage & Promotions", "Refunds + reverse logistics by root cause, and what discount-acquired customers do next")
    slicer_row(p)
    p.visual("clusteredBarChart", 20, 80, 760, 400, {"Category": [col("returns", "root_cause")], "Y": [mea("Revenue Leakage (Lakh)")]},
             title="Revenue leakage by root cause (INR lakh)", order_by=("Measure", M, "Revenue Leakage (Lakh)", "desc"),
             objects=merge(fill_by("Color Root Cause"), labels_on()))
    p.visual("card", 790, 80, 470, 110, {"Values": [mea("Revenue Leakage")]}, title="Total revenue leakage")
    p.visual("tableEx", 790, 200, 470, 280,
             {"Values": [col("customers", "acquisition_coupon"), mea("Customer Count"), mea("Repeat Purchase Rate"), mea("Item Return Rate")]},
             title="Acquisition coupon impact", order_by=("Measure", M, "Customer Count", "desc"))
    p.text(20, 495, 1240, 210, [
        [("Recommended actions", {"fontWeight": "bold", "fontSize": "14pt", "color": "#1F3864"})],
        [("1. Re-grade Loomline sizing + fit badge + exchange-first (Category)  |  2. Courier SLA scorecard + packaging standard (Logistics)", {"fontSize": "11pt"})],
        [("3. 48-hour service recovery after a bad first order (CRM)  |  4. Deep-discount guardrails against bracketing (Marketing)", {"fontSize": "11pt"})],
        [("5. Structured return-reason codes + Home Decor listing QA (CX / Catalogue)  -  together worth about INR 63 lakh a year", {"fontSize": "11pt"})],
    ])
    pages.append(p)

    config = {"version": "5.43", "themeCollection": {}, "activeSectionIndex": 0, "defaultDrillFilterOtherVisuals": True,
              "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": 1}}
    return {"config": json.dumps(config), "layoutOptimization": 0, "resourcePackages": [],
            "sections": [pg.section(i) for i, pg in enumerate(pages)]}


# =====================================================================
# Write the project
# =====================================================================
def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    sm, rp = OUT / f"{NAME}.SemanticModel", OUT / f"{NAME}.Report"
    write_json(OUT / f"{NAME}.pbip", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})
    write_json(sm / "definition.pbism", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "1.0", "settings": {}})
    write_json(sm / "model.bim", build_model())
    write_json(rp / "definition.pbir", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
        "version": "1.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}, "byConnection": None}})
    write_json(rp / "report.json", build_report())
    lines = ["// TrendNest Returns & Retention - all DAX in the PBIP model (generated by scripts/10_build_pbip.py)", ""]
    lines += ["// ===== Calculated tables =====", f"Date = {DATE_EXPR.strip()}", "",
              'Cohort Offset = SELECTCOLUMNS ( GENERATESERIES ( 1, 6, 1 ), "MonthNumber", [Value] )', ""]
    lines.append("// ===== Calculated columns =====")
    for t, cc in CALC_COLS.items():
        lines += [f"{t}[{c['name']}] = {c['expression'].strip()}\n" for c in cc]
    folder = None
    for n, e, fs, fo in MEASURES:
        if fo != folder:
            lines.append(f"// ===== Measures: {fo} ====="); folder = fo
        lines.append(f"{n} = {e.strip()}" + (f"    // format: {fs}" if fs and "\n" not in e.strip() else ""))
    (ROOT / "06_PowerBI" / "DAX_Measures.dax").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / ".gitignore").write_text("**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")
    shutil.copy(ROOT / "06_PowerBI" / "TrendNest_theme.json", OUT / "TrendNest_theme.json")
    n_vis = sum(len(s["visualContainers"]) for s in build_report()["sections"])
    print(f"PBIP written to {OUT} | {len(MEASURES)} measures | {n_vis} visuals on 5 pages")
