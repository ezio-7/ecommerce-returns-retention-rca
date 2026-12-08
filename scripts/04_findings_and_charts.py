"""Compute headline findings + opportunity sizing (findings.json) and render charts (assets/*.png)."""
import json
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / "05_SQL" / "query_outputs"
A = ROOT / "assets"
con = sqlite3.connect(ROOT / "05_SQL" / "returns_rca.db")
q = lambda n: pd.read_csv(Q / f"{n}.csv")

INK, INK2, GRID, MUTED = "#191919", "#666666", "#e6e6e6", "#b9b9b9"
BLUE, RED, ORANGE = "#257de0", "#ec4647", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": MUTED, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "axes.titleweight": "bold", "axes.titlesize": 13, "axes.titlelocation": "left", "axes.titlecolor": INK})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(A / f"{name}.png", dpi=200, facecolor="white")
    plt.close(fig)


def bars(ax, labels, values, highlight, fmt="{:.1f}%", horizontal=True):
    colors = [RED if h else MUTED for h in highlight]
    if horizontal:
        b = ax.barh(labels, values, color=colors, height=0.62)
        ax.invert_yaxis(); ax.grid(axis="y", visible=False)
        for r, v in zip(b, values):
            ax.text(r.get_width() + max(values) * 0.01, r.get_y() + r.get_height() / 2, fmt.format(v), va="center", color=INK, fontsize=10)
        ax.set_xlim(0, max(values) * 1.15)
    else:
        b = ax.bar(labels, values, color=colors, width=0.62)
        ax.grid(axis="x", visible=False)
        for r, v in zip(b, values):
            ax.text(r.get_x() + r.get_width() / 2, r.get_height() + max(values) * 0.01, fmt.format(v), ha="center", va="bottom", color=INK, fontsize=10)
        ax.set_ylim(0, max(values) * 1.18)


# ---------------- findings ----------------
kpi = q("q01_executive_kpis").iloc[0].to_dict()
trend = q("q02_monthly_trend")
pre_post = pd.read_sql_query("""
    SELECT CASE WHEN o.order_date < '2024-10-01' THEN 'pre' ELSE 'post' END AS period,
           100.0*SUM(r.return_id IS NOT NULL)/COUNT(*) AS item_return_rate,
           100.0*SUM(COALESCE(r.refund_amount,0))/SUM(oi.net_sales) AS value_return_rate,
           SUM(oi.net_sales) AS net_sales, SUM(COALESCE(r.refund_amount,0)) AS refunds
    FROM order_items oi JOIN orders o ON o.order_id=oi.order_id LEFT JOIN returns r ON r.order_item_id=oi.order_item_id
    GROUP BY 1""", con).set_index("period")
ontime = pd.read_sql_query("""SELECT CASE WHEN order_date < '2024-10-01' THEN 'pre' ELSE 'post' END AS period,
    100.0*SUM(is_late=0)/COUNT(*) AS on_time FROM orders WHERE actual_delivery_date IS NOT NULL GROUP BY 1""", con).set_index("period")
rep = q("q15_repeat_rate_by_cohort_quarter").set_index("cohort_quarter")
leak = q("q14_revenue_leakage_by_root_cause")
exp = q("q12_first_experience_vs_repeat")

# opportunity sizing on the post-change run-rate (Oct-24..Jun-25 = 9 months -> annualise x12/9)
ann = 12 / 9
item_level = pd.read_sql_query("""
    SELECT p.category, p.brand, p.sub_category, o.courier, o.coupon_code, oi.net_sales,
           r.return_id IS NOT NULL AS ret, r.return_reason,
           COALESCE(r.refund_amount,0)+COALESCE(r.reverse_logistics_cost,0) AS leakage
    FROM order_items oi JOIN orders o ON o.order_id=oi.order_id JOIN products p ON p.product_id=oi.product_id
    LEFT JOIN returns r ON r.order_item_id=oi.order_item_id WHERE o.order_date >= '2024-10-01'""", con)


def opportunity(mask, target_rate, reason=None):
    d = item_level[mask]
    hit = d.ret == 1 if reason is None else (d.return_reason == reason)
    cur = hit.mean()
    avg_leak = d.loc[hit, "leakage"].mean()
    avoided = max(cur - target_rate, 0) * len(d)
    return dict(items=int(len(d)), current_rate_pct=round(cur * 100, 1), target_rate_pct=round(target_rate * 100, 1),
                returns_avoided_annual=int(avoided * ann), savings_annual_inr=int(avoided * avg_leak * ann))


