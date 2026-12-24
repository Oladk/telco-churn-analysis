"""Case 2: the CRM team can call 500 customers a month. Who first?

Protocol, fixed before looking at the test set:
  1. Hide 20% of customers (the test set). It is used once, at the end.
  2. On the other 80%, compare three ways to pick the calls by 5-fold
     cross-validation repeated 3 times: the simple rule from case 1,
     a logistic regression, and XGBoost.
  3. Keep the logistic regression unless XGBoost catches more leavers
     in the calls with a 95% interval above zero (rule 7: keep it simple).
  4. Refit the chosen model on the 80% and score the hidden 20% once.
  5. Ask why: what the model adds to the rule, why it stops there,
     and what each score is made of.

Every number in the case note comes from this script.

Run from the repository root:
    python case_02_who_to_call_first/score.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xgboost as xgb
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, train_test_split
from sklearn.preprocessing import SplineTransformer, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
CASE = ROOT / "case_02_who_to_call_first"
FIG = CASE / "figures"
TAB = CASE / "tables"
for folder in (FIG, TAB):
    folder.mkdir(exist_ok=True)

RED, GREY, GREEN = "#C8323F", "#B8BEC6", "#2A9D8F"
PROTECTION = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport"]
CALLS = 500
SEED = 42


# 1. Data ---------------------------------------------------------------------

df = pd.read_csv(ROOT / "data" / "raw" / "telco_churn_brut.csv")
# The 11 blank TotalCharges are customers who joined this month (see case 1).
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
y = (df["Churn"] == "Yes").astype(int).to_numpy()
bill = df["MonthlyCharges"].to_numpy()
CALL_SHARE = CALLS / len(df)  # 500 calls for 7,043 customers: about 7.1%

# Model inputs: every column the operator knows, except TotalCharges,
# which is close to tenure x monthly bill and adds nothing but noise.
text_columns = [c for c in df.columns
                if not pd.api.types.is_numeric_dtype(df[c])
                and c not in ("customerID", "Churn", "TotalCharges")]
X = pd.get_dummies(df[text_columns], drop_first=True).astype(float)
for column in ["tenure", "MonthlyCharges", "SeniorCitizen"]:
    X[column] = df[column].astype(float)

# Which original column each model input comes from, to explain scores in plain words.
source_column = {c: next((t for t in text_columns if c.startswith(t + "_")), c) for c in X.columns}

# The case 1 rule: month-to-month fiber, first year, no protection option.
rule = ((df["Contract"] == "Month-to-month") & (df["InternetService"] == "Fiber optic")
        & (df["tenure"] <= 12) & (df[PROTECTION] == "No").all(axis=1)).to_numpy()
print(f"Customers: {len(df)}, churn {y.mean():.1%}, calls {CALLS} ({CALL_SHARE:.1%} of the base)")
print(f"Case 1 rule: {rule.sum()} customers, {y[rule].mean():.1%} left")


# 2. Models and the rule as scores ---------------------------------------------

def fit_logistic(Xa, ya):
    scaler = StandardScaler().fit(Xa)
    model = LogisticRegression(max_iter=3000).fit(scaler.transform(Xa), ya)
    return scaler, model


def score_logistic(fitted, Xb):
    scaler, model = fitted
    return model.predict_proba(scaler.transform(Xb))[:, 1]


CURVES = ["tenure", "MonthlyCharges"]


def logistic_with_curves(Xa, ya, Xb):
    """Logistic regression where tenure and the bill may follow a curve, not a straight line."""
    curve = SplineTransformer(n_knots=5).fit(Xa[CURVES])
    wide = [np.hstack([part.drop(columns=CURVES).to_numpy(), curve.transform(part[CURVES])]) for part in (Xa, Xb)]
    return score_logistic(fit_logistic(wide[0], ya), wide[1])


def fit_xgboost(Xa, ya):
    # Fixed, modest settings: shallow trees, slow learning. No tuning on the test set.
    return xgb.XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.03,
                             subsample=0.8, colsample_bytree=0.8, random_state=SEED).fit(Xa, ya)


def score_xgboost(model, Xb):
    return model.predict_proba(Xb)[:, 1]


def rule_score(rows):
    # Rule members first; ties are broken by the bill, so the rule also fills exactly the calls.
    return rule[rows] * 1000 + bill[rows] / 1000


def top(score, share=CALL_SHARE):
    k = int(round(share * len(score)))
    return np.argsort(-score, kind="stable")[:k]


def caught(score, yy, share=CALL_SHARE):
    """Share of leavers among the customers called."""
    return yy[top(score, share)].mean()


def wilson(hits, n, z=1.96):
    p = hits / n
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return centre - half, centre + half


# 3. Hide the test set, compare on the rest ------------------------------------

rows = np.arange(len(df))
work, test = train_test_split(rows, test_size=0.2, stratify=y, random_state=SEED)
Xw, yw = X.iloc[work], y[work]

cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=SEED)
results = []
for fold, (a, b) in enumerate(cv.split(Xw, yw)):
    p_lr = score_logistic(fit_logistic(Xw.iloc[a], yw[a]), Xw.iloc[b])
    p_xg = score_xgboost(fit_xgboost(Xw.iloc[a], yw[a]), Xw.iloc[b])
    p_curves = logistic_with_curves(Xw.iloc[a], yw[a], Xw.iloc[b])
    p_rule = rule_score(work[b])
    results.append({
        "fold": fold,
        "auc_logistic": roc_auc_score(yw[b], p_lr),
        "auc_xgboost": roc_auc_score(yw[b], p_xg),
        "caught_rule": caught(p_rule, yw[b]),
        "caught_logistic": caught(p_lr, yw[b]),
        "caught_xgboost": caught(p_xg, yw[b]),
        "caught_logistic_curves": caught(p_curves, yw[b]),
        "caught_logistic_by_revenue": caught(p_lr * bill[work[b]], yw[b]),
    })
cv_table = pd.DataFrame(results)
cv_table.to_csv(TAB / "cross_validation.csv", index=False)

summary = cv_table.drop(columns="fold").agg(["mean", "std"]).T
print("\nCross-validation on 80% of customers (15 folds):")
print(summary.round(3).to_string())

# Decision rule: XGBoost only if it catches more leavers with an interval above zero.
gain = cv_table["caught_xgboost"] - cv_table["caught_logistic"]
boot = np.random.default_rng(SEED)
boot_means = [boot.choice(gain, len(gain)).mean() for _ in range(5000)]
gain_low, gain_high = np.percentile(boot_means, [2.5, 97.5])
use_xgboost = gain_low > 0
chosen = "XGBoost" if use_xgboost else "logistic regression"
print(f"XGBoost minus logistic, share of leavers in the calls: {gain.mean():+.1%} "
      f"(95% interval {gain_low:+.1%} to {gain_high:+.1%}) -> keep {chosen}")

# Check added after the first version: the 15 rounds share customers, so the interval above is
# too narrow. Corrected interval (Nadeau and Bengio): the variance is raised by test size / train size.
def corrected_interval(difference):
    n = len(difference)
    half = stats.t.ppf(0.975, n - 1) * np.sqrt(difference.var(ddof=1) * (1 / n + 0.2 / 0.8))
    return difference.mean(), difference.mean() - half, difference.mean() + half


checks = pd.DataFrame(
    [("XGBoost minus logistic regression", *corrected_interval(gain)),
     ("Logistic regression with curves minus XGBoost", *corrected_interval(cv_table["caught_logistic_curves"] - cv_table["caught_xgboost"]))],
    columns=["comparison", "difference", "ci_low", "ci_high"])
checks.to_csv(TAB / "model_choice_check.csv", index=False)
print("\nCorrected intervals, share of leavers in the calls:")
print(checks.round(3).to_string(index=False), "| with curves:", round(cv_table["caught_logistic_curves"].mean(), 3))

gain_rule = cv_table["caught_logistic"] - cv_table["caught_rule"]
print(f"Logistic minus case 1 rule: {gain_rule.mean():+.1%} "
      f"(worst fold {gain_rule.min():+.1%}, best {gain_rule.max():+.1%})")

fit, score = (fit_xgboost, score_xgboost) if use_xgboost else (fit_logistic, score_logistic)


# 4. One look at the hidden 20% -------------------------------------------------

final = fit(X.iloc[work], y[work])
p_test = score(final, X.iloc[test])
y_test = y[test]
k_test = int(round(CALL_SHARE * len(test)))
test_rows = []
for name, s in [("Random calls", np.random.default_rng(SEED).random(len(test))),
                ("Case 1 rule", rule_score(test)),
                ("XGBoost" if use_xgboost else "Logistic regression", p_test)]:
    hits = int(y_test[top(s)].sum())
    low, high = wilson(hits, k_test)
    test_rows.append({"method": name, "calls": k_test, "leavers_reached": hits,
                      "share_leavers": hits / k_test, "ci_low": low, "ci_high": high})
test_table = pd.DataFrame(test_rows)
test_table.to_csv(TAB / "test_result.csv", index=False)
print(f"\nHidden test set ({len(test)} customers, {k_test} calls), AUC {roc_auc_score(y_test, p_test):.3f}:")
print(test_table.round(3).to_string(index=False))


# 5. A score for every customer, never from a model that saw them ----------------

def contributions(fitted, Xb):
    """Each input's push on the score (log-odds), from the model that gave the score."""
    if use_xgboost:
        return fitted.get_booster().predict(xgb.DMatrix(Xb), pred_contribs=True)[:, :-1]
    scaler, model = fitted
    return scaler.transform(Xb) * model.coef_[0]


