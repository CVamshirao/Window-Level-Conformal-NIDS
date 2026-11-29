# PHASE 2: FINAL METHODOLOGY ALIGNMENT AND MATHEMATICAL FORMULATION

**Project:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Status:** Frozen Methodology Specification for Phase 2  
**Date:** November 2026  

---

## 1. Executive Summary

This document establishes the authoritative mathematical and methodological framework governing Phase 2 multi-dataset training and calibration. In accordance with the governing instructions, Phase 2 strictly preserves the **$K=6$ monitored attack channel structure** from NIDS Methodology Final v3.2.3, enforces the authoritative primary budget $\delta_{\text{joint}} = 0.10$ ($\delta_{\text{joint}} = 0.05$ as sensitivity), recalculates M1/M2 feasibility rules for both CIC-IDS2017 and CSE-CIC-IDS2018, and delineates the exact epistemic boundary between certified intra-dataset conformal guarantees and uncertified cross-dataset generalization stress-tests.

---

## 2. Mathematical Formulation: Decision Layers D0 to D5

To prevent terminology drift, all detection and calibration layers are defined strictly per Methodology v3.2.3:

```
+--------------------------------------------------------------------------------------------------+
|                                    NIDS DECISION LAYERS (D0 - D5)                                |
+--------------------------------------------------------------------------------------------------+
| Layer | Name                                        | Decision Rule / Threshold Mechanism       |
+-------+---------------------------------------------+--------------------------------------------+
| D0    | Uncalibrated Raw Argmax / Standard 0.5     | y_hat = argmax_k p_k(x)                   |
| D1    | Global Fixed Score Threshold                | Flag if max_{k>=1} p_k(x) >= tau_global   |
| D2    | Flow-Level Split Conformal (Marginal)       | Standard conformal quantile on flow scores|
| D3    | Pooled Window-Level Calibration             | Single pooled non-conformity score         |
| D4=M1 | Per-Type Window Conformal (Union Bound)     | Independent tau_c per channel (delta_c)   |
| D5=M2 | Joint-Path Window Conformal Risk Control    | Quantile path with feasibility gate        |
+--------------------------------------------------------------------------------------------------+
```

---

## 3. Class Taxonomy and Budget Allocation ($K=6$)

### 3.1 Closed-World Primary Monitored Channels
The primary multi-class classifiers (LightGBM, XGBoost, and Random Forest) are trained across exactly $K=6$ monitored attack classes plus the background benign class ($C=7$ total classes):
- **Class 0:** `BENIGN`
- **Class 1:** `FTP-BRUTE`
- **Class 2:** `DOS-SLOWLORIS`
- **Class 3:** `DOS-SLOWHTTPTEST`
- **Class 4:** `DOS-GOLDENEYE`
- **Class 5:** `WEB`
- **Class 6:** `BOT`

### 3.2 Treatment of Open-World and Additional Attacks
Additional attack categories present in CIC-IDS2017 and CSE-CIC-IDS2018 are **strictly excluded from the primary $K=6$ loss function** and evaluated as open-world categories:
1. **DoS Hulk:** Massive volumetric attack ($231,073$ flows in 2017; $461,912$ flows in 2018). Withheld from primary training to prevent loss domination; evaluated as an open-world stress test (retaining the isolated A7-H arm for ablation).
2. **DDoS (HOIC / LOIC):** Evaluated strictly out-of-session in the test partitions.
3. **PortScan:** Evaluated in the Friday test partition of CIC-IDS2017 ($158,558$ test flows).
4. **SSH-Brute:** Evaluated as an open-world category in test partitions.
5. **Infiltration & Heartbleed:** Designated as Excluded-Tiny categories ($N < 50$ flows in 2017).

---

## 4. Conformal Calibration Mechanics: M1 and M2

Let $\mathcal{W}_b = \{x_1^{(b)}, \dots, x_{N_b}^{(b)}\}$ denote a 15-minute calibration window containing only benign flows ($y_i = \text{BENIGN}$). For each monitored attack channel $c \in \{1, \dots, 6\}$, the detector computes a non-conformity score $S_{i,c} = p_c(x_i)$.

The window-level maximum non-conformity score for channel $c$ in calibration window $b$ is:
$$M_{b,c} = \max_{x_i \in \mathcal{W}_b} p_c(x_i)$$

The operational requirement is window-level false-alarm budget control: across an evaluation window, at most $k^* = 0$ false alarms may be generated for channel $c$. A window breach occurs if $\exists x_i \in \mathcal{W}_b$ such that $p_c(x_i) \ge \tau_c$, which is equivalent to $M_{b,c} \ge \tau_c$.

### 4.1 M1 Calibration: Per-Channel Union-Bound Allocation
Under Methodology v3.2.3, the joint false-alarm budget across all $K=6$ channels is bounded using the Boole-Fréchet union bound:
$$\mathbb{P}\left(\bigcup_{c=1}^K \{M_c \ge \tau_c\}\right) \le \sum_{c=1}^K \mathbb{P}(M_c \ge \tau_c) \le \sum_{c=1}^K \delta_c = \delta_{\text{joint}}$$

Under equal channel weighting ($w_c = 1/6$):
$$\delta_c = \frac{\delta_{\text{joint}}}{K} = \frac{0.10}{6} \approx 0.016667 \quad (\text{Sensitivity: } \delta_c = \frac{0.05}{6} \approx 0.008333)$$

