# How to read the score

*For the agents who make the calls. One page.*

## What the score is

A number between 0 and 1 for each customer. It is the chance that this customer leaves, estimated from what we know about them: contract, months with us, internet type, options, bill and payment method.

**0.80 means:** among 100 customers scored around 0.80, about 80 leave. It does not mean this customer will surely leave, and it says nothing about whether a call will keep them.

## How to use the list

1. **Call in the order of the list.** Line 1 has the highest score. Among active customers, expect about 7 future leavers in 10 for the first 250 calls, and between 5 and 6 in 10 for calls 251 to 500.
2. **Read the three reasons before calling.** They tell you what pushes this score up, for example "1 month with us; internet: Fiber optic; contract: Month-to-month". On most lines they are these same three: they make most of the risk. Open the call on the customer's situation, not on the score.
3. **Match the offer to the line.**

| What the line shows | What to offer or ask |
|---|---|
| 1 to 3 months with us | Check the installation and the connection. Ask how the first weeks went |
| Fiber, `has_security_or_support` = no | One free month of technical support or online security |
| Month-to-month contract, after the first year | A one-year contract with a price advantage |
| High bill | Review the package: is the customer paying for options they do not use? |

4. **Never tell the customer they have a score.** The call is a service call.
5. **Write down the answer** to one question: if you were thinking of leaving, why? Price, quality, a competitor's offer, or something else. This is the data the score is missing.

## What the score cannot do

- **It cannot see the customer's experience.** It knows the contract, not the outages, the complaints or a neighbour's better offer. Two customers with the same contract and the same bill get almost the same score, even if one is happy and the other is not.
- **It does not know who can be kept.** Some customers at the top will leave whatever we say. Others lower down might have stayed with one call. Only the test with a group not called will tell (case 3, planned).
- **It ages.** It is recomputed every month on active customers. A score from three months ago is out of date.

## The columns of `call_list_500.csv`

| Column | Meaning |
|---|---|
| `call_order` | 1 = call first |
| `customerID` | The customer |
| `risk_score` | Chance of leaving, 0 to 1 |
| `tenure` | Months with us |
| `Contract`, `InternetService`, `MonthlyCharges`, `PaymentMethod` | The customer's situation |
| `top_3_reasons` | What pushes this customer's score up most |
| `has_security_or_support` | Whether the customer already has online security or technical support, the two options that go with staying |
| `left_in_snapshot` | In this sample only: whether the customer actually left. It lets anyone check the list. A real list would not have it |
