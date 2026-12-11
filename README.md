# E-commerce Returns & Customer Retention: Root-Cause Analysis

**Business Analyst portfolio project** · Domain: E-commerce / Retail operations · Tools: SQL, Excel, Power BI, Jira, draw.io, Word, PowerPoint

> TrendNest, a fictional mid-size Indian online retailer, saw product returns rise and repeat purchases fall from Q4-2024. This project finds out why and recommends what to do about it. The dataset is synthetic, built to mirror a real retailer, and has realistic data-quality problems added on purpose.

## The answer in 30 seconds

| Metric | Jan–Sep 2024 | Oct 2024–Jun 2025 |
|---|---|---|
| Item return rate | 12.0% | **20.3%** |
| On-time delivery | 89.8% | **76.9%** |
| Refunds as % of net sales | 10.4% | **16.1%** |
| 90-day repeat purchase rate (new customers) | 42.8% | **31.9%** (Q4-24 cohort) |

Over 18 months, ₹1.25 Cr was lost to refunds and reverse logistics. **The top 3 return reasons cause 65% of returns.** The causes:

1. **Sizing.** Private-label brand *Loomline* is returned at 40.7%, about twice its peers, and 68% of those returns are for size/fit.
2. **Courier switch.** Low-cost *SwiftShip* (about 45% of volume from Oct-24) delivers 63% on time and has a damage-return rate of 5.7%, against 2.0% for the other couriers.
3. **Bad first orders kill loyalty.** Customers repeat at 54% after a smooth first order but only 11% after a late *and* faulty one. Buyers acquired with the *FESTIVE50* coupon repeat at 25% and return 34% of what they buy.

**Recommendation:** 5 actions worth about **₹63 lakh a year**: size re-grading plus fit guidance, a courier SLA scorecard, a service-recovery journey, promotion guardrails, and structured return reasons. See `09_Recommendation/Final_Recommendation.pptx`.

![Return rate trend](assets/c01_return_rate_trend.png)
![Pareto](assets/c03_pareto_reasons.png)

## Deliverables

| # | Deliverable | Tool | File |
|---|---|---|---|
| 1 | Business problem and project charter | Word | `01_Project_Charter/Project_Charter.docx` |
| 2 | BRD / FRD | Word | `02_BRD_FRD/BRD_FRD.docx` |
| 3 | AS-IS and TO-BE returns process flows (swimlanes) | draw.io | `03_Process_Flows/returns_process.drawio` |
| 4 | Raw and clean dataset, cleaning log, data dictionary, Excel KPI formulas | Excel | `04_Data/Data_Cleaning_Workbook.xlsx`, `04_Data/raw`, `04_Data/clean` |
| 5 | Star schema and 16 analysis queries, with saved outputs | SQL | `05_SQL/01_schema.sql`, `05_SQL/02_analysis_queries.sql`, `05_SQL/query_outputs/` |
| 6 | **Power BI Project (PBIP)**: 5-page report, 42 DAX measures, calculated columns, RLS roles, plus an interactive HTML preview | Power BI | `06_PowerBI/TrendNest_PBIP/TrendNest.pbip`, `06_PowerBI/Dashboard_Preview.html` |
| 7 | 12 user stories with Given/When/Then criteria (Jira CSV import) | Jira | `07_Jira/` |
| 8 | 25 UAT test cases, defect log, traceability matrix, sign-off | Excel | `08_UAT/UAT_Test_Cases.xlsx` |
| 9 | Final business recommendation (14 slides) | PowerPoint | `09_Recommendation/Final_Recommendation.pptx` |
| – | Resume bullets, LinkedIn text, interview prep | – | `10_Resume/Resume_and_Interview_Kit.md` |
| – | Interview question bank: about 100 questions with full written answers and tested SQL | – | `10_Resume/Interview_Question_Bank.md` |

## Method

```
Raw extracts (5 CSVs, ~59K rows, with defects)
  → Data profiling + 22 cleaning rules (logged)           04_Data
  → Star schema in SQLite + 8 integrity checks            05_SQL
  → KPI, Pareto, drill-down, cohort, segmentation queries 05_SQL
  → 5 Whys + fishbone → root causes                       09_Recommendation
  → Requirements, stories, dashboard, UAT                 02, 06, 07, 08
  → Sized recommendations + 30-60-90 roadmap              09_Recommendation
```

**Skills shown:** data cleaning and validation · SQL joins, CTEs, window functions · customer segmentation (RFM plus return behaviour) · cohort retention · Pareto and 5 Whys RCA · Power BI (DAX, RLS) · process improvement (AS-IS/TO-BE) · user stories and UAT.

## Reproduce

Python 3.10+ with `pandas numpy openpyxl python-docx python-pptx matplotlib`:

```bash
pip install pandas numpy openpyxl python-docx python-pptx matplotlib
```

```bash
cd scripts && for s in 01_generate_data 02_clean_data 03_run_analysis 04_findings_and_charts 05_build_excel 06_build_word 07_build_flows_jira_pbi 08_build_deck 09_build_dashboard_html 10_build_pbip; do python $s.py; done
```

The data generator uses a fixed random seed (42), so every number above can be reproduced exactly.

## Still to do by hand

- **Open the Power BI project.** On Windows, open `06_PowerBI/TrendNest_PBIP/TrendNest.pbip` in Power BI Desktop, set the `DataFolder` parameter and click Refresh (about 10 minutes; see `06_PowerBI/PowerBI_Build_Guide.md`). Then use **File > Save As** if you want a single `.pbix` file.
- **Jira screenshots.** Import the CSV into a free Jira Cloud site.
- **UAT execution.** The data-layer cases are already executed (10 Pass). The 13 dashboard cases are marked *To Execute*: run them once the `.pbix` is built.
