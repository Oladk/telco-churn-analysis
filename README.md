# Telco Customer Churn : End-to-End Data Science Project

**Predicting which telecom customers will leave and explaining why, using machine learning and business-first analytics.**

## Case studies on this data

| Case | The question | Delivered |
|---|---|---|
| [1. Who leaves, and where to act first](case_01_who_leaves/) | A marketing director with 26.5% churn: which groups get the retention budget? | [Note for the director](case_01_who_leaves/note_one_page.md) with the why behind each finding, tables with confidence intervals, [Power BI page](case_01_who_leaves/dashboard/) |
| [2. Who to call first](case_02_who_to_call_first/) | A CRM team that can call 500 customers a month: which 500? | [Note for the CRM lead](case_02_who_to_call_first/note_one_page.md), [call list](case_02_who_to_call_first/tables/call_list_500.csv) with the reasons behind each score, [guide for the agents](case_02_who_to_call_first/how_to_read_the_score.md) |
| 3. What an action changes | Did the retention offer reduce churn? | In preparation |

*Short on time? The [note of case 1](case_01_who_leaves/note_one_page.md) takes three minutes.*

*In French: a deck and a one-page PDF note for each case, in [case 1 deliverables](case_01_who_leaves/livrables/) and [case 2 deliverables](case_02_who_to_call_first/livrables/).*

## The business question

In this dataset, 26.5% of the 7,043 customers of a telecom operator left (IBM sample data).
The retention team cannot call everyone. It needs to know who is most likely to leave,
and why, to justify a retention budget in front of a Director.

This project ranks customers by churn risk and explains each score.
The data is a snapshot: it says who left, not when, so the model ranks risk; it does not predict a date.

## Key findings

| Finding | Detail | Business implication |
|---|---|---|
| Contract type dominates | Month-to-month customers churn at 42.7% vs 2.8% for 2-year contracts | Converting MTM → annual is itself a retention intervention |
| The fiber optic paradox | Premium internet customers churn at 41.9% : highest of any segment | Fiber customers leave more even at equal contract; the file cannot say whether it is the service or the price (see case 1) |
| Streaming-only customers | 62.0% churn rate (574 customers), higher than customers with zero add-ons | Streaming alone does not keep customers; support and security add-ons are the ones that go with staying (see case 2) |
| Maximum risk segment | MTM + Fiber + no support add-ons + electronic check + tenure ≤12m = **74.5% churn** (377 customers) | Actionable without ML, these customers can be called tomorrow |
| Best engineered feature | `charge_per_tenure` (monthly cost ÷ relationship duration) ranked #2 in SHAP | Customers who pay a lot before feeling the value are the most volatile |

## Model performance

Figures on the test set (1,409 customers), as saved in [`outputs/models/model_metadata.csv`](outputs/models/model_metadata.csv).

| Model | AUC-ROC | Recall (churners) | Precision | Threshold |
|---|---|---|---|---|
| Dummy baseline | 0.500 | 0% | - | - |
| Logistic Regression | computed in notebook 04, not saved | - | - | 0.50 |
| **XGBoost + SMOTE** | **0.833** | **92.8%** | **41.7%** | **0.11** |

**Why so many alerts?** The threshold maximises the F2-score, which weights recall twice as much as precision.
The assumption behind it: a retention offer costs about $4 and a lost customer about $168 of lifetime value.
These two amounts are assumptions, not data from the operator.

**What to read with care.**
- The threshold was chosen on the test set itself, so the recall above is optimistic.
- 0.11 sits at the lower edge of the thresholds searched (0.10 to 0.89).
- A threshold of 0.11 flags many customers; a real team would set it from its call capacity.

These three points are fixed in [case 2](case_02_who_to_call_first/) of the retention series (separate validation set, threshold set by call capacity, logistic regression saved as the reference).

## Project architecture