oof = np.zeros(len(df))
contrib = np.zeros(X.shape)
for a, b in StratifiedKFold(5, shuffle=True, random_state=SEED).split(X, y):
    fitted = fit(X.iloc[a], y[a])
    oof[b] = score(fitted, X.iloc[b])
    contrib[b] = contributions(fitted, X.iloc[b])  # reasons and score come from the same model
order = np.argsort(-oof, kind="stable")
calls = order[:CALLS]
print(f"\nWhole base, out-of-fold scores: AUC {roc_auc_score(y, oof):.3f}")
print(f"Top {CALLS}: {y[calls].mean():.1%} left ({y[calls].sum()}), "
      f"rule: {y[rule].mean():.1%} ({y[rule].sum()} of {rule.sum()})")

# Calibration: does a score of 0.6 mean 6 in 10 leave?
decile = pd.qcut(oof, 10, labels=False)
calibration = (pd.DataFrame({"decile": decile + 1, "score": oof, "left": y})
               .groupby("decile").agg(mean_score=("score", "mean"), share_left=("left", "mean"),
                                      customers=("left", "size")).reset_index())
calibration.to_csv(TAB / "calibration.csv", index=False)
print(f"Expected leavers in the {CALLS} calls from the scores: {oof[calls].sum():.0f}, actual {y[calls].sum()}")

