# Retention calls: who to call first

**To:** CRM team lead · **From:** Ronald Oladé Dossou-Kohi, data analyst · **Data:** IBM Telco sample, 7,043 customers, one snapshot

**In one line:** call the 500 customers with the highest score, in the order of the list. About 8 in 10 of them are leavers, against 7 in 10 with the simple rule from case 1 and 3 in 10 at random.

## Three findings

1. **The score finds more leavers than the rule, by a clear but modest margin.** Among 500 calls, the score reaches 404 leavers, the case 1 rule 368, random calls about 132. On customers the model never saw during its choice, it reached 80 leavers in 100 calls, against 71 for the rule and 30 at random. In the 15 comparison rounds on the other customers, the score beat the rule every time, by 9 points on average (1 to 19 points).
2. **Calls beyond 500 are still worth making, up to about 1,000.** Calls 501 to 750 still reach 64% leavers, calls 751 to 1,000 reach 58%. After 2,000 calls, fewer than 4 in 10 are leavers.
3. **The score means what it says.** A group scored 0.6 has about 6 in 10 leavers. For the 500 calls, the scores predicted 399 leavers; there were 404. The team can plan its workload and its offers from the scores.

![Leavers reached by number of calls](figures/01_calls_and_leavers_reached.png)

## Why the score does better, and why it stops there

- **It keeps the riskiest part of the rule and swaps the rest.** Of the 519 rule customers, it keeps 293 (84% leave) and drops 226 (61% leave), who are later in their first year (median 6 months). It adds 207 customers outside the rule (77% leave): very new (median 3 months), mostly paying by electronic check (83%), often seniors (41%), and holding one option.
- **Not every option goes with staying.** Among month-to-month fiber customers in their first year, those whose only option is technical support leave at 50%, online security at 52%. Those with only online backup leave at 70%, only device protection at 74%, the same as no option (74%). 88% of the customers the model adds have neither security nor technical support. The groups are small (30 and 48 customers), but it matches case 1: the option to offer is technical support or security, not any option.
- **Electronic check helps choose whom to call, not what to change.** Case 1 showed it is mostly a marker of a profile. A marker is still useful to rank customers: the score uses it, at 7% of its weight.
- **Among the 500 called, leavers and stayers look the same.** Same contract, nearly all on fiber, same bill (81 USD), the same payment methods. Only tenure differs: a median of 1 month for leavers, 3 for stayers. Inside the list, the score barely tells them apart (0.61 on a scale where 0.50 is a coin toss). The file describes the contract, not the customer's experience. Network incidents, calls to support, a drop in usage or a competitor's offer would tell more.

![The score keeps the riskiest part of the rule](figures/02_model_against_rule.png)

## Four actions

1. **This month:** call the 500 customers in the order of [`call_list_500.csv`](tables/call_list_500.csv). Each line gives the score and the three main reasons. 95% of them have neither technical support nor security: offer one free month of it.
2. **If the team can do more:** go to 1,000 calls. Beyond 2,000, fewer than 4 calls in 10 reach a leaver.
3. **Every month:** rerun the score on active customers and check that the predicted number of leavers matches the actual one.
4. **Keep 1 customer in 5 from the list uncalled, drawn at random.** Comparing the two groups is the only way to know whether the calls keep customers. That is case 3.

**The order by revenue, if the goal is money rather than customers:** ranking by score times bill reaches 5.9% more monthly revenue among leavers (34,845 USD against 32,913), but 20 fewer leavers in the 500 calls.

## Limits

- **A score predicts who leaves, not who can be kept.** Some of the highest-risk customers may leave whatever is said. Only the test of action 4 will tell.
- **One snapshot, one month.** The source counts as churners the customers who left within the last month, and records their profile at that time. In real use, the score is computed on active customers from last month's data. The rates compare customers; they are not a monthly forecast.
- **Sample data.** IBM's public, North American sample, amounts in US dollars. The method carries over to an African operator; the numbers do not.
- **The choice of XGBoost over the logistic regression rests on 15 overlapping rounds**, so its margin (2.8 points) is a little less certain than its interval says. Either model would serve the team; the logistic regression stays the reference.
- **The hidden 20% was not entirely unseen.** The XGBoost settings come from a short first exploration on all customers. The settings tried gave almost the same results (AUC 0.858 to 0.860), so the effect on the test is small, but the test is a little less independent than a fully sealed one.

*Every number comes from `score.py`, in this folder.*
