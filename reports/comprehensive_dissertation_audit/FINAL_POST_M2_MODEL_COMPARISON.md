# FINAL POST-M2 MODEL COMPARISON & COMPLIANCE EVALUATION

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Auditor:** Senior AI/ML Research Supervisor & Independent Experimental Auditor  
**Governing Standard:** NIDS Methodology Final v3.2.3  
**Status:** Rigorous Empirical Comparison of Default Argmax vs. Calibrated Method M2  
**Date:** November 2026  

---

## 1. Executive Summary: Head-to-Head Comparison

We evaluate the decision rules:
- **Rule 1 (Default Argmax):** $\hat{y} = \arg\max_{c=0..6} p_c(x)$.
- **Rule 2 (Calibrated M2 Multi-Threshold):** $\hat{y} = \arg\max_{c \in \mathcal{A}(x)} p_c(x)$ if $\mathcal{A}(x) \neq \emptyset$, else $\text{BENIGN}$, where $\mathcal{A}(x) = \{c : p_c(x) > \theta_c(\lambda^*)\}$.

### Key Empirical Findings:
1. **Holdout Attack Detection Accuracy:** Substantially improves across all models:
   - XGBoost Seed 2026: $81.24\% \to \mathbf{89.35\%}$ ($+8.11\%$)
   - XGBoost Seed 2028: $81.44\% \to \mathbf{89.57\%}$ ($+8.13\%$)
   - Random Forest Seed 2026: $81.86\% \to \mathbf{88.66\%}$ ($+6.80\%$)
   - LightGBM Seed 2026: $73.33\% \to \mathbf{80.27\%}$ ($+6.94\%$)
2. **Slowloris Recall Recovery:** Substantially improves:
   - LightGBM Seed 2026: $59.93\% \to \mathbf{76.77\%}$
   - XGBoost Seed 2028: $64.25\% \to \mathbf{73.40\%}$
   - Random Forest Seed 2026: $55.44\% \to \mathbf{69.60\%}$
3. **Botnet Detection Reality:**
   - On Holdout ($366$ Bot flows), Bot recall remains virtually unchanged: $1.91\% \to \mathbf{2.19\%}$ on XGBoost and Random Forest ($7 \to 8$ flows detected out of $366$).
   - On Validation ($70$ Bot flows), all $70$ flows remain undetected because their predicted Bot probabilities fall below the calibrated threshold.
4. **False Alarm Rate Compliance Breakdown:**
   - **Tier 1 Budget ($\alpha_{\text{joint}} \le 0.01$):** Empirical false alarm rate on clean calibration windows rises to $\mathbf{2.0\% - 4.1\%}$ for GBDTs and $\mathbf{14.2\% - 15.1\%}$ for Random Forest, violating the $1.0\%$ budget.
   - **Tier 2 Budget ($\delta_{\text{joint}} \le 0.10$):** Exactly **14 out of 14 clean calibration windows ($100\%$)** exceed the within-window false alarm threshold, resulting in a **window breach rate of $1.00$** against the allowed budget of $0.10$.

---

## 2. Empirical Performance Comparison Table

