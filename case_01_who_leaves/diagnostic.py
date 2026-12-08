"""Case 1: who leaves, and where should marketing act first?

Reads the raw IBM Telco file, checks it, cuts churn by group with a 95%
confidence interval, compares groups at equal contract, and sizes the
three priority groups. Every number in the case note comes from this script.

Run from the repository root:
    python case_01_who_leaves/diagnostic.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CASE = ROOT / "case_01_who_leaves"
FIG = CASE / "figures"
TAB = CASE / "tables"
PBI = CASE / "dashboard"
for folder in (FIG, TAB, PBI):
    folder.mkdir(exist_ok=True)

RED, GREY, GREEN = "#C8323F", "#B8BEC6", "#2A9D8F"
PROTECTION = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport"]


# 1. Load and check the data ------------------------------------------------

df = pd.read_csv(ROOT / "data" / "raw" / "telco_churn_brut.csv")

blank_total = df["TotalCharges"].str.strip() == ""
checks = {
    "rows": len(df),
    "duplicate customer IDs": int(df["customerID"].duplicated().sum()),
    "blank TotalCharges": int(blank_total.sum()),
    "customers with 0 months of tenure": int((df["tenure"] == 0).sum()),
    "blank TotalCharges that are not 0-month customers": int((blank_total & (df["tenure"] != 0)).sum()),
    "churners among 0-month customers": int(((df["tenure"] == 0) & (df["Churn"] == "Yes")).sum()),
}
for name, value in checks.items():
    print(f"{name}: {value}")

# The 11 blank TotalCharges are customers who joined this month: nothing billed yet.
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
df["churn"] = (df["Churn"] == "Yes").astype(int)
df["tenure_band"] = pd.cut(
    df["tenure"], bins=[-1, 12, 24, 48, 72],
    labels=["0-12 months", "13-24 months", "25-48 months", "49-72 months"],
)
df["no_protection"] = (df[PROTECTION] == "No").all(axis=1)
df["payment"] = df["PaymentMethod"].str.replace(" (automatic)", " (auto)", regex=False)


# 2. Churn by group, with a 95% confidence interval -------------------------

def wilson(churners, n, z=1.96):
    """95% Wilson interval for a rate: stays sensible for small groups."""
    p = churners / n
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return centre - half, centre + half


def churn_table(data, column):
    out = data.groupby(column, observed=True)["churn"].agg(customers="size", churners="sum").reset_index()
    out["churn_rate"] = out["churners"] / out["customers"]
    low, high = wilson(out["churners"], out["customers"])
    out["ci_low"], out["ci_high"] = low, high
    out.insert(0, "dimension", column)
    return out.rename(columns={column: "group"})


overall = df["churn"].mean()
print(f"\nOverall churn: {overall:.1%} ({df['churn'].sum()} of {len(df)} customers)")

dimensions = ["Contract", "tenure_band", "InternetService", "payment", "no_protection", "SeniorCitizen"]
by_group = pd.concat([churn_table(df, d) for d in dimensions], ignore_index=True)
by_group.to_csv(TAB / "churn_by_group.csv", index=False, float_format="%.4f")
print(by_group.to_string(index=False, float_format=lambda x: f"{x:.3f}"))


# 3. Compare at equal contract ----------------------------------------------
# Fiber customers are more often on month-to-month contracts. Comparing inside
# each contract type checks that the fiber gap is not just a contract effect.

equal_contract = []
for column in ["InternetService", "payment", "tenure_band"]:
    t = df.groupby(["Contract", column], observed=True)["churn"].agg(customers="size", churn_rate="mean").reset_index()
    t.insert(1, "dimension", column)
    equal_contract.append(t.rename(columns={column: "group"}))
equal_contract = pd.concat(equal_contract, ignore_index=True)
equal_contract.to_csv(TAB / "churn_at_equal_contract.csv", index=False, float_format="%.4f")
print("\nAt equal contract:")
print(equal_contract.to_string(index=False, float_format=lambda x: f"{x:.3f}"))


# 4. The three priority groups ----------------------------------------------
# Built to be mutually exclusive, so their sizes add up.

mtm = df["Contract"] == "Month-to-month"
fiber = df["InternetService"] == "Fiber optic"
first_year = df["tenure"] <= 12
e_check = df["PaymentMethod"] == "Electronic check"

group_1 = mtm & fiber & first_year & e_check & df["no_protection"]
group_2 = mtm & fiber & first_year & ~group_1
group_3 = mtm & fiber & ~first_year

df["priority_group"] = "Other customers"
df.loc[mtm & ~fiber & first_year, "priority_group"] = "Next in line: month-to-month, not fiber, first year"
df.loc[group_3, "priority_group"] = "3. Month-to-month fiber, after first year"
df.loc[group_2, "priority_group"] = "2. Month-to-month fiber, first year, other"
df.loc[group_1, "priority_group"] = "1. Highest risk: month-to-month fiber, first year, e-check, no protection"

all_churners = df["churn"].sum()
monthly_revenue_lost = df.loc[df["churn"] == 1, "MonthlyCharges"].sum()
priority = df.groupby("priority_group")["churn"].agg(customers="size", churners="sum").reset_index()
priority["churn_rate"] = priority["churners"] / priority["customers"]
priority["share_of_customers"] = priority["customers"] / len(df)
priority["share_of_churners"] = priority["churners"] / all_churners
priority["monthly_charges_lost"] = priority["priority_group"].map(
    df[df["churn"] == 1].groupby("priority_group")["MonthlyCharges"].sum()
)
priority["share_of_monthly_charges_lost"] = priority["monthly_charges_lost"] / monthly_revenue_lost
low, high = wilson(priority["churners"], priority["customers"])
priority["ci_low"], priority["ci_high"] = low, high
priority.to_csv(TAB / "priority_groups.csv", index=False, float_format="%.4f")
print("\nPriority groups:")
print(priority.to_string(index=False, float_format=lambda x: f"{x:.3f}"))

top3 = group_1 | group_2 | group_3
print(
    f"\nGroups 1 to 3 together: {top3.sum()} customers ({top3.mean():.1%} of the base), "
    f"{df.loc[top3, 'churn'].sum()} churners ({df.loc[top3, 'churn'].sum() / all_churners:.1%} of all churners), "
    f"churn {df.loc[top3, 'churn'].mean():.1%}"
)
top3_lost = df.loc[top3 & (df["churn"] == 1), "MonthlyCharges"].sum()
print(f"Monthly charges of churners: {monthly_revenue_lost:,.0f} USD, of which groups 1 to 3: {top3_lost / monthly_revenue_lost:.1%}")

# A few shares quoted in the note.
churners = df[df["churn"] == 1]
print(f"Share of churners on month-to-month contracts: {(churners['Contract'] == 'Month-to-month').mean():.1%}")
print(f"Share of churners in their first 12 months: {(churners['tenure'] <= 12).mean():.1%}")
print(f"Customers on 1- or 2-year contracts: {(~mtm).sum()}, churn {df.loc[~mtm, 'churn'].mean():.1%}")


# 5. Figures -----------------------------------------------------------------

def clean_axes(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xticks([])


def bar_chart(table, colours, title, filename, order=None):
    t = table.set_index("group").loc[order] if order else table.set_index("group")
    fig, ax = plt.subplots(figsize=(8, 0.6 * len(t) + 1.4))
    y = np.arange(len(t))[::-1]
    errors = [t["churn_rate"] - t["ci_low"], t["ci_high"] - t["churn_rate"]]
    ax.barh(y, t["churn_rate"], color=colours, height=0.6, xerr=errors, ecolor="#555555", capsize=3)
    for yi, (label, row) in zip(y, t.iterrows()):
        ax.text(row["ci_high"] + 0.01, yi, f"{row['churn_rate']:.1%}  (n = {row['customers']:,})", va="center", fontsize=10)
    ax.axvline(overall, color="#333333", linestyle=":", linewidth=1)
    ax.text(overall, -0.75, f" overall {overall:.1%}", fontsize=9, color="#333333")
    ax.set_yticks(y)
    ax.set_yticklabels(t.index)
    ax.set_xlim(0, max(t["ci_high"]) + 0.25)
    clean_axes(ax)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    fig.text(0.01, 0.01, "Bars: churn rate. Lines: 95% confidence interval. IBM Telco sample, 7,043 customers.", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIG / filename, dpi=150)
    plt.close(fig)


contract = by_group[by_group["dimension"] == "Contract"]
bar_chart(contract, [RED, GREY, GREEN], f"Month-to-month: {contract.set_index('group').loc['Month-to-month', 'churn_rate']:.1%} leave. "
          f"Two-year contract: {contract.set_index('group').loc['Two year', 'churn_rate']:.1%}",
          "01_churn_by_contract.png", ["Month-to-month", "One year", "Two year"])

tenure = by_group[by_group["dimension"] == "tenure_band"]
bar_chart(tenure, [RED, GREY, GREY, GREEN], "Almost half of first-year customers leave",
          "02_churn_by_tenure.png", ["0-12 months", "13-24 months", "25-48 months", "49-72 months"])

payment = by_group[by_group["dimension"] == "payment"]
bar_chart(payment, [RED, GREY, GREY, GREY], "Electronic check payers leave the most",
          "03_churn_by_payment.png",
          ["Electronic check", "Mailed check", "Bank transfer (auto)", "Credit card (auto)"])

# Fiber against DSL inside each contract type.
fig, ax = plt.subplots(figsize=(8, 3.6))
contracts = ["Month-to-month", "One year", "Two year"]
internet = equal_contract[equal_contract["dimension"] == "InternetService"].set_index(["Contract", "group"])
x = np.arange(len(contracts))
for offset, service, colour in [(-0.2, "Fiber optic", RED), (0.2, "DSL", GREY)]:
    rates = [internet.loc[(c, service), "churn_rate"] for c in contracts]
    ax.bar(x + offset, rates, width=0.38, color=colour, label=service)
    for xi, r in zip(x + offset, rates):
        ax.text(xi, r + 0.01, f"{r:.1%}", ha="center", fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels(contracts)
ax.set_yticks([])
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.legend(frameon=False)
ax.set_title("At equal contract, fiber customers still leave more than DSL customers", loc="left", fontsize=12, fontweight="bold")
fig.text(0.01, 0.01, "Churn rate by internet service inside each contract type. IBM Telco sample.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(FIG / "04_fiber_at_equal_contract.png", dpi=150)
plt.close(fig)

# Priority groups: share of the base against share of departures.
p = priority.set_index("priority_group").loc[[
    "1. Highest risk: month-to-month fiber, first year, e-check, no protection",
    "2. Month-to-month fiber, first year, other",
    "3. Month-to-month fiber, after first year",
    "Next in line: month-to-month, not fiber, first year",
    "Other customers",
]]
labels = ["1. Highest risk", "2. MTM fiber, first year", "3. MTM fiber, after year 1", "Next: MTM non-fiber, year 1", "All other customers"]
fig, ax = plt.subplots(figsize=(8, 3.8))
y = np.arange(len(p))[::-1]
ax.barh(y + 0.18, p["share_of_customers"], height=0.34, color=GREY, label="Share of customers")
ax.barh(y - 0.18, p["share_of_churners"], height=0.34, color=[RED, RED, RED, GREY, GREEN], label="Share of departures")
for yi, (_, row) in zip(y, p.iterrows()):
    ax.text(row["share_of_customers"] + 0.005, yi + 0.18, f"{row['share_of_customers']:.0%} of customers", va="center", fontsize=8)
    ax.text(row["share_of_churners"] + 0.005, yi - 0.18, f"{row['share_of_churners']:.0%} of departures, churn {row['churn_rate']:.0%}", va="center", fontsize=8)
ax.set_yticks(y)
ax.set_yticklabels(labels)
ax.set_xlim(0, 0.75)
clean_axes(ax)
ax.set_title("Three groups hold 30% of customers and 62% of departures", loc="left", fontsize=12, fontweight="bold")
fig.text(0.01, 0.01, "Groups are mutually exclusive. MTM = month-to-month contract. IBM Telco sample.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(FIG / "05_priority_groups.png", dpi=150)
plt.close(fig)


# 6. Flat file for the Power BI page -----------------------------------------

# Short labels and sort keys, so the report shows groups in a sensible order.
df["contract_order"] = df["Contract"].map({"Month-to-month": 1, "One year": 2, "Two year": 3})
df["tenure_order"] = df["tenure_band"].cat.codes + 1
df["group_label"] = df["priority_group"].map({
    "1. Highest risk: month-to-month fiber, first year, e-check, no protection": "1. Highest risk: MTM fiber, year 1, e-check, no option",
    "2. Month-to-month fiber, first year, other": "2. Other MTM fiber, year 1",
    "3. Month-to-month fiber, after first year": "3. MTM fiber, after year 1",
    "Next in line: month-to-month, not fiber, first year": "Next: MTM not fiber, year 1",
    "Other customers": "All other customers",
})
df["group_order"] = df["group_label"].str[0].map({"1": 1, "2": 2, "3": 3, "N": 4, "A": 5})

columns = ["customerID", "Contract", "contract_order", "tenure", "tenure_band", "tenure_order",
           "InternetService", "payment", "no_protection", "SeniorCitizen", "MonthlyCharges",
           "priority_group", "group_label", "group_order", "churn"]
export = df[columns].copy()
export["InternetService"] = export["InternetService"].replace({"No": "No internet"})
export.to_csv(PBI / "telco_customers.csv", index=False)
print(f"\nSaved tables in {TAB.relative_to(ROOT)}, figures in {FIG.relative_to(ROOT)}, Power BI file in {PBI.relative_to(ROOT)}")
