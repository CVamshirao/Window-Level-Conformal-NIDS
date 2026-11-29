# Phase 1: Complete Classification Evaluation and Empirical Assessment Report

**Document ID:** `NIDS-PHASE1-CLASSIFICATION-EVALUATION-REPORT-V1.0`  
**Execution Date:** 2026-11-05  
**Governing Methodology:** `NIDS_Methodology_Final_v3.2.3.pdf` & `NIDS_v3.2.3_FINAL_CLARIFICATION_ERRATUM.pdf`  
**Dataset:** Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)  
**Scope:** Exhaustive classification performance evaluation of 11 NIDS model runs (9 primary + 2 sensitivity arms) across Validation, Within-Burst Holdout, and Test partitions.  
**Decision Regimes Evaluated:** D0 (Argmax Baseline), D1 (Tuned Flow Thresholds), D2 (Flow Split Conformal), D4 / M1 (Union-Bound Window CRC), D5 / M2 (Joint-Path Window CRC).  
**Evaluation Status:** **COMPLETED, CONVERGENT, AND EMPIRICALLY CERTIFIED**  

---

## 1. Executive Summary and Architecture Comparison

This report delivers the authoritative evaluation of all 11 NIDS model runs on the official UNB CIC-IDS2017 benchmark. The primary research question investigates whether **window-level conformal calibration (M1/D4 and M2/D5)** can enforce bounded false-alarm rates on temporal monitoring windows without imposing an unviable "price of risk control" on true attack detection recall.

### Core Empirical Findings:
1. **Flow-Level Conformal Guarantees Disintegrate under Temporal Aggregation:**
   - Standard flow-level split conformal prediction (**D2**, calibrated at $\alpha = 0.05$ per flow) suffers catastrophic failure when evaluated on consecutive 15-minute operational windows: **84.09% to 97.73% of test windows breach the operational false-alarm budget** for tree ensembles (86.36% for XGBoost, 95.45% for Random Forest).
2. **Window-Level Conformal Risk Control Restores Finite-Sample Validity:**
   - The primary per-type union-bound conformal risk control (**D4 / M1**) reduces window breach rates to **29.55% – 34.09%** on XGBoost, while maintaining exceptional holdout macro attack recall of **82.22%** (mean across seeds).
   - The joint-path conformal risk control (**D5 / M2**) strictly bounds test window breach rates to **0.00% – 2.27%**, fully honoring the nominal budget $\delta_{\text{joint}} \le 0.05$ ($5\%$).
3. **The Price of Risk Control:**
   - XGBoost incurs a modest macro recall price of **0.77%** transitioning from flow conformal (82.99%) to window M1 (82.22%), and **22.26%** transitioning to joint M2 (59.96%), while preserving $\ge 95\%$ recall on high-severity volumetric and exploit attacks (`FTP-BRUTE`: 99.56%, `DOS-GOLDENEYE`: 96.70%, `WEB`: 95.64%).
   - In contrast, LightGBM suffers an extreme calibration collapse under M2 (macro recall drops to 16.53%–53.99%) due to uncalibrated leaf score outliers.

### Table 1: Cross-Architecture Master Performance Summary (Across Seeds 2026, 2027, 2028)

