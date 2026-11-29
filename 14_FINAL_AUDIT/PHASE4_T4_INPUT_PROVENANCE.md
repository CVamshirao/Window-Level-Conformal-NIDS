# Phase 4 T4 Input Provenance & Macro-Recall Reconciliation

## 1. Executive Summary
- **Hypothesis Tested (T4 / H4):**
  $$H_0: \Delta = 0 \quad \text{vs} \quad H_1: \Delta \neq 0, \quad \text{where } \Delta = \text{MacroRecall}_{M2} - \text{MacroRecall}_{M1}$$
- **Difference Direction:** Confirmed against the GLM record and frozen specification: $M_2$ minus $M_1$.
- **Confirmatory Result on Test Partition:**
  $$\hat{\Delta} = 0.000000, \quad p_{\text{raw}} = 1.000000, \quad \alpha_{\text{Holm}} = 0.050000 \implies \textbf{FAIL TO REJECT } H_0$$
- **Rigorous Scientific Boundary:** Zero true positives observed on unsupported monitored classes does **NOT** establish meaningful recall equivalence, recall preservation, or population-level invariance between $M_1$ and $M_2$. It proves strictly that on the evaluated test windows, no statistically significant difference was detected ($p = 1.000000$).

---

## 2. Formal Macro-Recall Definition & Evaluation Rules

In accordance with Methodology v3.2.3 Section 8 and frozen confirmatory pipeline:
1. **Monitored Class Membership:** Evaluated over the set of 6 pre-registered attack channels:
   $$C = \{1: \text{FTP-BRUTE}, 2: \text{DOS-SLOWLORIS}, 3: \text{DOS-SLOWHTTPTEST}, 4: \text{DOS-GOLDENEYE}, 5: \text{WEB}, 6: \text{BOT}\}$$
2. **Unseen-Family Handling:** Attack flows in the test partition belonging to unmonitored attack families (PortScan: 158,558 flows; DDoS: 128,027 flows; SSH-Brute: 3,143 flows; Infiltration: 18 flows; Heartbleed: 11 flows) are not members of $C$. They are unmonitored drift attacks. Under the frozen specification, they are not attributed to any monitored channel $c \in C$ and cannot contribute true positives to the monitored channels.
3. **True-Positive Definition:** For flow $i$ with ground truth label $y_i = c \in C$:
   $$\text{TP}_c = \sum_{i: y_i = c} \mathbb{I}(s_{i, c} > \tau_c)$$
4. **Class Support in `test.parquet`:**
   $$N_c = \sum_{i \in \text{test}} \mathbb{I}(y_i = c) = 0 \quad \forall c \in C$$
   All 6 monitored attack classes have zero ground-truth support in `test.parquet` ($N_c = 0$).
5. **Zero-Support Macro-Averaging Convention:** When $N_c = 0$, the per-class recall is conventionally set to 0.0 (zero true positives possible), yielding:
   $$\text{Recall}_c(M_1) = 0.0, \quad \text{Recall}_c(M_2) = 0.0 \quad \forall c \in C$$
   $$\text{MacroRecall}_{M1} = \frac{1}{|C|} \sum_{c=1}^6 \text{Recall}_c(M_1) = 0.0$$
   $$\text{MacroRecall}_{M2} = \frac{1}{|C|} \sum_{c=1}^6 \text{Recall}_c(M_2) = 0.0$$
   $$\Delta = \text{MacroRecall}_{M2} - \text{MacroRecall}_{M1} = 0.0 - 0.0 = 0.000000$$
6. **Bootstrap Replicate Distribution:** Because $N_c = 0$ across all 44 test windows, every moving-block bootstrap replicate ($B = 10,000$ bootstrap replicates, indexed $b = 1, \dots, 10,000$) selects windows with zero true positives, producing $\Delta^*(b) \equiv 0.000000$ for all $b \in \{1, \dots, 10,000\}$.
7. **P-Value Derivation:**
   $$K_{\text{left}} = \sum_{r=1}^{10,000} \mathbb{I}(\Delta^*(r) \le 0) = 10,000, \quad K_{\text{right}} = \sum_{r=1}^{10,000} \mathbb{I}(\Delta^*(r) \ge 0) = 10,000$$
   $$p_{\text{raw}} = \min\left(1.0, 2 \times \frac{\min(K_{\text{left}}, K_{\text{right}}) + 1}{R + 1}\right) = \min\left(1.0, 2 \times \frac{10,001}{10,001}\right) = 1.000000$$