# How many calls are worth making: each extra block of 250 calls, share of leavers.
capacity = []
for k in range(250, 3001, 250):
    block = order[k - 250:k]
    capacity.append({"calls": k, "leavers_reached": int(y[order[:k]].sum()),
                     "share_leavers_all_calls": y[order[:k]].mean(),
                     "share_leavers_last_250": y[block].mean(),
                     "share_of_all_leavers": y[order[:k]].sum() / y.sum()})
capacity = pd.DataFrame(capacity)
capacity.to_csv(TAB / "capacity_curve.csv", index=False)
print("\nCalls and leavers reached:")
print(capacity.round(3).to_string(index=False))


# The curve above counts customers who have already left. In real use the team calls active customers.
# Their expected share of leavers is the mean score (the score is well calibrated, see the deciles).
active = np.where(y == 0)[0]
active_order = active[np.argsort(-oof[active], kind="stable")]
blocks = []
for k in range(250, 2001, 250):
    block = active_order[k - 250:k]
    blocks.append({"calls": k, "expected_leavers_last_250": oof[block].mean(),
                   "expected_leavers_all_calls": oof[active_order[:k]].mean(), "mean_bill": bill[block].mean()})
blocks = pd.DataFrame(blocks)
blocks.to_csv(TAB / "capacity_curve_active.csv", index=False)
print("\nActive customers only, expected share of leavers:")
print(blocks.round(3).to_string(index=False))

