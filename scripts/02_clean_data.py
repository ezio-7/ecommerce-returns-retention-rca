"""Clean and validate raw files, write clean CSVs, a cleaning log, and load a SQLite DB."""
import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "04_Data" / "raw", ROOT / "04_Data" / "clean"
log = []


def note(table, rule, issue, action, n):
    log.append(dict(step=len(log) + 1, table=table, rule_id=rule, issue=issue, action=action, rows_affected=int(n)))


def clean():
    c = pd.read_csv(RAW / "customers_raw.csv")
    p = pd.read_csv(RAW / "products_raw.csv")
    o = pd.read_csv(RAW / "orders_raw.csv")
    i = pd.read_csv(RAW / "order_items_raw.csv")
    r = pd.read_csv(RAW / "returns_raw.csv")
    profile = [dict(table=t, raw_rows=len(d), columns=d.shape[1], null_cells=int(d.isna().sum().sum()))
               for t, d in [("customers", c), ("products", p), ("orders", o), ("order_items", i), ("returns", r)]]

    # ---- customers
    n = c.customer_id.duplicated().sum(); c = c.drop_duplicates("customer_id"); note("customers", "DQ-01", "Exact duplicate customer rows", "Removed duplicates", n)
    st = {"MH": "Maharashtra", "KA": "Karnataka", "DL": "Delhi", "WB": "West Bengal", "TN": "Tamil Nadu", "GJ": "Gujarat"}
    n = c.state.isin(st).sum(); c["state"] = c.state.replace(st); note("customers", "DQ-02", "State stored as abbreviation (MH, KA...)", "Mapped to full state name", n)
    n = (c.city != c.city.str.strip().str.title()).sum(); c["city"] = c.city.str.strip().str.title(); note("customers", "DQ-03", "City casing / trailing spaces", "Trimmed and title-cased", n)
    n = c.email.isna().sum(); c["email"] = c.email.fillna("unknown"); note("customers", "DQ-04", "Missing email", "Flagged as 'unknown' (kept: not needed for analysis)", n)

    # ---- products
    n = (p.category != p.category.str.strip().str.title()).sum()
    p["category"] = p.category.str.strip().str.title().replace({"Home & Kitchen": "Home & Kitchen"})
    p["category"] = p.category.str.replace("& kitchen", "& Kitchen", case=False)
    note("products", "DQ-05", "Category casing / whitespace ('apparel ')", "Standardised to master category list", n)
    miss = p.unit_cost.isna()
    med_margin = (p.unit_cost / p.unit_price).groupby(p.category).transform("median")
    p.loc[miss, "unit_cost"] = (p.unit_price * med_margin)[miss].round(2)
    note("products", "DQ-06", "Missing unit cost", "Imputed from category median cost ratio", miss.sum())

    # ---- orders
    n = o.duplicated().sum(); o = o.drop_duplicates(); note("orders", "DQ-07", "Duplicate order rows (double ingestion)", "Removed duplicates", n)
    n = o.order_id.str.startswith("TEST").sum(); o = o[~o.order_id.str.startswith("TEST")]; note("orders", "DQ-08", "Internal test orders (TEST-*, customer C000000)", "Excluded", n)
    mixed = o.order_date.str.contains("/")
    o["order_date"] = pd.to_datetime(o.order_date.where(~mixed), format="%Y-%m-%d").fillna(pd.to_datetime(o.order_date.where(mixed), format="%d/%m/%Y"))
    note("orders", "DQ-09", "Mixed date formats (DD/MM/YYYY vs ISO)", "Parsed both formats to ISO date", mixed.sum())
    n = o.order_id.duplicated().sum(); o = o.drop_duplicates("order_id")
    note("orders", "DQ-09b", "Same order_id loaded twice with different date format", "Kept first record per order_id", n)
    for col in ("promised_delivery_date", "actual_delivery_date"):
        o[col] = pd.to_datetime(o[col])
    n = (o.order_status == "Cancelled").sum(); cancelled = set(o.loc[o.order_status == "Cancelled", "order_id"])
    o = o[o.order_status != "Cancelled"]; note("orders", "DQ-10", "Cancelled orders (never shipped)", "Excluded from delivery/return metrics", n)
    bad = o.actual_delivery_date < o.order_date
    o.loc[bad, "actual_delivery_date"] = pd.NaT
    note("orders", "DQ-11", "Delivery date earlier than order date", "Set delivery date to NULL; excluded from delivery KPIs", bad.sum())
    n = o.coupon_code.notna().sum() - (o.coupon_code == o.coupon_code.str.upper()).sum()
    o["coupon_code"] = o.coupon_code.str.upper(); note("orders", "DQ-12", "Coupon code casing (festive50 vs FESTIVE50)", "Upper-cased", n)
    o["days_late"] = (o.actual_delivery_date - o.promised_delivery_date).dt.days
    o["is_late"] = (o.days_late > 0).astype(int)

    # ---- order items
    n = (~i.order_id.isin(o.order_id)).sum()
    i = i[i.order_id.isin(o.order_id)]; note("order_items", "DQ-13", "Line items of cancelled/test orders", "Excluded (referential integrity)", n)
    n = (i.quantity <= 0).sum(); i = i[i.quantity > 0]; note("order_items", "DQ-14", "Zero / negative quantity", "Excluded as invalid", n)
    i = i.merge(p[["product_id", "unit_price"]].rename(columns={"unit_price": "list_price"}), on="product_id", how="left")
    out = i.unit_price > i.list_price * 3
    i.loc[out, "unit_price"] = i.loc[out, "list_price"]
    note("order_items", "DQ-15", "Unit price > 3x catalogue price (decimal shift)", "Replaced with catalogue price", out.sum())
    i = i.drop(columns="list_price")
    i["gross_sales"] = (i.quantity * i.unit_price).round(2)
    i["net_sales"] = (i.gross_sales * (1 - i.discount_pct)).round(2)

    # ---- returns
    n = r.return_id.duplicated().sum(); r = r.drop_duplicates("return_id"); note("returns", "DQ-16", "Duplicate return records (same return_id)", "Kept first record per return_id", n)
    n = (~r.order_item_id.isin(i.order_item_id)).sum(); r = r[r.order_item_id.isin(i.order_item_id)]
    note("returns", "DQ-17", "Return linked to excluded/invalid line item", "Excluded (orphan)", n)
    canon = {"size issue": "Size/Fit issue", "too small": "Size/Fit issue", "too big": "Size/Fit issue", "wrong size": "Size/Fit issue",
             "size/fit issue": "Size/Fit issue", "fit not good": "Size/Fit issue", "damaged": "Damaged/Defective", "defective product": "Damaged/Defective",
             "broken on arrival": "Damaged/Defective", "not as shown in pic": "Not as described", "not as described": "Not as described",
             "colour different": "Not as described", "dont want": "Changed mind", "changed my mind": "Changed mind",
             "late delivery": "Arrived late / No longer needed", "no longer needed": "Arrived late / No longer needed"}
    key = r.return_reason.str.lower().str.strip()
    hit = key.isin(canon) & (r.return_reason != key.map(canon))
    r.loc[hit, "return_reason"] = key[hit].map(canon)
    note("returns", "DQ-18", "Free-text reason variants ('too small', 'damaged'...)", "Mapped to 8 standard reason codes", hit.sum())
    n = r.return_reason.isna().sum(); r["return_reason"] = r.return_reason.fillna("Not specified")
    note("returns", "DQ-19", "Missing return reason", "Labelled 'Not specified'", n)
    r = r.merge(i[["order_item_id", "net_sales"]], on="order_item_id")
    over = r.refund_amount > r.net_sales + 0.01
    r.loc[over, "refund_amount"] = r.loc[over, "net_sales"]
    note("returns", "DQ-20", "Refund greater than amount paid", "Capped at line net sales (flag for Finance)", over.sum())
    r["return_request_date"] = pd.to_datetime(r.return_request_date)
    r = r.merge(o[["order_id", "actual_delivery_date", "order_date"]], on="order_id")
    early = r.return_request_date < r.order_date
    note("returns", "DQ-21", "Return requested before order date", "Excluded as invalid", early.sum())
    r = r[~early].drop(columns=["net_sales", "actual_delivery_date", "order_date"])

    # derived dims
    first = o.groupby("customer_id").order_date.min().rename("first_order_date")
    c = c.merge(first, on="customer_id", how="left")
    n = c.first_order_date.isna().sum()
    c = c[c.first_order_date.notna()]; note("customers", "DQ-22", "Customers with no valid order", "Excluded from customer metrics", n)
    c["cohort_month"] = pd.to_datetime(c.first_order_date).dt.to_period("M").astype(str)

    tables = dict(customers=c, products=p, orders=o, order_items=i, returns=r)
    for t, d in tables.items():
        d.to_csv(CLEAN / f"{t}.csv", index=False, date_format="%Y-%m-%d")
    for pr in profile:
        pr["clean_rows"] = len(tables[pr["table"]])
    pd.DataFrame(log).to_csv(CLEAN / "_cleaning_log.csv", index=False)
    pd.DataFrame(profile).to_csv(CLEAN / "_profile.csv", index=False)

    db = ROOT / "05_SQL" / "returns_rca.db"
    db.unlink(missing_ok=True)
    con = sqlite3.connect(db)
    con.executescript((ROOT / "05_SQL" / "01_schema.sql").read_text())
    for t, d in tables.items():
        d = d.copy()
        for col in d.select_dtypes("datetime").columns:
            d[col] = d[col].dt.strftime("%Y-%m-%d")
        d.to_sql(t, con, if_exists="append", index=False)
    con.commit(); con.close()
    print(pd.DataFrame(profile).to_string(index=False))
    print(pd.DataFrame(log)[["rule_id", "table", "rows_affected"]].to_string(index=False))


if __name__ == "__main__":
    clean()
