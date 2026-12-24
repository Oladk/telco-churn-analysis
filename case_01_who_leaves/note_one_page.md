# Retention: where to act first

**To:** Marketing Director · **From:** Ronald Oladé Dossou-Kohi, data analyst · **Data:** IBM Telco sample, 7,043 customers, one snapshot

**In one line:** put this quarter's retention budget on month-to-month fiber customers. They are 2,128 customers, 30% of the base, and 62% of all departures.

## Three findings

1. **The contract is the main dividing line.** 42.7% of month-to-month customers left (3,875 customers), against 11.3% on one-year contracts and 2.8% on two-year contracts. 89% of all departures are month-to-month customers.
2. **The first year is the risk window.** 47.4% of customers in their first 12 months left, against 9.5% after four years. It holds inside month-to-month contracts too: 51.4% in the first year, 26.0% after four years. 55% of all departures are customers in their first year.
3. **Fiber and electronic check go with more departures, even at equal contract.** Fiber customers leave at 41.9% overall. Among month-to-month customers, 54.6% of fiber customers left against 32.2% for DSL. Electronic check payers leave at 45.3%; among month-to-month customers, 53.7% against 32% to 34% for the other payment methods. The next section checks what lies behind these gaps.

![Three groups hold 30% of customers and 62% of departures](figures/05_priority_groups.png)

## The three groups to treat

| Group | Customers | Churn rate | Departures | Share of all departures |
|---|---:|---:|---:|---:|
| 1. Highest risk: month-to-month fiber, first year, no protection or support option | 519 | 73.6% | 382 | 20% |
| 2. Month-to-month fiber, first year, with at least one option | 397 | 65.7% | 261 | 14% |
| 3. Month-to-month fiber customers after their first year | 1,212 | 42.8% | 519 | 28% |
| **Total** | **2,128** | **54.6%** | **1,162** | **62%** |

These departures also carry 72% of the monthly revenue lost.

## Why they leave: what the data can and cannot say

- **They leave very early.** Of all first-year leavers, 37% left after one month and 49% within two. Waiting until month 3 to call is too late.
- **For fiber, the service and its price cannot be told apart.** At equal contract, tenure, options and payment method, fiber still loses 42% against 25% for DSL. In this file the bill is set by the package, and for the same package fiber costs about 25 USD more a month. So the gap may come from the fiber service, from that price difference, or from competing offers: this file cannot say which. Among month-to-month fiber customers, a higher bill (more options) does not go with more departures: 50% for the highest bills against 63% for the lowest.
- **Protection and support options go with staying, at equal tenure.** Month-to-month fiber customers in their first year leave at 74% with no option, 64% with two. After four years, 13% leave with technical support against 34% without. Customers who choose options may simply be more engaged, so this needs a test.
- **Electronic check is mostly a marker, not a lever.** Among month-to-month customers, electronic check payers are more often on fiber (71% against 41%) and more often seniors (28% against 15%). Overall they leave at 45% against 17% for the other methods. At equal contract, service, tenure and options, the others would leave at 36.5%: the gap drops from 28 points to 9. Among month-to-month fiber customers in their first year, it almost disappears (71% against 68%). Mailed check, also paid by hand, does as well as automatic payment.

![Half of first-year leavers go within two months](figures/07_when_first_year_leavers_go.png)

## Four actions, to test before rolling out

1. **Group 1, this month:** call active customers with this profile (137 here; the other 382 have already left). Offer one free month of technical support or online security. 131 of these 137 are also in the case 2 list: make one single random draw for both, the one of case 2 (one customer in five is not called). Tested alone, half against half, this group would only show an effect above 23 points. Offer automatic payment as a convenience only: the data does not show it keeps customers.
2. **Group 2 and every new fiber customer, from week 2:** a check-in call before the end of the first month, then at month 2 and month 6, with a check of the connection quality. One customer in five, drawn at random, is not called, to measure the effect.
3. **Group 3, this quarter:** offer a move to a one-year contract with a price advantage. Send it to half of the active customers only (693 here, minus those already in the case 2 list), drawn at random, so the effect can be measured against the other half.
4. **Find the fiber cause:** ask the network team for incidents and speed tests per fiber customer, and add one reason-for-leaving question to the cancellation call (price, quality, competitor offer).

Do not spend retention budget on one- and two-year contract customers: 3,168 customers, 6.8% churn.

## Limits

- **One snapshot, and an unclear window.** IBM describes the departure window as a month in one place and a quarter in another. The rates compare groups. They are not monthly churn rates.
- **Association, not cause.** The checks above rule out some explanations (the bill, the payment method alone) but cannot prove the others.
- **Sample data.** An IBM sample about a fictional company in California, amounts in US dollars. The method carries over to other markets; the numbers do not. In a prepaid market there is no contract to cancel: "leaving" must first be defined, for example 90 days without a top-up.
- **The effect of each action is unknown.** It will be measured by tests, starting with action 3 (case 3 of this series, planned).

*Every number comes from `diagnostic.py`, in this folder.*
