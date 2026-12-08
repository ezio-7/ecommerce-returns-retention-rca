# Resume and interview kit

## 1. Resume entry (Projects section)

Pick one version and paste it under **Projects**. Keep the words "synthetic data" or "case study". Recruiters respect that, and it protects you in interviews.

**E-commerce Returns & Customer Retention: Root-Cause Analysis** | *SQL, Excel, Power BI, Jira, draw.io* | [GitHub link]
- Analysed **16.5K orders, 28K line items and 4.8K returns** from a synthetic online retailer to find why the item return rate rose from **12% to 20%** and the 90-day repeat purchase rate fell from **43% to 32%**.
- Cleaned and validated 5 raw source tables with **22 documented data-quality rules** (duplicates, mixed date formats, free-text reason codes, refund > paid). Built a SQL star schema with **8 of 8 integrity checks passing**.
- Wrote **16 SQL queries** (joins, CTEs, window functions) for KPIs, **Pareto**, cohort retention, RFM-style segmentation and revenue-leakage analysis. The top 3 return reasons caused **65% of returns**.
- Used **5 Whys and a fishbone** to trace the decline to 3 root causes: a private-label brand with **2x peer return rates** from sizing, a low-cost courier with **63% on-time delivery**, and a 50%-off campaign whose customers repeated at **25% vs 44%**.
- Recommended 5 process changes worth about **₹63 lakh a year**, with owners, KPIs and a 30-60-90 day roadmap, in a leadership deck.
- Wrote the project charter, BRD/FRD (10 business and 12 functional requirements), AS-IS/TO-BE swimlane flows, **12 Jira user stories** with Given/When/Then criteria, and **25 UAT test cases** with a traceability matrix. Built a **5-page Power BI report as a version-controlled PBIP project** with 42 DAX measures, calculated columns and row-level security.

**Short version (3 bullets, if space is tight):**
- Ran a root-cause analysis of rising returns (12% → 20%) and falling repeat purchases (43% → 32%) for a synthetic e-commerce retailer, using SQL (CTEs, window functions), Pareto, 5 Whys and cohort analysis on 28K order lines.
- Cleaned 5 source tables with 22 documented DQ rules. Built a 5-page Power BI dashboard (DAX, RLS) for return rate, repeat rate, revenue after refunds and delivery SLA.
- Delivered the full BA artefact set: charter, BRD/FRD, AS-IS/TO-BE flows, 12 Jira stories, 25 UAT cases. Recommended 5 actions worth about ₹63 lakh a year.

**Skills line to add:** SQL (CTEs, window functions) · Power BI (DAX, Power Query, RLS) · Excel (COUNTIFS/SUMIFS, data validation, conditional formatting) · Requirements (BRD/FRD, user stories, Gherkin AC) · Process mapping (BPMN swimlanes) · RCA (Pareto, 5 Whys, fishbone) · Cohort & retention analysis · UAT

## 2. LinkedIn "Projects" / post text

> **Why are customers sending products back, and not coming back?**
> I ran an end-to-end business analysis case study on a synthetic e-commerce dataset (16.5K orders, 9K customers). After cleaning the data with 22 documented rules, I used SQL, Pareto and 5 Whys to trace an 8-point jump in returns to three causes: a new brand's sizing, a courier switch, and a deep-discount campaign. The courier switch cut on-time delivery to 63%. Customers whose first order went wrong repeated at 11%, against 54% for those whose first order went smoothly.
> Deliverables: project charter, BRD/FRD, process flows, a Power BI dashboard, Jira stories, UAT, and a recommendation deck worth about ₹63L a year.
> #BusinessAnalysis #SQL #PowerBI #RootCauseAnalysis #Ecommerce

## 3. Interview talking points (STAR)

**"Walk me through this project."**
- **Situation:** Returns rose from 12% to 20% and new-customer repeat purchase fell from 43% to 32% within one quarter (Q4-2024).
- **Task:** Find the root causes, give leadership a way to monitor them, and recommend fixes with a business case.
- **Action:** I profiled and cleaned 5 extracts, logging every rule. I modelled them in SQL and ran a Pareto on return reasons: size/fit was 36%. I drilled down by brand and found Loomline at 40% vs 19% for peers. Return rate and on-time delivery both broke in the same month, so I checked couriers and found SwiftShip at 63% on-time. I then used cohort analysis to link bad first orders to churn. 5 Whys took both symptoms back to process gaps. Return data never reached product launch decisions or the CRM team.
- **Result:** 5 prioritised actions with owners and KPIs, worth about ₹63L a year. The dashboard tracks them, and UAT confirmed the numbers reconcile to SQL.

**Questions to expect, with your answers:**
1. *How did you define return rate?* Returned line items ÷ line items sold, excluding cancelled and test orders. I also tracked value return rate (refunds ÷ net sales), because a high return rate on cheap items matters less.
2. *Why not just tighten the return policy?* Returns here are mostly a symptom of size, delivery and listing problems. Tightening the policy would hurt repeat purchase, which is already falling. Fixing causes at source protects both.
3. *How do you know it's the courier and not the season?* Other couriers stayed at 87-90% on-time in the same months. SwiftShip's damage-return rate was 2.9x theirs, and the East region, which has the most SwiftShip volume, was the worst. A seasonal effect would hit all couriers.
4. *How did you size the ₹63L?* Avoided returns (current rate minus the peer or target rate, times items) × average refund plus reverse-logistics cost, annualised from the Oct-24 to Jun-25 run-rate. I flagged that actions overlap, so the total is an upper bound.
5. *What was the hardest data issue?* Some orders were loaded twice, once with an ISO date and once with DD/MM/YYYY. Exact-row de-duplication can't see those as the same row, and they would have broken the order_id primary key. I fixed it by parsing dates first and then de-duplicating on the business key (DEF-01 in the defect log).
6. *What would you do next?* A/B test the fit-guidance badge on Loomline product pages. Build a business case for an ML size recommender. Add the brand return-rate alert to Power BI Service.

## 4. Publishing the portfolio

1. Open `06_PowerBI/TrendNest_PBIP/TrendNest.pbip` in Power BI Desktop, set the DataFolder parameter and refresh (see `06_PowerBI/PowerBI_Build_Guide.md`). Then run the "To Execute" UAT cases and fill in the results.
2. Import `07_Jira/jira_import_user_stories.csv` into a free Jira Cloud site and screenshot the backlog and board.
3. Open `03_Process_Flows/returns_process.drawio` at app.diagrams.net and export both pages as PNG.
4. Push the whole folder to a public GitHub repo named something like `ecommerce-returns-retention-rca`. The `README.md` is the landing page. Add the dashboard screenshots to it.
5. Put the GitHub link (and the Power BI "Publish to web" link, if you made one) on your resume and in your LinkedIn Featured section.