| Model & Algorithm | Seed | Decision Rule | Holdout Overall Acc | Macro F1 | BOT Recall (TP / 366) | Slowloris Recall (TP / 1,158) | Val Benign FAR (N=77,359) | Cal Clean FAR (N=204,453) | Cal Window Breaches (out of 14) | Joint Compliance Verdict |
|---|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `lightgbm_c1` | 2026 | Default Argmax | $73.33\%$ | $0.6974$ | $3.01\%$ (11) | $59.93\%$ | $0.071\%$ | $0.000\%$ | $0 / 14$ | Baseline |
| `lightgbm_c1` | 2026 | Calibrated M2 | **80.27%** | **0.7113** | $3.01\%$ (11) | **76.77%** | $2.234\%$ | $2.594\%$ | **14 / 14** | **FAIL (Risk Breach)** |
| `lightgbm_c1` | 2027 | Default Argmax | $69.87\%$ | $0.6355$ | $1.91\%$ (7) | $51.64\%$ | $0.067\%$ | $0.000\%$ | $0 / 14$ | Baseline |
| `lightgbm_c1` | 2027 | Calibrated M2 | **72.36%** | $0.6179$ | $1.91\%$ (7) | **59.07%** | $1.766\%$ | $2.309\%$ | **14 / 14** | **FAIL (Risk Breach)** |
| `lightgbm_c1` | 2028 | Default Argmax | $69.81\%$ | $0.6718$ | $1.91\%$ (7) | $51.64\%$ | $0.058\%$ | $0.000\%$ | $0 / 14$ | Baseline |
| `lightgbm_c1` | 2028 | Calibrated M2 | **76.40%** | $0.6669$ | $1.91\%$ (7) | **60.45%** | $1.982\%$ | $2.027\%$ | **14 / 14** | **FAIL (Risk Breach)** |
| `xgboost_c2` | 2026 | Default Argmax | $81.24\%$ | $0.7449$ | $1.91\%$ (7) | $68.39\%$ | $0.016\%$ | $0.000\%$ | $0 / 14$ | Baseline |
| `xgboost_c2` | 2026 | Calibrated M2 | **89.35%** | **0.7766** | **2.19%** (8) | **71.76%** | $3.466\%$ | $4.069\%$ | **14 / 14** | **FAIL (Risk Breach)** |
| `xgboost_c2` | 2027 | Default Argmax | $82.29\%$ | $0.7517$ | $1.91\%$ (7) | $64.34\%$ | $0.017\%$ | $0.000\%$ | $0 / 14$ | Baseline |
| `xgboost_c2` | 2027 | Calibrated M2 | **88.08%** | **0.7693** | **2.19%** (8) | **64.68%** | $3.118\%$ | $3.714\%$ | **14 / 14** | **FAIL (Risk Breach)** |
| `xgboost_c2` | 2028 | Default Argmax | $81.44\%$ | $0.7461$ | $1.91\%$ (7) | $64.25\%$ | $0.017\%$ | $0.000\%$ | $0 / 14$ | Baseline |
| `xgboost_c2` | 2028 | Calibrated M2 | **89.57%** | **0.7792** | **2.19%** (8) | **73.40%** | $2.977\%$ | $3.639\%$ | **14 / 14** | **FAIL (Risk Breach)** |
| `random_forest_c3` | 2026 | Default Argmax | $81.86\%$ | $0.7487$ | $1.91\%$ (7) | $55.44\%$ | $0.030\%$ | $0.000\%$ | $0 / 14$ | Baseline |
| `random_forest_c3` | 2026 | Calibrated M2 | **88.66%** | **0.7788** | **2.19%** (8) | **69.60%** | $15.013\%$ | $14.248\%$ | **14 / 14** | **FAIL (Risk Breach)** |
| `random_forest_c3` | 2027 | Default Argmax | $80.58\%$ | $0.7358$ | $1.91\%$ (7) | $51.30\%$ | $0.038\%$ | $0.000\%$ | $0 / 14$ | Baseline |
| `random_forest_c3` | 2027 | Calibrated M2 | **87.99%** | **0.7605** | $1.91\%$ (7) | **65.80%** | $15.420\%$ | $15.077\%$ | **14 / 14** | **FAIL (Risk Breach)** |
| `random_forest_c3` | 2028 | Default Argmax | $82.29\%$ | $0.7546$ | $1.91\%$ (7) | $59.59\%$ | $0.035\%$ | $0.000\%$ | $0 / 14$ | Baseline |
| `random_forest_c3` | 2028 | Calibrated M2 | **87.59%** | **0.7585** | $1.91\%$ (7) | **62.69%** | $15.387\%$ | $14.589\%$ | **14 / 14** | **FAIL (Risk Breach)** |

---

## 3. Scientific Analysis of Outcome B

1. **Why Overall Attack Accuracy Improves:** Calibrated M2 successfully lowers the detection barriers on high-volume attack classes (DoS-Slowloris, DoS-SlowHTTPTest, DoS-GoldenEye), recovering hundreds of attacks that default argmax had assigned to Benign.
2. **Why False Alarms Breach the Budget:** Because all 6 channels simultaneously lower their thresholds, benign flows in the calibration windows experience cumulative false alarm probabilities. The union of alarms across 6 channels produces a joint false alarm rate of $2.0\% - 4.1\%$ (for GBDTs) and $> 14\%$ (for RF), breaching the strict $1.0\%$ budget ($\alpha_{\text{joint}} = 0.01$).
3. **Why Botnet Detection Does Not Recover:** The latent separation between Bot and Benign flows in the holdout partition is insufficiently elevated relative to benign tails when port numbers are purged. Attempting to lower the Bot threshold further to catch Bot flows causes severe benign false alarm cascades.

