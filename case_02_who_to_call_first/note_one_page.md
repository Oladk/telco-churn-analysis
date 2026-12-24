# Retention calls: who to call first

**To:** CRM team lead · **From:** Ronald Oladé Dossou-Kohi, data analyst · **Data:** IBM Telco sample, 7,043 customers, one snapshot

**In one line:** each month, score the active customers and call the 500 highest. In this file, about 8 in 10 of the 500 highest scores are leavers, against 7 in 10 with the simple rule from case 1 and 3 in 10 at random.

## Three findings

1. **The score finds more leavers than the rule, by a clear but modest margin.** Among 500 calls, the score reaches 404 leavers, the case 1 rule 368, random calls about 133. On the 20% of customers set aside, it reached 80 leavers in 100 calls, against 71 for the rule and 30 at random. In the 15 comparison rounds on the other customers, the score beat the rule every time, by 9 points on average (1 to 19 points).
2. **500 calls is about the right number.** The team calls customers who are still active. Among them, the score expects 63% of leavers in the first 500 calls, 46% in calls 501 to 750 and 27% in calls 1,251 to 1,500. A first version of this note said calls were useful up to 1,500: that curve counted customers who had already left.
3. **The score means what it says.** A group scored 0.6 has about 6 in 10 leavers. For the 500 calls, the scores predicted 399 leavers; there were 404. The team can plan its workload and its offers from the scores.

![Leavers reached by number of calls](figures/01_calls_and_leavers_reached.png)

## Why the score does better, and why it stops there

- **It keeps the riskiest part of the rule and swaps the rest.** Of the 519 rule customers, it keeps 293 (84% leave) and drops 226 (61% leave), who are later in their first year (median 6 months). It adds 207 customers outside the rule (77% leave): very new (median 3 months), mostly paying by electronic check (83%), often seniors (41%), and holding one option.
- **Not every option goes with staying.** Among month-to-month fiber customers in their first year, those whose only option is technical support leave at 50%, online security at 52%. Those with only online backup leave at 70%, only device protection at 74%, the same as no option (74%). 88% of the customers the model adds have neither security nor technical support. The groups are small (30 and 48 customers), but it matches case 1: the option to offer is technical support or security, not any option.
- **Electronic check helps choose whom to call, not what to change.** Case 1 showed it is mostly a marker of a profile. A marker is still useful to rank customers: the score uses it, at 7% of its weight.
- **Among the 500 called, leavers and stayers look the same.** Same contract, nearly all on fiber, same bill (81 USD), the same payment methods. Only tenure differs: a median of 1 month for leavers, 3 for stayers. Inside the list, the score barely tells them apart (0.61 on a scale where 0.50 is a coin toss). The file describes the contract, not the customer's experience. Network incidents, calls to support, a drop in usage or a competitor's offer would tell more.

![The score keeps the riskiest part of the rule](figures/02_model_against_rule.png)

## Four actions

1. **Each month:** score the active customers, call the 500 highest in order and offer one free month of technical support or online security (95% of the list has neither). The published list, [`call_list_500.csv`](tables/call_list_500.csv), only checks the score: 404 of its 500 customers have already left. Each line gives the score and the three main reasons.
2. **Beyond 500 calls:** go on only while a call costs less than it brings (table below).
3. **Every month:** rerun the score on active customers and check that the predicted number of leavers matches the actual one.
4. **Extend the list to 625 customers and draw 125 at random who are not called.** Comparing the two groups is the only way to know whether the calls keep customers. This is the only draw: the first group of case 1 is almost entirely in this list. One month shows an effect of 14 points or more, three months added together 8 points. Designing this test is case 3 (planned).

**What a call may cost at most**, in USD, by share of leavers the call would keep for a year (unknown before the test; revenue, not margin):

| Calls | Expected leavers | 5% kept | 10% kept | 20% kept |
|---|---:|---:|---:|---:|
| 1 to 500 | 63% | 29 | 59 | 117 |
| 501 to 750 | 46% | 21 | 41 | 82 |
| 751 to 1,000 | 38% | 17 | 34 | 68 |
| 1,251 to 1,500 | 27% | 12 | 23 | 46 |

**The order by revenue, if the goal is money rather than customers:** ranking by score times bill reaches 5.9% more monthly revenue among leavers (34,845 USD against 32,913), but 20 fewer leavers in the 500 calls.

## Limits

- **A score predicts who leaves, not who can be kept.** Some of the highest-risk customers may leave whatever is said. Only the test of action 4 will tell.
- **One snapshot, and an unclear window.** IBM describes the departure window as a month in one place and a quarter in another. The rates compare groups. They are not monthly churn rates. In real use, the score is computed on active customers from last month's data.
- **Sample data.** An IBM sample about a fictional company in California, amounts in US dollars. The method carries over to other markets; the numbers do not. In a prepaid market there is no contract to cancel: "leaving" must first be defined, for example 90 days without a top-up.
- **A simple model does as well.** The first interval was too narrow because the rounds overlap. Corrected, it runs from -0.2 to +5.8 points, so the rule would have kept the logistic regression. With curves for tenure and bill, that model reaches 81.8% leavers against 80.6% for XGBoost: a tie. The published XGBoost list is kept because the hidden customers had already been used.
- **The hidden 20% was not entirely unseen.** The XGBoost settings come from a short first exploration on all customers. The settings tried gave almost the same results (AUC 0.858 to 0.860), so the effect on the test is small, but the test is a little less independent than a fully sealed one.

*Every number comes from `score.py`, in this folder.*