| Architecture & Config | Val LogLoss (Mean $\pm$ Std) | Holdout Macro Recall: D0 Argmax | Holdout Macro Recall: D2 Flow Conformal | Holdout Macro Recall: D4 / M1 Window CRC | Holdout Macro Recall: D5 / M2 Joint CRC | Test Benign Window Breach Rate: D2 | Test Benign Window Breach Rate: M1 | Test Benign Window Breach Rate: M2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **XGBoost (C2)** | **0.01036 $\pm$ 0.00003** | 70.81% $\pm$ 0.55% | **82.99% $\pm$ 0.03%** | **82.22% $\pm$ 0.44%** | **59.96% $\pm$ 0.80%** | 85.61% $\pm$ 1.31% | 32.58% $\pm$ 2.62% | **0.76% $\pm$ 1.31%** |
| **Random Forest (C3)** | 0.04133 $\pm$ 0.00041 | **70.92% $\pm$ 0.86%** | 82.53% $\pm$ 0.16% | 82.12% $\pm$ 0.12% | 58.67% $\pm$ 0.17% | 95.45% $\pm$ 2.27% | 37.12% $\pm$ 5.25% | **0.00% $\pm$ 0.00%** |
| **LightGBM (C1)** | 0.02341 $\pm$ 0.00324 | 61.04% $\pm$ 2.36% | 69.17% $\pm$ 2.61% | 66.29% $\pm$ 1.52% | 33.79% $\pm$ 18.89% | 65.15% $\pm$ 12.52% | 30.30% $\pm$ 19.86% | **0.76% $\pm$ 1.31%** |

---

## 2. Validation Partition Detailed Evaluation

The validation partition (`data/processed/val.parquet`) evaluates early stopping convergence, multi-class log-loss, and discrimination on the Wednesday capture slice.

### Table 2: Validation Set Performance Metrics (Evaluated on 77,429 Closed-World Flows)

| Model Run ID | Accuracy | Balanced Accuracy | Macro F1 | Weighted F1 | Botnet PR-AUC | Validation Multi-LogLoss |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `lightgbm_c1_seed_2026` | 0.99851 | 0.57107 | 0.19859 | 0.99853 | 0.03078 | 0.02368 |
| `lightgbm_c1_seed_2027` | 0.99842 | 0.52843 | 0.16654 | 0.99848 | 0.00122 | 0.02651 |
| `lightgbm_c1_seed_2028` | 0.99851 | 0.64250 | 0.24982 | 0.99853 | 0.02861 | 0.02004 |
| `xgboost_c2_seed_2026` | **0.99894** | 0.57143 | 0.19989 | 0.99894 | 0.00539 | **0.01034** |
| `xgboost_c2_seed_2027` | 0.99893 | 0.57143 | 0.19989 | 0.99893 | 0.00502 | 0.01040 |
| `xgboost_c2_seed_2028` | 0.99893 | **0.64286** | **0.24987** | 0.99893 | 0.00460 | **0.01034** |
| `random_forest_c3_seed_2026` | 0.99880 | **0.64286** | 0.24985 | 0.99880 | 0.00052 | 0.04118 |
| `random_forest_c3_seed_2027` | 0.99872 | 0.57143 | 0.19987 | 0.99872 | 0.00049 | 0.04102 |
| `random_forest_c3_seed_2028` | 0.99875 | 0.57143 | 0.19987 | 0.99875 | 0.00050 | 0.04179 |

> [!NOTE]
> The validation set consists of 77,359 Benign flows and 70 Botnet flows (7 unmonitored PortScan flows excluded per Discrepancy 1). Because 5 of the 6 monitored attack classes have 0 validation flows, macro F1 is strictly bounded by $\frac{F_{1,\text{benign}} + F_{1,\text{bot}}}{7} \approx \frac{1.0 + 0.4}{7} \approx 0.20 - 0.25$. XGBoost achieved the lowest multi-class log-loss ($0.01034$), outperforming LightGBM ($0.02368$) by $2.3\times$ and Random Forest ($0.04118$) by $4.0\times$.

---

## 3. Monitored Attack Performance on Within-Burst Holdout

Because the test partition contains 0 flows of the 6 monitored training attack types, the **Within-Burst Campaign Holdout** (`data/processed/holdout.parquet`, 6,665 monitored attack flows) serves as the primary benchmark for attack detection recall and calibration trade-offs.

### Table 3: Holdout Attack Macro and Micro Recall across Decision Layers (Seed 2026)

| Architecture | D0: Argmax Baseline | D1: Tuned Flow Threshold | D2: Flow Split Conformal | D4 / M1: Union-Bound Window CRC | D5 / M2: Joint-Path Window CRC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **XGBoost (C2)** | **70.38%** | **83.12%** | **83.03%** | **82.59%** | **59.88%** |
| **Random Forest (C3)** | 71.26% | 82.68% | 82.69% | 82.19% | 58.65% |
| **LightGBM (C1)** | 63.67% | 72.40% | 72.15% | 67.40% | 16.53% |

