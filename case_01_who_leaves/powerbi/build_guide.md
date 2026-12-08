# Power BI page: build guide

One page, built in Power BI Desktop from `telco_customers.csv` (one row per customer, written by `diagnostic.py`). About half a day.

## 1. Load

Get data > Text/CSV > `telco_customers.csv`. Check the types: `tenure`, `SeniorCitizen`, `churn` as whole numbers, `MonthlyCharges` as decimal, `no_protection` as true/false. Name the table `customers`.

Sort `tenure_band` in the right order: add a column `band_order = VALUE(LEFT(customers[tenure_band], 2))`, then Column tools > Sort by column > `band_order`.

## 2. Measures

```DAX
Customers = COUNTROWS(customers)
Departures = SUM(customers[churn])
Churn rate = DIVIDE([Departures], [Customers])
Overall churn = CALCULATE([Churn rate], ALL(customers))
Share of departures = DIVIDE([Departures], CALCULATE([Departures], ALL(customers)))
Share of customers = DIVIDE([Customers], CALCULATE([Customers], ALL(customers)))
Monthly revenue lost = CALCULATE(SUM(customers[MonthlyCharges]), customers[churn] = 1)
```

Format `Churn rate`, `Overall churn` and both shares as percentages with one decimal.

## 3. Layout (16:9)

| Zone | Visual | Fields |
|---|---|---|
| Top, left to right | 3 cards | `Customers`, `Churn rate`, `Departures` |
| Middle left | Bar chart | `Contract` by `Churn rate` |
| Middle right | Bar chart | `tenure_band` by `Churn rate` |
| Bottom left | Bar chart | `InternetService` by `Churn rate` |
| Bottom middle | Bar chart | `PaymentMethod` by `Churn rate` |
| Bottom right | Table | `priority_group`, `Customers`, `Churn rate`, `Departures`, `Share of departures` |
| Right edge | 2 slicers | `Contract`, `InternetService` |

On every bar chart: data labels on, `Customers` in the tooltip, so each rate shows the number of customers behind it. Add a constant line at `Overall churn` (Analytics pane).

## 4. Style

- Grey bars by default. Red for the worst group of each chart, green for the best.
- No gridlines, no chart borders, no background images.
- Title of each visual written as a finding, for example "Month-to-month customers leave the most", not "Churn by contract".
- A footer text box: "IBM Telco sample, 7,043 customers, one snapshot. Rates go with departures; they do not prove a cause."

## 5. Check before saving

With no filter, the page must show the numbers of the note:

| Where | Expected |
|---|---|
| Card `Churn rate` | 26.5% |
| Month-to-month / Two year | 42.7% / 2.8% |
| 0-12 months | 47.4% |
| Fiber optic | 41.9% |
| Electronic check | 45.3% |
| Priority group 1 | 377 customers, 74.5% |

If one differs, the file or a measure is wrong: fix it before publishing.

Save as `case_01_who_leaves/powerbi/telco_retention.pbix`, and export a PNG of the page to `case_01_who_leaves/figures/06_dashboard.png` for the README.
