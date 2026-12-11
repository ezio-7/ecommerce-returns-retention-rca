# Interview question bank: Business Analyst

Questions on this project, plus general BA questions, each with a full written answer. Every number comes from this repo's data and SQL outputs. ⭐ marks the questions asked most often. Learn those first.

**How to use this file**
- Don't memorise answers word for word. Learn the structure and the numbers, then say it in your own words.
- For "tell me about a time…" questions, use **STAR**: Situation, Task, Action, Result. Spend most of the time on Action.
- Keep most answers to 60–90 seconds. Stop, and let the interviewer ask for more.

**Numbers to know by heart**

| What | Number |
|---|---|
| Item return rate, Jan–Sep 2024 → Oct 2024–Jun 2025 | 12.0% → 20.3% |
| Refunds as % of net sales, same periods | 10.4% → 16.1% |
| 90-day repeat rate, earlier cohorts → Q4-2024 cohort | 42.8% → 31.9% |
| On-time delivery, same periods | 89.8% → 76.9% |
| Top 3 return reasons' share of returns / size-fit alone | 65% / 36% |
| Loomline return rate vs peer brands | 40.7% vs ~19.7% |
| SwiftShip on-time / damage-return rate vs others | 63% / 5.7% vs ~2.0% |
| Repeat rate after a smooth vs late-and-faulty first order | 54.4% vs 11.0% |
| FESTIVE50 customers: repeat rate / return rate (no coupon: 44.3% / 15.1%) | 25.1% / 34.1% |
| Lost to refunds + reverse logistics (18 months) | ₹1.25 Cr |
| Value of the 5 recommendations | ≈ ₹63 lakh a year |
| Data size (clean) | 8,953 customers · 16,485 orders · 28,003 items · 4,818 returns |
| Artefacts | 22 DQ rules · 16 SQL queries · 12 stories (53 points) · 25 UAT cases · 42 DAX measures · 5 report pages |

---