# What a call may cost at most: chance of leaving x share of leavers the call keeps x 12 months of bill.
# This is revenue, not margin. The share kept is unknown before the test.
value = pd.DataFrame([{"calls": f"{a + 1} to {b}", "expected_leavers": oof[active_order[a:b]].mean(),
                       **{f"max_cost_usd_if_{int(kept_share * 100)}pct_kept":
                          (oof[active_order[a:b]] * bill[active_order[a:b]]).mean() * 12 * kept_share for kept_share in (0.05, 0.10, 0.20)}}
                      for a, b in ((0, 500), (500, 750), (750, 1000), (1250, 1500))])
value.to_csv(TAB / "call_value.csv", index=False)
print(value.round(2).to_string(index=False))


# The smallest effect a test can see (80% power, 5% level), for several designs.
def smallest_effect(p, called, not_called):
    h = (stats.norm.ppf(0.975) + stats.norm.ppf(0.8)) * np.sqrt(1 / called + 1 / not_called)
    return p - np.sin(np.arcsin(np.sqrt(p)) - h / 2) ** 2


rule_active = np.where(rule & (y == 0))[0]
base_625 = oof[active_order[:625]].mean()
half = len(rule_active) // 2
power = pd.DataFrame([
    ("Case 1 group alone, half and half", len(rule_active) - half, half, smallest_effect(oof[rule_active].mean(), len(rule_active) - half, half)),
    ("Case 2 list, 500 called and 125 not", 500, 125, smallest_effect(base_625, 500, 125)),
    ("Case 2 list, three months added", 1500, 375, smallest_effect(base_625, 1500, 375)),
], columns=["design", "called", "not_called", "smallest_effect"])
power.to_csv(TAB / "test_size.csv", index=False)
print(power.round(3).to_string(index=False))
print(f"Active customers of the case 1 group: {len(rule_active)}, in the 625: {np.isin(rule_active, active_order[:625]).sum()}")


# 6. Why? ------------------------------------------------------------------------

why = []

# Why 1: what does the model change in the rule's list?
kept = np.intersect1d(calls, np.where(rule)[0])
dropped = np.setdiff1d(np.where(rule)[0], calls)
added = np.setdiff1d(calls, np.where(rule)[0])
swap = pd.DataFrame([
    {"group": "In the rule and in the model's calls", "customers": len(kept), "share_left": y[kept].mean()},
    {"group": "In the rule, dropped by the model", "customers": len(dropped), "share_left": y[dropped].mean()},
    {"group": "Added by the model, outside the rule", "customers": len(added), "share_left": y[added].mean()},
])
swap.to_csv(TAB / "model_vs_rule.csv", index=False)
print("\nWhy 1. The model against the rule:")
print(swap.round(3).to_string(index=False))

