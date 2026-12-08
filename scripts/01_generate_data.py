"""Generate a realistic, deliberately messy e-commerce dataset for TrendNest (fictional retailer).

Period: Jan 2024 - Jun 2025. Root causes are embedded so the analysis has something real to find:
  1. Sizing: private-label apparel brand 'Loomline' (launched Sep 2024) has inconsistent size charts.
  2. Logistics: from Oct 2024, ~45% of volume moved to low-cost courier 'SwiftShip' (more late + damaged).
  3. Listings: Home Decor product images over-promise -> 'Not as described'.
  4. Promotions: FESTIVE50 deep-discount campaign attracts bracketing, low-loyalty buyers.
  5. Bad first experience (return / late delivery) sharply lowers repeat purchase.
Raw files then get realistic data-quality defects injected (see inject_defects).
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
OUT = Path(__file__).resolve().parents[1] / "04_Data" / "raw"
START, END = pd.Timestamp("2024-01-01"), pd.Timestamp("2025-06-30")

# ---------------- reference data ----------------
REGIONS = {
    "North": [("Delhi", "Delhi"), ("Gurugram", "Haryana"), ("Lucknow", "Uttar Pradesh"), ("Jaipur", "Rajasthan"), ("Chandigarh", "Punjab")],
    "West": [("Mumbai", "Maharashtra"), ("Pune", "Maharashtra"), ("Ahmedabad", "Gujarat"), ("Surat", "Gujarat")],
    "South": [("Bengaluru", "Karnataka"), ("Chennai", "Tamil Nadu"), ("Hyderabad", "Telangana"), ("Kochi", "Kerala")],
    "East": [("Kolkata", "West Bengal"), ("Bhubaneswar", "Odisha"), ("Patna", "Bihar"), ("Guwahati", "Assam")],
}
REGION_WH = {"North": "WH-DEL", "West": "WH-MUM", "South": "WH-BLR", "East": "WH-KOL"}
CHANNELS = ["Organic Search", "Paid Social", "Referral", "Email", "Affiliate"]

CATS = {  # category: (sub_categories, share, price range, margin, base return prob)
    "Apparel": (["Men Tops", "Women Tops", "Dresses", "Jeans", "Ethnic Wear"], 0.34, (499, 2999), 0.55, 0.16),
    "Footwear": (["Sneakers", "Formal Shoes", "Sandals"], 0.12, (799, 4499), 0.50, 0.15),
    "Electronics": (["Headphones", "Smartwatches", "Chargers & Cables", "Speakers"], 0.15, (399, 8999), 0.22, 0.07),
    "Home & Kitchen": (["Cookware", "Home Decor", "Bedding", "Storage"], 0.18, (299, 3999), 0.45, 0.06),
    "Beauty": (["Skincare", "Haircare", "Fragrance"], 0.13, (199, 1999), 0.60, 0.03),
    "Accessories": (["Bags", "Watches", "Sunglasses"], 0.08, (399, 3499), 0.58, 0.09),
}
BRANDS = {
    "Apparel": ["Loomline", "Northwind Co", "Vastra", "UrbanThread"],
    "Footwear": ["StrideOn", "Peakstep", "Loomline"],
    "Electronics": ["Voltix", "SonicArc", "Chargio"],
    "Home & Kitchen": ["Casa Verde", "Hearthly", "NestCraft"],
    "Beauty": ["Glowra", "PureLeaf", "Aromé"],
    "Accessories": ["Carryall", "Tempo", "ShadeLab"],
}
REASONS_BY_CAT = {  # reason -> weight
    "Apparel": {"Size/Fit issue": 0.52, "Quality not as expected": 0.16, "Not as described": 0.10, "Changed mind": 0.12, "Wrong item delivered": 0.05, "Damaged/Defective": 0.05},
    "Footwear": {"Size/Fit issue": 0.50, "Quality not as expected": 0.16, "Not as described": 0.07, "Changed mind": 0.12, "Wrong item delivered": 0.07, "Damaged/Defective": 0.08},
    "Electronics": {"Damaged/Defective": 0.45, "Not as described": 0.15, "Changed mind": 0.12, "Wrong item delivered": 0.10, "Quality not as expected": 0.18},
    "Home & Kitchen": {"Damaged/Defective": 0.35, "Not as described": 0.30, "Quality not as expected": 0.15, "Changed mind": 0.12, "Wrong item delivered": 0.08},
    "Beauty": {"Damaged/Defective": 0.40, "Changed mind": 0.25, "Wrong item delivered": 0.20, "Quality not as expected": 0.15},
    "Accessories": {"Quality not as expected": 0.30, "Not as described": 0.25, "Damaged/Defective": 0.20, "Changed mind": 0.17, "Wrong item delivered": 0.08},
}
FIRST = ["Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ishaan", "Krishna", "Rohan", "Ananya", "Diya", "Aadhya", "Saanvi",
         "Pari", "Myra", "Anika", "Kiara", "Riya", "Neha", "Priya", "Kabir", "Meera", "Tanvi", "Rahul", "Sneha", "Amit", "Pooja", "Karan", "Isha"]
LAST = ["Sharma", "Verma", "Iyer", "Reddy", "Nair", "Gupta", "Mehta", "Das", "Banerjee", "Patel", "Singh", "Rao", "Kulkarni", "Joshi", "Khan", "Menon", "Bose", "Chopra"]


def build_products():
    rows, pid = [], 1000
    for cat, (subs, _, (lo, hi), margin, _) in CATS.items():
        for sub in subs:
            for brand in BRANDS[cat]:
                for _ in range(rng.integers(3, 7)):
                    pid += 1
                    price = float(np.round(rng.uniform(lo, hi) / 10) * 10 - 1)
                    launch = pd.Timestamp("2024-09-01") if brand == "Loomline" else START - pd.Timedelta(days=int(rng.integers(30, 600)))
                    rows.append(dict(product_id=f"P{pid}", product_name=f"{brand} {sub} {rng.choice(['Classic','Pro','Lite','Essential','Prime','Flex'])}",
                                     category=cat, sub_category=sub, brand=brand, unit_price=price,
                                     unit_cost=round(price * (1 - margin) * rng.uniform(0.9, 1.1), 2), launch_date=launch.date()))
    return pd.DataFrame(rows)


def month_weights():
    months = pd.period_range(START, END, freq="M")
    base = np.linspace(1.0, 1.35, len(months))
    w = pd.Series(base, index=months)
    for m, f in {"2024-10": 1.9, "2024-11": 2.1, "2024-12": 1.3, "2025-01": 1.1}.items():
        w[pd.Period(m)] *= f
    return w / w.sum()


def courier_for(date, region):
    if date >= pd.Timestamp("2024-10-01"):
        p = {"SwiftShip": 0.45, "ExpressLane": 0.33, "RapidRoute": 0.22}
        if region == "East":
            p = {"SwiftShip": 0.65, "ExpressLane": 0.20, "RapidRoute": 0.15}
    else:
        p = {"ExpressLane": 0.58, "RapidRoute": 0.42}
    return rng.choice(list(p), p=list(p.values()))


def simulate():
    products = build_products()
    by_cat = {c: products[products.category == c] for c in CATS}
    cat_names, cat_share = list(CATS), np.array([CATS[c][1] for c in CATS])
    mw = month_weights()

    n_customers = 9000
    signup_months = rng.choice(mw.index.astype(str), size=n_customers, p=mw.values)
    customers, orders, items, returns = [], [], [], []
    oid, iid, rid = 500000, 900000, 70000

    for cidx in range(n_customers):
        cid = f"C{100000 + cidx}"
        region = rng.choice(list(REGIONS), p=[0.28, 0.30, 0.27, 0.15])
        city, state = REGIONS[region][rng.integers(len(REGIONS[region]))]
        m = pd.Period(signup_months[cidx])
        signup = m.start_time + pd.Timedelta(days=int(rng.integers(0, m.days_in_month)))
        festive = signup >= pd.Timestamp("2024-10-01") and signup < pd.Timestamp("2024-12-01")
        channel = rng.choice(CHANNELS, p=[0.30, 0.30, 0.15, 0.10, 0.15])
        acq_coupon = "FESTIVE50" if (festive and rng.random() < 0.55) else None
        fn, ln = rng.choice(FIRST), rng.choice(LAST)
        customers.append(dict(customer_id=cid, customer_name=f"{fn} {ln}", email=f"{fn.lower()}.{ln.lower()}{cidx}@mail.example",
                              city=city, state=state, region=region, signup_date=signup.date(), acquisition_channel=channel,
                              age_band=rng.choice(["18-24", "25-34", "35-44", "45-54", "55+"], p=[0.24, 0.38, 0.22, 0.11, 0.05])))
        bracketer = acq_coupon is not None and rng.random() < 0.35
        odate = signup + pd.Timedelta(days=int(rng.integers(0, 4)))
        n_order = 0
        while odate <= END:
            n_order += 1
            oid += 1
            coupon = acq_coupon if n_order == 1 else (rng.choice(["SAVE10", "WELCOME15", None], p=[0.12, 0.03, 0.85]))
            if n_order == 1 and coupon is None and rng.random() < 0.25:
                coupon = "WELCOME15"
            disc = {"FESTIVE50": 0.50, "SAVE10": 0.10, "WELCOME15": 0.15}.get(coupon, 0.0)
            courier = courier_for(odate, region)
            ship = rng.choice(["Standard", "Express"], p=[0.8, 0.2])
            promise_days = 2 if ship == "Express" else 5
            promised = odate + pd.Timedelta(days=promise_days)
            late_p = {"SwiftShip": 0.34, "ExpressLane": 0.08, "RapidRoute": 0.11}[courier] + (0.06 if region == "East" else 0)
            if odate.month in (10, 11) and odate.year == 2024:
                late_p += 0.05
            is_late = rng.random() < late_p
            delay = int(rng.integers(1, 7)) if is_late else -int(rng.integers(0, 2))
            delivered = promised + pd.Timedelta(days=delay)
            orders.append(dict(order_id=f"O{oid}", customer_id=cid, order_date=odate.date(), channel=rng.choice(["Web", "App"], p=[0.42, 0.58]),
                               payment_method=rng.choice(["UPI", "Card", "COD", "Wallet"], p=[0.45, 0.25, 0.22, 0.08]),
                               coupon_code=coupon, shipping_method=ship, warehouse=REGION_WH[region], courier=courier,
                               promised_delivery_date=promised.date(), actual_delivery_date=delivered.date(), order_status="Delivered"))
            # basket
            n_items = rng.choice([1, 2, 3, 4], p=[0.55, 0.28, 0.12, 0.05]) + (1 if bracketer else 0)
            bad_exp = is_late
            had_return = False
            chosen_cat = rng.choice(cat_names, p=cat_share)
            for k in range(n_items):
                cat = chosen_cat if (bracketer or rng.random() < 0.4) else rng.choice(cat_names, p=cat_share)
                pool = by_cat[cat]
                if odate < pd.Timestamp("2024-09-01"):
                    pool = pool[pool.brand != "Loomline"]
                elif cat == "Apparel":  # private label gets prominent placement
                    w = np.where(pool.brand == "Loomline", 3.0, 1.0)
                    pool = pool.sample(1, weights=w, random_state=int(rng.integers(1e9)))
                prod = pool.sample(1, random_state=int(rng.integers(1e9))).iloc[0]
                iid += 1
                qty = int(rng.choice([1, 1, 1, 1, 2, 3]))
                items.append(dict(order_item_id=f"I{iid}", order_id=f"O{oid}", product_id=prod.product_id, quantity=qty,
                                  unit_price=prod.unit_price, discount_pct=disc))
                # return probability
                p = CATS[cat][4]
                if prod.brand == "Loomline":
                    p += 0.20
                if prod.sub_category == "Home Decor":
                    p += 0.10
                if is_late:
                    p += 0.07
                if courier == "SwiftShip" and cat in ("Electronics", "Home & Kitchen", "Beauty"):
                    p += 0.06
                if bracketer:
                    p += 0.28
                elif coupon == "FESTIVE50":
                    p += 0.08
                if rng.random() < min(p, 0.9):
                    reasons = dict(REASONS_BY_CAT[cat])
                    if prod.brand == "Loomline":
                        reasons["Size/Fit issue"] = reasons.get("Size/Fit issue", 0) + 1.2
                    if prod.sub_category == "Home Decor":
                        reasons["Not as described"] += 0.9
                    if is_late:
                        reasons["Arrived late / No longer needed"] = 0.35
                    if courier == "SwiftShip":
                        reasons["Damaged/Defective"] = reasons.get("Damaged/Defective", 0) + 0.25
                    if bracketer:
                        reasons["Ordered multiple sizes/variants"] = 1.0
                        reasons["Changed mind"] = reasons.get("Changed mind", 0) + 0.3
                    r = rng.choice(list(reasons), p=np.array(list(reasons.values())) / sum(reasons.values()))
                    rid += 1
                    req = delivered + pd.Timedelta(days=int(rng.integers(1, 10)))
                    value = qty * prod.unit_price * (1 - disc)
                    status = rng.choice(["Refunded", "Refunded", "Refunded", "Refunded", "Rejected", "In Transit"], p=[0.25, 0.25, 0.2, 0.2, 0.06, 0.04])
                    if req > END - pd.Timedelta(days=5):
                        status = "In Transit"
                    returns.append(dict(return_id=f"R{rid}", order_item_id=f"I{iid}", order_id=f"O{oid}", return_request_date=req.date(),
                                        return_reason=r, return_status=status,
                                        refund_amount=round(value, 2) if status == "Refunded" else 0.0,
                                        reverse_logistics_cost=round(rng.uniform(80, 180), 2)))
                    had_return = True
                    if r not in ("Changed mind", "Ordered multiple sizes/variants"):
                        bad_exp = True
            # next order?
            p_repeat = 0.58 - (0.24 if had_return and bad_exp else 0) - (0.16 if is_late else 0) - (0.18 if acq_coupon and n_order == 1 else 0)
            p_repeat += min(0.04 * (n_order - 1), 0.2)
            if rng.random() > max(p_repeat, 0.05):
                break
            odate = odate + pd.Timedelta(days=int(rng.exponential(48)) + 7)

    return (pd.DataFrame(customers), products, pd.DataFrame(orders), pd.DataFrame(items), pd.DataFrame(returns))


def inject_defects(customers, products, orders, items, returns):
    """Add the kind of mess a BA actually gets from source systems."""
    c, p, o, i, r = (d.copy() for d in (customers, products, orders, items, returns))
    # customers: duplicates, null emails, state abbreviations, stray whitespace/casing
    dup = c.sample(140, random_state=1)
    c = pd.concat([c, dup], ignore_index=True)
    c.loc[c.sample(260, random_state=2).index, "email"] = None
    abbr = {"Maharashtra": "MH", "Karnataka": "KA", "Delhi": "DL", "West Bengal": "WB", "Tamil Nadu": "TN", "Gujarat": "GJ"}
    idx = c.sample(600, random_state=3).index
    c.loc[idx, "state"] = c.loc[idx, "state"].map(lambda s: abbr.get(s, s))
    idx = c.sample(400, random_state=4).index
    c.loc[idx, "city"] = c.loc[idx, "city"].str.upper() + " "
    # products: category casing/whitespace, a few missing costs
    idx = p.sample(40, random_state=5).index
    p.loc[idx, "category"] = p.loc[idx, "category"].str.lower() + " "
    p.loc[p.sample(12, random_state=6).index, "unit_cost"] = None
    # orders: duplicate rows, mixed date formats, test orders, cancelled, delivery before order
    o = pd.concat([o, o.sample(220, random_state=7)], ignore_index=True)
    o["order_date"] = o["order_date"].astype(str)
    idx = o.sample(1500, random_state=8).index
    o.loc[idx, "order_date"] = pd.to_datetime(o.loc[idx, "order_date"]).dt.strftime("%d/%m/%Y")
    test = o.sample(35, random_state=9).copy()
    test["order_id"] = ["TEST-" + str(k) for k in range(len(test))]
    test["customer_id"] = "C000000"
    o = pd.concat([o, test], ignore_index=True)
    idx = o.sample(90, random_state=10).index
    o.loc[idx, "actual_delivery_date"] = None
    o.loc[idx, "order_status"] = "Cancelled"
    idx = o[o.order_status == "Delivered"].sample(25, random_state=11).index
    o.loc[idx, "actual_delivery_date"] = (pd.to_datetime(o.loc[idx, "promised_delivery_date"]) - pd.Timedelta(days=15)).dt.date
    o.loc[o.sample(300, random_state=12).index, "coupon_code"] = o["coupon_code"].str.lower()
    # items: negative/zero qty, price outliers
    idx = i.sample(45, random_state=13).index
    i.loc[idx, "quantity"] = -i.loc[idx, "quantity"]
    i.loc[i.sample(20, random_state=14).index, "quantity"] = 0
    idx = i.sample(15, random_state=15).index
    i.loc[idx, "unit_price"] = i.loc[idx, "unit_price"] * 100
    # returns: free-text reason variants, duplicates, refund > item value, date before delivery
    variants = {"Size/Fit issue": ["size issue", "Too small", "too big", "Wrong Size", "SIZE/FIT ISSUE", "fit not good"],
                "Damaged/Defective": ["damaged", "Defective product", "broken on arrival"],
                "Not as described": ["not as shown in pic", "Not As Described", "colour different"],
                "Changed mind": ["dont want", "changed my mind"],
                "Arrived late / No longer needed": ["late delivery", "no longer needed"]}
    idx = r.sample(int(len(r) * 0.18), random_state=16).index
    r.loc[idx, "return_reason"] = r.loc[idx, "return_reason"].map(lambda x: rng.choice(variants[x]) if x in variants else x)
    r.loc[r.sample(60, random_state=17).index, "return_reason"] = None
    r = pd.concat([r, r.sample(110, random_state=18)], ignore_index=True)
    idx = r[r.return_status == "Refunded"].sample(30, random_state=19).index
    r.loc[idx, "refund_amount"] = r.loc[idx, "refund_amount"] * 3
    idx = r.sample(30, random_state=20).index
    r.loc[idx, "return_request_date"] = (pd.to_datetime(r.loc[idx, "return_request_date"]) - pd.Timedelta(days=40)).dt.date
    return c, p, o.sample(frac=1, random_state=21), i, r


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    data = simulate()
    names = ["customers", "products", "orders", "order_items", "returns"]
    for n, d in zip(names, inject_defects(*data)):
        d.to_csv(OUT / f"{n}_raw.csv", index=False)
        print(f"{n:12s} {len(d):>7,} rows")