Given $B$ clean benign calibration windows, order statistics are selected via:
$$j = \lfloor \delta_c (B + 1) \rfloor$$

1. **For CIC-IDS2017 ($B=14$ clean windows):**
   $$j = \lfloor 0.016667 \times 15 \rfloor = \lfloor 0.25 \rfloor = 0$$
   Because $j=0$, no window breaches are permitted during calibration. The calibrated threshold $\tau_c$ is selected as the supremum across all 14 calibration windows:
   $$\tau_c = \max_{b=1, \dots, 14} M_{b,c}$$
2. **For CSE-CIC-IDS2018 ($B=53$ clean windows):**
   $$j = \lfloor 0.016667 \times 54 \rfloor = \lfloor 0.90 \rfloor = 0 \implies \tau_c = \max_{b=1, \dots, 53} M_{b,c}$$

### 4.2 M2 Calibration: Joint-Path Conformal Risk Control & Feasibility Gate
M2 constructs a parameterized joint threshold path $\boldsymbol{\tau}(\lambda) = (\tau_1(\lambda), \dots, \tau_K(\lambda))$ on the validation partition, where $\lambda \in [0, 1]$ controls simultaneous threshold relaxation.

For joint violation probability $\delta_{\text{joint}} = 0.10$:
- **For $B=14$ (CIC-IDS2017):**
  $$j_{\text{joint}} = \lfloor \delta_{\text{joint}} (B + 1) \rfloor = \lfloor 0.10 \times 15 \rfloor = 1$$
  Exactly one window breach is permitted on the joint path across the 14 calibration windows.
- **For $B=53$ (CSE-CIC-IDS2018):**
  $$j_{\text{joint}} = \lfloor 0.10 \times 54 \rfloor = 5$$
  Up to five window breaches are permitted on the joint path across the 53 calibration windows.

#### The Mandatory M2 Feasibility Gate:
The M2 path compliance limit requires that the joint path satisfies monotonicity and bounded risk on the calibration pool. 
- **Prescribed Fallback Rule:** If the validation-derived path $\boldsymbol{\tau}(\lambda)$ fails the pre-registered feasibility condition (e.g. if the maximum calibration score exceeds the path domain, or if required channel coverage cannot be satisfied), **the detector fails the feasibility gate and falls back to M1 as the primary certified method**.
- M2 must NEVER be claimed as formally valid where the feasibility gate failed.

---

## 5. Conformal Guarantee Boundaries: Intra-Dataset vs. Cross-Dataset

```
+---------------------------------------------------------------------------------------------------+
|                              CONFORMAL CERTIFICATION BOUNDARY MATRIX                              |
+---------------------------------------------------------------------------------------------------+
| Evaluation Regime                  | Exchangeability Status | Finite-Sample Conformal Validity    |
+------------------------------------+------------------------+-------------------------------------+
| 2017 Calib -> 2017 Test            | Satisfied              | CERTIFIED FORMALLY (M1 / M2 Gate)   |
| 2018 Calib -> 2018 Test            | Satisfied              | CERTIFIED FORMALLY (M1 / M2 Gate)   |
| Combined Calib -> 2017 & 2018 Test | Conditionally Valid   | Certified Intra-Environment Only    |
| 2017 Calib -> 2018 Test (Transfer) | VIOLATED (Domain Shift)| UNCERTIFIED (Stress-Test Only)      |
| 2018 Calib -> 2017 Test (Transfer) | VIOLATED (Domain Shift)| UNCERTIFIED (Stress-Test Only)      |
+---------------------------------------------------------------------------------------------------+
```

### 5.1 Intra-Dataset Exchangeability
Within a continuous experimental testbed (e.g. CIC-IDS2017 university network or CSE-CIC-IDS2018 AWS VPC), the non-conformity scores of benign calibration windows and benign test windows satisfy exchangeability. Under exchangeability, the split-conformal coverage theorem guarantees that:
$$\mathbb{P}\left(\sum_{x_i \in \mathcal{W}_{\text{test}}} \mathbb{I}\{p_c(x_i) \ge \tau_c\} > k^*\right) \le \delta_c$$

### 5.2 Cross-Dataset Non-Exchangeability
When transferring models and thresholds across datasets:
1. Network topology shifts from a university subnet (`192.168.10.0/24`) to an AWS cloud VPC (`172.31.0.0/16`).
2. Operating systems, background traffic distributions, and daemon services differ fundamentally.
3. Feature distributions experience covariate shift: $P_{2017}(X) \ne P_{2018}(X)$.

Consequently, **exchangeability is violated**. Cross-dataset transfer results must be documented strictly as **empirical generalization stress-tests**. The dissertation manuscript will not assert mathematical conformal guarantees for cross-dataset transfer.

---

## 6. Preprocessing and Feature Pipeline Rigor

To prevent subtle information leakage across partitions:
1. **73 Canonical Features:** The 73 features listed in `PHASE_2_FINAL_FEATURE_SCHEMA.csv` are extracted strictly by column name matching, completely eliminating positional column indexing bugs.
2. **Training-Fitted Statistics:**
   - Imputation medians for `Flow Bytes/s` and `Flow Packets/s` are fitted **strictly on the Training split**.
   - Clipping percentiles (99.9th percentile) are computed **strictly on the Training split**.
3. **Frozen Transformation:** The exact fitted statistics from Training are applied directly to Validation, Calibration, and Test splits. No statistics are re-computed on evaluation partitions.