added_df, dropped_df = df.iloc[added], df.iloc[dropped]
profile = pd.DataFrame({
    "added by the model": [
        (added_df["Contract"] == "Month-to-month").mean(), (added_df["InternetService"] == "Fiber optic").mean(),
        (added_df["tenure"] <= 12).mean(), added_df["tenure"].median(), (added_df["PaymentMethod"] == "Electronic check").mean(),
        added_df["SeniorCitizen"].mean(), (added_df[PROTECTION] == "Yes").sum(axis=1).mean()],
    "dropped from the rule": [
        (dropped_df["Contract"] == "Month-to-month").mean(), (dropped_df["InternetService"] == "Fiber optic").mean(),
        (dropped_df["tenure"] <= 12).mean(), dropped_df["tenure"].median(), (dropped_df["PaymentMethod"] == "Electronic check").mean(),
        dropped_df["SeniorCitizen"].mean(), (dropped_df[PROTECTION] == "Yes").sum(axis=1).mean()],
}, index=["month-to-month", "fiber", "first year", "median tenure (months)", "electronic check", "senior", "protection options (mean)"])
print(profile.round(2).to_string())
for name in profile.index:
    why.append({"question": "Who the model adds and drops", "measure": name,
                "added": profile.loc[name, "added by the model"], "dropped": profile.loc[name, "dropped from the rule"]})

# The model adds customers who have one option. Which option? Among month-to-month
# fiber customers in their first year, churn by the single option they hold.
mtm_fiber_y1 = ((df["Contract"] == "Month-to-month") & (df["InternetService"] == "Fiber optic")
                & (df["tenure"] <= 12)).to_numpy()
n_options = (df[PROTECTION] == "Yes").sum(axis=1).to_numpy()
single = {"no option": mtm_fiber_y1 & (n_options == 0)}
for option in PROTECTION:
    single[option] = mtm_fiber_y1 & (n_options == 1) & (df[option] == "Yes").to_numpy()
print("\nMonth-to-month fiber, first year, by the only option held:")
for name, mask in single.items():
    print(f"  {name}: {mask.sum()} customers, {y[mask].mean():.1%} left")
    why.append({"question": "Which option protects (MTM fiber, year 1)", "measure": name,
                "customers": int(mask.sum()), "share_left": y[mask].mean()})
weak_only = ((df[["OnlineSecurity", "TechSupport"]] != "Yes").all(axis=1)).to_numpy()
share_weak = weak_only[added].mean()
print(f"  Added by the model with neither security nor tech support: {share_weak:.0%}")
why.append({"question": "Which option protects (MTM fiber, year 1)",
            "measure": "added by the model, without security or tech support", "value": share_weak})

# Within the rule, who leaves? Tenure in months and payment method.
rule_df = df[rule].assign(left=y[rule])
by_month = rule_df.assign(first_months=np.where(rule_df["tenure"] <= 3, "1-3 months", "4-12 months"))
print(by_month.groupby("first_months")["left"].agg(["size", "mean"]).round(3).to_string())
echeck = rule_df.groupby(rule_df["PaymentMethod"] == "Electronic check")["left"].agg(["size", "mean"])
print(echeck.round(3).to_string())
for label, part in by_month.groupby("first_months"):
    why.append({"question": "Rule members who leave", "measure": f"tenure {label}",
                "customers": len(part), "share_left": part["left"].mean()})
for paid_echeck, part in rule_df.groupby(rule_df["PaymentMethod"] == "Electronic check"):
    why.append({"question": "Rule members who leave", "measure": "electronic check" if paid_echeck else "other payment",
                "customers": len(part), "share_left": part["left"].mean()})

# Why 2: why does it stop at about 8 in 10? Can the data tell leavers from stayers
# among customers who look alike? AUC inside the rule and inside the calls.
auc_rule = roc_auc_score(y[rule], oof[rule])
auc_calls = roc_auc_score(y[calls], oof[calls])
print(f"\nWhy 2. AUC inside the rule group: {auc_rule:.2f}; inside the {CALLS} calls: {auc_calls:.2f} (0.50 = coin toss)")
why.append({"question": "Separating leavers from look-alikes", "measure": "AUC inside the rule group", "value": auc_rule})
why.append({"question": "Separating leavers from look-alikes", "measure": "AUC inside the calls", "value": auc_calls})