app_fw = item_level.category.isin(["Apparel", "Footwear"])
peer = item_level[app_fw & (item_level.brand != "Loomline")].ret.mean()
ex_rate = item_level[item_level.courier == "ExpressLane"].ret.mean()
opps = {
    "R1 Loomline size standardisation + fit finder": opportunity(app_fw & (item_level.brand == "Loomline"), peer),
    "R2 Courier SLA & packaging (SwiftShip)": opportunity(item_level.courier == "SwiftShip", ex_rate),
    "R3 Home Decor listing accuracy": opportunity(item_level.sub_category == "Home Decor", 0.025, reason="Not as described"),
    "R4 FESTIVE50 redesign / bracketing controls": opportunity(item_level.coupon_code == "FESTIVE50", 0.20),
}
total_savings = sum(o["savings_annual_inr"] for o in opps.values())

# retention upside: move half of 'bad first experience' customers to the smooth repeat rate
smooth = exp.iloc[0].repeat_purchase_rate_pct / 100
bad = exp.iloc[1:]
extra_repeaters = float(((smooth - bad.repeat_purchase_rate_pct / 100) * bad.customers * 0.5).sum())
aov = pd.read_sql_query("SELECT AVG(s) FROM (SELECT SUM(net_sales) s FROM order_items GROUP BY order_id)", con).iloc[0, 0]
period_years = 1.5
retention_upside = int(extra_repeaters / period_years * aov * 1.7)  # repeaters place ~1.7 extra orders on average

findings = dict(
    company="TrendNest (fictional)", period="Jan 2024 - Jun 2025",
    kpi=kpi,
    pre=dict(item_return_rate=round(pre_post.loc["pre", "item_return_rate"], 1), value_return_rate=round(pre_post.loc["pre", "value_return_rate"], 1), on_time=round(ontime.loc["pre", "on_time"], 1)),
    post=dict(item_return_rate=round(pre_post.loc["post", "item_return_rate"], 1), value_return_rate=round(pre_post.loc["post", "value_return_rate"], 1), on_time=round(ontime.loc["post", "on_time"], 1)),
    repeat_90d=dict(pre_avg=round(rep.loc[["2024-Q1", "2024-Q2", "2024-Q3"], "repeat_within_90d_pct"].mean(), 1), q4_2024=rep.loc["2024-Q4", "repeat_within_90d_pct"], q1_2025=rep.loc["2025-Q1", "repeat_within_90d_pct"]),
    top2_reasons_share=float(q("q04_pareto_return_reasons").cumulative_pct.iloc[1]),
    top3_reasons_share=float(q("q04_pareto_return_reasons").cumulative_pct.iloc[2]),
    total_leakage=int(leak.total_leakage.sum()),
    opportunities=opps, total_return_savings_annual=int(total_savings),
    retention_upside_annual=retention_upside, aov=round(aov, 0),
)
(ROOT / "assets" / "findings.json").write_text(json.dumps(findings, indent=2, default=float))
print(json.dumps(findings, indent=2, default=float))

# ---------------- charts ----------------
x = pd.to_datetime(trend.month)
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.plot(x, trend.item_return_rate_pct, color=RED, lw=2, marker="o", ms=5)
ax.axvline(pd.Timestamp("2024-10-01"), color=INK2, lw=1, ls="--")
ax.text(pd.Timestamp("2024-10-05"), trend.item_return_rate_pct.max() * 0.98, "Oct-24: courier switch,\nFESTIVE50, Loomline ramp-up", color=INK2, fontsize=9, va="top")
ax.set_title("Item return rate by order month"); ax.yaxis.set_major_formatter(PercentFormatter(decimals=0)); ax.set_ylim(0, 30)
save(fig, "c01_return_rate_trend")

fig, ax = plt.subplots(figsize=(10, 4.2))
ax.plot(x, trend.on_time_pct, color=BLUE, lw=2, marker="o", ms=5)
ax.axvline(pd.Timestamp("2024-10-01"), color=INK2, lw=1, ls="--")
ax.axhline(90, color=MUTED, lw=1); ax.text(x.iloc[0], 90.6, "90% SLA target", color=INK2, fontsize=9)
ax.set_title("On-time delivery % by order month"); ax.yaxis.set_major_formatter(PercentFormatter(decimals=0)); ax.set_ylim(60, 100)
save(fig, "c02_on_time_trend")

par = q("q04_pareto_return_reasons")
fig, ax = plt.subplots(figsize=(11, 5.2))
colors = [RED if c <= 66 else MUTED for c in par.cumulative_pct]
import textwrap
ax.bar([textwrap.fill(t, 13) for t in par.return_reason], par.pct_of_returns, color=colors, width=0.62)
ax.plot(range(len(par)), par.cumulative_pct, color=INK, lw=2, marker="o", ms=5)
for k, v in enumerate(par.cumulative_pct):
    ax.text(k, v + 2.5, f"{v:.0f}%", ha="center", fontsize=9, color=INK)
