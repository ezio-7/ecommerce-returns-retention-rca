-- =====================================================================
-- TrendNest | Returns & Customer Retention Root-Cause Analysis
-- Dialect: SQLite 3.25+ (window functions). Portable to PostgreSQL / SQL Server
-- with minor date-function changes (strftime -> DATE_TRUNC / FORMAT).
-- Each query starts with a "-- @name:" marker; scripts/03_run_analysis.py
-- executes them and saves results to 05_SQL/query_outputs/<name>.csv
-- =====================================================================


-- @name: q01_executive_kpis
-- Headline KPIs for the whole period.
WITH item AS (
    SELECT oi.order_item_id, oi.order_id, oi.quantity, oi.net_sales,
           CASE WHEN r.return_id IS NOT NULL THEN 1 ELSE 0 END AS is_returned,
           COALESCE(r.refund_amount, 0)          AS refund,
           COALESCE(r.reverse_logistics_cost, 0) AS rev_cost
    FROM order_items oi
    LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
),
cust AS (
    SELECT customer_id, COUNT(*) AS n_orders FROM orders GROUP BY customer_id
)
SELECT
    (SELECT COUNT(*) FROM orders)                                        AS total_orders,
    (SELECT COUNT(*) FROM cust)                                          AS active_customers,
    ROUND(SUM(net_sales), 0)                                             AS net_sales,
    ROUND(SUM(refund), 0)                                                AS refunds,
    ROUND(SUM(rev_cost), 0)                                              AS reverse_logistics_cost,
    ROUND(SUM(net_sales) - SUM(refund), 0)                               AS revenue_after_refunds,
    ROUND(100.0 * SUM(is_returned) / COUNT(*), 2)                        AS item_return_rate_pct,
    ROUND(100.0 * SUM(refund) / SUM(net_sales), 2)                       AS value_return_rate_pct,
    (SELECT ROUND(100.0 * SUM(n_orders > 1) / COUNT(*), 2) FROM cust)    AS repeat_purchase_rate_pct,
    (SELECT ROUND(100.0 * SUM(is_late = 0) / COUNT(*), 2)
       FROM orders WHERE actual_delivery_date IS NOT NULL)               AS on_time_delivery_pct
FROM item;


-- @name: q02_monthly_trend
-- Return rate, on-time delivery and revenue after refunds by order month.
WITH item AS (
    SELECT strftime('%Y-%m', o.order_date) AS month, oi.net_sales, o.is_late,
           CASE WHEN r.return_id IS NOT NULL THEN 1 ELSE 0 END AS is_returned,
           COALESCE(r.refund_amount, 0) AS refund
    FROM order_items oi
    JOIN orders o       ON o.order_id = oi.order_id
    LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
),
ord AS (
    SELECT strftime('%Y-%m', order_date) AS month,
           COUNT(*) AS orders,
           ROUND(100.0 * SUM(is_late = 0) / SUM(actual_delivery_date IS NOT NULL), 2) AS on_time_pct
    FROM orders GROUP BY 1
)
SELECT i.month, ord.orders,
       ROUND(SUM(i.net_sales), 0)                         AS net_sales,
       ROUND(SUM(i.refund), 0)                            AS refunds,
       ROUND(SUM(i.net_sales) - SUM(i.refund), 0)         AS revenue_after_refunds,
       ROUND(100.0 * SUM(i.is_returned) / COUNT(*), 2)    AS item_return_rate_pct,
       ord.on_time_pct
FROM item i JOIN ord USING (month)
GROUP BY i.month ORDER BY i.month;


-- @name: q03_return_rate_by_category
WITH item AS (
    SELECT p.category, oi.net_sales,
           CASE WHEN r.return_id IS NOT NULL THEN 1 ELSE 0 END AS is_returned,
           COALESCE(r.refund_amount, 0) AS refund
    FROM order_items oi
    JOIN products p     ON p.product_id = oi.product_id
    LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
)
SELECT category,
       COUNT(*)                                         AS items_sold,
       SUM(is_returned)                                 AS items_returned,
       ROUND(100.0 * SUM(is_returned) / COUNT(*), 2)    AS return_rate_pct,
       ROUND(SUM(refund), 0)                            AS refunds,
       ROUND(100.0 * SUM(refund) / (SELECT SUM(refund_amount) FROM returns), 1) AS share_of_refunds_pct
FROM item GROUP BY category ORDER BY return_rate_pct DESC;


