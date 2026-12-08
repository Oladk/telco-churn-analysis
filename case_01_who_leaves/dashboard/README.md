# Power BI page: where to act first

One page, for one reader: the marketing director who has to decide where this quarter's retention budget goes. It is not a general churn dashboard. The CRM team of case 2 will get a different view, built for its own decision.

![Power BI page](../figures/06_dashboard.png)

## How the page reads, top to bottom

1. **Five cards:** the size of the problem (7,043 customers, 26.5% churn, 1,869 departures, 139,131 USD of monthly revenue lost) and the one number that frames the decision: 62.2% of departures sit in groups 1 to 3.
2. **The decision table:** the three groups to treat, plus the next group in line and everyone else, with customers, churn rate, departures, share of departures and monthly revenue lost. The groups do not overlap, so the rows add up to the total.
3. **Four charts, the evidence:** churn by contract, by tenure, by internet service and by payment method. Each title states the finding.

## Reading the colours

Same rule as the other cases of this portfolio: grey for context, red for what goes badly, green for what goes well. Here the rule is computed by a DAX measure (`Color churn`): red when a group's churn rate is above 1.5 times the average (26.5%), green when it is below half of it. Bars carry their value, so there is no axis and no gridline. Hover a bar to see the number of customers and departures behind each rate.

## Open it

1. Run `python case_01_who_leaves/diagnostic.py` from the repository root. It writes `telco_customers.csv` in this folder.
2. Open `telco_retention.pbip` in Power BI Desktop. No Power BI account is needed.
3. The `DataFolder` parameter holds an example path. Replace it with the path of this folder on your machine: Home > Transform data > Edit parameters. Keep the final backslash.
4. Click Refresh.

The report is saved as a Power BI project (PBIP): the model, the measures and the page are text files, so each change shows line by line in Git.

## Model

One table, `customers`, one row per customer, written by `diagnostic.py` from the raw IBM file. Measures:

| Measure | Definition |
|---|---|
| Customers | number of rows |
| Departures | customers who left |
| Churn rate | departures / customers |
| Share of departures | departures of the group / all departures |
| Monthly revenue lost | monthly charges of the customers who left |
| Departures in groups 1 to 3 | share of all departures in the three priority groups |

Every number on the page matches the [one-page note](../note_one_page.md) and the tables of `diagnostic.py`. Checked in Power BI Desktop on 8 December 2026.
