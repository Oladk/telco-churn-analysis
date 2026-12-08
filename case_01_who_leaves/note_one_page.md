# Retention: where to act first

**To:** Marketing Director · **From:** Ronald Oladé Dossou-Kohi, data analyst · **Data:** IBM Telco sample, 7,043 customers, one snapshot

**In one line:** put this quarter's retention budget on month-to-month fiber customers. They are 2,128 customers, 30% of the base, and 62% of all departures.

## Three findings

1. **The contract is the main dividing line.** 42.7% of month-to-month customers left (3,875 customers), against 11.3% on one-year contracts and 2.8% on two-year contracts. 89% of all departures are month-to-month customers.
2. **The first year is the risk window.** 47.4% of customers in their first 12 months left, against 9.5% after four years. It holds inside month-to-month contracts too: 51.4% in the first year, 26.0% after four years. 56% of all departures are customers in their first year.
3. **Fiber and electronic check go with more departures, even at equal contract.** Fiber customers leave at 41.9% overall. Among month-to-month customers, 54.6% of fiber customers left against 32.2% for DSL. Electronic check payers leave at 45.3%; among month-to-month customers, 53.7% against 32% to 34% for the other payment methods. The next section checks what lies behind these gaps.

![Three groups hold 30% of customers and 62% of departures](figures/05_priority_groups.png)

## The three groups to treat

| Group | Customers | Churn rate | Departures | Share of all departures |
|---|---:|---:|---:|---:|
| 1. Highest risk: month-to-month fiber, first year, electronic check, no protection or support option | 377 | 74.5% | 281 | 15% |
| 2. Other month-to-month fiber customers in their first year | 539 | 67.2% | 362 | 19% |
| 3. Month-to-month fiber customers after their first year | 1,212 | 42.8% | 519 | 28% |
| **Total** | **2,128** | **54.6%** | **1,162** | **62%** |

These departures also carry 72% of the monthly revenue lost.

## Why they leave: what the data can and cannot say

- **They leave very early.** 37% of first-year leavers left after one month, 49% within two months, 76% within six. Waiting until month 3 to call is too late.
- **For fiber, the size of the bill is not the reason.** At the same monthly bill (60 to 80 USD), 58.7% of month-to-month fiber customers left against 17.8% for DSL. Among fiber customers, those with the highest bills leave a little less (50% against 63% for the lowest). At equal contract, tenure, options and payment method, fiber still loses 42% against 25% for DSL. The cause sits with the fiber service or with competing offers: this file cannot say which.
- **Protection and support options go with staying, at equal tenure.** Month-to-month fiber customers in their first year leave at 74% with no option, 64% with two. After four years, 13% leave with technical support against 34% without. Customers who choose options may simply be more engaged, so this needs a test.
- **Electronic check is mostly a marker, not a lever.** Electronic check payers are more often on fiber (71% against 41%) and more often seniors (28% against 15%). Overall they leave at 45% against 17% for the other methods. At equal contract, service and tenure, the others would leave at 36%: the gap drops from 28 points to 9. Among month-to-month fiber customers in their first year, it almost disappears (71% against 68%). Mailed check, also paid by hand, does as well as automatic payment.

![Half of first-year leavers go within two months](figures/07_when_first_year_leavers_go.png)

## Four actions, to test before rolling out

1. **Group 1, this month:** call the 377 customers and offer one free month of technical support or online security. Offer automatic payment as a convenience only: the data does not show it keeps customers.
2. **Group 2 and every new fiber customer, from week 2:** a check-in call before the end of the first month, then at month 2 and month 6, with a check of the connection quality.
3. **Group 3, this quarter:** offer a move to a one-year contract with a price advantage. Send the offer to half of the group only, so the effect can be measured against the other half.
4. **Find the fiber cause:** ask the network team for incidents and speed tests per fiber customer, and add one reason-for-leaving question to the cancellation call.

Do not spend retention budget on one- and two-year contract customers: 3,168 customers, 6.8% churn.

## Limits

- **One snapshot.** We know who left and how many months they stayed, not the calendar date. Rates cover the whole period in the file, not one quarter.
- **Association, not cause.** The checks above rule out some explanations (the bill, the payment method alone) but cannot prove the others.
- **Sample data.** IBM's public, North American sample, amounts in US dollars. The method carries over to an African operator; the numbers do not.
- **The effect of each action is unknown.** It will be measured by tests, starting with action 3 (case 3 of this series).

*Every number comes from `diagnostic.py`, in this folder.*
