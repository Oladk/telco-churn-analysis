# Telecom customer churn: who leaves, and who to call first

**The answer in five lines**
1. Month-to-month fiber customers are 30% of the base and 62% of departures.
2. Among customers lost in their first year, nearly half left within two months.
3. In this file, 500 calls chosen by a risk score reach 404 leavers, a simple rule 368, random calls about 133. Among customers still active, expect about 63 in 100 for the first 500 calls, then 46.
4. A simple model does as well as a complex one.
5. Nothing here proves that a call keeps a customer. Only a test with a group not called can.

![Three groups hold 30% of customers and 62% of departures](case_01_who_leaves/figures/05_priority_groups.png)

## What to read

| Case | Question | Start here |
|---|---|---|
| [1. Who leaves](case_01_who_leaves/) | Where should the retention budget go? | [Note](case_01_who_leaves/note_one_page.md), [Power BI page](case_01_who_leaves/dashboard/) |
| [2. Who to call first](case_02_who_to_call_first/) | Which 500 customers should the team call? | [Note](case_02_who_to_call_first/note_one_page.md), [guide for agents](case_02_who_to_call_first/how_to_read_the_score.md) |
| 3. Does the offer work? | How to design a test with a control group | Planned |

In French: slides and a one-page note for [case 1](case_01_who_leaves/livrables/) and [case 2](case_02_who_to_call_first/livrables/).

## Limits

- The data is an IBM sample about a fictional company in California: 7,043 customers, one snapshot.
- IBM describes the departure window as a month in one place and a quarter in another. The rates compare groups. They are not monthly churn rates.
- In a prepaid market there is no contract to cancel. "Leaving" must first be defined, for example 90 days without a top-up.

## Run it

```bash
pip install pandas numpy scipy matplotlib scikit-learn xgboost
python case_01_who_leaves/diagnostic.py
python case_02_who_to_call_first/score.py
```

Cases 1 and 2 replace the [first version](archive/first_version/) of this repository, kept for the record.

Ronald Oladé Dossou-Kohi, statistician and economist engineer (ISE).