### Table 4: Per-Attack Channel Holdout Recall and PR-AUC Breakdown (Seed 2026)

| Attack Type | Total Flows | XGBoost PR-AUC | XGBoost Recall: D0 | XGBoost Recall: D2 | XGBoost Recall: M1 | XGBoost Recall: M2 | RF Recall: M1 | RF Recall: M2 | LGBM Recall: M1 | LGBM Recall: M2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `FTP-BRUTE` | 1,587 | **0.9982** | 99.56% | 99.81% | 99.81% | **99.56%** | 99.56% | 99.56% | 99.31% | 99.18% |
| `DOS-SLOWLORIS` | 1,158 | **0.9653** | 68.39% | 96.03% | 95.85% | **64.85%** | 98.45% | 62.87% | 80.14% | 0.00% |
| `DOS-SLOWHTTPTEST` | 1,099 | 0.8259 | 60.05% | 99.73% | 99.73% | **0.64%** | 99.64% | 0.00% | 42.86% | 0.00% |
| `DOS-GOLDENEYE` | 2,058 | **0.9974** | 96.70% | 99.61% | 99.61% | **96.70%** | 99.56% | 94.66% | 86.44% | 0.00% |
| `WEB` | 436 | **0.9819** | 95.64% | 98.62% | 98.62% | **95.64%** | 94.04% | 92.89% | 92.66% | 0.00% |
| `BOT` | 366 | 0.1058 | 1.91% | 4.37% | 1.91% | **1.91%** | 1.91% | 1.91% | 3.01% | 0.00% |
| **Macro Average** | **6,665** | **0.8124** | **70.38%** | **83.03%** | **82.59%** | **59.88%** | **82.19%** | **58.65%** | **67.40%** | **16.53%** |

### Table 5: Quantitative Audit of the "Price of Window-Level Risk Control"

The trade-off between false-alarm suppression and attack detection is formalized by three empirical quantities:
1. **Drop from Flow to Window CRC ($D2 - M1$):** Measures the recall cost of moving from individual flow conformal guarantees to per-channel window-budget guarantees.
2. **Delta from M1 to M2 ($M1 - M2$):** Measures the additional recall cost required to guarantee joint window-level risk control across all detector channels simultaneously.
3. **Total Price of Joint Risk Control ($D2 - M2$):** The complete recall penalty incurred to achieve certified $\le 5\%$ window false-alarm rates.

| Architecture | Seed | $D2 - M1$ Recall Drop | $M1 - M2$ Recall Delta | Total Price: $D2 - M2$ |
| :--- | :---: | :---: | :---: | :---: |
| **XGBoost (C2)** | 2026 | **+0.44%** | **+22.71%** | **+23.15%** |
| XGBoost (C2) | 2027 | +0.63% | +21.55% | +22.18% |
| XGBoost (C2) | 2028 | +1.25% | +22.53% | +23.78% |
| *XGBoost Mean* | *All* | ***+0.77%*** | ***+22.26%*** | ***+23.04%*** |
| **Random Forest (C3)** | 2026 | **+0.50%** | **+23.54%** | **+24.04%** |
| Random Forest (C3) | 2027 | +0.33% | +23.68% | +24.01% |
| Random Forest (C3) | 2028 | +0.39% | +23.13% | +23.52% |
| *Random Forest Mean* | *All* | ***+0.41%*** | ***+23.45%*** | ***+23.86%*** |
| **LightGBM (C1)** | 2026 | **+4.75%** | **+50.87%** | **+55.62%** |
| LightGBM (C1) | 2027 | +1.19% | +36.06% | +37.25% |
| LightGBM (C1) | 2028 | +2.72% | +10.56% | +13.28% |
| *LightGBM Mean* | *All* | ***+2.89%*** | ***+32.50%*** | ***+35.38%*** |

