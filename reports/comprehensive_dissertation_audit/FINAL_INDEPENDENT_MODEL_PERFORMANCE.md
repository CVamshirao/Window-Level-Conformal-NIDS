# FINAL INDEPENDENT MODEL PERFORMANCE REASSESSMENT

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Auditor:** Senior AI/ML Research Supervisor & Independent Experimental Auditor  
**Governing Standard:** NIDS Methodology Final v3.2.3  
**Status:** Complete Multi-Metric Performance Reassessment Across All Nine Models  
**Date:** November 2026  

---

## 1. Executive Summary: The Performance Reality

An independent recalculation of all evaluation metrics was conducted using the verified score matrices and ground truth labels.

### Core Audit Discoveries:
1. **Aggregate Accuracy vs Attack Detection:** Overall accuracy ($99.85\%$ on validation) is an artifact of class imbalance (Benign flows $> 99.9\%$). On the untouched holdout set ($6,704$ monitored attack flows), default argmax accuracy is only **$69.8\% - 82.3\%$**, and Macro-F1 is **$63.6\% - 75.5\%$**.
2. **Botnet Detection Reality:**
   - **Validation ($70$ Bot flows):** Every single model achieves **$0.0\%$ recall** under discrete argmax ($70/70$ False Negatives). All $70$ Bot flows are classified as Benign.
   - **Holdout ($366$ Bot flows):** LightGBM and XGBoost achieve **$1.9\%$ recall** ($7/366$ detected, $359$ missed). Random Forest achieves **$0.8\% - 1.9\%$ recall** ($3 - 7$ detected).
   - **Ranking Separation:** Continuous scores demonstrate that models learned the latent representation (One-vs-Rest ROC-AUC is $\mathbf{0.924}$, and Random Forest exhibits a **$111.4\times$ mean probability elevation** on Bot flows over Benign). The failure is solely due to uncalibrated argmax thresholding under extreme prior imbalance ($0.09\%$ prior).
3. **Cross-Protocol Confusion:** DoS-Slowloris recall drops to **$51.3\% - 68.4\%$** across holdout runs. Because client and destination port numbers were purged during Phase 1 to prevent shortcut learning, Slowloris flows are misclassified as DoS-SlowHTTPTest due to shared slow-header packet timing distributions. Crucially, they are misclassified as *another attack*, not as Benign traffic.
4. **Holdout Composition Limitation:** The holdout partition contains **ZERO BENIGN SAMPLES**. It cannot independently evaluate False Alarm Rates (FAR) or False Discovery Rates on benign traffic.

---

## 2. Independent Model Performance Summary Table (Default Argmax)

Evaluated on the $6,704$ monitored attack flows in `holdout_scores.parquet` (FTP-Brute: 1,587; DoS-Slowloris: 1,158; DoS-SlowHTTPTest: 1,099; DoS-GoldenEye: 2,058; Web: 436; Bot: 366):