-- @name: q04_pareto_return_reasons
-- Pareto: which few reasons drive most returns?
WITH r AS (
    SELECT return_reason, COUNT(*) AS returns, SUM(refund_amount) AS refunds
    FROM returns GROUP BY return_reason
)
SELECT return_reason, returns,
       ROUND(100.0 * returns / SUM(returns) OVER (), 1)                                         AS pct_of_returns,
       ROUND(100.0 * SUM(returns) OVER (ORDER BY returns DESC ROWS UNBOUNDED PRECEDING)
                   / SUM(returns) OVER (), 1)                                                   AS cumulative_pct,
       ROUND(refunds, 0) AS refunds
FROM r ORDER BY returns DESC;


-- @name: q05_reason_by_category
SELECT p.category, r.return_reason, COUNT(*) AS returns,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY p.category), 1) AS pct_within_category
FROM returns r
JOIN order_items oi ON oi.order_item_id = r.order_item_id
JOIN products p     ON p.product_id = oi.product_id
GROUP BY p.category, r.return_reason
ORDER BY p.category, returns DESC;


-- @name: q06_brand_drilldown_apparel_footwear
-- Why are Apparel/Footwear returns rising? Drill to brand.
SELECT p.category, p.brand,
       COUNT(*) AS items_sold,
       SUM(r.return_id IS NOT NULL) AS items_returned,
       ROUND(100.0 * SUM(r.return_id IS NOT NULL) / COUNT(*), 2) AS return_rate_pct,
       ROUND(100.0 * SUM(r.return_reason = 'Size/Fit issue') / NULLIF(SUM(r.return_id IS NOT NULL), 0), 1) AS size_fit_share_pct
FROM order_items oi
JOIN products p     ON p.product_id = oi.product_id
JOIN orders o       ON o.order_id = oi.order_id
LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
WHERE p.category IN ('Apparel', 'Footwear') AND o.order_date >= '2024-09-01'
GROUP BY p.category, p.brand
ORDER BY return_rate_pct DESC;


-- @name: q07_subcategory_not_as_described
SELECT p.category, p.sub_category,
       COUNT(*) AS items_sold,
       ROUND(100.0 * SUM(r.return_id IS NOT NULL) / COUNT(*), 2) AS return_rate_pct,
       ROUND(100.0 * SUM(r.return_reason = 'Not as described') / COUNT(*), 2) AS not_as_described_rate_pct
FROM order_items oi
JOIN products p     ON p.product_id = oi.product_id
LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
GROUP BY p.category, p.sub_category
HAVING COUNT(*) >= 200
ORDER BY not_as_described_rate_pct DESC
LIMIT 10;


-- @name: q08_courier_performance
-- Delivery performance and its link to returns, before vs after the Oct-2024 courier change.
SELECT CASE WHEN o.order_date < '2024-10-01' THEN '1. Jan-Sep 2024' ELSE '2. Oct 2024-Jun 2025' END AS period,
       o.courier,
       COUNT(DISTINCT o.order_id)                                                   AS orders,
       ROUND(100.0 * SUM(o.is_late = 0) / COUNT(*), 1)                              AS on_time_pct_items,
       ROUND(AVG(CASE WHEN o.is_late = 1 THEN o.days_late END), 1)                  AS avg_days_late_when_late,
       ROUND(100.0 * SUM(r.return_id IS NOT NULL) / COUNT(*), 2)                    AS item_return_rate_pct,
       ROUND(100.0 * SUM(r.return_reason = 'Damaged/Defective') / COUNT(*), 2)      AS damaged_rate_pct
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
WHERE o.actual_delivery_date IS NOT NULL
GROUP BY 1, 2 ORDER BY 1, 2;


-- @name: q09_region_warehouse
SELECT c.region, o.warehouse,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(100.0 * SUM(o.is_late = 0) / COUNT(*), 1) AS on_time_pct_items,
       ROUND(100.0 * SUM(r.return_id IS NOT NULL) / COUNT(*), 2) AS item_return_rate_pct
FROM orders o
JOIN customers c    ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
WHERE o.actual_delivery_date IS NOT NULL
GROUP BY c.region, o.warehouse ORDER BY item_return_rate_pct DESC;


-- @name: q10_coupon_impact
-- Do deep-discount acquisition coupons bring low-quality, high-return customers?
WITH first_order AS (
    SELECT o.customer_id, COALESCE(o.coupon_code, 'NO COUPON') AS acquisition_coupon
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id AND o.order_date = c.first_order_date
    GROUP BY o.customer_id
),
cust AS (
    SELECT customer_id, COUNT(*) AS n_orders FROM orders GROUP BY customer_id
),
item AS (
    SELECT o.customer_id, CASE WHEN r.return_id IS NOT NULL THEN 1 ELSE 0 END AS is_returned
    FROM order_items oi JOIN orders o ON o.order_id = oi.order_id
    LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
)
SELECT f.acquisition_coupon,
       COUNT(DISTINCT f.customer_id)                                        AS customers,
       ROUND(100.0 * SUM(cu.n_orders > 1) / COUNT(*), 1)                    AS repeat_purchase_rate_pct,
       ROUND((SELECT 100.0 * SUM(is_returned) / COUNT(*) FROM item i
               WHERE i.customer_id IN (SELECT customer_id FROM first_order f2
                                        WHERE f2.acquisition_coupon = f.acquisition_coupon)), 2) AS lifetime_item_return_rate_pct
