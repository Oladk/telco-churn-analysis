# Retention: where to act first

**To:** Marketing Director · **From:** Ronald Oladé Dossou-Kohi, data analyst · **Data:** IBM Telco sample, 7,043 customers, one snapshot

**In one line:** put this quarter's retention budget on month-to-month fiber customers. They are 2,128 customers, 30% of the base, and 62% of all departures.

## Three findings

1. **The contract is the main dividing line.** 42.7% of month-to-month customers left (3,875 customers), against 11.3% on one-year contracts and 2.8% on two-year contracts. 89% of all departures are month-to-month customers.
2. **The first year is the risk window.** 47.4% of customers in their first 12 months left, against 9.5% after four years. It holds inside month-to-month contracts too: 51.4% in the first year, 26.0% after four years. 56% of all departures are customers in their first year.
3. **Fiber and electronic check go with more departures, even at equal contract.** Fiber customers leave at 41.9% overall. Among month-to-month customers, 54.6% of fiber customers left against 32.2% for DSL. Electronic check payers leave at 45.3%; among month-to-month customers, 53.7% against 32% to 34% for the other payment methods.

![Three groups hold 30% of customers and 62% of departures](figures/05_priority_groups.png)

## The three groups to treat

| Group | Customers | Churn rate | Departures | Share of all departures |
|---|---:|---:|---:|---:|
| 1. Highest risk: month-to-month fiber, first year, electronic check, no protection or support option | 377 | 74.5% | 281 | 15% |
| 2. Other month-to-month fiber customers in their first year | 539 | 67.2% | 362 | 19% |
| 3. Month-to-month fiber customers after their first year | 1,212 | 42.8% | 519 | 28% |
| **Total** | **2,128** | **54.6%** | **1,162** | **62%** |

These departures also carry 72% of the monthly revenue lost.

## Three actions, to test before rolling out

1. **Group 1, this month:** call the 377 customers. Offer to switch to automatic payment and include one month of a support option.
2. **Group 2, from the first day:** a first-year follow-up for new fiber customers: a check-in call at month 1, 3 and 6, and a check of service quality.
3. **Group 3, this quarter:** offer a move to a one-year contract with a price advantage. Send the offer to half of the group only, so the effect can be measured against the other half.

Do not spend retention budget on one- and two-year contract customers: 3,168 customers, 6.8% churn.

## Limits

- **One snapshot.** We know who left, not when. Rates cover the whole period in the file, not one quarter.
- **Association, not cause.** Fiber customers may leave because of price, service quality or competition. This data cannot tell which.
- **Sample data.** IBM's public, North American sample, amounts in US dollars. The method carries over to an African operator; the numbers do not.
- **The effect of each action is unknown.** It will be measured by the test in action 3 (case 3 of this series).

*Every number comes from `diagnostic.py`, in this folder.*