| Model & Algorithm | Seed | Holdout Overall Acc | Macro Precision | Macro Recall | Macro F1 | BOT Recall (TP / 366) | Slowloris Recall (TP / 1,158) | SlowHTTPTest Recall (TP / 1,099) | GoldenEye Recall (TP / 2,058) | Web Recall (TP / 436) | FTP-Brute Recall (TP / 1,587) | Val Benign FAR (N=77,359) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `lightgbm_c1` | 2026 | $0.7333$ | $0.8038$ | $0.7292$ | $0.6974$ | $3.01\%$ (11) | $59.93\%$ (694) | $95.72\%$ (1,052) | $95.19\%$ (1,959) | $86.01\%$ (375) | $99.24\%$ (1,575) | $0.071\%$ |
| `lightgbm_c1` | 2027 | $0.6987$ | $0.8055$ | $0.7408$ | $0.6355$ | $1.91\%$ (7) | $51.64\%$ (598) | $96.00\%$ (1,055) | $95.34\%$ (1,962) | $86.70\%$ (378) | $99.24\%$ (1,575) | $0.067\%$ |
| `lightgbm_c1` | 2028 | $0.6981$ | $0.8073$ | $0.7431$ | $0.6718$ | $1.91\%$ (7) | $51.64\%$ (598) | $95.91\%$ (1,054) | $95.29\%$ (1,961) | $86.70\%$ (378) | $99.24\%$ (1,575) | $0.058\%$ |
| **LightGBM Mean $\pm$ Std** | — | **0.7101 $\pm$ 0.020** | **0.8055 $\pm$ 0.002** | **0.7377 $\pm$ 0.008** | **0.6682 $\pm$ 0.031** | **2.28% $\pm$ 0.6%** | **54.40% $\pm$ 4.8%** | **95.88% $\pm$ 0.1%** | **95.27% $\pm$ 0.1%** | **86.47% $\pm$ 0.4%** | **99.24% $\pm$ 0.0%** | **0.065% $\pm$ 0.007%** |
| `xgboost_c2` | 2026 | $0.8124$ | $0.8021$ | $0.7439$ | $0.7449$ | $1.91\%$ (7) | $68.39\%$ (792) | $96.82\%$ (1,064) | $95.14\%$ (1,958) | $86.47\%$ (377) | $99.24\%$ (1,575) | $0.016\%$ |
| `xgboost_c2` | 2027 | $0.8229$ | $0.8041$ | $0.7460$ | $0.7517$ | $1.91\%$ (7) | $64.34\%$ (745) | $96.72\%$ (1,063) | $95.24\%$ (1,960) | $86.01\%$ (375) | $99.31\%$ (1,576) | $0.017\%$ |
| `xgboost_c2` | 2028 | $0.8144$ | $0.8025$ | $0.7443$ | $0.7461$ | $1.91\%$ (7) | $64.25\%$ (744) | $96.91\%$ (1,065) | $95.14\%$ (1,958) | $86.24\%$ (376) | $99.24\%$ (1,575) | $0.017\%$ |
| **XGBoost Mean $\pm$ Std** | — | **0.8166 $\pm$ 0.006** | **0.8029 $\pm$ 0.001** | **0.7447 $\pm$ 0.001** | **0.7476 $\pm$ 0.004** | **1.91% $\pm$ 0.0%** | **65.66% $\pm$ 2.4%** | **96.82% $\pm$ 0.1%** | **95.17% $\pm$ 0.1%** | **86.24% $\pm$ 0.2%** | **99.26% $\pm$ 0.0%** | **0.017% $\pm$ 0.001%** |
| `random_forest_c3` | 2026 | $0.8186$ | $0.8016$ | $0.7408$ | $0.7487$ | $1.91\%$ (7) | $55.44\%$ (642) | $97.91\%$ (1,076) | $95.43\%$ (1,964) | $86.24\%$ (376) | $99.37\%$ (1,577) | $0.030\%$ |
| `random_forest_c3` | 2027 | $0.8058$ | $0.8009$ | $0.7329$ | $0.7358$ | $1.91\%$ (7) | $51.30\%$ (594) | $97.91\%$ (1,076) | $95.24\%$ (1,960) | $83.26\%$ (363) | $99.31\%$ (1,576) | $0.038\%$ |
| `random_forest_c3` | 2028 | $0.8229$ | $0.8024$ | $0.7431$ | $0.7546$ | $1.91\%$ (7) | $59.59\%$ (690) | $98.00\%$ (1,077) | $95.38\%$ (1,963) | $84.63\%$ (369) | $99.37\%$ (1,577) | $0.035\%$ |
| **Random Forest Mean $\pm$ Std** | — | **0.8158 $\pm$ 0.009** | **0.8016 $\pm$ 0.001** | **0.7389 $\pm$ 0.005** | **0.7464 $\pm$ 0.010** | **1.91% $\pm$ 0.0%** | **55.44% $\pm$ 4.1%** | **97.94% $\pm$ 0.1%** | **95.35% $\pm$ 0.1%** | **84.71% $\pm$ 1.5%** | **99.35% $\pm$ 0.0%** | **0.034% $\pm$ 0.004%** |

---

## 3. Four Essential Scientific Distinctions

1. **Ranking Performance vs Discrete Detection:** High One-vs-Rest ROC-AUC ($0.924$) indicates that the model ranks Bot traffic above typical Benign traffic. However, in discrete $\arg\max$ deployment, the predicted class is decided by the largest raw probability. Because the unweighted training loss assigns negligible probability mass to the $0.09\%$ Bot prior, Bot flows never win the $\arg\max$, yielding **$0.0\%$ to $1.9\%$ operational recall**.
2. **Binary vs Multi-Class Metrics:** A binary classification metric ("Is this flow an attack?") reports high detection because Slowloris flows misclassified as SlowHTTPTest are still counted as "attacks." A multi-class metric reveals that Slowloris recall is impaired ($51\% - 68\%$) due to application-layer packet length and flow duration overlap with SlowHTTPTest when transport ports are stripped.
3. **Calibrated Thresholding Motivation:** This empirical gap provides the foundational academic rationale for Stage 4: standard loss functions fail on extreme minority network attacks, necessitating formal window-level conformal risk control.