stayers = df.iloc[calls][y[calls] == 0]
leavers = df.iloc[calls][y[calls] == 1]
lookalike = pd.DataFrame({
    "leavers called": [(leavers["Contract"] == "Month-to-month").mean(), (leavers["InternetService"] == "Fiber optic").mean(),
                       leavers["tenure"].median(), leavers["MonthlyCharges"].median(),
                       (leavers["PaymentMethod"] == "Electronic check").mean()],
    "stayers called": [(stayers["Contract"] == "Month-to-month").mean(), (stayers["InternetService"] == "Fiber optic").mean(),
                       stayers["tenure"].median(), stayers["MonthlyCharges"].median(),
                       (stayers["PaymentMethod"] == "Electronic check").mean()],
}, index=["month-to-month", "fiber", "median tenure (months)", "median bill (USD)", "electronic check"])
print(lookalike.round(2).to_string())
for name in lookalike.index:
    why.append({"question": "Leavers and stayers among the calls", "measure": name,
                "leavers": lookalike.loc[name, "leavers called"], "stayers": lookalike.loc[name, "stayers called"]})

# Why 3: ranking by revenue at risk instead of by risk.
by_revenue = np.argsort(-(oof * bill), kind="stable")[:CALLS]
rev = {"by risk": (y[calls].mean(), bill[calls][y[calls] == 1].sum(), bill[calls].mean()),
       "by revenue at risk": (y[by_revenue].mean(), bill[by_revenue][y[by_revenue] == 1].sum(), bill[by_revenue].mean())}
print("\nWhy 3. Order of the calls:")
for name, (share, revenue, mean_bill) in rev.items():
    print(f"  {name}: {share:.1%} leavers, monthly revenue of the leavers reached {revenue:,.0f} USD, mean bill {mean_bill:.0f} USD")
    why.append({"question": "Order of the calls", "measure": name, "share_left": share,
                "monthly_revenue_of_leavers_reached": revenue, "mean_bill": mean_bill})

pd.DataFrame(why).to_csv(TAB / "why_checks.csv", index=False)


# 7. What each score is made of ---------------------------------------------------

# One-hot inputs are added back to their original column: "contract", not "Contract_Two year".
contrib = pd.DataFrame(contrib, columns=X.columns).T.groupby(source_column).sum().T

plain = {
    "Contract": "contract", "tenure": "months with us", "InternetService": "internet",
    "MonthlyCharges": "monthly bill", "PaymentMethod": "payment", "TechSupport": "tech support",
    "OnlineSecurity": "online security", "OnlineBackup": "online backup", "DeviceProtection": "device protection",
    "StreamingTV": "streaming TV", "StreamingMovies": "streaming movies", "PaperlessBilling": "paperless billing",
    "MultipleLines": "multiple lines", "PhoneService": "phone service", "SeniorCitizen": "senior",
    "Partner": "partner", "Dependents": "dependents", "gender": "gender",
}


def reason(column, row):
    value = df.loc[row, column]
    if column == "tenure":
        return f"{value} month with us" if value == 1 else f"{value} months with us"
    if column == "MonthlyCharges":
        return f"bill {value:.0f} USD"
    if column == "SeniorCitizen":
        return "senior" if value == 1 else "not senior"
    return f"{plain[column]}: {value}"


weight = contrib.abs().mean().sort_values(ascending=False)
weight = (weight / weight.sum()).rename("share_of_score").reset_index().rename(columns={"index": "input"})
weight["input"] = weight["input"].map(plain)
weight.to_csv(TAB / "score_ingredients.csv", index=False)
print("\nWhat moves the score most (share of the average push):")
print(weight.head(8).round(3).to_string(index=False))

call_list = df.loc[calls, ["customerID", "tenure", "Contract", "InternetService", "MonthlyCharges", "PaymentMethod"]].copy()
call_list.insert(0, "call_order", np.arange(1, CALLS + 1))
call_list.insert(2, "risk_score", oof[calls].round(2))
call_list["top_3_reasons"] = [
    "; ".join(reason(c, r) for c in contrib.loc[r].sort_values(ascending=False).index[:3]) for r in calls]
call_list["has_security_or_support"] = np.where(
    (df.loc[calls, ["OnlineSecurity", "TechSupport"]] == "Yes").any(axis=1), "yes", "no")
