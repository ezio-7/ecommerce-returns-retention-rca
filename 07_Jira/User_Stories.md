# User Stories & Acceptance Criteria - Returns & Retention Analytics (Jira project RRA)

Import `jira_import_user_stories.csv` via Jira > Settings > System > External System Import > CSV (map columns 1:1). Screenshot the board/backlog after import for your portfolio.

| Epic | Stories | Points |
|---|---|---|
| Data Foundation | RRA-1, RRA-11 | 11 |
| Returns Dashboard | RRA-2, RRA-3, RRA-4, RRA-5, RRA-9 | 21 |
| Retention Analytics | RRA-6, RRA-7, RRA-8 | 13 |
| Process Improvement | RRA-10, RRA-12 | 8 |
| **Total** | 12 stories | **53** |

Definition of Ready: story has persona, value statement, Given/When/Then criteria, data source identified, estimated.  
Definition of Done: built, peer-reviewed, numbers reconciled to SQL, UAT case passed, documented in FRD.

## RRA-1 - Raw order, item, return, customer and product extracts to be cleaned, ...

**Epic:** Data Foundation | **Priority:** Highest | **Story points:** 8 | **Sprint:** Sprint 1

> As a **Data Analyst**, I want raw order, item, return, customer and product extracts to be cleaned, de-duplicated and validated against documented rules, so that every KPI on the dashboard is trustworthy and reconcilable.

**Acceptance criteria**

1. Given the raw extracts, when the cleaning pipeline runs, then duplicates, test orders and cancelled orders are excluded and every rule is logged with rows affected
2. Given the clean tables, when the validation query (q16) runs, then all 8 integrity checks return 0 issues
3. Given free-text return reasons, when cleaned, then 100% of reasons map to one of 9 standard reason codes

## RRA-2 - An executive KPI page showing return rate, repeat purchase rate, reven...

**Epic:** Returns Dashboard | **Priority:** Highest | **Story points:** 5 | **Sprint:** Sprint 1

> As a **Head of Customer Experience**, I want an executive KPI page showing return rate, repeat purchase rate, revenue after refunds and on-time delivery with month and category filters, so that I can see in one place whether returns and retention are improving.

**Acceptance criteria**

1. Given the Executive page, when no filter is applied, then KPI cards show Item Return Rate 17.2%, Repeat Purchase Rate 42.3%, On-time Delivery 81.8%
2. Given a month filter, when I select Oct-2024, then all cards and visuals refresh to that month only
3. Given any KPI card, when I hover, then a tooltip shows the KPI definition and prior-period comparison

## RRA-3 - To drill return rate from category to sub-category to brand to product...

**Epic:** Returns Dashboard | **Priority:** High | **Story points:** 5 | **Sprint:** Sprint 2

> As a **Category Manager**, I want to drill return rate from category to sub-category to brand to product, so that I can find exactly which products and brands are driving returns.

**Acceptance criteria**

1. Given the Returns page, when I click Apparel, then the brand visual filters to Apparel brands
2. Given the drill-down, when I reach product level, then I see items sold, items returned, return rate and top reason per product
3. Given a brand with return rate above 30%, then it is highlighted with conditional formatting

## RRA-4 - A Pareto chart of return reasons with cumulative %...

**Epic:** Returns Dashboard | **Priority:** High | **Story points:** 3 | **Sprint:** Sprint 2

> As a **Category Manager**, I want a Pareto chart of return reasons with cumulative %, so that we focus on the vital few reasons that cause most returns.

**Acceptance criteria**

1. Given the Pareto visual, then reasons are sorted descending and the cumulative line reaches 100%
2. Given the category slicer, when I select Footwear, then the Pareto recalculates for Footwear only

## RRA-5 - Courier and warehouse delivery performance against the 90% on-time SLA...

**Epic:** Returns Dashboard | **Priority:** High | **Story points:** 5 | **Sprint:** Sprint 2

> As a **Logistics Manager**, I want courier and warehouse delivery performance against the 90% on-time SLA, with the related return and damage rates, so that I can hold couriers accountable and decide volume allocation.

**Acceptance criteria**