FROM first_order f JOIN cust cu USING (customer_id)
GROUP BY f.acquisition_coupon ORDER BY customers DESC;


-- @name: q11_cohort_retention
-- Monthly cohort retention: % of each first-order cohort that ordered again N months later.
WITH activity AS (
    SELECT DISTINCT o.customer_id, c.cohort_month,
           (CAST(strftime('%Y', o.order_date) AS INT) * 12 + CAST(strftime('%m', o.order_date) AS INT))
         - (CAST(substr(c.cohort_month, 1, 4) AS INT) * 12 + CAST(substr(c.cohort_month, 6, 2) AS INT)) AS month_number
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
),
size AS (SELECT cohort_month, COUNT(*) AS cohort_size FROM customers GROUP BY cohort_month)
SELECT a.cohort_month, s.cohort_size, a.month_number,
       COUNT(DISTINCT a.customer_id) AS active_customers,
       ROUND(100.0 * COUNT(DISTINCT a.customer_id) / s.cohort_size, 1) AS retention_pct
FROM activity a JOIN size s USING (cohort_month)
WHERE a.month_number BETWEEN 0 AND 6
GROUP BY a.cohort_month, a.month_number
ORDER BY a.cohort_month, a.month_number;


-- @name: q12_first_experience_vs_repeat
-- 5 Whys anchor: customers whose FIRST order went wrong rarely come back.
WITH first_ord AS (
    SELECT o.customer_id, o.order_id, o.is_late
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id AND o.order_date = c.first_order_date
    WHERE c.first_order_date <= '2025-03-31'         -- allow >= 90 days to repurchase
    GROUP BY o.customer_id
),
first_ret AS (
    SELECT DISTINCT r.order_id FROM returns r
    WHERE r.return_reason NOT IN ('Changed mind', 'Ordered multiple sizes/variants')
),
cust AS (SELECT customer_id, COUNT(*) AS n_orders FROM orders GROUP BY customer_id)
SELECT CASE
         WHEN fr.order_id IS NOT NULL AND f.is_late = 1 THEN '4. Late AND faulty return'
         WHEN fr.order_id IS NOT NULL                   THEN '3. Faulty return (size/damage/etc.)'
         WHEN f.is_late = 1                             THEN '2. Late delivery only'
         ELSE                                                '1. Smooth first order'
       END AS first_order_experience,
       COUNT(*)                                          AS customers,
       ROUND(100.0 * SUM(cu.n_orders > 1) / COUNT(*), 1) AS repeat_purchase_rate_pct
FROM first_ord f
LEFT JOIN first_ret fr ON fr.order_id = f.order_id
JOIN cust cu ON cu.customer_id = f.customer_id
GROUP BY 1 ORDER BY 1;


-- @name: q13_customer_segments
-- Behavioural segmentation (RFM + return behaviour). Reference date = 2025-06-30.
WITH c AS (
    SELECT o.customer_id,
           COUNT(DISTINCT o.order_id)                                   AS frequency,
           julianday('2025-06-30') - julianday(MAX(o.order_date))       AS recency_days,
           SUM(oi.net_sales)                                            AS monetary,
           SUM(r.return_id IS NOT NULL) * 1.0 / COUNT(oi.order_item_id) AS item_return_rate
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    LEFT JOIN returns r ON r.order_item_id = oi.order_item_id
    GROUP BY o.customer_id
),
seg AS (
    SELECT *, CASE
        WHEN item_return_rate >= 0.5 AND frequency >= 1      THEN 'Serial Returners'
        WHEN frequency >= 3 AND recency_days <= 90            THEN 'Champions'
        WHEN frequency >= 2 AND recency_days <= 180           THEN 'Loyal'
        WHEN frequency >= 2                                   THEN 'At Risk (lapsed repeaters)'
        WHEN frequency = 1 AND recency_days <= 90             THEN 'New - Yet to Repeat'
        ELSE                                                       'One-and-Done'
    END AS segment
    FROM c
)
SELECT segment, COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_customers,
       ROUND(AVG(frequency), 2)                           AS avg_orders,
       ROUND(AVG(monetary), 0)                            AS avg_net_sales,
       ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1) AS pct_net_sales,
       ROUND(100.0 * AVG(item_return_rate), 1)            AS avg_item_return_rate_pct