call_list["left_in_snapshot"] = np.where(y[calls] == 1, "yes", "no")
print(f"Calls without security or tech support: {(call_list['has_security_or_support'] == 'no').mean():.0%}")
call_list.to_csv(TAB / "call_list_500.csv", index=False)
print(call_list.head(3).to_string(index=False))


# 8. Figures ---------------------------------------------------------------------

def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(False)


# Figure 1: calls made and leavers reached.
k_grid = np.arange(0, 3001, 25)
random_line = k_grid * y.mean()
model_line = [y[order[:k]].sum() for k in k_grid]
rule_order = np.argsort(-rule_score(rows), kind="stable")
rule_line = [y[rule_order[:k]].sum() for k in k_grid]
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.plot(k_grid, random_line, color=GREY, lw=2, label="Random calls")
ax.plot(k_grid, rule_line, color=GREY, lw=2, ls="--", label="Case 1 rule, then by bill")
ax.plot(k_grid, model_line, color=GREEN, lw=2.5, label=f"Score ({chosen})")
ax.axvline(CALLS, color=RED, lw=1)
ax.text(CALLS + 30, 40, f"{CALLS} calls:\n{y[calls].sum()} leavers reached", color=RED, fontsize=9)
ax.set_xlabel("Customers called, from highest score down")
ax.set_ylabel("Leavers reached")
ax.set_title("The score finds leavers fast, then each extra call finds fewer", fontsize=11, loc="left")
ax.legend(frameon=False, loc="lower right")
style(ax)
fig.tight_layout()
fig.savefig(FIG / "01_calls_and_leavers_reached.png", dpi=150)
plt.close(fig)

# Figure 2: the model keeps part of the rule, drops part, adds new customers.
fig, ax = plt.subplots(figsize=(8, 3.6))
labels = [f"{g}\n({n} customers)" for g, n in zip(swap["group"], swap["customers"])]
colors = [GREEN, GREY, GREEN]
ax.barh(labels[::-1], swap["share_left"][::-1] * 100, color=colors[::-1])
for i, v in enumerate(swap["share_left"][::-1] * 100):
    ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=10)
ax.set_xlim(0, 100)
ax.set_xlabel("Share who left")
ax.set_title("The score keeps the riskiest part of the rule and swaps the rest", fontsize=11, loc="left")
style(ax)
fig.tight_layout()
fig.savefig(FIG / "02_model_against_rule.png", dpi=150)
plt.close(fig)

# Figure 3: calibration.
fig, ax = plt.subplots(figsize=(5.6, 5))
ax.plot([0, 1], [0, 1], color=GREY, lw=1, ls="--")
ax.plot(calibration["mean_score"], calibration["share_left"], color=GREEN, marker="o", lw=2)
ax.set_xlabel("Mean score of the group")
ax.set_ylabel("Share who actually left")
ax.set_title("A score of 0.6 means about 6 in 10 leave", fontsize=11, loc="left")
style(ax)
fig.tight_layout()
fig.savefig(FIG / "03_score_means_what_it_says.png", dpi=150)
plt.close(fig)

# Figure 4: what moves the score.
top_inputs = weight.head(8).iloc[::-1]
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(top_inputs["input"], top_inputs["share_of_score"] * 100,
        color=[GREEN if i >= len(top_inputs) - 3 else GREY for i in range(len(top_inputs))])
for i, v in enumerate(top_inputs["share_of_score"] * 100):
    ax.text(v + 0.5, i, f"{v:.0f}%", va="center", fontsize=9)
ax.set_xlabel("Share of the average push on the score")
ax.set_title("Months with us, contract and internet type make most of the score", fontsize=11, loc="left")
style(ax)
fig.tight_layout()
fig.savefig(FIG / "04_what_moves_the_score.png", dpi=150)
plt.close(fig)

print("\nDone: tables in", TAB.relative_to(ROOT), "and figures in", FIG.relative_to(ROOT))