1. Given the Delivery page, then on-time %, average days late and damaged-return rate are shown per courier and warehouse
2. Given a courier below the 90% SLA, then its bar is shown in the alert colour with an icon and label
3. Given the period slicer, when I compare Jan-Sep 2024 to Oct 2024-Jun 2025, then SwiftShip shows 63.7% of orders on time

## RRA-6 - A monthly cohort retention heatmap (M+1 to M+6)...

**Epic:** Retention Analytics | **Priority:** High | **Story points:** 5 | **Sprint:** Sprint 3

> As a **CRM & Retention Manager**, I want a monthly cohort retention heatmap (M+1 to M+6), so that I can see whether newer customer cohorts are coming back less often.

**Acceptance criteria**

1. Given the Retention page, then each row is a first-order cohort month and each column the % of that cohort ordering N months later
2. Given incomplete months, then cells that cannot yet be observed are blank, not 0%

## RRA-7 - Customers segmented into Champions, Loyal, At Risk, New, One-and-Done ...

**Epic:** Retention Analytics | **Priority:** Medium | **Story points:** 5 | **Sprint:** Sprint 3

> As a **CRM & Retention Manager**, I want customers segmented into Champions, Loyal, At Risk, New, One-and-Done and Serial Returners, so that I can run targeted win-back and return-prevention journeys.

**Acceptance criteria**

1. Given the segment rules in the FRD, when the model refreshes, then every active customer belongs to exactly one segment
2. Given the segment table, then I can export customer IDs per segment to CSV

## RRA-8 - To compare repeat purchase and return rates by acquisition coupon...

**Epic:** Retention Analytics | **Priority:** Medium | **Story points:** 3 | **Sprint:** Sprint 3

> As a **Marketing Manager**, I want to compare repeat purchase and return rates by acquisition coupon, so that I can design promotions that bring profitable, loyal customers.

**Acceptance criteria**

1. Given the Promotions view, then FESTIVE50 customers show repeat rate and lifetime item return rate vs no-coupon customers

## RRA-9 - Revenue leakage (refunds + reverse-logistics cost) split by root cause...

**Epic:** Returns Dashboard | **Priority:** High | **Story points:** 3 | **Sprint:** Sprint 3

> As a **Finance Controller**, I want revenue leakage (refunds + reverse-logistics cost) split by root cause, so that I can quantify the business case for each fix.

**Acceptance criteria**

1. Given the Leakage visual, then the sum across root causes equals total refunds + reverse logistics cost for the period (tolerance ₹1)
2. Given the root-cause mapping rules in the FRD, then every return maps to exactly one root cause

## RRA-10 - An automatic alert when any brand's weekly return rate exceeds 30% for...

**Epic:** Process Improvement | **Priority:** Medium | **Story points:** 3 | **Sprint:** Sprint 4

> As a **Category Manager**, I want an automatic alert when any brand's weekly return rate exceeds 30% for two consecutive weeks, so that we catch issues like the Loomline sizing problem within weeks, not quarters.

**Acceptance criteria**

1. Given a brand with return rate > 30% for 2 consecutive ISO weeks and at least 50 units sold, then a Power BI data alert e-mails the category owner

## RRA-11 - Row-level security so each Category Manager sees only their categories...

**Epic:** Data Foundation | **Priority:** Medium | **Story points:** 3 | **Sprint:** Sprint 4

> As a **Dashboard Administrator**, I want row-level security so each Category Manager sees only their categories, so that commercially sensitive brand data is protected.

**Acceptance criteria**

1. Given a user mapped to Apparel, when they open the report, then only Apparel rows are visible on all pages
2. Given the Head of CX role, then all categories are visible

## RRA-12 - Return reasons captured as a mandatory structured dropdown (with optio...

**Epic:** Process Improvement | **Priority:** High | **Story points:** 5 | **Sprint:** Sprint 4

> As a **Customer Support Lead**, I want return reasons captured as a mandatory structured dropdown (with optional free text) at return initiation, so that reason data is clean at source and no longer needs manual mapping.

**Acceptance criteria**

1. Given the return form, when a customer submits without a reason, then submission is blocked with a message
2. Given reason = Size/Fit issue, then the form also asks 'Too small / Too large / Fit not as expected'
