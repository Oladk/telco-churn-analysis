# Telco Customer Churn : End-to-End Data Science Project

**Predicting which telecom customers will leave and explaining why, using machine learning and business-first analytics.**

## The business question

A telecom operator loses between 3% and 6% of its subscriber base every month.
Each lost customer cost $15–25 to acquire and represents $168 in lifetime value destroyed.
Replacing them costs 5 to 8 times more than retaining them.

This project builds an early-warning system that identifies at-risk customers
60–90 days before they churn : with enough explainability to justify
a retention budget in front of a Director.

## Key findings

| Finding | Detail | Business implication |
|---|---|---|
| Contract type dominates | Month-to-month customers churn at 42% vs 3% for 2-year contracts | Converting MTM → annual is itself a retention intervention |
| The fiber optic paradox | Premium internet customers churn at 41.9% : highest of any segment | High-value customers have high expectations; proactive support is non-negotiable |
| Streaming-only customers | 62% churn rate, higher than customers with zero add-ons | Entertainment without structural dependency = false retention |
| Maximum risk segment | MTM + Fiber + no support add-ons + electronic check + tenure ≤12m = **74.5% churn** | Actionable without ML, these customers can be called tomorrow |
| Best engineered feature | `charge_per_tenure` (monthly cost ÷ relationship duration) ranked #2 in SHAP | Customers who pay a lot before feeling the value are the most volatile |

## Model performance

| Model | AUC-ROC | Recall (churners) | Threshold |
|---|---|---|---|
| Dummy baseline | 0.500 | 0% | - |
| Logistic Regression | ~0.84 | - | 0.50 |
| **XGBoost + SMOTE** | **~0.86** | **93%** | **optimized (F2)** |

**Why 93% recall and not higher precision?**  
Retaining a customer costs ~$4. A missed churner costs ~$168 in lost lifetime value.  
The threshold was optimized using F2-score (recall weighted 2× over precision)  
because the asymmetry in costs justifies accepting false positives to avoid false negatives.

## Project architecture

```
telco-churn-analysis/
│
├── data/
│   ├── raw
│   │   └──telco_churn_raw.csv          # Original IBM dataset (unmodified)
│   └── processed
│       ├── telco_churn_clean.csv        # After Phase 1 cleaning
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
├── reports/                         # Power BI dashboard assets
├── requirements.txt
└── README.md
```

## Five-phase methodology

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

- Class imbalance handled via SMOTE (applied to train set only — never test)
- Threshold optimized via F2-score to reflect asymmetric retention costs
- SHAP explainability: every prediction traceable to individual feature contributions
- Alert prioritization: predictions ranked by `churn_probability × monthly_charges`

### Phase 5 : Storytelling

- Power BI dashboard structured around 5 Director-level questions
- Dataset limitations documented for African telecom context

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
| Dashboard | Power BI |
| Environment | Python 3.10+, VS Code |

## About this project

Built as part of a customer revenue analytics portfolio targeting  
roles in telecom, finance, and marketing analytics across West Africa  
and international remote markets.

*Methodology designed to be transferable to real operator data with adaptation for prepaid market dynamics,  
mobile money integration, and multi-SIM behavior.*
