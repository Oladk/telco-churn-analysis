# Case 1: who leaves, and where to act first

*Retention series on the IBM Telco data. One dataset, several business questions. Case 1 describes; case 2 ranks the customers to call; case 3 measures what an action changes.*

**Short on time?** Read the [note](note_one_page.md). It takes three minutes.

## The brief

**Who asks:** the marketing director of a telecom operator.

**What he says:** "Our churn is 26.5%. I cannot treat everyone. Where should I act first?"

**The decision he has to make:** which customer groups get this quarter's retention budget.

**What he receives:**
1. A short note: three findings, why these customers leave, three groups with their size, four actions, the limits.
2. A one-page Power BI dashboard: churn by contract, tenure, internet service and payment method, with the number of customers behind each rate.

**It worked if** he can read the note in three minutes and name the three groups to treat, with their size and the first action for each.

**What this case does not claim:** the effect of a retention action. That is case 3.

## Method, in plain words

1. **Check the data.** 7,043 customers, no duplicate ID. 11 customers have no total billed: they all joined this month (0 months of tenure), so their total is set to 0. None of them left.
2. **Cut churn by group**, with the number of customers and a 95% confidence interval for each rate, so a small group cannot look more certain than it is.
3. **Compare at equal profile.** Fiber customers are more often on month-to-month contracts, so fiber is compared with DSL inside each contract type. The same check is done for payment method and tenure.
4. **Size the groups to treat.** Three groups that do not overlap, so their sizes add up. For each: customers, churn rate, departures, share of all departures, monthly revenue lost.
5. **Ask why, and test what the data can test.** When do first-year customers leave? Is fiber churn about the size of the bill? Do protection options go with staying at equal tenure? Is electronic check a cause or a marker of a profile? Each answer compares customers at equal profile: the others are reweighted to the same mix of contract, service and tenure.
6. **Say "goes with", never "causes".** A snapshot cannot show cause. The checks rule out some explanations; they cannot prove the others.

## Results

| | |
|---|---|
| Month-to-month contract | 42.7% churn (n = 3,875), against 2.8% on two-year contracts (n = 1,695) |
| First 12 months | 47.4% churn (n = 2,186), against 9.5% after four years (n = 2,239) |
| Fiber, at equal contract | month-to-month: 54.6% fiber against 32.2% DSL |
| Electronic check | 45.3% churn (n = 2,365); month-to-month: 53.7% against 32% to 34% |
| Three priority groups | 2,128 customers (30% of the base), 62% of departures, 72% of monthly revenue lost |
| Highest-risk group | 377 customers, 74.5% churn |

**Why they leave**

| Question | Answer |
|---|---|
| When do first-year leavers go? | 37% after one month, 49% within two months, 76% within six |
| Is fiber churn about the bill? | No. At the same bill (60 to 80 USD), month-to-month: fiber 58.7%, DSL 17.8%. At equal contract, tenure, options and payment: 42% against 25% |
| Do protection options go with staying? | Yes, at equal tenure. Month-to-month fiber, first year: 74% with no option, 64% with two |
| Is electronic check a lever? | Mostly a marker. Gap of 28 points overall, 9 points at equal contract, service and tenure, 3 points among month-to-month fiber customers in their first year |

![Churn by contract](figures/01_churn_by_contract.png)
![Fiber at equal contract](figures/04_fiber_at_equal_contract.png)
![When first-year leavers go](figures/07_when_first_year_leavers_go.png)
![Fiber at the same bill](figures/08_fiber_at_same_bill.png)

**The Power BI page for the director:**

![Power BI page](figures/06_dashboard.png)

All figures: [`figures/`](figures). All tables: [`tables/`](tables).

## Files

| File | What it is |
|---|---|
| [`note_one_page.md`](note_one_page.md) | The note for the director |
| [`diagnostic.py`](diagnostic.py) | The whole analysis, from the raw file to every number, table and figure |
| [`tables/`](tables) | Churn by group with confidence intervals, comparisons at equal contract, priority groups, the "why" checks |
| [`dashboard/`](dashboard) | The Power BI page for the director (PBIP project) and its customer file |

## Reproduce

```bash
pip install pandas numpy matplotlib
python case_01_who_leaves/diagnostic.py
```

Run it from the repository root. It reads `data/raw/telco_churn_brut.csv` and rewrites `figures/`, `tables/` and `dashboard/telco_customers.csv`. To open the Power BI page, see [`dashboard/`](dashboard).

## Limits

- One snapshot: we know who left and how many months they stayed, not the calendar date.
- Association, not cause.
- Public North American sample data, in US dollars. The method carries over to an African operator; the numbers do not.