```
telco-churn-analysis/
│
├── data/
│   ├── raw
│   │   └──telco_churn_brut.csv         # Original IBM dataset (unmodified)
│   └── processed
│       ├── telco_churn_propre.csv       # After Phase 1 cleaning
│       ├── telco_churn_model_ready.csv  # After Phase 3 feature engineering
│       └── feature_list.txt             # Feature names for SHAP consistency
│
├── notebooks/
│   ├── 01_data_loading.ipynb        # Data ingestion + quality audit
│   ├── 02_eda.ipynb                 # Exploratory data analysis
│   ├── 03_feature_engineering.ipynb # Feature construction + risk score
│   └── 04_modeling.ipynb            # XGBoost + SMOTE + SHAP
│
├── outputs/
│   ├── 01_churn_overview.png
│   ├── 02_churn_by_contract.png
│   ├── 03_churn_by_tenure.png
│   ├── 04_monthly_charges.png
│   ├── 05_fiber_paradox.png
│   ├── 06_addon_stickiness.png
│   ├── 07_payment_method.png
│   ├── 08_life_anchors.png
│   ├── 09_correlation_matrix.png
│   ├── 10_addon_anatomy.png
│   ├── 11_risk_score_validation.png
│   ├── 12_roc_pr_curves.png
│   ├── 13_threshold_optimization.png
│   ├── 14_confusion_matrix.png
│   ├── 15_shap_summary.png
│   ├── 16_shap_waterfall.png
│   └── churn_predictions_prioritized.csv
│
├── outputs/models/
│   ├── xgb_churn_model.pkl
│   ├── scaler.pkl
│   ├── shap_explainer.pkl
│   └── model_metadata.csv
│
├── reports/
│   └── africa_market_limitations.md
├── requirements.txt
└── README.md
```

## Methodology

### Phase 1 : Data loading & quality audit

- Source: [IBM Telco Customer Churn dataset](https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv)
- 7,043 customers × 21 variables
- Key finding: `TotalCharges` stored as object dtype with whitespace strings for new customers (tenure = 0), documented and corrected

### Phase 2 : Exploratory data analysis

- Hypothesis-driven: 10 pre-defined business hypotheses tested against data
- 9 production-quality visualizations with consistent color system
- Counter-intuitive finding surfaced: fiber optic customers (premium segment) show the highest churn rate

### Phase 3 : Feature engineering

- 11 features engineered from domain logic, not statistical search
- Key feature: `charge_per_tenure` = MonthlyCharges ÷ (tenure + 1)
- Composite `risk_score` built from 5 business rules, validated as monotone from 7% (score=0) to 77.4% (score=5)
- `is_streaming_only` flag: customers with entertainment add-ons but no security/support add-ons churn at 62%

### Phase 4 : Modeling

- Class imbalance handled via SMOTE (applied to train set only, never test)
- Threshold optimized via F2-score to reflect asymmetric retention costs
- SHAP explainability: every prediction traceable to individual feature contributions
- Alert prioritization: predictions ranked by `churn_probability × monthly_charges`

### Phase 5 : Limits

- Dataset limitations documented for the African telecom context (below)

## Critical limitation: African market validity

This dataset models a North American postpaid subscriber base.  
**It does not reflect West African telecom realities.**

See [`reports/africa_market_limitations.md`](reports/africa_market_limitations.md)  
for a full analysis of what this dataset misses and what variables  
a real MTN or Orange dataset would require.

This section exists because applying a methodology honestly  
requires knowing where that methodology's data does not travel.

## How to reproduce

```bash
# Clone the repository
git clone https://github.com/Oladk/telco-churn-analysis.git
cd telco-churn-analysis

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt

# Run notebooks in order
# 01 → 02 → 03 → 04
# Each notebook saves its output before the next begins
```

## Tools & stack

| Layer | Tool |
|---|---|
| Data manipulation | pandas, numpy |
| Visualization | matplotlib, seaborn |
| Modeling | scikit-learn, XGBoost |
| Class imbalance | imbalanced-learn (SMOTE) |
| Explainability | SHAP |
| Environment | Python 3.10+, VS Code |

## About this project

Built as part of a customer revenue analytics portfolio targeting  
roles in telecom, finance, and marketing analytics across West Africa  
and international remote markets.

*Methodology designed to be transferable to real operator data with adaptation for prepaid market dynamics,  
mobile money integration, and multi-SIM behavior.*
