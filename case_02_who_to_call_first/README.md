# Case 2: who to call first

*Retention series on the IBM Telco data. One dataset, several business questions. Case 1 describes; case 2 ranks the customers to call; case 3 (planned) designs the test that will say whether the offer works.*

**Short on time?** Read the [note](note_one_page.md). It takes three minutes.

## The brief

**Who asks:** the CRM team lead of a telecom operator.

**What she says:** "My team can call 500 customers a month. Which 500?"

**The decision she has to make:** the call list for this month, and how many calls are worth making.

**What she receives:**
1. A short note: three findings, why the score does better than a simple rule and why it stops there, four actions, the limits.
2. The call list: 500 customers in order, with their score and the three main reasons behind it.
3. A one-page guide for the agents: [how to read the score](how_to_read_the_score.md).

**It worked if** the team can start calling from line 1 without asking a data person what the score means.

**What this case does not claim:** that the calls keep customers. A score predicts who leaves, not who can be kept. That is case 3 (planned).

## Method, in plain words

1. **Hide 20% of customers** before anything else. They are used once, at the very end, to check the chosen method.
2. **Compare three ways to pick the 500 calls** on the other 80%, in 15 rounds: each round learns on part of the customers and is checked on the rest. The three ways are the simple rule from case 1, a logistic regression and XGBoost.
3. **Set the choice rule in advance:** keep the logistic regression, the simpler model, unless XGBoost reaches more leavers among the calls with a 95% interval above zero. It did (+2.8 points, interval +1.7 to +4.1), so XGBoost was kept, with fixed, modest settings. A later check changes the reading: the first interval was too narrow because the rounds overlap. Corrected, it runs from -0.2 to +5.8 points, so the rule would have kept the logistic regression. With curves for tenure and bill, that model reaches 81.8% leavers against 80.6% for XGBoost: a tie. The published XGBoost list is kept because the hidden customers had already been used. Those settings come from a short first exploration that looked at all customers, the hidden 20% included; the settings tried gave almost the same AUC (0.858 to 0.860), so the test stays a fair check, but not a fully sealed one.
4. **Judge on what the team will live with:** the share of leavers among the calls, not only the AUC. The number of calls comes from the team's capacity (500 of 7,043 customers, 7.1%), not from a threshold tuned on the test set.
5. **Check the score means what it says:** customers grouped by score, predicted against actual share of leavers.
6. **Ask why:** whom the score adds to the rule and whom it drops, which protection option goes with staying, why leavers and stayers in the list look alike, and what changes if calls are ranked by revenue.
7. **Explain each score** with the exact share of each input in it (XGBoost's built-in contributions, the same values SHAP gives for trees), computed by the same model that gave the score. They explain the score; they do not prove a cause.

## Results

| | |
|---|---|
| Leavers among 500 calls | 404 with the score (80.8%), 368 with the case 1 rule, about 133 at random |
| Hidden 20%, 100 calls | 80 leavers with the score (95% interval 71% to 87%), 71 with the rule, 30 at random. AUC 0.846 |
| 15 comparison rounds | score 80.6% leavers, logistic regression 77.7% (81.8% with curves for tenure and bill), rule 71.7%. The score beat the rule in every round |
| Active customers only (the real use) | expected leavers: 63% of the first 500 calls, 46% of calls 501 to 750, 27% of calls 1,251 to 1,500 |
| What a call may cost | if one leaver in ten stays a year, at most 59 USD per call for the first 500, 41 for the next 250, 23 for calls 1,251 to 1,500 (revenue, not margin) |
| Whole file, leavers included | calls 501 to 750: 64% leavers; 751 to 1,000: 58%. This only checks the score: those customers have already left |
| Calibration | 399 leavers predicted in the 500 calls, 404 actual |

**Why**

| Question | Answer |
|---|---|
| What does the score change in the rule's list? | Keeps 293 rule customers (84% leave), drops 226 later in their first year (61%), adds 207 very new customers outside the rule (77%), mostly paying by electronic check and holding one option |
| Does any option go with staying? | Only technical support (50% leave) and online security (52%). Online backup (70%) and device protection (74%) do no better than no option (74%). Month-to-month fiber, first year; small groups |
| Why does it stop at 8 in 10? | Leavers and stayers in the list share the same contract, fiber, bill and payment; only tenure differs (median 1 against 3 months). Inside the list the score separates them barely better than chance (0.61) |
| Rank by revenue instead? | 5.9% more monthly revenue among leavers reached, 20 fewer leavers. A choice of goal, not of method |

![Leavers reached by number of calls](figures/01_calls_and_leavers_reached.png)
![The score against the rule](figures/02_model_against_rule.png)
![Calibration](figures/03_score_means_what_it_says.png)
![What moves the score](figures/04_what_moves_the_score.png)

All tables: [`tables/`](tables).

## What changed from the first version

The [first model of this repository](../archive/first_version/) chose its threshold on the test set and reported results that could not be checked again. Here the test set is hidden first and used once, the choice rule is written before the comparison, the number of calls comes from the team's capacity, and the simple rule from case 1 is the bar to beat.

## Files

| File | What it is |
|---|---|
| [`note_one_page.md`](note_one_page.md) | The note for the CRM team lead |
| [`livrables/`](livrables) | In French: the [deck](livrables/Appels_de_retention_qui_appeler.pdf) ([PowerPoint](livrables/Appels_de_retention_qui_appeler.pptx)) and the [one-page note](livrables/Note_appels_de_retention.pdf), built by [`build_deliverables.py`](build_deliverables.py) |
| [`how_to_read_the_score.md`](how_to_read_the_score.md) | The one-page guide for the agents |
| [`score.py`](score.py) | The whole case, from the raw file to every number, table and figure |
| [`tables/call_list_500.csv`](tables/call_list_500.csv) | The 500 calls, in order, with score and reasons |
| [`tables/`](tables) | Comparison rounds, hidden test result, calls and leavers, calibration, the "why" checks, what moves the score |

## Reproduce

```bash
pip install pandas numpy matplotlib scikit-learn xgboost
python case_02_who_to_call_first/score.py
```

Run it from the repository root. It reads `data/raw/telco_churn_brut.csv` and rewrites `figures/` and `tables/`. It takes about a minute.