ax.axhline(80, color=INK2, lw=1, ls="--"); ax.text(len(par) - 0.6, 81.5, "80%", color=INK2, fontsize=9, ha="right")
ax.set_ylim(0, 110); ax.yaxis.set_major_formatter(PercentFormatter(decimals=0)); ax.grid(axis="x", visible=False)
ax.set_title("Pareto of return reasons: top 3 reasons = 65% of returns"); plt.xticks(fontsize=8.5)
save(fig, "c03_pareto_reasons")

cat = q("q03_return_rate_by_category")
fig, ax = plt.subplots(figsize=(7, 4))
bars(ax, cat.category, cat.return_rate_pct, [c in ("Apparel", "Footwear") for c in cat.category])
ax.set_title("Item return rate by category"); ax.xaxis.set_major_formatter(PercentFormatter(decimals=0))
save(fig, "c04_return_rate_by_category")

br = q("q06_brand_drilldown_apparel_footwear")
br["label"] = br.brand + " (" + br.category + ")"
fig, ax = plt.subplots(figsize=(7, 4))
bars(ax, br.label, br.return_rate_pct, [b == "Loomline" for b in br.brand])
ax.set_title("Return rate by brand, Apparel & Footwear (Sep-24 on)"); ax.xaxis.set_major_formatter(PercentFormatter(decimals=0))
save(fig, "c05_brand_drilldown")

cp = q("q08_courier_performance")
cp["label"] = cp.courier + "\n" + cp.period.str[3:]
fig, axs = plt.subplots(1, 2, figsize=(11, 4))
bars(axs[0], cp.label, cp.on_time_pct_items, [c == "SwiftShip" for c in cp.courier]); axs[0].set_title("On-time delivery %")
bars(axs[1], cp.label, cp.damaged_rate_pct, [c == "SwiftShip" for c in cp.courier], fmt="{:.2f}%"); axs[1].set_title("Damaged/defective return rate")
for a in axs:
    a.xaxis.set_major_formatter(PercentFormatter(decimals=0)); a.tick_params(axis="y", labelsize=9)
save(fig, "c06_courier")

fig, ax = plt.subplots(figsize=(8, 4))
lab = exp.first_order_experience.str[3:]
bars(ax, lab, exp.repeat_purchase_rate_pct, [k > 0 for k in range(len(exp))])
ax.set_title("Repeat purchase rate by first-order experience"); ax.xaxis.set_major_formatter(PercentFormatter(decimals=0))
save(fig, "c07_first_experience_repeat")

coh = q("q11_cohort_retention").pivot(index="cohort_month", columns="month_number", values="retention_pct")
coh = coh.drop(columns=0).dropna(how="all")
fig, ax = plt.subplots(figsize=(8, 6.5))
im = ax.imshow(coh.values, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#cce3fd", "#257de0", "#0e3d7e"]), aspect="auto", vmin=0, vmax=25)
for (i, j), v in pd.DataFrame(coh.values).stack().dropna().items():
    ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8, color="white" if v > 14 else INK)
ax.set_xticks(range(coh.shape[1]), [f"M+{c}" for c in coh.columns]); ax.set_yticks(range(len(coh)), coh.index, fontsize=9)
ax.grid(False); ax.set_title("Cohort retention: % of cohort ordering in month N\n(Oct-Nov 2024 festive cohorts retain worst)")
save(fig, "c08_cohort_heatmap")

r15 = q("q15_repeat_rate_by_cohort_quarter")
fig, ax = plt.subplots(figsize=(7, 4))
bars(ax, r15.cohort_quarter, r15.repeat_within_90d_pct, [c == "2024-Q4" for c in r15.cohort_quarter], horizontal=False)
ax.set_title("90-day repeat purchase rate by acquisition quarter"); ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
save(fig, "c09_repeat_by_quarter")

lk = leak.copy(); lk["root_cause"] = lk.root_cause.str[3:]
lk = lk.sort_values("total_leakage", ascending=False)
fig, ax = plt.subplots(figsize=(8, 4.2))
bars(ax, lk.root_cause, lk.total_leakage / 1e5, [not r.startswith("Other") for r in lk.root_cause], fmt="₹{:.1f}L")
ax.set_title("Revenue leakage by root cause (refund + reverse logistics, ₹ lakh)")
save(fig, "c10_leakage_root_cause")

seg = q("q13_customer_segments")
fig, ax = plt.subplots(figsize=(8, 4))
bars(ax, seg.segment, seg.pct_customers, [s in ("Serial Returners", "One-and-Done", "At Risk (lapsed repeaters)") for s in seg.segment])
ax.set_title("Customer segments (% of customers)"); ax.xaxis.set_major_formatter(PercentFormatter(decimals=0))
save(fig, "c11_segments")
print("charts written")
