# Dataset validity for African telecom markets

## The honest assessment

The IBM Telco Churn dataset is an excellent methodology benchmark.  
It is a poor representation of West African telecom reality.

Using it without this acknowledgment would be analytically dishonest.  
In the other hand, using it with this acknowledgment; and a clear articulation of the gaps;  
demonstrates exactly the market understanding that operators in the region need.

## What the dataset gets right (methodology transfers)

The underlying churn mechanisms are universal:

- **Commitment signals** (contract type → prepaid recharge regularity)
- **Value perception** (monthly charges → ARPU vs. perceived network quality)
- **Product stickiness** (add-on depth → mobile money + service embedding)
- **Payment behavior** (auto-payment → MoMo auto-recharge enrollment)
- **Life anchors** (partner + dependents → household infrastructure dependency)

The statistical tools : XGBoost, SMOTE, SHAP, threshold optimization,  
apply identically to real operator data. Only the variables change.

## What the dataset gets wrong (critical gaps)

### 1. Postpaid vs. prepaid market structure

| IBM dataset | West African reality |
|---|---|
| Month-to-month / 1-year / 2-year contracts | No contracts. Prepaid dominates (92–97% of subscribers) |
| Formal churn event (account cancellation) | Silent churn: subscriber stops recharging. No cancellation event. |
| Clean binary churn label | Churn definition is a business decision: 60 days dormant? 90 days? |

**Implication:** The target variable itself must be redefined.  
A real West African churn model begins with the question:  
*"What does churn mean for a prepaid subscriber with no contract?"*

### 2. Mobile money : the missing variable

Mobile money is the most powerful retention variable in West African telecom.  
It does not exist in this dataset.

A subscriber embedded in Orange Money or MTN MoMo:

- Receives salary, pays rent, saves, all through the same number
- Cannot switch operators without migrating their financial life
- Generates float revenue for the operator beyond voice and data

**Variables a real dataset would include:**

| Variable | Churn signal |
|---|---|
| MoMo transaction frequency (last 30 days) | Sharp drop = early warning |
| MoMo wallet balance trend | Declining balance = financial stress or migration |
| MoMo auto-recharge enrollment | Enrolled = structural lock-in |
| Incoming vs. outgoing transfer ratio | Receiver-heavy subscribers are harder to move |

### 3. Multi-SIM behavior

The IBM dataset assumes one subscriber = one exclusive relationship.  
In Benin, Côte d'Ivoire, Nigeria, and Ghana, 40–60% of subscribers  
carry 2 or more active SIMs simultaneously.

"Churn" in this context is rarely binary : it is a gradual shift  
in primary SIM usage share. A subscriber generating 80% of their  
traffic on your network who drops to 30% has not churned in any  
technical sense. They have churned economically.

**Variable needed:** `primary_sim_traffic_share`, the % of total  
mobile activity (calls + data + MoMo) conducted on this operator's SIM.

### 4. Network quality as a churn driver

In North American markets modeled by IBM's data, network quality  
differences between operators are marginal. In West Africa, they  
are decisive, particularly in peri-urban and rural zones.

A subscriber who churns because your 4G signal drops every evening  
in their neighborhood looks identical to a price-sensitive churner  
in this dataset. The intervention required is completely different.

**Variables needed:**

- `coverage_quality_score` : network quality index at subscriber's home zone
- `dropped_call_rate_30d` : service failure frequency, personal level
- `data_speed_consistency` : 4G reliability vs. competitor in same zone

### 5. Payment method variables are wrong

| IBM variable | West African equivalent |
|---|---|
| Electronic check | Scratch card / over-the-counter recharge |
| Mailed check | Does not exist |
| Bank transfer (automatic) | MoMo auto-recharge |
| Credit card (automatic) | Rare : <5% of adult population in Benin |

The behavioral signal is the same; passive payment = retained,  
active payment = at-risk; but the variables that carry it are  
completely different.

## What a real West African churn model would look like

### Target variable redefinition

Churned = 1 if subscriber has not generated revenue-generating activity
(recharge, data bundle purchase, MoMo transaction) in the last [60 / 90]
days AND was active in the prior 90-day period

The threshold (60 vs. 90 days) is a business decision,  
not a statistical one. It defines the intervention window.

### Priority variables to collect

| Variable | Type | Churn signal direction |
|---|---|---|
| `days_since_last_recharge` | Numeric | Higher → higher risk |
| `recharge_frequency_trend` | Numeric | Declining → high risk |
| `momo_transaction_count_30d` | Numeric | Dropping → high risk |
| `primary_sim_share_pct` | Numeric | Declining → partial churn |
| `data_bundle_renewal_rate` | Numeric | Dropping → high risk |
| `network_quality_home_zone` | Numeric | Low → churn trigger |
| `competitor_offer_exposure` | Binary | Exposed → higher risk |
| `agent_proximity_score` | Numeric | Far from agent → harder to retain |
| `is_momo_enrolled` | Binary | Enrolled → lower risk |
| `has_family_plan` | Binary | Yes → lower risk |

### Revised SCQA for West Africa

**Situation:** Telecom operators in West Africa manage predominantly  
prepaid subscriber bases in saturated markets, with mobile money  
as a central retention mechanism and multi-SIM behavior masking  
the true scale of revenue churn.

**Complication:** Standard churn models built on postpaid logic  
misidentify the at-risk population, miss the MoMo stickiness signal,  
and cannot detect partial churn : the most economically significant  
form of subscriber disengagement in the region.

**Question:** How can a West African operator build a churn early-warning  
system that reflects prepaid dynamics, incorporates mobile money behavior,  
and captures revenue churn rather than just subscriber churn?

**Answer:** By redefining the churn label around revenue-generating  
activity rather than account status, engineering features from MoMo  
transaction patterns and recharge frequency trends, and deploying  
a risk-scoring model that segments subscribers by both churn probability  
and revenue at stake; the operator transforms retention from a  
reactive cost center into a measurable, predictive profit lever.



*This analysis was written before accessing the data;  
as a hypothesis framework, not a post-hoc rationalization.*  
