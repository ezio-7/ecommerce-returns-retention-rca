# Power BI guide: TrendNest Returns & Retention report

The report is already built as a **Power BI Project (PBIP)** in `TrendNest_PBIP/`. A PBIP is Power BI's text-based project format: the data model and the report pages are stored as readable JSON, which also makes it Git-friendly. Power BI Desktop opens it like any report.

You need **Power BI Desktop (Windows, free, any 2024 or later version)**. It does not run on macOS, so on a Mac use a Windows VM or a cloud PC.

`Dashboard_Preview.html` shows what each page should look like and the numbers to expect.

---

## 1. Open, point at the data, refresh (about 10 minutes)

1. Copy the whole project folder to the Windows machine, for example `C:\TrendNest\`. The CSVs then sit in `C:\TrendNest\04_Data\clean\`.
2. If Desktop is older than mid-2024, turn on **File > Options and settings > Options > Preview features > Power BI Project (.pbip) save option**, then restart Desktop.
3. Double-click `06_PowerBI\TrendNest_PBIP\TrendNest.pbip`.
4. The model opens with no data yet. Go to **Home > Transform data > Edit parameters** and set **DataFolder** to the folder holding the clean CSVs. The path must end with a backslash, for example `C:\TrendNest\04_Data\clean\`. If you copied the project to `C:\TrendNest\`, the default value already works.
5. Click **Refresh**. It loads 5 CSVs, about 60K rows, and computes the calculated columns and tables. It takes under a minute.
6. Apply the theme: **View > Themes > Browse for themes > `TrendNest_theme.json`**.
7. Optional: **File > Save As > Power BI file (.pbix)** gives you a single file to share. Keep the PBIP folder in GitHub. It shows your work far better than a binary file.

## 2. What's inside

**Model** (`TrendNest.SemanticModel/model.bim`)

| Part | Details |
|---|---|
| Tables | `customers`, `products`, `orders`, `order_items`, `returns`, loaded from CSV through the `DataFolder` parameter. Blanks become nulls and types use the en-US culture. |
| Calculated tables | `Date` (marked as the date table; `Month` sorts by `MonthKey`) · `Cohort Offset` (1–6) · `_Measures` (home for all measures) |
| Relationships | order_items → orders, order_items → products, orders → customers, returns → order_items, orders[order_date] → Date. All many-to-one and single direction. |
| Calculated columns | `customers`: order_count, cohort_quarter, acquisition_coupon, repeat_90d, first_order_experience, segment · `returns`: root_cause · `orders`: period |
| Measures | 42, in display folders Volume / Revenue / Returns / Delivery / Retention / Formatting |
| Row-level security | `Apparel Manager` (products[category] = "Apparel") and `Head of CX` (no filter) |
| Auto date/time | Off, because the model has its own Date table |

The customer calculated columns use `CALCULATE ( …, ALLEXCEPT ( customers, customers[customer_id] ) )`. This is the standard way to stop calculated columns that use CALCULATE from depending on each other in a circle. Be ready to explain it in an interview.

**Report** (`TrendNest.Report/report.json`): 5 pages, 35 visuals, 1280 × 720.

| Page | Visuals |
|---|---|
| Executive Overview | Period and Category slicers · 4 KPI cards · return-rate trend · on-time % vs a 90% SLA line · revenue after refunds by month |
| Return Drivers | Pareto combo chart (share bars + cumulative line) · return rate by category (red above 20%) · brand table (shaded above 30%) · reason × category matrix |
| Delivery Performance | Courier scorecard by period with SLA status icon · on-time % by courier and by warehouse (red below 85%) |
| Customer Retention | Cohort heatmap M+1 to M+6 (colour comes from a measure) · repeat rate by first-order experience · 90-day repeat rate by acquisition quarter · segment table |
| Leakage & Promotions | Leakage by root cause · total leakage card · acquisition-coupon table · recommended-actions text box |

Conditional colours use **field-value formatting**: measures in the *Formatting* folder return hex colours. Red always appears with a label or icon, so colour is never the only signal.

## 3. Check the numbers (UAT-07 to UAT-24)

After refreshing, with no slicers applied, the visuals should show these values:

| Visual | Expected |
|---|---|
| Item return rate card | 17.2% |
| Repeat purchase rate card | 42.3% |
| Revenue after refunds card | 7.34 Cr |
| On-time delivery card | 81.8% |
| Return rate, Oct-2024 (hover on the trend line) | 24.0% |
| On-time %, Oct-2024 | 73.1% |
| SwiftShip on-time, period Oct 2024–Jun 2025 (Delivery page) | 63.7% of orders |
| Loomline rows in the brand table | Apparel 40.3%, Footwear 40.0% |
| Pareto: first bar / last cumulative point | Size/Fit issue 36.3% / 100% |
| Repeat rate by first-order experience | Smooth 54.4% · Late only 35.6% · Faulty return 29.5% · Late AND faulty 11.0% |
| 90-day repeat by quarter | Q1-24 42.7% · Q2 42.3% · Q3 43.5% · **Q4 31.9%** · Q1-25 40.1% |
| Coupon table | FESTIVE50: 1,033 customers, repeat 25.1%, return 34.1% |
| Cohort 2024-01, M+1 | 19.6% |
| Total revenue leakage card | ₹12,494,455 (₹1.25 Cr) |

Then fill in **Actual Result** and **Status** for each "To Execute" case in `08_UAT/UAT_Test_Cases.xlsx`. Test row-level security with **Modeling > View as > Apparel Manager** (UAT-24).

## 4. If something doesn't open or render

I generated this project as text and checked it statically: valid JSON, and every table, column and measure that a visual or DAX formula refers to exists in the model. I could not open it in Power BI Desktop, because Desktop doesn't run on a Mac. If you hit a problem:

- **A refresh error naming a file:** the DataFolder path is wrong or has no trailing backslash.
- **A visual shows "Can't display the visual":** click it and check the field wells. Re-adding the same field usually fixes it. Tell me the visual and the error text, and I'll patch the generator (`scripts/10_build_pbip.py`).
- **A conditional colour doesn't show:** select the visual, go to **Format > (Bars or Cell elements) > fx**, choose *Field value* and pick the matching measure from the *Formatting* folder.
- **Desktop refuses to open the project:** send me the error message. The generator rebuilds the whole folder in one command.

## 5. Publish for your portfolio

- **File > Export > PDF** gives a static copy for recruiters.
- **Publish** to the Power BI Service (free account). **Publish to web** then gives a public link, which is safe here because the data is synthetic.
- Take one screenshot per page for the GitHub README and LinkedIn.
- Commit `TrendNest_PBIP/` to GitHub. The `.gitignore` already excludes the local cache and user settings.

## 6. Building it by hand instead (optional practice)

If you'd rather show that you can build it from scratch: load the 5 CSVs with **Get Data > Text/CSV**, recreate the relationships in section 2, and create the Date table and `Cohort Offset` with these formulas:

```DAX
Date =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2024, 1, 1 ), DATE ( 2025, 6, 30 ) ),
    "Year", YEAR ( [Date] ),
    "MonthStart", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 ),
    "Month", FORMAT ( [Date], "MMM-yy" ),
    "MonthKey", YEAR ( [Date] ) * 100 + MONTH ( [Date] ),
    "Quarter", YEAR ( [Date] ) & "-Q" & QUARTER ( [Date] ),
    "Period", IF ( [Date] < DATE ( 2024, 10, 1 ), "1. Jan-Sep 2024", "2. Oct 2024-Jun 2025" )
)
```

```DAX
Cohort Offset = SELECTCOLUMNS ( GENERATESERIES ( 1, 6, 1 ), "MonthNumber", [Value] )
```

Then paste the measures from `DAX_Measures.dax`. The full, current set of measures and calculated columns is in `TrendNest_PBIP/TrendNest.SemanticModel/model.bim` (search for `"measures"`).