FROM seg GROUP BY segment ORDER BY customers DESC;


-- @name: q14_revenue_leakage_by_root_cause
-- Map every return to a root-cause bucket and size the money lost (refund + reverse logistics).
WITH x AS (
    SELECT r.*, p.brand, p.sub_category, o.courier, o.is_late, o.coupon_code,
           CASE
             WHEN r.return_reason = 'Size/Fit issue'                                     THEN 'A. Sizing & fit information'
             WHEN r.return_reason IN ('Damaged/Defective') AND o.courier = 'SwiftShip'   THEN 'B. Courier handling (SwiftShip)'
             WHEN r.return_reason = 'Arrived late / No longer needed'                    THEN 'C. Late delivery'
             WHEN r.return_reason = 'Not as described'                                   THEN 'D. Listing accuracy (images/specs)'
             WHEN r.return_reason = 'Ordered multiple sizes/variants'
               OR o.coupon_code = 'FESTIVE50'                                            THEN 'E. Promo-driven bracketing'
             WHEN r.return_reason IN ('Damaged/Defective', 'Quality not as expected')    THEN 'F. Product quality / QC'
             ELSE                                                                             'G. Other (changed mind, wrong item, n/a)'
           END AS root_cause
    FROM returns r
    JOIN order_items oi ON oi.order_item_id = r.order_item_id
    JOIN products p     ON p.product_id = oi.product_id
    JOIN orders o       ON o.order_id = r.order_id
)
SELECT root_cause, COUNT(*) AS returns,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_returns,
       ROUND(SUM(refund_amount), 0)                       AS refunds,
       ROUND(SUM(reverse_logistics_cost), 0)              AS reverse_logistics_cost,
       ROUND(SUM(refund_amount + reverse_logistics_cost), 0) AS total_leakage
FROM x GROUP BY root_cause ORDER BY root_cause;


-- @name: q15_repeat_rate_by_cohort_quarter
-- Is repeat purchase really declining? Compare 90-day repeat rate by acquisition quarter.
WITH f AS (
    SELECT c.customer_id, c.first_order_date,
           substr(c.first_order_date, 1, 4) || '-Q' || ((CAST(substr(c.first_order_date, 6, 2) AS INT) + 2) / 3) AS cohort_quarter
    FROM customers c WHERE c.first_order_date <= '2025-03-31'
),
rep AS (
    SELECT f.customer_id,
           MAX(CASE WHEN o.order_date > f.first_order_date
                     AND julianday(o.order_date) - julianday(f.first_order_date) <= 90 THEN 1 ELSE 0 END) AS repeat_90d
    FROM f JOIN orders o ON o.customer_id = f.customer_id
    GROUP BY f.customer_id
)
SELECT f.cohort_quarter, COUNT(*) AS new_customers,
       ROUND(100.0 * SUM(rep.repeat_90d) / COUNT(*), 1) AS repeat_within_90d_pct
FROM f JOIN rep USING (customer_id)
GROUP BY f.cohort_quarter ORDER BY f.cohort_quarter;


-- @name: q16_data_validation_checks
-- Post-load reconciliation checks (all should return 0 issues).
SELECT 'Orphan order_items (no order)' AS check_name, COUNT(*) AS issues
  FROM order_items oi LEFT JOIN orders o ON o.order_id = oi.order_id WHERE o.order_id IS NULL
UNION ALL
SELECT 'Orphan returns (no item)', COUNT(*)
  FROM returns r LEFT JOIN order_items oi ON oi.order_item_id = r.order_item_id WHERE oi.order_item_id IS NULL
UNION ALL
SELECT 'Refund > net sales', COUNT(*)
  FROM returns r JOIN order_items oi ON oi.order_item_id = r.order_item_id WHERE r.refund_amount > oi.net_sales + 0.01
UNION ALL
SELECT 'Non-positive quantity', COUNT(*) FROM order_items WHERE quantity <= 0
UNION ALL
SELECT 'Duplicate order_id', COUNT(*) - COUNT(DISTINCT order_id) FROM orders
UNION ALL
SELECT 'Delivery before order date', COUNT(*) FROM orders WHERE actual_delivery_date < order_date
UNION ALL
SELECT 'Return before order date', COUNT(*)
  FROM returns r JOIN orders o ON o.order_id = r.order_id WHERE r.return_request_date < o.order_date
UNION ALL
SELECT 'Non-standard return reasons', COUNT(*) FROM returns
  WHERE return_reason NOT IN ('Size/Fit issue','Damaged/Defective','Not as described','Quality not as expected','Changed mind',
                              'Wrong item delivered','Arrived late / No longer needed','Ordered multiple sizes/variants','Not specified');