## Contents
1. [Walking through the project](#1-walking-through-the-project)
2. [Business problem and metrics](#2-business-problem-and-metrics)
3. [Data cleaning and validation](#3-data-cleaning-and-validation)
4. [SQL](#4-sql)
5. [Analysis methods](#5-analysis-methods)
6. [Power BI and DAX](#6-power-bi-and-dax)
7. [Requirements: BRD, FRD, user stories](#7-requirements-brd-frd-user-stories)
8. [Process mapping](#8-process-mapping)
9. [UAT and testing](#9-uat-and-testing)
10. [Recommendations and business case](#10-recommendations-and-business-case)
11. [Stakeholder and behavioural questions](#11-stakeholder-and-behavioural-questions)
12. [Challenging questions](#12-challenging-questions)
13. [General BA fundamentals](#13-general-ba-fundamentals)
14. [Questions to ask the interviewer](#14-questions-to-ask-the-interviewer)

---

## 1. Walking through the project

### 1.1 ⭐ "Walk me through this project."
> **Situation:** An online retailer saw two problems start in the same quarter. The item return rate went from 12% to just over 20%, and new customers stopped coming back: the 90-day repeat purchase rate fell from about 43% to 32%.
>
> **Task:** Find out why, give leadership a way to track it, and recommend fixes with a business case.
>
> **Action:** I started with the data. Five raw extracts had duplicates, mixed date formats and free-text return reasons, so I wrote 22 cleaning rules and logged every one. I modelled the data as a star schema in SQL and ran a Pareto on return reasons: the top three reasons made up 65% of returns, and size/fit alone was 36%. Drilling into size/fit led to one new private-label brand, Loomline, returned at about 41% against roughly 20% for other brands. Return rate and on-time delivery both broke in October, so I checked couriers. A low-cost courier introduced that month delivered only 63% of orders on time and had nearly three times the damage returns. Cohort analysis then showed the link to retention: customers whose first order was late *and* came back faulty repeated at 11%, against 54% after a smooth first order. I used 5 Whys to trace both problems to process gaps: return data never reached product launch decisions or the CRM team. I also wrote the charter, the BRD/FRD and user stories, built a Power BI report, and ran UAT.
>
> **Result:** Five prioritised actions with owners and KPIs, worth about ₹63 lakh a year. The main ones are fixing the brand's sizing, putting the courier on an SLA scorecard, and a service-recovery journey after a bad first order.

### 1.2 ⭐ "Why did you pick this problem?"
> Returns and retention connect almost every part of an e-commerce business: product, logistics, marketing, customer service and finance. That makes it a good BA problem. You can't solve it from one team's data. You have to connect behaviour, operations and revenue, and then get several stakeholders to agree on actions. It also has clear, measurable KPIs, so I could show the business impact in rupees.

### 1.3 "What was your role? What would a team have done differently?"
> I did the whole thing end to end, as practice for the BA role. In a real organisation I'd own the same core work (requirements, analysis, process design, UAT coordination and the recommendation), but some parts would be shared. Data Engineering would own the extracts and refresh pipeline. The category, logistics and CRM leads would validate root causes in a workshop, not just through my data. Business users would execute UAT while I prepared and coordinated it. I documented the RACI in the project charter to show how that would work.

### 1.4 "How long did it take, and what took longest?"
> I planned it as six weeks, as in the charter. The longest part was data cleaning and validation. That's normal: if the data is wrong, every conclusion after it is wrong. Example issues were duplicate orders stored with two different date formats, and 700 return reasons typed as free text. The analysis itself was faster once I could trust the data.

### 1.5 "If you had two more weeks, what would you add?"
> Four things. First, an A/B test plan for the fit-guidance badge on Loomline product pages, to prove the size fix works before rolling it out. Second, a short survey of customers who returned items, to validate the reasons they selected. Third, a business case for an ML size recommender as phase 2. Fourth, the brand return-rate alert running in the Power BI Service, which needs a Pro licence.

---

## 2. Business problem and metrics

### 2.1 ⭐ "How do you define return rate?"
> I used two versions. **Item return rate** is returned line items divided by line items sold, excluding cancelled and test orders. It was 17.2% overall. **Value return rate** is refunds divided by net sales, 13.9% overall. You need both, because a high return rate on cheap items matters less than a lower rate on expensive ones. For example, Electronics had a below-average item return rate but 20% of all refund value.

### 2.2 "Item level or order level, and why?"
> Item level. One order can contain a dress that's kept and a pair of shoes that's returned. At order level you'd count that whole order as "returned" and lose which product caused it. Root-cause work needs the grain where the problem happens, and here that's the product line.

### 2.3 ⭐ "How do you define repeat purchase rate? Why also a 90-day version?"
> Repeat purchase rate is customers with two or more orders divided by all customers. It was 42.3%. The plain version is biased: someone who joined in January 2024 has had 18 months to come back, while someone who joined in May 2025 has had one. So for trends I used a **90-day repeat rate per acquisition cohort**: of customers acquired in a quarter, how many ordered again within 90 days. Every customer gets the same window, and only customers acquired before April 2025 are included, so everyone has had the full 90 days. That metric showed the real drop: about 43% for earlier quarters, 31.9% for Q4-2024.

### 2.4 "What's revenue after refunds, and why track it instead of revenue?"
> It's net sales minus refunds. Revenue alone can look healthy while the business loses money. The FESTIVE50 campaign is the example: it doubled new customers in October and November and looked great on revenue. But those customers returned 34% of what they bought and only 25% came back. Judged on revenue after refunds, and on retention, the campaign looks very different.

### 2.5 "What's your North Star metric here?"
> I'd choose revenue after refunds. It goes down when returns rise and up when customers come back, so one number captures both problems. Under it I'd track the drivers: item return rate, on-time delivery and the 90-day repeat rate.

### 2.6 "Which metrics are leading and which are lagging?"
> **Leading** indicators move first and can be acted on: on-time delivery %, the size/fit share of returns, damage-return rate by courier, and a brand's weekly return rate. **Lagging** indicators show the outcome later: repeat purchase rate, cohort retention, revenue after refunds. In this project on-time delivery dropped in October, and the cohort repeat rate showed the damage about three months later. That's why the dashboard alert is on a leading indicator: brand return rate above 30%.

### 2.7 "What's a good return rate for e-commerce?"
> It depends heavily on category. Fashion and footwear typically have much higher return rates than beauty or electronics, because fit is hard to judge online. So I'd never benchmark one overall number. In this data Apparel was 25%, Footwear 22% and Beauty 8%. The meaningful comparisons were within a category, for example Loomline against other apparel brands, and against the company's own baseline before October.

### 2.8 "How did you set your targets (return rate < 14%, repeat rate > 40%)?"
> I started from the baseline: return rate was 12% before October, and the 90-day repeat rate was about 43%. I didn't assume all the damage could be reversed in two quarters, so I set targets between today and the old baseline, informed by the size of each fix. These are proposals. In a real project I'd agree them with the sponsor and the owners of each action, because targets nobody commits to don't get met.

---

## 3. Data cleaning and validation

### 3.1 ⭐ "What data-quality issues did you find?"
> I logged 22 rules. The main ones:
> - **Duplicates:** 140 customers, 220 orders and 110 returns.
> - **Test and cancelled orders:** 35 test orders and 88 cancelled orders, which shouldn't count in delivery or return metrics.
> - **Mixed date formats:** 1,500 orders in DD/MM/YYYY instead of ISO.
> - **Free-text return reasons:** 700 variants like "too small", "Wrong Size" and "fit not good".
> - **Invalid values:** 65 zero or negative quantities, 15 prices about 100 times the catalogue price, 29 refunds larger than the amount paid.
> - **Impossible dates:** deliveries before the order date, and returns before the order date.
>
> After cleaning, all 8 integrity checks returned zero issues.

### 3.2 ⭐ "What was the hardest data issue?"
> Duplicate orders stored with two different date formats. The same order appeared once with an ISO date and once in DD/MM/YYYY. Exact-row de-duplication can't catch that, because the two rows don't match character for character. It would also have broken the primary key on order_id. The fix was to do things in the right order: parse both date formats into one standard first, then de-duplicate on the business key, order_id. I logged it as defect DEF-01. The lesson: de-duplicate on business keys, not whole rows, and standardise before comparing.

### 3.3 "How did you decide whether to exclude, fix, or flag a record?"
> Three rules:
> - **Exclude** when the record is invalid for the analysis: test orders, quantities of zero or less, returns dated before the order.
> - **Fix** when the correct value is knowable: parsing dates, standardising state names and casing, replacing a 100x price with the catalogue price.
> - **Flag** when the business must decide. Refunds larger than the amount paid could be fraud or a system error, so I capped them for analysis and flagged them to Finance rather than deciding myself.
>
> Every decision went into the cleaning log with a row count, so anyone can audit it.

### 3.4 "How did you handle missing values?"
> It depended on whether the field mattered and whether a sensible value existed. Missing unit cost in 12 products: I imputed it from the category's median cost-to-price ratio, because margin calculations need it. Missing return reason in 59 returns: labelled "Not specified", not guessed. Missing customer email: kept as "unknown", because email isn't used in the analysis and dropping those customers would bias the numbers. Missing delivery dates: left as null and excluded from on-time metrics only, not from sales.

### 3.5 "How do you know your clean data is right?"
> Three ways. First, **integrity checks** in SQL: no orphan records, no duplicate keys, no refund above the amount paid, no impossible dates. All 8 return zero. Second, **reconciliation**: I tracked row counts from raw to clean for each table, and every removed row is explained in the cleaning log. Third, **cross-tool agreement**: the same KPI calculated in SQL, in Excel with COUNTIFS, and in Power BI gives the same number, and the UAT cases check exactly that.

### 3.6 "How did you standardise 700 free-text reasons?"
> With a mapping table from each variant to one of 9 standard codes. For example "too small", "too big", "Wrong Size" and "fit not good" all map to "Size/Fit issue". In a real project I'd have the Customer Support lead review that mapping, because they know what customers mean. But mapping is a workaround. The real fix is at source: user story RRA-12 makes the reason a mandatory dropdown in the return form, with a sub-reason for size, so the data arrives clean.

### 3.7 "What's the difference between data validation and data verification?"
> **Validation** checks that data follows the rules: correct format, allowed values, sensible ranges. For example, quantity must be positive and the reason must be one of 9 codes. **Verification** checks that data matches its source or reality, for example that totals reconcile to the finance system. Both matter: data can follow every rule and still be wrong.

---

## 4. SQL

All queries below run on `05_SQL/returns_rca.db` (SQLite). Practise writing them without looking.

### 4.1 ⭐ "Explain the joins you used. INNER vs LEFT?"
> An INNER JOIN keeps only rows that match in both tables. A LEFT JOIN keeps every row from the left table and fills NULLs where there's no match. For return rate I used `order_items LEFT JOIN returns`, because most items are never returned. With an INNER JOIN, only the 4,818 returned items survive, the denominator collapses, and the return rate comes out as 100%. That's the classic mistake. I used INNER JOINs where a match must exist, like order_items to products.

### 4.2 ⭐ "How did you build the Pareto in SQL?"
```sql
WITH r AS (
    SELECT return_reason, COUNT(*) AS returns
    FROM returns GROUP BY return_reason
)
SELECT return_reason, returns,
       ROUND(100.0 * returns / SUM(returns) OVER (), 1) AS pct_of_returns,
       ROUND(100.0 * SUM(returns) OVER (ORDER BY returns DESC ROWS UNBOUNDED PRECEDING)
                   / SUM(returns) OVER (), 1)          AS cumulative_pct
FROM r ORDER BY returns DESC;
```
> `SUM() OVER ()` with an empty window is the grand total. Adding `ORDER BY returns DESC ROWS UNBOUNDED PRECEDING` turns it into a running total from the biggest reason down. Dividing one by the other gives the cumulative percentage.

### 4.3 ⭐ "How did you calculate cohort retention?"
> Three steps (query q11). First, give each customer a cohort: the month of their first valid order. Second, list every month each customer was active and compute the month offset, `(year*12 + month) of the order minus (year*12 + month) of the cohort`. Third, for each cohort and offset, divide distinct active customers by cohort size. For example, the January 2024 cohort had 352 customers, and 69 of them (19.6%) ordered again the next month.

### 4.4 "WHERE vs HAVING?"
> WHERE filters rows before grouping. HAVING filters groups after aggregation, so it can use aggregates. In q07 I used `HAVING COUNT(*) >= 200` to drop sub-categories with too few sales to give a reliable rate. That can't go in WHERE, because COUNT doesn't exist until the grouping is done.

### 4.5 "What's a CTE, and why use one instead of a subquery?"
> A CTE (`WITH name AS (…)`) is a named, temporary result you can refer to later in the same query. CTEs read top to bottom like steps, can be referenced more than once, and are easier to debug, because you can run each step on its own. My analysis queries use them to separate "build the item-level table" from "aggregate it".

### 4.6 "ROW_NUMBER vs RANK vs DENSE_RANK?"
> All three number rows in order. They differ on ties. With values 100, 90, 90, 80:
> - ROW_NUMBER gives 1, 2, 3, 4 (ties broken arbitrarily).
> - RANK gives 1, 2, 2, 4 (it skips a number after the tie).
> - DENSE_RANK gives 1, 2, 2, 3 (no gaps).
>
> ROW_NUMBER is the standard tool for de-duplication: partition by the business key and keep `rn = 1`.

### 4.7 Live task: "Find customers who ordered but never returned anything."
```sql
SELECT COUNT(DISTINCT o.customer_id) AS never_returned
FROM orders o
WHERE NOT EXISTS (
    SELECT 1
    FROM order_items oi
    JOIN returns r  ON r.order_item_id = oi.order_item_id
    JOIN orders o2  ON o2.order_id = oi.order_id
    WHERE o2.customer_id = o.customer_id
);
-- 5,339 of 8,953 customers
```
> NOT EXISTS is clearer and safer than NOT IN, which behaves unexpectedly when the subquery returns NULLs. A LEFT JOIN with `WHERE r.return_id IS NULL` also works, but only at item level, so it needs care.

### 4.8 Live task: "Top 3 products by return rate in each category."
```sql
WITH product_rate AS (
    SELECT p.category, p.product_name, COUNT(*) AS items_sold,
           1.0 * COUNT(r.return_id) / COUNT(*) AS return_rate
    FROM order_items oi
    JOIN products p     ON p.product_id = oi.product_id
    LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
    GROUP BY p.category, p.product_id, p.product_name
    HAVING COUNT(*) >= 30            -- ignore products with too few sales
),
ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY category ORDER BY return_rate DESC) AS rn
    FROM product_rate
)
SELECT category, product_name, items_sold, ROUND(100 * return_rate, 1) AS return_rate_pct
FROM ranked WHERE rn <= 3;
```
> Mention the minimum-volume filter without being asked. A product with 1 sale and 1 return has a 100% return rate, which is noise. In Apparel, all top 3 are Loomline products at 45–47%.

### 4.9 Live task: "Month-over-month change in return rate."
```sql
WITH monthly AS (
    SELECT strftime('%Y-%m', o.order_date) AS month,
           100.0 * COUNT(r.return_id) / COUNT(*) AS return_rate
    FROM order_items oi
    JOIN orders o       ON o.order_id = oi.order_id
    LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
    GROUP BY 1
)
SELECT month, ROUND(return_rate, 1) AS return_rate,
       ROUND(return_rate - LAG(return_rate) OVER (ORDER BY month), 1) AS change_pts
FROM monthly ORDER BY month;
-- Oct-2024: 24.0%, +9.0 points vs September
```

### 4.10 Live task: "Running total of revenue by month."
```sql
WITH monthly AS (
    SELECT strftime('%Y-%m', o.order_date) AS month, SUM(oi.net_sales) AS net_sales
    FROM order_items oi JOIN orders o ON o.order_id = oi.order_id
    GROUP BY 1
)
SELECT month, net_sales,
       SUM(net_sales) OVER (ORDER BY month ROWS UNBOUNDED PRECEDING) AS running_total
FROM monthly;
```

### 4.11 Live task: "Remove duplicates, keeping the earliest record."
```sql
WITH ranked AS (
    SELECT r.*,
           ROW_NUMBER() OVER (PARTITION BY order_item_id ORDER BY return_request_date) AS rn
    FROM returns r
)
SELECT * FROM ranked WHERE rn = 1;
```
> Partition by the business key, order by the rule that decides which record wins (earliest, latest, most complete), and keep row 1.

### 4.12 Live task: "Find the second-highest refund."
```sql
-- Option 1: subquery
SELECT MAX(refund_amount) FROM returns
WHERE refund_amount < (SELECT MAX(refund_amount) FROM returns);

-- Option 2: window function (generalises to the Nth highest)
SELECT DISTINCT refund_amount FROM (
    SELECT refund_amount, DENSE_RANK() OVER (ORDER BY refund_amount DESC) AS rk FROM returns
) WHERE rk = 2;
```
> Use DENSE_RANK so that ties for first place don't push the real second value to rank 3.

### 4.13 Live task: "Average days between a customer's first and second order."
```sql
WITH seq AS (
    SELECT customer_id, order_date,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS n,
           LEAD(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS next_date
    FROM orders
)
SELECT ROUND(AVG(julianday(next_date) - julianday(order_date)), 1) AS avg_days
FROM seq WHERE n = 1 AND next_date IS NOT NULL;
-- about 49 days, which supports using a 90-day repeat window
```

### 4.14 "Why might COUNT(*) and COUNT(column) differ?"
> COUNT(*) counts rows. COUNT(column) counts non-NULL values in that column. In the orders table, COUNT(*) is 16,485 but COUNT(coupon_code) is 4,261, because most orders had no coupon. That's also why `COUNT(r.return_id)` after a LEFT JOIN counts returned items: the NULLs from non-returned items are skipped.

### 4.15 "How would you make a slow query faster?"
> Find out why it's slow first: read the execution plan. Common fixes are indexes on join and filter columns (my schema indexes the 4 main join keys), filtering early so less data reaches the joins, selecting only the columns needed instead of `SELECT *`, avoiding functions on indexed columns in WHERE, and pre-aggregating in a CTE before joining large tables.

### 4.16 "What is a star schema? Name your facts and dimensions."
> A star schema has fact tables holding measurable events, surrounded by dimension tables describing them. Here the facts are **order_items** (one row per product line sold) and **returns** (one row per returned line). The dimensions are **customers**, **products** and the **Date** table, and **orders** acts as the order header with courier, warehouse and delivery dates. Star schemas are simple to query and are what Power BI is optimised for.

---

## 5. Analysis methods

### 5.1 ⭐ "What is Pareto analysis, and what did it show?"
> Pareto analysis is based on the 80/20 principle: a few causes usually drive most of the effect. You rank causes by size and plot the cumulative share. Here, the top 3 return reasons were 65% of all returns: size/fit 36%, damaged/defective 17% and quality not as expected 12%. Size/fit alone was over a third. It told me where to dig first, instead of spreading effort over nine reasons.

### 5.2 ⭐ "Walk me through your 5 Whys."
> I ran it for both problems. For returns:
> 1. Why are returns up? Apparel and Footwear returns rose sharply from September 2024.
> 2. Why? One new brand, Loomline, is returned at twice its peers, mostly for size/fit.
> 3. Why? Its sizes differ from other brands and the product page gives no fit guidance.
> 4. Why? The private label launched with no fit testing and no size-chart standard.
> 5. Why? **Root cause:** no quality gate links return data to product launch decisions.
>
> For retention, the chain went: more first orders going badly → the courier switch and sizing problems hit new customers hardest → nobody follows up after a failed first order → return data isn't shared with CRM → **root cause:** returns are treated as a cost to process, not a signal to act on.
>
> I checked each "why" against data wherever I could.

### 5.3 "What are the limits of 5 Whys?"
> It tends to follow a single chain, so you can miss causes that run in parallel. It depends on who's in the room. And people can stop at a convenient answer. I handled this two ways: I checked each step against data instead of opinion, and I used a fishbone to check other categories of cause, which is how the courier and the promotions surfaced as separate root causes.

### 5.4 "What is a fishbone diagram? What were your categories?"
> A fishbone (Ishikawa) diagram puts the problem at the head and groups possible causes along the bones by category, so a team brainstorms broadly before narrowing down. I adapted the categories to e-commerce:
> - People: no owner for fit testing
> - Process: no reason codes, no root-cause forum
> - Product: sizing, listings
> - Partners: courier SLA
> - Promotions: discount-driven bracketing
> - Platform: no fit guidance on product pages

### 5.5 ⭐ "How did you prove it was the courier and not seasonality?"
> If the festive season caused the delays, every courier would have slowed down in the same months. They didn't. In October 2024 to June 2025, ExpressLane stayed at about 90% on time and RapidRoute at about 87%, while SwiftShip delivered 63%. SwiftShip's damage-return rate was 5.7%, against about 2% for the others in the same period. And the East region, where SwiftShip carried about 65% of volume, had the worst on-time rate at 73.5%. Comparing couriers in the same period separates the courier effect from the season.

### 5.6 ⭐ "Correlation isn't causation. How do you know a bad first order causes churn?"
> Strictly, I don't. What I have is strong evidence: 54% of customers repeat after a smooth first order, 30% after a faulty return, and 11% after a late delivery *plus* a faulty return. The pattern gets worse as the experience gets worse, which supports a causal link. But some customers might be less loyal for other reasons. So I recommended proving it with an experiment: offer the service-recovery journey to a random half of customers with a bad first order, and compare their repeat rate with the other half. That's how you turn correlation into evidence of cause.

### 5.7 "Explain your customer segmentation."
> I used RFM (recency, frequency, monetary value) plus return behaviour, because returns are what this project is about. Six segments, assigned in order:
> - **Serial Returners:** at least half their items returned. 18% of customers, 72% average return rate.
> - **Champions:** 3+ orders and active in the last 90 days.
> - **Loyal:** 2+ orders, active in the last 180 days.
> - **At Risk:** 2+ orders but not active in 180 days.
> - **New:** one order within 90 days.
> - **One-and-Done:** one order, more than 90 days ago.
>
> The key insight: Champions and Loyal are 21% of customers but 38% of sales, so protect them. The At Risk group holds 27% of sales and is the win-back target.

### 5.8 "What is cohort analysis, and why not just track monthly churn?"
> A cohort is a group of customers who share a starting point, here the month of their first order. Cohort analysis follows each group over time. A monthly total mixes new and old customers together, so a flood of new customers can hide the fact that each group is retaining worse. The cohort heatmap made the problem visible: the October and November 2024 cohorts, the festive-campaign customers, retained the worst of all.

### 5.9 "What other analyses would you consider?"
> - Customer lifetime value, to see which segments are worth the most acquisition spend.
> - A regression or decision tree on return drivers, to measure each factor's effect while controlling for the others. For example, is it the courier or the region?
> - Market-basket analysis, to spot bracketing: the same item ordered in several sizes.
> - A statistical significance test on key differences, to confirm they aren't noise.

---

## 6. Power BI and DAX

### 6.1 ⭐ "Walk me through your data model."
> It's a star schema. order_items and returns are the facts. customers, products and a Date table are the dimensions, and orders is the order header. There are five relationships, all many-to-one and single direction, so filters flow predictably from dimensions to facts. I built my own Date table, marked it as the date table, and turned off auto date/time, which would otherwise create hidden date tables for every date column. All 42 measures live in a dedicated `_Measures` table, organised in display folders.

### 6.2 ⭐ "Calculated column vs measure?"
> A **calculated column** is computed once per row at refresh and stored, like a new column in the table. Use it when you need to slice or filter by the value. My customer segment and return root cause are calculated columns because they go on chart axes. A **measure** is computed at query time, in the current filter context, so it responds to slicers. Return rate must be a measure, because its value depends on what's selected. Rule of thumb: prefer measures, and use columns only when you need to filter or group by the result.

### 6.3 ⭐ "What does CALCULATE do?"
> CALCULATE evaluates an expression in a modified filter context. It can add filters, replace them, or remove them with REMOVEFILTERS or ALL. Example: `CALCULATE([Items Returned], returns[return_reason] = "Damaged/Defective")` counts only damaged returns, whatever else is selected. It also performs **context transition**: inside a row context, such as a calculated column, it turns the current row into a filter. That's how a customer-level column can count that customer's orders.

### 6.4 "Why did you use ALLEXCEPT in the customer columns?"
> Several calculated columns on the customers table use CALCULATE. Context transition makes each one depend on *every* column in the table, including the other calculated columns, which creates a circular dependency error. Wrapping the filter as `CALCULATE(..., ALLEXCEPT(customers, customers[customer_id]))` removes every filter except the customer key, so each column depends only on customer_id and the circle is broken. It's a standard pattern, and the result is still one customer per row.

### 6.5 "How does your cumulative % measure work?"
```dax
Returns Cumulative % =
VAR _cur = [Items Returned]
VAR _all = CALCULATE ( [Items Returned], ALLSELECTED ( returns[return_reason] ) )
VAR _tbl = ADDCOLUMNS ( ALLSELECTED ( returns[return_reason] ), "@n", [Items Returned] )
RETURN DIVIDE ( SUMX ( FILTER ( _tbl, [@n] >= _cur ), [@n] ), _all )
```
> For the current reason, it builds a table of every reason with its return count. It then sums the counts of all reasons at least as big as the current one, which are the bars to its left on a descending Pareto, and divides by the total. ALLSELECTED respects the user's slicers, so selecting Footwear recalculates the Pareto for Footwear only.

### 6.6 "Why a separate Date table?"
> Time-intelligence functions like DATEADD and SAMEPERIODLASTYEAR need a continuous date table marked as the date table. It also gives one consistent calendar for every fact table, lets me add business columns like Period ("Jan–Sep 2024" vs "Oct 2024–Jun 2025") and Quarter, and lets me sort the Month name by a numeric MonthKey so months don't appear alphabetically.

### 6.7 "What is row-level security, and how did you set it up?"
> Row-level security (RLS) restricts which rows a user can see. I created two roles. **Apparel Manager** has the DAX filter `products[category] = "Apparel"`. **Head of CX** has no filter and sees everything. Because the relationships flow from products into order_items and returns, the filter restricts every page automatically. You test it with **Modeling → View as**, and in the Power BI Service you assign users or groups to each role.

### 6.8 "Single vs bidirectional relationships?"
> Single direction means filters flow from the "one" side to the "many" side, for example from products to order_items. Bidirectional lets filters flow both ways. I kept every relationship single direction. Bidirectional relationships can create ambiguous paths, give unexpected results, and slow the model. I'd only enable one for a specific need, and preferably inside a single measure using CROSSFILTER rather than on the relationship itself.

### 6.9 "Import vs DirectQuery?"
> **Import** loads a compressed copy of the data into the model. It's very fast and supports all DAX, but the data is only as fresh as the last refresh. **DirectQuery** sends queries to the source every time. The data is live, but it's slower and some features are limited. This dataset is small and refreshed daily, so Import is right. I'd use DirectQuery for very large or near-real-time data, or a composite model mixing both.

### 6.10 "How do you make a report fast?"
> Start with a good model: star schema, only the columns you need, correct data types, single-direction relationships. Then prefer measures over calculated columns where possible, use variables in DAX, limit the number of visuals per page, and use Performance Analyzer to find the slowest visuals. My non-functional requirement was each page rendering in under 5 seconds.

### 6.11 "What is a PBIP, and why use it?"
> A Power BI Project (PBIP) saves a report as a folder of text files: the data model as JSON and the report layout as JSON, instead of one binary .pbix. Because it's text, you can put it in Git, see exactly what changed between versions, review changes like code, and roll back. My report is stored that way in the repo, and Power BI Desktop opens it like a normal report.

### 6.12 "How did you design for accessibility?"
> Colour is never the only signal. A courier below SLA shows a warning icon and "Below SLA" text, not just a red bar, so colour-blind users can read it. Red is reserved for problems and everything else is neutral grey, so the eye goes straight to what needs action. The palette was checked for colour-blind safety. Chart titles state the finding, for example "Top 3 reasons cause 65% of returns", rather than just naming the chart.

### 6.13 "How would you keep the dashboard refreshed?"
> Publish it to the Power BI Service, connect the source through an on-premises data gateway if the data is on internal servers, and schedule a daily refresh before business hours: 07:00 IST per my requirement NFR-01. I'd also set up failure notifications to the BI admin, and data alerts on key measures, such as a brand's return rate above 30%.

---

## 7. Requirements: BRD, FRD, user stories

### 7.1 ⭐ "BRD vs FRD?"
> The **BRD** (Business Requirements Document) describes what the business needs and why, in business language. For example, BR-02: "identify the vital few return reasons that drive most returns." The **FRD** (Functional Requirements Document) describes how the solution will meet each need. For example, FR-04: "a Pareto visual of return reasons with a cumulative % line, filterable by category." Every FR traces back to a BR, and every BR has an owner, so nothing gets built without a reason.

### 7.2 ⭐ "How do you write a good user story?"
> Use the format: *As a [role], I want [capability], so that [benefit].* The "so that" part is the most important, because it explains the value and helps the team find better solutions. A good story meets **INVEST**: Independent, Negotiable, Valuable, Estimable, Small and Testable. Example, RRA-5: *As a Logistics Manager, I want courier and warehouse delivery performance against the 90% on-time SLA, so that I can hold couriers accountable and decide volume allocation.*

### 7.3 ⭐ "How do you write acceptance criteria?"
> I use Given/When/Then (Gherkin) format, so each criterion is a testable scenario. From RRA-2:
> - *Given* the Executive page, *when* no filter is applied, *then* the KPI cards show Item Return Rate 17.2%, Repeat Purchase Rate 42.3% and On-time Delivery 81.8%.
> - *Given* a month filter, *when* I select Oct-2024, *then* all cards and visuals refresh to that month only.
>
> Good criteria are specific, measurable and agreed before development starts. Each one becomes at least one UAT test case.

### 7.4 "What's MoSCoW prioritisation? Give an example."
> MoSCoW sorts requirements into **Must have** (the solution fails without it), **Should have** (important but not vital), **Could have** (nice to have) and **Won't have this time**. In my BRD, measuring return rate by category and brand (BR-01) is a Must. Customer segmentation (BR-05) is a Should. The automatic brand alert (BR-08) is a Could, because the dashboard is useful without it.

### 7.5 "What are non-functional requirements? Name some."
> They describe *how well* the system works, not *what* it does. Mine were:
> - Daily refresh completes by 07:00 IST (reliability).
> - Each page loads in under 5 seconds (performance).
> - No personal data such as names or emails appears on any page (security and privacy).
> - Colour is never the only signal (accessibility).
> - KPI definitions are shown in tooltips (usability).

### 7.6 "Definition of Ready vs Definition of Done?"
> **Definition of Ready** is the checklist a story must meet before the team picks it up. Mine: persona, value statement, Given/When/Then criteria, data source identified, estimated. **Definition of Done** is what must be true before it counts as complete. Mine: built, peer-reviewed, numbers reconciled to SQL, UAT case passed, documented in the FRD. Ready protects the team from vague work, and Done protects quality.

### 7.7 "What's a traceability matrix, and why does it matter?"
> It links each requirement to the stories that deliver it and the tests that prove it. In my UAT workbook, the Traceability sheet maps each user story to its UAT cases. It makes sure nothing is built without a need, nothing needed goes untested, and it shows the impact of a change: if a requirement changes, you can see which stories and tests are affected.

### 7.8 "How do you gather requirements?"
> I use several techniques, depending on the stakeholder:
> - interviews with individual leaders
> - workshops to align several teams
> - document analysis of existing reports and processes
> - observation of how people actually work
> - data analysis to check what people say against what happens
> - prototypes, like my HTML dashboard preview, because people react better to something they can see than to a document
>
> I always confirm my understanding by playing it back in writing.

### 7.9 "How do you handle changing requirements?"
> Change is normal, so I manage it rather than resist it. I clarify the change and the reason for it. I assess the impact on scope, timeline, cost and other requirements, using the traceability matrix. I take it to the product owner or sponsor to re-prioritise. Then I update the backlog and documents so everyone works from one version. What I avoid is quietly absorbing changes, because that's how scope creep happens.

### 7.10 "Story points vs hours?"
> Story points measure relative size: complexity, effort and uncertainty compared with other stories. Hours estimate time. Points are useful because teams are better at comparing ("this is about twice that one") than at predicting hours, and the team's velocity in points per sprint then gives realistic forecasts. My 12 stories total 53 points across 4 sprints.

---

## 8. Process mapping

### 8.1 ⭐ "Explain your AS-IS and TO-BE processes."
> **AS-IS:** the customer raises a return with a free-text reason and no photo. Customer Support re-keys the reason manually, which takes 1–2 days. Pickup takes 3–5 days and the refund 7–10 days. Finance reports only a monthly total return rate, so nothing feeds back to the teams who could fix the causes, and nobody follows up with the customer.
>
> **TO-BE:** the reason is a mandatory code with a photo for damage. Size issues get an instant exchange offer. Low-risk returns are auto-approved, pickup happens within 48 hours, and trusted customers are refunded at pickup. Most importantly, return data feeds a daily dashboard and a weekly root-cause review, and customers with a bad first order get a service-recovery contact within 48 hours.

### 8.2 "Why use swimlanes?"
> Swimlanes show who is responsible for each step. Problems usually sit in the hand-offs between teams. In my AS-IS map, the biggest delays and the missing feedback loop sit exactly where work passes from Customer Support to Courier to Warehouse to Finance.

### 8.3 "What is BPMN?"
> Business Process Model and Notation is the standard notation for process diagrams. The basics:
> - **Events** (circles): start, end, triggers.
> - **Tasks** (rounded rectangles): work being done.
> - **Gateways** (diamonds): decisions or splits.
> - **Sequence flows** (arrows).
> - **Pools and lanes:** organisations and roles.
>
> Using a standard means anyone can read the diagram.

### 8.4 "How do you find improvement opportunities in a process?"
> I look for:
> - delays and waiting time
> - rework, like re-keying return reasons
> - unnecessary hand-offs
> - manual steps that could be automated
> - missing controls
> - missing feedback loops, where information exists but never reaches the people who could act on it
>
> I check each against data where I can: how long each step takes and how often it fails.

---

## 9. UAT and testing

### 9.1 ⭐ "What is UAT, and who does it?"
> User Acceptance Testing is the final check that the solution meets business needs in realistic conditions, before go-live. Business users execute it, because they're the ones accepting the solution. The BA usually writes the test cases from the acceptance criteria, prepares the test data, coordinates execution, logs defects and gets sign-off. I wrote 25 cases: 10 data-layer cases run against the database, all passing, and 13 dashboard cases that are run in Power BI, plus 2 tracked for later phases.

### 9.2 "UAT vs SIT vs unit testing?"
> - **Unit testing:** developers test individual components, for example that one DAX measure returns the right value.
> - **System integration testing (SIT):** checks that components and systems work together, for example that the data pipeline feeds the model correctly.
> - **UAT:** checks that the solution meets the business need from the user's point of view.
>
> A solution can pass unit tests and SIT and still fail UAT if it solves the wrong problem.

### 9.3 "What's in a good test case?"
> A unique ID, the linked requirement or story, preconditions, clear step-by-step actions, test data, an expected result that is specific and measurable, the actual result, a pass/fail status, severity, tester and date. Example, UAT-07: open the Executive page with no filters; expected result: Item Return Rate card shows 17.2%, matching SQL query q01.

### 9.4 "Tell me about a defect you found."
> DEF-01. While loading the clean data, I realised some orders were present twice, once with an ISO date and once with DD/MM/YYYY. Exact-row de-duplication can't see those as the same row, and they would have broken the order_id primary key and double-counted revenue. I fixed it by parsing dates first and then de-duplicating on order_id, added it as rule DQ-09b, and retested: zero duplicates. Another defect was a Pareto chart whose labels overlapped and couldn't be read. Small, but users can't act on what they can't read.

### 9.5 "What are entry and exit criteria?"
> **Entry criteria** must be met before UAT starts. Mine: all data validation checks at zero, dashboard published to a test workspace, test users and security roles set up. **Exit criteria** must be met to finish. Mine: 100% of high-severity cases passed, no open high-severity defects, and sponsor sign-off recorded. Without exit criteria, testing either never ends or ends too early.

### 9.6 "A stakeholder won't sign off UAT. What do you do?"
> First, understand the specific concern. Is it a defect (the solution doesn't meet an agreed criterion) or a new requirement (something not agreed before)? For a defect, I log it, agree a fix and a date, and retest. For a new requirement, I log it as a change request and prioritise it, possibly for a later release, so it doesn't block everything else. If we still disagree, I take it to the sponsor with the facts. The goal is a decision, not winning an argument.

---

## 10. Recommendations and business case

### 10.1 ⭐ "How did you calculate the ₹63 lakh?"
> For each return-related action: avoided returns × the average cost of a return. Avoided returns = current return rate minus a realistic target rate (for Loomline, the peer-brand rate), times items sold. The average cost = refund + reverse logistics per return. I used the October 2024 to June 2025 run-rate and annualised it. That gave about ₹22 lakh for Loomline sizing, ₹13 lakh for the courier, ₹7 lakh for promotion guardrails and ₹1.6 lakh for listings. The retention action: if half of the customers with a bad first order behaved like those with a smooth one, the extra repeat orders × average order value gives about ₹19 lakh. I state clearly that the actions overlap, for example Loomline items shipped by SwiftShip, so ₹63 lakh is an upper bound.

### 10.2 ⭐ "Which recommendation would you do first, and why?"
> The courier change. It's low effort: moving volume and adding SLA terms doesn't need new systems. It works within weeks, and it improves two problems at once, because late and damaged deliveries drive both returns and churn. Loomline sizing has the highest value, but re-grading production takes a full product cycle, so I'd start it in parallel and use quick wins like a "fits small" badge meanwhile.

### 10.3 "Why not just tighten the return policy?"
> Because returns here are mostly a symptom. Customers return items that don't fit, arrive late or arrive damaged, which is the company's fault, not theirs. A stricter policy would punish customers for the company's problems, and the repeat rate, which is already falling, would fall further. It might cut refunds in the short term, but it would cost more in lost lifetime value. Fixing causes at source protects both returns and retention. The exception is serial returners, where a targeted policy can make sense.

### 10.4 "How would you measure whether the fixes worked?"
> Each action has a KPI with a baseline and a target, tracked on the dashboard. For example, Loomline return rate from 40% to 20%, and on-time delivery from 77% to 90%. Where possible I'd use a controlled test, like the fit badge on half the Loomline products, so the effect can be separated from other changes. I'd review at 30, 60 and 90 days, and stop or adjust any action that isn't moving its KPI.

### 10.5 "What are the risks of your recommendations?"
> - The better courier costs more per shipment, which needs to be weighed against the return and churn savings.
> - Re-grading Loomline sizes delays new stock.
> - Promotion guardrails might reduce new-customer acquisition.
> - Auto-approving returns could be abused.
>
> For each, I'd use a pilot (for example the East region first), define a stop condition, and monitor the KPI that would show the downside.

### 10.6 "How would you present this to a CEO in two minutes?"
> Lead with the answer, not the method:
> - "Returns rose from 12% to 20%, and fewer new customers came back, costing us ₹1.25 crore in refunds over 18 months.
> - Three fixable causes explain most of it: one brand's sizing, a courier switch, and bad first orders.
> - Five actions, worth about ₹63 lakh a year, can bring return rate back under 14% in two quarters.
> - I need approval to start the courier change and the Loomline re-grade this month."
>
> Then stop, and take questions. That's slide 2 of my deck.

### 10.7 "What if the Logistics head disagrees about the courier?"
> I'd listen first. They chose SwiftShip for a reason, probably cost per shipment, and that's a real constraint. Then I'd show the data side by side for the same period, so it isn't about blame: on-time rates, damage-return rates, and the total cost of returns and churn compared with the shipping saving. I'd propose a low-risk trial: move the East region's volume for four weeks and measure. A time-boxed experiment is easier to agree to than a permanent change, and the data settles it.

---

## 11. Stakeholder and behavioural questions

Answer these from your own experience. Engineering work counts: requirements, defects, releases and working with business users are all BA-relevant. The answers below are structures for you to fill in with your real examples.

### 11.1 ⭐ "Tell me about a time you dealt with a difficult stakeholder."
> **Structure:** who they were and what made it difficult, *without blaming them*. What you did to understand their real concern (listened, asked what success meant for them). How you used facts and options instead of opinions. The outcome and the relationship afterwards.
> **Key message:** difficult stakeholders usually have an unmet concern, so find it.

### 11.2 ⭐ "Tell me about a time you had to say no or push back on a requirement."
> **Structure:** the request. Why it was a problem (out of scope, conflicted with another need, low value for high effort). How you explained the impact in business terms and offered an alternative or a later phase. What was decided.
> **Key message:** you don't just say no. You show the trade-off and let the right person decide.

### 11.3 "Tell me about a time your analysis was wrong."
> **Structure:** what you concluded, how you found the mistake (a reconciliation that didn't tie, a stakeholder's question), how quickly and openly you corrected it, and what you changed in your process to prevent a repeat.
> **Key message:** owning mistakes fast builds trust. Example from this project: I first reported SwiftShip on-time as 63.1% and later 63.7%. The difference was measuring by order lines versus orders, so now I always state the grain of a metric.

### 11.4 "How do you explain technical findings to non-technical people?"
> Start with what it means for them, not how I found it. Use their language (rupees, customers, deliveries, not "window functions"), one clear chart per point, and a concrete example. For instance: "customers whose first parcel was late and faulty almost never come back: 11 in 100, against 54 in 100." Then check understanding by asking what they'd do with it.

### 11.5 "How do you prioritise when stakeholders want different things?"
> Make the trade-off visible and objective. Link each request to a business goal, estimate value and effort, and use a framework like MoSCoW or value-vs-effort. Bring the stakeholders together so they see each other's priorities. If they still disagree, the sponsor decides, and I document the decision so it doesn't get re-argued.

### 11.6 "Tell me about working with developers or engineers."
> **Structure:** a real example where you translated a business need into something developers could build: clear acceptance criteria, examples and edge cases. How you handled questions or technical constraints, and how you made sure what was built matched the need.
> **Your advantage:** with an engineering background you understand data pipelines, data quality and technical constraints, so you can talk credibly to both sides.

### 11.7 "Tell me about a time you worked with ambiguous requirements."
> **Structure:** the vague request ("make the report better"). How you clarified it: asked what decision it supports, who uses it and what "better" means, built a quick prototype, and confirmed in writing. The result.
> **Key message:** ambiguity is reduced by questions and prototypes, not by guessing.

### 11.8 ⭐ "Why do you want to move into business analysis?"
> **Structure:** what you enjoy about the BA side of your current work: understanding the problem, working with users, data. Why your background helps: engineering experience means you understand how systems and data really work, so your requirements are realistic and you can spot data-quality problems early. What you've done to prepare: this project, covering the full BA lifecycle. What you want next.
> **Key message:** it's a deliberate move, building on strengths you already have.

---

## 12. Challenging questions

### 12.1 ⭐ "Is this real data?"
> "No, it's synthetic, and I say so in the README. Real retail data is confidential, so I built a realistic dataset modelled on an Indian e-commerce retailer, including the data-quality problems you see in real extracts, like duplicates, mixed date formats and free-text reasons. That let me practise the full BA process end to end and share everything publicly." Say it confidently. It's a strength, not an excuse.

### 12.2 "You designed the root causes into the data. Isn't that circular?"
> "The scenario was designed, yes. What the project demonstrates is the method: how I cleaned the data, which drill-downs I chose, how I checked the courier against seasonality, how I sized the impact, and how I turned findings into requirements and tests. That method is the same on real data, where you don't know the answer in advance. I also had to find details I didn't plan, like the exact numbers, the overlaps between causes, and the right grain for each metric."

### 12.3 "What assumptions could make your conclusions wrong?"
> - Customers may choose an inaccurate return reason, for example "changed my mind" when the real reason was size. I'd validate with a QC sample.
> - Recent months are incomplete: returns still in transit make June 2025 look better than it is.
> - The opportunities overlap, so the ₹63 lakh is an upper bound.
> - The retention link is correlation until it's tested with an experiment.
>
> Naming these yourself shows maturity.

### 12.4 "The return rate dropped in June 2025. Is that good news?"
> "No. That's right-censoring. Customers return items days or weeks after delivery, so orders from the last few weeks haven't had time to be returned. That's why I marked June 2025 as provisional. The fix is to measure each month's return rate only after a full return window, for example 30 days, has passed."

### 12.5 "Why is SwiftShip's on-time rate 63.1% in one place and 63.7% in another?"
> "Different grain. 63.1% is calculated over order *lines*, 63.7% over *orders*. An order with three items counts three times in the first and once in the second. Both are correct; they answer different questions. On the dashboard I use orders, because a delivery is late or on time as a whole parcel. The lesson is to always state the grain of a metric."

### 12.6 "Isn't 9,000 customers too few to draw conclusions?"
> "It depends on the size of the difference. A gap like 54% vs 11% repeat rate across hundreds of customers per group is far beyond random noise. For small differences, say 44% vs 45%, I wouldn't draw conclusions without a significance test, and I'd say so. Sample size matters most when the effect is small."

### 12.7 "What would you do differently next time?"
> "Validate the return reasons earlier with a small QC sample, because so much of the analysis depends on them. Agree metric definitions, like item vs order grain, with stakeholders on day one. And involve the operational teams in a root-cause workshop sooner, because data finds the 'where' faster, but people explain the 'why'."

---

## 13. General BA fundamentals

### 13.1 "What does a Business Analyst do?"
> A BA helps an organisation solve problems and take opportunities by understanding the business need, analysing data and processes, defining requirements, and making sure the delivered solution actually delivers the value. In practice: discover the real problem, get stakeholders to agree on it, specify what's needed, support delivery, and confirm the outcome.

### 13.2 "What's the difference between a BA, a Product Owner and a Data Analyst?"
> - A **Data Analyst** focuses on answering questions with data: queries, analysis, reports.
> - A **Business Analyst** uses data as one input, but also owns requirements, processes and stakeholder alignment, and works across the whole change.
> - A **Product Owner** owns the product backlog and makes the prioritisation decisions, maximising value from the development team.
>
> The roles overlap. A BA often writes the stories that a PO prioritises.

### 13.3 "Agile vs Waterfall? Which suits a BA?"
> **Waterfall** delivers in sequential phases (requirements, design, build, test), with detailed requirements up front. It suits fixed, regulated or well-understood work. **Agile** delivers in short iterations with evolving requirements and frequent feedback. It suits uncertain or fast-changing problems. A BA works in both. In Agile the BA writes and refines user stories continuously, instead of one big document. My project uses both: a charter and BRD/FRD up front, then stories delivered in 4 sprints.

### 13.4 "What are SWOT, PESTLE, gap analysis and cost-benefit analysis?"
> - **SWOT:** internal Strengths and Weaknesses, external Opportunities and Threats. Used for strategic assessment.
> - **PESTLE:** external factors: Political, Economic, Social, Technological, Legal, Environmental.
> - **Gap analysis:** the difference between the current state and the desired state, and what's needed to close it. My AS-IS vs TO-BE is a gap analysis.
> - **Cost-benefit analysis:** compare the costs of a change with its benefits to decide whether it's worth doing. My ₹63 lakh sizing is the benefit side.

### 13.5 "What is a RACI matrix?"
> For each task it shows who is **Responsible** (does the work), **Accountable** (owns the outcome and signs off; only one person), **Consulted** (gives input, two-way) and **Informed** (kept updated, one-way). It prevents confusion about ownership. In my charter, the sponsor is Accountable for sign-off, the BA Responsible for analysis, and the category, logistics and CRM managers are Consulted and Responsible for their actions.

### 13.6 "What is scope creep, and how do you prevent it?"
> Scope creep is the gradual expansion of a project through uncontrolled additions. You prevent it with a clear scope statement listing what's **in** and **out** (my charter has a table), a change-control process where every new request is assessed and approved, and traceability, so every requirement links back to an agreed objective.

### 13.7 "How do you do stakeholder analysis?"
> Identify everyone affected by or able to influence the project. Assess each one's interest and influence, often on a power/interest grid. Plan engagement accordingly: high-power, high-interest stakeholders are managed closely, others are kept informed or satisfied. My charter lists 8 stakeholders with their role, interest and influence.

### 13.8 "What's the difference between a KPI and a metric?"
> Every KPI is a metric, but not every metric is a KPI. A **metric** is any measurement, like the number of returns. A **KPI** is a metric chosen because it shows progress toward a key objective, and it has a target, for example item return rate below 14%. Too many KPIs means none of them get attention.

### 13.9 "What tools have you used?"
> SQL (joins, CTEs, window functions), Excel (COUNTIFS and SUMIFS, data validation, conditional formatting), Power BI (Power Query, DAX, row-level security, PBIP projects), Jira (backlogs, user stories, sprints), draw.io for BPMN-style process maps, Word and PowerPoint for documents and presentations, Python for data preparation, and Git and GitHub for version control. Add any tools from your current job, such as Confluence.

---

## 14. Questions to ask the interviewer

Ask two or three. Good questions show you think like a BA.

1. "What are the biggest problems the BA team is working on right now?"
2. "How do BAs work with the data and engineering teams here? Who owns the requirements?"
3. "What does success look like in this role after 6 months?"
4. "Which tools and methods do you use for requirements and reporting: Agile, Waterfall, a mix?"
5. "How are decisions made when stakeholders disagree on priorities?"
6. "What's one thing the last person in this role did really well?"

---

## Practice plan

| Day | Do |
|---|---|
| 1 | Learn the numbers table. Present the deck out loud in 5 minutes. |
| 2 | ⭐ questions in sections 1–3, out loud, timed (60–90 seconds each). |
| 3 | Section 4 SQL tasks on `05_SQL/returns_rca.db`, without looking at the answers. |
| 4 | ⭐ questions in sections 5–7. Explain the DAX measures from `06_PowerBI/DAX_Measures.dax`. |
| 5 | Sections 8–10. Practise the 2-minute CEO pitch (10.6). |
| 6 | Write your own STAR stories for section 11, using examples from your current job. |
| 7 | Mock interview with a friend: they pick 15 random questions. |