---

## 3. Calibration Thresholds Provenance (Both UNIFORM & SEVERITY_WEIGHTED)

### Complete Calibration Thresholds: UNIFORM Allocation Scheme (Direct from `calibration_thresholds.json`)

| Detector | Channel ID | Channel Name | Uniform Budget | $M_1$ Threshold (Pooled) | $M_2$ Threshold (Window CRC) | Difference ($\Delta\tau = M_2 - M_1$) | Audit Status |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** | 1 | FTP-BRUTE | 0.001667 | 0.002024 | 0.007711 | +0.005687 | MATCH 100% |
| | 2 | DOS-SLOWLORIS | 0.001667 | 0.001478 | 0.005671 | +0.004193 | MATCH 100% |
| | 3 | DOS-SLOWHTTPTEST | 0.001667 | 0.001556 | 0.028498 | +0.026942 | MATCH 100% |
| | 4 | DOS-GOLDENEYE | 0.001667 | 0.002586 | 0.010923 | +0.008337 | MATCH 100% |
| | 5 | WEB | 0.001667 | 0.001607 | 0.047136 | +0.045529 | MATCH 100% |
| | 6 | BOT | 0.001667 | 0.001063 | 0.002907 | +0.001844 | MATCH 100% |
| **XGBoost** | 1 | FTP-BRUTE | 0.001667 | 0.002097 | 0.004226 | +0.002129 | MATCH 100% |
| | 2 | DOS-SLOWLORIS | 0.001667 | 0.001694 | 0.005626 | +0.003932 | MATCH 100% |
| | 3 | DOS-SLOWHTTPTEST | 0.001667 | 0.002103 | 0.018101 | +0.015998 | MATCH 100% |
| | 4 | DOS-GOLDENEYE | 0.001667 | 0.003013 | 0.108989 | +0.105976 | MATCH 100% |
| | 5 | WEB | 0.001667 | 0.002044 | 0.019041 | +0.016997 | MATCH 100% |
| | 6 | BOT | 0.001667 | 0.004554 | 0.017456 | +0.012902 | MATCH 100% |
| **Random Forest** | 1 | FTP-BRUTE | 0.001667 | 0.000000 | 0.013333 | +0.013333 | MATCH 100% |
| | 2 | DOS-SLOWLORIS | 0.001667 | 0.006667 | 0.020000 | +0.013333 | MATCH 100% |
| | 3 | DOS-SLOWHTTPTEST | 0.001667 | 0.003333 | 0.016667 | +0.013334 | MATCH 100% |
| | 4 | DOS-GOLDENEYE | 0.001667 | 0.010000 | 0.186667 | +0.176667 | MATCH 100% |
| | 5 | WEB | 0.001667 | 0.020000 | 0.066667 | +0.046667 | MATCH 100% |
| | 6 | BOT | 0.001667 | 0.020000 | 0.066667 | +0.046667 | MATCH 100% |


### Complete Calibration Thresholds: SEVERITY_WEIGHTED Allocation Scheme (Direct from `calibration_thresholds.json`)

