"""Build 06_PowerBI/Dashboard_Preview.html - a self-contained interactive mock of the Power BI report."""
import json
import pandas as pd
from content import ROOT, F, K

Q = ROOT / "05_SQL" / "query_outputs"
r = lambda n: pd.read_csv(Q / f"{n}.csv").to_dict(orient="records")
data = dict(F=F, trend=r("q02_monthly_trend"), cat=r("q03_return_rate_by_category"), pareto=r("q04_pareto_return_reasons"),
            rbc=r("q05_reason_by_category"), brand=r("q06_brand_drilldown_apparel_footwear"), courier=r("q08_courier_performance"),
            region=r("q09_region_warehouse"), coupon=r("q10_coupon_impact"), cohort=r("q11_cohort_retention"), exp=r("q12_first_experience_vs_repeat"),
            seg=r("q13_customer_segments"), leak=r("q14_revenue_leakage_by_root_cause"), rq=r("q15_repeat_rate_by_cohort_quarter"))

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TrendNest Returns & Retention Dashboard (preview)</title>
<style>
.viz-root{color-scheme:light;--bg:#f4f6fa;--surface:#fff;--ink:#191919;--ink2:#666;--grid:#e6e6e6;--muted:#b9b9b9;--accent:#257de0;--bad:#dc3c3d;--navy:#1F3864;--good:#0aac23}
@media (prefers-color-scheme:dark){.viz-root{color-scheme:dark;--bg:#111;--surface:#191919;--ink:#efefef;--ink2:#9c9c9c;--grid:#2c2c2c;--muted:#555;--accent:#338ced;--bad:#eb6263;--navy:#9dc8f7}}
*{box-sizing:border-box}body{margin:0;font-family:"Segoe UI",system-ui,-apple-system,sans-serif}
.viz-root{background:var(--bg);color:var(--ink);min-height:100vh;padding:20px 28px}
header{display:flex;align-items:baseline;gap:16px;flex-wrap:wrap}h1{font-size:20px;margin:0;color:var(--navy)}
.sub{color:var(--ink2);font-size:13px}
nav{display:flex;gap:4px;margin:16px 0;flex-wrap:wrap}nav button{border:1px solid var(--grid);background:var(--surface);color:var(--ink);padding:8px 14px;border-radius:6px;cursor:pointer;font-size:13px}
nav button.on{background:var(--navy);color:var(--surface);border-color:var(--navy)}
.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:14px}.card{background:var(--surface);border-radius:8px;padding:14px 16px;border:1px solid var(--grid)}
.kpi{grid-column:span 3}.kpi .v{font-size:28px;font-weight:600;margin-top:4px}.kpi .l{font-size:12px;color:var(--ink2)}.kpi .d{font-size:12px;margin-top:4px}
.w6{grid-column:span 6}.w12{grid-column:span 12}.w4{grid-column:span 4}.w8{grid-column:span 8}
h3{margin:0 0 8px;font-size:14px}.note{font-size:12px;color:var(--ink2);margin-top:6px}
svg text{fill:var(--ink2);font-size:11px}svg .val{fill:var(--ink);font-size:11px}
table{border-collapse:collapse;width:100%;font-size:12.5px}th,td{padding:6px 8px;text-align:left;border-bottom:1px solid var(--grid)}th{color:var(--ink2);font-weight:600}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.flag{color:var(--bad);font-weight:600}.ok{color:var(--good)}
#tip{position:fixed;pointer-events:none;background:var(--surface);border:1px solid var(--grid);box-shadow:0 2px 8px rgba(0,0,0,.15);padding:6px 9px;border-radius:6px;font-size:12px;display:none;z-index:9}
select{padding:5px 8px;border-radius:6px;border:1px solid var(--grid);background:var(--surface);color:var(--ink)}
.page{display:none}.page.on{display:block}
@media (max-width:900px){.kpi{grid-column:span 6}.w6,.w4,.w8{grid-column:span 12}}
</style></head>
<body><div class="viz-root">
<header><h1>TrendNest | Returns & Customer Retention</h1><span class="sub">Interactive preview of the Power BI report · synthetic data, Jan 2024 to Jun 2025 · hover any mark for details</span></header>
<nav id="nav"></nav>
<section class="page" data-p="Executive Overview"><div class="grid">
 <div class="card kpi"><div class="l">Item return rate</div><div class="v" id="k1"></div><div class="d" id="k1d"></div></div>
 <div class="card kpi"><div class="l">Repeat purchase rate</div><div class="v" id="k2"></div><div class="d" id="k2d"></div></div>
 <div class="card kpi"><div class="l">Revenue after refunds</div><div class="v" id="k3"></div><div class="d" id="k3d"></div></div>
 <div class="card kpi"><div class="l">On-time delivery</div><div class="v" id="k4"></div><div class="d" id="k4d"></div></div>
 <div class="card w6"><h3>Item return rate by month</h3><div id="c_ret"></div><div class="note">The dashed line marks Oct-24, when the courier switch, FESTIVE50 and the Loomline ramp-up all happened</div></div>
 <div class="card w6"><h3>On-time delivery % by month (SLA 90%)</h3><div id="c_ot"></div></div>
 <div class="card w12"><h3>Revenue after refunds by month (₹ lakh)</h3><div id="c_rev"></div><div class="note">Jun-25 refunds are provisional: some returns are still in transit</div></div>
</div></section>
<section class="page" data-p="Return Drivers"><div class="grid">
 <div class="card w12"><h3>Pareto of return reasons <select id="pcat"></select></h3><div id="c_par"></div></div>
 <div class="card w4"><h3>Item return rate by category</h3><div id="c_cat"></div></div>
 <div class="card w8"><h3>Apparel & Footwear brands, Sep-24 onward (rate &gt; 30% flagged)</h3><div id="t_brand"></div></div>
</div></section>
<section class="page" data-p="Delivery Performance"><div class="grid">
 <div class="card w12"><h3>Courier scorecard, before and after the Oct-24 switch</h3><div id="t_cour"></div></div>
 <div class="card w6"><h3>On-time % by courier and period</h3><div id="c_cour"></div></div>
 <div class="card w6"><h3>Region / warehouse</h3><div id="t_reg"></div></div>
</div></section>
<section class="page" data-p="Customer Retention"><div class="grid">
 <div class="card w6"><h3>Cohort retention: % of cohort ordering in month M+n</h3><div id="t_coh"></div></div>
 <div class="card w6"><h3>Repeat purchase rate by first-order experience</h3><div id="c_exp"></div>
   <h3 style="margin-top:18px">90-day repeat rate by acquisition quarter</h3><div id="c_rq"></div></div>
 <div class="card w12"><h3>Customer segments</h3><div id="t_seg"></div></div>
</div></section>
<section class="page" data-p="Leakage & Promotions"><div class="grid">
 <div class="card w8"><h3>Revenue leakage by root cause (refund + reverse logistics, ₹ lakh)</h3><div id="c_leak"></div></div>
 <div class="card w4"><h3>Acquisition coupon impact</h3><div id="t_coup"></div></div>
 <div class="card w12"><h3>Recommended actions and annual value</h3><div id="t_opp"></div></div>
</div></section>
<div id="tip"></div>
</div>
<script>
const D = __DATA__;
const css = n => getComputedStyle(document.querySelector('.viz-root')).getPropertyValue(n).trim();
const pct = v => v.toFixed(1) + '%', lakh = v => '₹' + (v / 1e5).toFixed(1) + ' L', cr = v => '₹' + (v / 1e7).toFixed(2) + ' Cr';
const mon = m => new Date(m + '-01').toLocaleString('en', {month: 'short'}) + '-' + m.slice(2, 4);
const tip = document.getElementById('tip');
function showTip(e, html) { tip.innerHTML = html; tip.style.display = 'block'; tip.style.left = (e.clientX + 12) + 'px'; tip.style.top = (e.clientY + 12) + 'px'; }
function hideTip() { tip.style.display = 'none'; }
const NS = 'http://www.w3.org/2000/svg';
function el(tag, attrs, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
function svg(id, h) { const host = document.getElementById(id); host.innerHTML = ''; const w = host.clientWidth || 560; const s = el('svg', {width: w, height: h, viewBox: `0 0 ${w} ${h}`}); host.appendChild(s); return [s, w]; }

function line(id, labels, values, {min = 0, max, fmt = pct, ref, refLabel, marker, color = css('--accent')} = {}) {
  const [s, w] = svg(id, 230), L = 44, R = 14, T = 12, B = 26, H = 230;
  max = max ?? Math.ceil(Math.max(...values) * 1.15);
  const x = i => L + i * (w - L - R) / (labels.length - 1), y = v => T + (1 - (v - min) / (max - min)) * (H - T - B);
  for (let k = 0; k <= 4; k++) { const v = min + k * (max - min) / 4; el('line', {x1: L, x2: w - R, y1: y(v), y2: y(v), stroke: css('--grid')}, s); el('text', {x: L - 6, y: y(v) + 4, 'text-anchor': 'end'}, s).textContent = fmt(v).replace('.0', ''); }
  labels.forEach((l, i) => { if (i % 3 === 0) el('text', {x: x(i), y: H - 8, 'text-anchor': 'middle'}, s).textContent = mon(l); });
  if (ref != null) { el('line', {x1: L, x2: w - R, y1: y(ref), y2: y(ref), stroke: css('--ink2'), 'stroke-dasharray': '4 3'}, s); el('text', {x: w - R, y: y(ref) - 4, 'text-anchor': 'end'}, s).textContent = refLabel; }
  if (marker != null) { const i = labels.indexOf(marker); el('line', {x1: x(i), x2: x(i), y1: T, y2: H - B, stroke: css('--ink2'), 'stroke-dasharray': '4 3'}, s); }
  el('polyline', {points: values.map((v, i) => `${x(i)},${y(v)}`).join(' '), fill: 'none', stroke: color, 'stroke-width': 2}, s);
  const cross = el('line', {y1: T, y2: H - B, stroke: css('--ink2'), visibility: 'hidden'}, s);
  const dot = el('circle', {r: 5, fill: color, stroke: css('--surface'), 'stroke-width': 2, visibility: 'hidden'}, s);
  const hit = el('rect', {x: L, y: T, width: w - L - R, height: H - T - B, fill: 'transparent'}, s);
  hit.addEventListener('mousemove', e => { const b = s.getBoundingClientRect(); const i = Math.max(0, Math.min(labels.length - 1, Math.round((e.clientX - b.left - L) / ((w - L - R) / (labels.length - 1)))));
    cross.setAttribute('x1', x(i)); cross.setAttribute('x2', x(i)); cross.setAttribute('visibility', 'visible'); dot.setAttribute('cx', x(i)); dot.setAttribute('cy', y(values[i])); dot.setAttribute('visibility', 'visible');
    showTip(e, `<b>${mon(labels[i])}</b><br>${fmt(values[i])}`); });
  hit.addEventListener('mouseleave', () => { hideTip(); cross.setAttribute('visibility', 'hidden'); dot.setAttribute('visibility', 'hidden'); });
}

function hbar(id, labels, values, flags, {fmt = pct, extra = () => ''} = {}) {
  const rowH = 30, H = labels.length * rowH + 8; const [s, w] = svg(id, H); const L = Math.min(210, w * 0.42), R = 64; const max = Math.max(...values);
  labels.forEach((l, i) => { const y = 4 + i * rowH, bw = (w - L - R) * values[i] / max;
    el('text', {x: L - 8, y: y + 18, 'text-anchor': 'end'}, s).textContent = l;
    const r = el('rect', {x: L, y: y + 5, width: Math.max(bw, 2), height: rowH - 10, rx: 3, fill: flags[i] ? css('--bad') : css('--muted')}, s);
    el('text', {x: L + bw + 6, y: y + 18, class: 'val'}, s).textContent = fmt(values[i]);
    const hit = el('rect', {x: 0, y, width: w, height: rowH, fill: 'transparent'}, s);
    hit.addEventListener('mousemove', e => showTip(e, `<b>${l}</b><br>${fmt(values[i])}${extra(i)}`)); hit.addEventListener('mouseleave', hideTip); });
}

function vbar(id, labels, values, flags, {fmt = pct, cum} = {}) {
  const [s, w] = svg(id, 260), L = 40, R = 10, T = 16, B = 46, H = 260; const max = cum ? 100 : Math.max(...values) * 1.15; const bw = (w - L - R) / labels.length;
  const y = v => T + (1 - v / max) * (H - T - B);
  for (let k = 0; k <= 4; k++) { const v = k * max / 4; el('line', {x1: L, x2: w - R, y1: y(v), y2: y(v), stroke: css('--grid')}, s); el('text', {x: L - 6, y: y(v) + 4, 'text-anchor': 'end'}, s).textContent = Math.round(v) + '%'; }
  labels.forEach((l, i) => { const x = L + i * bw;
    el('rect', {x: x + bw * 0.18, y: y(values[i]), width: bw * 0.64, height: H - B - y(values[i]), rx: 3, fill: flags[i] ? css('--bad') : css('--muted')}, s);
    const words = l.split(' '), lines = []; let cur = ''; words.forEach(wd => { if ((cur + ' ' + wd).trim().length > Math.max(6, Math.floor(bw / 6.2))) { lines.push(cur); cur = wd; } else cur = (cur + ' ' + wd).trim(); }); lines.push(cur);
    lines.slice(0, 3).forEach((ln, k) => { el('text', {x: x + bw / 2, y: H - B + 13 + k * 11, 'text-anchor': 'middle', 'font-size': 10}, s).textContent = ln; });
    if (!cum) el('text', {x: x + bw / 2, y: y(values[i]) - 4, 'text-anchor': 'middle', class: 'val'}, s).textContent = fmt(values[i]);
    const hit = el('rect', {x, y: T, width: bw, height: H - T - B, fill: 'transparent'}, s);
    hit.addEventListener('mousemove', e => showTip(e, `<b>${l}</b><br>${fmt(values[i])}${cum ? '<br>Cumulative ' + pct(cum[i]) : ''}`)); hit.addEventListener('mouseleave', hideTip); });
  if (cum) { el('polyline', {points: cum.map((v, i) => `${L + (i + 0.5) * bw},${y(v)}`).join(' '), fill: 'none', stroke: css('--ink'), 'stroke-width': 2}, s);
    cum.forEach((v, i) => { el('circle', {cx: L + (i + 0.5) * bw, cy: y(v), r: 4, fill: css('--ink'), stroke: css('--surface'), 'stroke-width': 2}, s); });
    el('line', {x1: L, x2: w - R, y1: y(80), y2: y(80), stroke: css('--ink2'), 'stroke-dasharray': '4 3'}, s); }
}

function tbl(id, cols, rows) {
  document.getElementById(id).innerHTML = '<table><thead><tr>' + cols.map(c => `<th class="${c[2] || ''}">${c[0]}</th>`).join('') + '</tr></thead><tbody>' +
    rows.map(r => '<tr>' + cols.map(c => `<td class="${c[2] || ''}">${c[1](r)}</td>`).join('') + '</tr>').join('') + '</tbody></table>';
}

const pages = {};
pages['Executive Overview'] = () => {
  const f = D.F, k = f.kpi;
  k1.textContent = pct(k.item_return_rate_pct); k1d.innerHTML = `<span class="flag">▲ ${pct(f.pre.item_return_rate)} → ${pct(f.post.item_return_rate)}</span> after Oct-24`;
  k2.textContent = pct(k.repeat_purchase_rate_pct); k2d.innerHTML = `<span class="flag">▼ 90-day: ${pct(f.repeat_90d.pre_avg)} → ${pct(f.repeat_90d.q4_2024)}</span> (Q4-24 cohort)`;
  k3.textContent = cr(k.revenue_after_refunds); k3d.innerHTML = `Refunds ${cr(k.refunds)} (${pct(k.value_return_rate_pct)} of net sales)`;
  k4.textContent = pct(k.on_time_delivery_pct); k4d.innerHTML = `<span class="flag">⚠ Below 90% SLA</span> · ${pct(f.pre.on_time)} → ${pct(f.post.on_time)}`;
  const m = D.trend.map(r => r.month);
  line('c_ret', m, D.trend.map(r => r.item_return_rate_pct), {max: 30, marker: '2024-10', color: css('--bad')});
  line('c_ot', m, D.trend.map(r => r.on_time_pct), {min: 60, max: 100, ref: 90, refLabel: '90% SLA', marker: '2024-10'});
  line('c_rev', m, D.trend.map(r => r.revenue_after_refunds), {fmt: lakh, max: 6e6});
};
pages['Return Drivers'] = () => {
  hbar('c_cat', D.cat.map(r => r.category), D.cat.map(r => r.return_rate_pct), D.cat.map(r => r.return_rate_pct > 20),
       {extra: i => `<br>${D.cat[i].items_returned.toLocaleString()} of ${D.cat[i].items_sold.toLocaleString()} items<br>${D.cat[i].share_of_refunds_pct}% of refund value`});
  const sel = document.getElementById('pcat');
  if (!sel.options.length) { ['All categories', ...D.cat.map(r => r.category)].forEach(c => sel.add(new Option(c, c))); sel.onchange = drawPareto; }
  drawPareto();
  tbl('t_brand', [['Category', r => r.category], ['Brand', r => r.return_rate_pct > 30 ? `<span class="flag">⚠ ${r.brand}</span>` : r.brand], ['Items sold', r => r.items_sold.toLocaleString(), 'num'],
                  ['Return rate', r => r.return_rate_pct > 30 ? `<span class="flag">${pct(r.return_rate_pct)}</span>` : pct(r.return_rate_pct), 'num'], ['Size/fit share of returns', r => pct(r.size_fit_share_pct), 'num']], D.brand);
};
function drawPareto() {
  const c = document.getElementById('pcat').value; let rows;
  if (c === 'All categories') rows = D.pareto.map(r => ({reason: r.return_reason, n: r.returns}));
  else rows = D.rbc.filter(r => r.category === c).map(r => ({reason: r.return_reason, n: r.returns}));
  rows.sort((a, b) => b.n - a.n); const tot = rows.reduce((a, r) => a + r.n, 0); let run = 0;
  const share = rows.map(r => 100 * r.n / tot), cum = rows.map(r => (run += r.n, 100 * run / tot));
  vbar('c_par', rows.map(r => r.reason), share, cum.map((v, i) => i < 3), {cum});
}
pages['Delivery Performance'] = () => {
  tbl('t_cour', [['Period', r => r.period.slice(3)], ['Courier', r => r.courier], ['Orders', r => r.orders.toLocaleString(), 'num'],
                 ['On-time %', r => r.on_time_pct_items < 90 ? `<span class="flag">⚠ ${pct(r.on_time_pct_items)}</span>` : `<span class="ok">✔</span> ${pct(r.on_time_pct_items)}`, 'num'],
                 ['Avg days late', r => r.avg_days_late_when_late, 'num'], ['Item return rate', r => pct(r.item_return_rate_pct), 'num'], ['Damaged-return rate', r => r.damaged_rate_pct.toFixed(2) + '%', 'num']], D.courier);
  hbar('c_cour', D.courier.map(r => r.courier + ' · ' + (r.period.startsWith('1') ? 'Jan-Sep 24' : 'Oct 24-Jun 25')), D.courier.map(r => r.on_time_pct_items), D.courier.map(r => r.on_time_pct_items < 85));
  tbl('t_reg', [['Region', r => r.region], ['Warehouse', r => r.warehouse], ['Orders', r => r.orders.toLocaleString(), 'num'], ['On-time %', r => pct(r.on_time_pct_items), 'num'], ['Return rate', r => pct(r.item_return_rate_pct), 'num']], D.region);
};
pages['Customer Retention'] = () => {
  const coh = {}; D.cohort.forEach(r => { (coh[r.cohort_month] ??= {})[r.month_number] = r.retention_pct; });
  const shade = v => { const t = Math.min(v / 25, 1); return `rgba(37,125,224,${0.12 + 0.85 * t})`; };
  let h = '<table><thead><tr><th>Cohort</th>' + [1, 2, 3, 4, 5, 6].map(n => `<th class="num">M+${n}</th>`).join('') + '</tr></thead><tbody>';
  Object.keys(coh).filter(c => coh[c][1] != null).forEach(c => { h += `<tr><td>${mon(c)}</td>` + [1, 2, 3, 4, 5, 6].map(n => coh[c][n] == null ? '<td></td>' :
      `<td class="num" style="background:${shade(coh[c][n])};color:${coh[c][n] > 14 ? '#fff' : 'inherit'}" title="${mon(c)} M+${n}: ${coh[c][n]}%">${coh[c][n].toFixed(0)}</td>`).join('') + '</tr>'; });
  document.getElementById('t_coh').innerHTML = h + '</tbody></table>';
  hbar('c_exp', D.exp.map(r => r.first_order_experience.slice(3)), D.exp.map(r => r.repeat_purchase_rate_pct), D.exp.map((r, i) => i > 0), {extra: i => `<br>${D.exp[i].customers.toLocaleString()} customers`});
  vbar('c_rq', D.rq.map(r => r.cohort_quarter), D.rq.map(r => r.repeat_within_90d_pct), D.rq.map(r => r.cohort_quarter === '2024-Q4'));
  tbl('t_seg', [['Segment', r => r.segment], ['Customers', r => r.customers.toLocaleString(), 'num'], ['% customers', r => pct(r.pct_customers), 'num'], ['Avg orders', r => r.avg_orders, 'num'],
                ['% net sales', r => pct(r.pct_net_sales), 'num'], ['Avg item return rate', r => pct(r.avg_item_return_rate_pct), 'num']], D.seg);
};
pages['Leakage & Promotions'] = () => {
  const lk = [...D.leak].sort((a, b) => b.total_leakage - a.total_leakage);
  hbar('c_leak', lk.map(r => r.root_cause.slice(3)), lk.map(r => r.total_leakage), lk.map(r => !r.root_cause.includes('Other')), {fmt: lakh, extra: i => `<br>${lk[i].returns.toLocaleString()} returns (${lk[i].pct_returns}%)`});
  tbl('t_coup', [['Coupon', r => r.acquisition_coupon], ['Customers', r => r.customers.toLocaleString(), 'num'], ['Repeat %', r => pct(r.repeat_purchase_rate_pct), 'num'],
                 ['Return %', r => r.lifetime_item_return_rate_pct > 25 ? `<span class="flag">${pct(r.lifetime_item_return_rate_pct)}</span>` : pct(r.lifetime_item_return_rate_pct), 'num']], D.coupon.filter(r => r.customers > 10));
  const o = Object.entries(D.F.opportunities).map(([k, v]) => ({k, ...v}));
  o.push({k: 'R5 Service-recovery journey for bad first orders', current_rate_pct: null, target_rate_pct: null, returns_avoided_annual: null, savings_annual_inr: D.F.retention_upside_annual});
  tbl('t_opp', [['Action', r => r.k], ['Current', r => r.current_rate_pct == null ? '90-day repeat 31.9%' : pct(r.current_rate_pct), 'num'], ['Target', r => r.target_rate_pct == null ? '> 40%' : pct(r.target_rate_pct), 'num'],
                ['Returns avoided / yr', r => r.returns_avoided_annual == null ? '-' : r.returns_avoided_annual.toLocaleString(), 'num'], ['Value / yr', r => lakh(r.savings_annual_inr), 'num']], o);
};

const nav = document.getElementById('nav'); let current;
function show(p) { current = p; document.querySelectorAll('.page').forEach(s => s.classList.toggle('on', s.dataset.p === p)); nav.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.textContent === p)); pages[p](); }
Object.keys(pages).forEach(p => { const b = document.createElement('button'); b.textContent = p; b.onclick = () => show(p); nav.appendChild(b); });
show('Executive Overview');
addEventListener('resize', () => pages[current]());
</script></body></html>"""

(ROOT / "06_PowerBI" / "Dashboard_Preview.html").write_text(HTML.replace("__DATA__", json.dumps(data, default=float)))
print("dashboard preview saved")
