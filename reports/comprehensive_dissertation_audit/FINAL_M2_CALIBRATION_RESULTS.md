# FINAL METHOD M2 CALIBRATION RESULTS & THRESHOLD REGISTRY

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Auditor:** Senior AI/ML Research Supervisor & Independent Experimental Auditor  
**Governing Standard:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  
**Status:** Method M2 Calibrated Thresholds Derived Across All Nine Models  
**Date:** November 2026  

---

## 1. Executive Summary: Derived Calibrated Thresholds

Method M2 conformal calibration was executed on the 14 clean calibration windows using the 9 verified model checkpoints.

The optimization derives a single scalar shrinkage parameter $\lambda^*$ for each model run, mapping onto 6 channel-specific decision thresholds:
$$\theta_c(\lambda^*) = Q_c(1 - \lambda^* w_c)$$

---

## 2. Calibrated Thresholds Registry

| Model & Algorithm | Seed | Calibrated $\lambda^*$ | $\theta_{\text{ftp}}$ ($w=3/9$) | $\theta_{\text{slowloris}}$ ($w=1/9$) | $\theta_{\text{slowhttp}}$ ($w=1/9$) | $\theta_{\text{goldeneye}}$ ($w=1/9$) | $\theta_{\text{web}}$ ($w=2/9$) | $\theta_{\text{bot}}$ ($w=1/9$) | Maximum Window Penalty $\Lambda_{(14)}$ |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `lightgbm_c1` | 2026 | $0.035135$ | $0.000488$ | $0.000417$ | $0.000388$ | $0.000721$ | $0.000153$ | $0.000184$ | $0.035135$ |
| `lightgbm_c1` | 2027 | $0.026060$ | $0.001110$ | $0.000943$ | $0.000917$ | $0.001741$ | $0.000309$ | $0.000292$ | $0.026060$ |
| `lightgbm_c1` | 2028 | $0.030016$ | $0.001123$ | $0.000953$ | $0.000901$ | $0.001541$ | $0.000311$ | $0.000281$ | $0.030016$ |
| `xgboost_c2` | 2026 | $0.055262$ | $0.000075$ | $0.000285$ | $0.000376$ | $0.000210$ | $0.000269$ | $0.000336$ | $0.055262$ |
| `xgboost_c2` | 2027 | $0.050026$ | $0.000077$ | $0.000291$ | $0.000446$ | $0.000259$ | $0.000310$ | $0.000358$ | $0.050026$ |
| `xgboost_c2` | 2028 | $0.048281$ | $0.000089$ | $0.000368$ | $0.000498$ | $0.000266$ | $0.000395$ | $0.000454$ | $0.048281$ |
| `random_forest_c3` | 2026 | $0.305278$ | $0.000000$ | $0.000725$ | $0.000388$ | $0.000000$ | $0.014593$ | $0.009979$ | $0.305278$ |
| `random_forest_c3` | 2027 | $0.306209$ | $0.000000$ | $0.000455$ | $0.000998$ | $0.000000$ | $0.013610$ | $0.008110$ | $0.306209$ |
| `random_forest_c3` | 2028 | $0.288292$ | $0.000000$ | $0.000731$ | $0.001044$ | $0.000499$ | $0.023883$ | $0.009959$ | $0.288292$ |

---

## 3. Analysis of Threshold Behaviors Across Architectures

1. **Gradient Boosted Decision Trees (LightGBM & XGBoost):**
   - $\lambda^*$ converges in the narrow interval $[0.026, 0.055]$.
   - Because tree leaves output continuous log-odds mapped via softmax, probability outputs are smooth and continuous.
   - The calibrated Bot channel threshold is set to $\approx 0.00018 - 0.00045$.
2. **Random Forest:**
   - $\lambda^*$ converges to $[0.288, 0.306]$.
   - Because Scikit-Learn's Random Forest averages discrete votes across 200 trees, predicted probabilities are quantized in multiples of $1/200 = 0.0050$.
   - A large mass of benign flows receive identical zero or near-zero probabilities, causing discrete quantile steps and pushing $\theta_{\text{ftp}}$ and $\theta_{\text{goldeneye}}$ to $0.000000$.
   - Calibrated Bot threshold is set to $\approx 0.0081 - 0.0100$.

The full calibrated JSON artifact is saved to: `reports/comprehensive_dissertation_audit/FINAL_M2_CALIBRATION_RESULTS.json`.