| Detector | Channel ID | Channel Name | Severity Weight | Severity Budget | $M_1$ Threshold (Pooled) | $M_2$ Threshold (Window CRC) | Difference ($\Delta\tau = M_2 - M_1$) | Audit Status |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** | 1 | FTP-BRUTE | 0.3333 | 0.003333 | 0.001695 | 0.002548 | +0.000853 | MATCH 100% |
| | 2 | DOS-SLOWLORIS | 0.1111 | 0.001111 | 0.001853 | 0.007026 | +0.005173 | MATCH 100% |
| | 3 | DOS-SLOWHTTPTEST | 0.1111 | 0.001111 | 0.002858 | 0.786862 | +0.784004 | MATCH 100% |
| | 4 | DOS-GOLDENEYE | 0.1111 | 0.001111 | 0.003052 | 0.013806 | +0.010754 | MATCH 100% |
| | 5 | WEB | 0.2222 | 0.002222 | 0.001010 | 0.022182 | +0.021172 | MATCH 100% |
| | 6 | BOT | 0.1111 | 0.001111 | 0.001750 | 0.054739 | +0.052989 | MATCH 100% |
| **XGBoost** | 1 | FTP-BRUTE | 0.3333 | 0.003333 | 0.001287 | 0.002600 | +0.001313 | MATCH 100% |
| | 2 | DOS-SLOWLORIS | 0.1111 | 0.001111 | 0.002140 | 0.005633 | +0.003493 | MATCH 100% |
| | 3 | DOS-SLOWHTTPTEST | 0.1111 | 0.001111 | 0.003302 | 0.126413 | +0.123111 | MATCH 100% |
| | 4 | DOS-GOLDENEYE | 0.1111 | 0.001111 | 0.003909 | 0.152743 | +0.148834 | MATCH 100% |
| | 5 | WEB | 0.2222 | 0.002222 | 0.001360 | 0.019041 | +0.017681 | MATCH 100% |
| | 6 | BOT | 0.1111 | 0.001111 | 0.013565 | 0.017962 | +0.004397 | MATCH 100% |
| **Random Forest** | 1 | FTP-BRUTE | 0.3333 | 0.003333 | 0.000000 | 0.000000 | 0.000000 | MATCH 100% |
| | 2 | DOS-SLOWLORIS | 0.1111 | 0.001111 | 0.006667 | 0.020000 | +0.013333 | MATCH 100% |
| | 3 | DOS-SLOWHTTPTEST | 0.1111 | 0.001111 | 0.006667 | 0.020000 | +0.013333 | MATCH 100% |
| | 4 | DOS-GOLDENEYE | 0.1111 | 0.001111 | 0.013333 | 0.253333 | +0.240000 | MATCH 100% |
| | 5 | WEB | 0.2222 | 0.002222 | 0.013333 | 0.056667 | +0.043334 | MATCH 100% |
| | 6 | BOT | 0.1111 | 0.001111 | 0.026667 | 0.156089 | +0.129422 | MATCH 100% |

All 72 threshold values match `06_CALIBRATION_OUTPUTS/calibration_thresholds.json` and `PHASE4_CALIBRATION_AUDIT.csv` 100%.

---

## 4. Empirical Within-Distribution Recall (HOLDOUT Partition)

To evaluate real detector recall differentiation where the 6 attack classes actually exist, evaluation was conducted on `holdout.parquet` (52,918 flows; 6,704 monitored attack flows). Full per-channel metrics across all models, seeds, and decision layers are published in `PHASE4_PER_CHANNEL_RECALL_AUDIT.csv` (270 rows).

Representative seed-2026 recall values on the Holdout partition:
- **LightGBM:**
  - FTP-Brute: $M_1 = 0.993069, M_2 = 0.991808$
  - DoS-Slowloris: $M_1 = 0.801382, M_2 = 0.000000$ (suppressed by CRC threshold $\tau=0.00703$ under test conditions)
  - DoS-Slowhttptest: $M_1 = 0.428571, M_2 = 0.000000$
  - DoS-GoldenEye: $M_1 = 0.864431, M_2 = 0.000000$
  - Web: $M_1 = 0.926606, M_2 = 0.000000$
  - Bot: $M_1 = 0.030055, M_2 = 0.000000$
- **Random Forest:**
  - FTP-Brute: $M_1 = 0.995589, M_2 = 0.994959$
  - DoS-Slowloris: $M_1 = 0.971503, M_2 = 0.647668$
  - DoS-Slowhttptest: $M_1 = 0.996360, M_2 = 0.000000$
  - DoS-GoldenEye: $M_1 = 0.995627, M_2 = 0.940233$
  - Web: $M_1 = 0.940367, M_2 = 0.928899$
  - Bot: $M_1 = 0.019126, M_2 = 0.019126$

This empirical holdout evidence demonstrates that $M_1$ and $M_2$ operate with distinct trade-offs on within-distribution traffic, confirming that the zero difference observed on `test.parquet` is strictly a consequence of test set composition ($N_c = 0$), not mathematical or functional equivalence.


### XGBoost Checkpoint and Score-Matrix Lineage Statement (Condition C17)
The three XGBoost checkpoint files are byte-identical. However, the seed-2027 and seed-2028 score matrices differ from the seed-2026 matrices across the evaluated partitions. Therefore, checkpoint-level identity is established, but score-level reproducibility across these seed-labelled matrices is not established. The available archived evidence does not determine the cause of the discrepancy. The confirmatory tests used the seed-2026 fit, and no seed-level prediction reproducibility claim is made.