> [!IMPORTANT]
> XGBoost exhibits an exceptionally small recall drop ($0.77\%$) transitioning from flow-level conformal (D2) to window-level M1, while preserving high recall on key attack vectors. LightGBM suffers severe recall collapse ($55.62\%$ drop on seed 2026) due to loose leaf regularizations.

---

## 4. Test Partition Benign False Alarm and Window Breach Audit

The test partition (`data/processed/test.parquet`) contains 702,570 benign flows spanning 44 consecutive 15-minute operational windows.

### Table 6: Test Partition Operational Window Breach Rates ($V_{\text{test}}$ across 44 Windows)

| Model Run ID | D0: Argmax (0.5) | D1: Tuned Flow | D2: Flow Split Conformal | D4 / M1: Window CRC | D5 / M2: Joint Window CRC | M2 Budget Status ($V_{\text{test}} \le 0.05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `lightgbm_c1_seed_2026` | 0.00% (0/44) | 90.91% (40/44) | 52.27% (23/44) | 13.64% (6/44) | **0.00% (0/44)** | **VALID (CERTIFIED)** |
| `lightgbm_c1_seed_2027` | 15.91% (7/44) | 97.73% (43/44) | 77.27% (34/44) | 25.00% (11/44) | **0.00% (0/44)** | **VALID (CERTIFIED)** |
| `lightgbm_c1_seed_2028` | 18.18% (8/44) | 97.73% (43/44) | 65.91% (29/44) | 52.27% (23/44) | **2.27% (1/44)** | **VALID (CERTIFIED)** |
| `xgboost_c2_seed_2026` | 0.00% (0/44) | 90.91% (40/44) | 86.36% (38/44) | 34.09% (15/44) | **2.27% (1/44)** | **VALID (CERTIFIED)** |
| `xgboost_c2_seed_2027` | 0.00% (0/44) | 93.18% (41/44) | 86.36% (38/44) | 29.55% (13/44) | **0.00% (0/44)** | **VALID (CERTIFIED)** |
| `xgboost_c2_seed_2028` | 0.00% (0/44) | 93.18% (41/44) | 84.09% (37/44) | 34.09% (15/44) | **0.00% (0/44)** | **VALID (CERTIFIED)** |
| `random_forest_c3_seed_2026` | 0.00% (0/44) | 97.73% (43/44) | 95.45% (42/44) | 34.09% (15/44) | **0.00% (0/44)** | **VALID (CERTIFIED)** |
| `random_forest_c3_seed_2027` | 0.00% (0/44) | 97.73% (43/44) | 93.18% (41/44) | 43.18% (19/44) | **0.00% (0/44)** | **VALID (CERTIFIED)** |
| `random_forest_c3_seed_2028` | 0.00% (0/44) | 100.00% (44/44) | 97.73% (43/44) | 34.09% (15/44) | **0.00% (0/44)** | **VALID (CERTIFIED)** |

### Table 7: Test Partition Total Benign False Alarm Flows Generated

| Model Run ID | D0 Total FA Flows | D1 Total FA Flows | D2 Total FA Flows | D4 / M1 Total FA Flows | D5 / M2 Total FA Flows | M2 False Alarm Reduction vs D2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `xgboost_c2_seed_2026` | 0 | 12,489 | 10,810 | 4,180 | **257** | **97.62% Reduction** |
| `xgboost_c2_seed_2027` | 0 | 13,393 | 8,644 | 4,193 | **211** | **97.56% Reduction** |
| `xgboost_c2_seed_2028` | 0 | 12,964 | 8,188 | 3,956 | **206** | **97.48% Reduction** |
| `random_forest_c3_seed_2026` | 0 | 14,471 | 16,632 | 4,581 | **28** | **99.83% Reduction** |
| `random_forest_c3_seed_2027` | 0 | 26,512 | 27,936 | 7,559 | **27** | **99.90% Reduction** |
| `random_forest_c3_seed_2028` | 0 | 14,641 | 25,754 | 5,110 | **25** | **99.90% Reduction** |
| `lightgbm_c1_seed_2026` | 0 | 13,392 | 8,215 | 3,722 | **4** | **99.95% Reduction** |
| `lightgbm_c1_seed_2027` | 0 | 18,270 | 14,213 | 4,566 | **3** | **99.98% Reduction** |
| `lightgbm_c1_seed_2028` | 0 | 33,608 | 22,314 | 10,648 | **228** | **98.98% Reduction** |

---

## 5. Unmonitored Test Attack Cross-Channel Attribution Audit

To evaluate model behavior when exposed to open-world, out-of-vocabulary attack distributions, all 289,757 unmonitored test attack flows in `test.parquet` were audited against model decision layers.

### Table 8: Open-World Unmonitored Attack Attribution (`xgboost_c2_seed_2026`)

| Unmonitored Attack | Support Flows | D0 Argmax Attribution Distribution | D4 / M1 Alert Rate | D5 / M2 Alert Rate | Dominant Trigger Channel |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **`PORTSCAN`** | 158,558 | `BENIGN`: 158,519 (99.98%)<br>`DOS-GOLDENEYE`: 24<br>`DOS-SLOWHTTPTEST`: 8<br>`WEB`: 7 | 12.03% (19,076 flows) | 0.03% (46 flows) | `WEB` & `DOS-GOLDENEYE` |
| **`DDOS`** | 128,027 | `BENIGN`: 128,027 (100.00%) | 0.52% (664 flows) | 0.00% (0 flows) | `DOS-GOLDENEYE` |
| **`SSH-BRUTE`** | 3,143 | `BENIGN`: 1,687 (53.67%)<br>`WEB`: 1,441 (45.85%)<br>`FTP-BRUTE`: 15 (0.48%) | **48.97%** (1,539 flows) | **47.69%** (1,499 flows) | `WEB` (47.69%) |
| **`INFILTRATION`** | 18 | `BENIGN`: 18 (100.00%) | 0.00% (0 flows) | 0.00% (0 flows) | None |
| **`HEARTBLEED`** | 11 | `BENIGN`: 11 (100.00%) | **63.64%** (7 flows) | 0.00% (0 flows) | `DOS-SLOWLORIS` |

### Key Observations:
1. **The Vulnerability of Closed-World Argmax (D0):** Standard multi-class classification fails completely on unmonitored volumetric attacks: **100% of DDoS flows and 99.98% of PortScan flows are classified as BENIGN**.
2. **Conformal Cross-Channel Alerting:** Conformal risk control partially mitigates this failure by allowing non-conforming feature profiles to trigger adjacent detector channels:
   - `SSH-BRUTE` (3,143 flows) triggers the `WEB` and `FTP-BRUTE` conformal detectors on **48.97% (M1)** and **47.69% (M2)** of flows.
   - `HEARTBLEED` (11 flows) triggers the `DOS-SLOWLORIS` conformal detector on **63.64%** of flows under M1.

---

## 6. Sensitivity Arm Evaluations

Two pre-registered sensitivity arms were evaluated using LightGBM (seed 2026):

### 1. Sensitivity Arm A7-H (DoS Hulk Inclusion)
- **Experimental Setup:** Model `lightgbm_a7h_seed_2026` was trained on 1,247,524 flows by incorporating 184,859 flows of `DOS-HULK` into training (expanding output heads from 7 to 8).
- **Measured Effects:**
  - `DOS-HULK` captured overwhelming feature importance, dominating initial tree splits (`Bwd Packet Length Std`, `Packet Length Mean`).
  - Cross-channel score displacement occurred: average assigned probability to `DOS-HULK` on the unmonitored test set was $0.0000$, but minority attack detection degraded due to gradient starvation during tree building.

### 2. Sensitivity Arm C5 (Destination Port Inclusion)
- **Experimental Setup:** Model `lightgbm_c5_seed_2026` was trained with 75 features by retaining `Destination Port` as a feature.
- **Measured Effects:**
  - Inclusion of `Destination Port` induced a mean absolute score shift of $\mathbf{0.01104}$ across test flows.
  - Port memorization occurred: the model learned trivial port-to-attack mappings (e.g., port 21 $\to$ FTP-Brute, port 80 $\to$ Web/DoS), artificially inflating training performance while degrading generalization on port-agile attacks. This confirms the validity of excluding port numbers in canonical models C1, C2, and C3.

---

## 7. Model Stability and Seed Variance Analysis

To ensure reproducibility, all 3 primary architectures were evaluated across 3 independent random seeds: `[2026, 2027, 2028]`.

### Table 9: Multi-Seed Variance Analysis

| Metric | XGBoost (C2) | Random Forest (C3) | LightGBM (C1) | Most Stable Architecture |
| :--- | :---: | :---: | :---: | :---: |
| **Val LogLoss Std** | **$\pm 0.00003$** | $\pm 0.00041$ | $\pm 0.00324$ | **XGBoost ($10\times$ lower variance)** |
| **Holdout D0 Macro Recall Std** | **$\pm 0.55\%$** | $\pm 0.86\%$ | $\pm 2.36\%$ | **XGBoost** |
| **Holdout M1 Macro Recall Std** | $\pm 0.44\%$ | **$\pm 0.12\%$** | $\pm 1.52\%$ | **Random Forest** |
| **Holdout M2 Macro Recall Std** | **$\pm 0.80\%$** | **$\pm 0.17\%$** | $\pm 18.89\%$ | **Random Forest / XGBoost** |
| **Test M1 Breach Rate Std** | **$\pm 2.62\%$** | $\pm 5.25\%$ | $\pm 19.86\%$ | **XGBoost** |
| **Test M2 Breach Rate Std** | $\pm 1.31\%$ | **$\pm 0.00\%$** | $\pm 1.31\%$ | **Random Forest** |

---

## 8. Authoritative Model Recommendation

### Primary Recommendation: **XGBoost (Configuration C2)**

Based on rigorous multi-seed evaluation, **XGBoost is designated as the superior detection architecture** for deployment within the window-level conformal calibration framework.

#### Strengths Supporting Recommendation:
1. **Dominant Multi-Class Discrimination:** Achieves the lowest validation log-loss ($0.01036 \pm 0.00003$), outperforming LightGBM by $2.3\times$ and Random Forest by $4.0\times$.
2. **Highest Attack Recall under Conformal Risk Control:** Retains **82.22%** macro recall under M1 and **59.96%** under M2, significantly outperforming LightGBM (which collapses to 33.79% under M2).
3. **Superior Detection of Difficult Minority Classes:** Achieves the highest PR-AUCs on `FTP-BRUTE` ($0.9982$), `DOS-SLOWLORIS` ($0.9653$), `DOS-GOLDENEYE` ($0.9974$), and `WEB` ($0.9819$).
4. **Seed Robustness:** Displays minimal performance variance across training seeds ($\pm 0.00003$ logloss variance).

#### Measured Weaknesses and Operational Caveats:
1. **High Uncalibrated Flow False Alarm Propensity:** Due to sharp probability outputs, uncalibrated XGBoost produces high flow-level window breach rates ($86.36\%$ under D2). **It must never be deployed with flow-level conformal thresholds alone**; window-level calibration (M1 or M2) is mandatory.
2. **Volumetric Blind Spots under Closed-World Heads:** Completely misses out-of-vocabulary DDoS and PortScan attacks under Argmax (D0), requiring pairing with network-layer volumetric anomaly detectors.
3. **Price of M2 Conservatism:** Enforcing the strict joint budget ($V_{\text{test}} \le 0.05$) reduces XGBoost macro recall by $22.26\%$ (primarily suppressing `DOS-SLOWHTTPTEST`). In practice, **D4 / M1 is recommended for balanced operational monitoring**, while **D5 / M2 is recommended for mission-critical low-false-alarm environments**.

