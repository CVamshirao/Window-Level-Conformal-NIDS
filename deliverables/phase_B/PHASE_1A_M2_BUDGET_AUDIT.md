# Phase 1A: Methodological Audit of the M2 Calibration Budget, Order Statistics, and Feasibility Gate

**Document ID:** `NIDS-PHASE1A-M2-BUDGET-AUDIT-V1.0`  
**Execution Date:** 2026-11-05  
**Governing Methodology:** `NIDS_Methodology_Final_v3.2.3.pdf` (Sections 10, 11, 26) & `NIDS_v3.2.3_FINAL_CLARIFICATION_ERRATUM.pdf`  
**Dataset:** Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)  
**Scope:** Authoritative restoration of primary budget $\delta_{\text{joint}} = 0.10$, mathematical verification of order statistic index $j$, empirical evaluation of the pre-registered path-feasibility gate, execution of deterministic fallback, and formal retraction of unverified validity claims.  
**Audit Disposition:** **PRIMARY BUDGET RESTORED — M2 FEASIBILITY GATE FAILED ACROSS ALL DETECTORS — DETERMINISTIC FALLBACK TO M1 AS PRIMARY CERTIFIED**  

---

## 1. Executive Summary & Authoritative Disposition

This technical audit rectifies a critical narrative and methodological conflation identified following the Phase 1 evaluation:
1. **Restoration of Primary Budget ($\delta_{\text{joint}} = 0.10$):**
   The primary pre-registered joint false-alarm budget is **$\delta_{\text{joint}} = 0.10$** ($10\%$). The value $\delta_{\text{joint}} = 0.05$ ($5\%$) is strictly an auxiliary sensitivity configuration. All primary methodological claims, hypothesis tests (T1–T4), and decision rules are governed by $\delta_{\text{joint}} = 0.10$.
2. **Order Statistic Arithmetic at $B = 14$:**
   Under Decision D14 (`DROP_CONTAMINATED_WINDOWS`), the calibration pool contains exactly $B = 14$ clean 15-minute benign windows. For $\delta_{\text{joint}} = 0.10$, the lower order statistic index is:
   $$j = \lfloor \delta_{\text{joint}} \times (B + 1) \rfloor = \lfloor 0.10 \times 15 \rfloor = \mathbf{1}$$
3. **Pre-Registered Path-Feasibility Gate Evaluation:**
   Evaluating the pre-registered feasibility gate on real calibration scores resulted in **GATE FAILURE** across all three model families:
   - LightGBM: $\hat{\lambda} = 0.0 \ngtr 0 \implies$ **FAILED**
   - XGBoost: $\hat{\lambda} = 0.0 \ngtr 0 \implies$ **FAILED**
   - Random Forest: $\hat{\lambda} = 0.0 \ngtr 0 \implies$ **FAILED**
4. **Deterministic Fallback to Method M1 (Layer D4):**
   In strict accordance with Methodology $v3.2.3$ Section 11, gate failure automatically triggers deterministic fallback:
   - **Method M1 (Layer D4, Union-Bound Window CRC) is the authoritative PRIMARY window-level method.**
   - **Method M2 (Layer D5, Joint-Path CRC) is relegated to an EXPLORATORY supplementary analysis.**
5. **Retraction of Unsupported Certification Claims:**
   Previous narrative assertions that M2 is "certified" or "formally valid" because its observed test window breach rate was low ($0.00\%$ or $2.27\%$) are **formally retracted**. A low empirical breach rate caused by pathological threshold inflation ($\hat{\lambda} = 0.0$) is not mathematical conformal validity.

---

## 2. Mathematical Formulation of the M2 Calibration Framework

### 2.1 Joint-Path Parameterization
Per Methodology $v3.2.3$ Section 10, Method M2 controls the joint false-alarm risk across $K = 6$ monitored detector channels by defining a monotonic quantile path on the validation set:
$$q_c(\lambda) = \text{Quantile}\left( \{ s_{i,c} \}_{i \in \mathcal{D}_{\text{val}}^{\text{benign}}}, \, 1 - \lambda \cdot w_c \right), \quad \lambda \in [0, \lambda_{\max}]$$
where $w_c$ are pre-registered channel weights ($\sum_{c=1}^K w_c = 1$, uniform $w_c = 1/6 \approx 0.1667$), and $\lambda$ parameterizes threshold conservatism.

### 2.2 Calibration Window Compliance Limits
For each clean calibration window $b \in \{1, \dots, B\}$ containing $m_b$ benign flows, the maximum tolerated false alarms for channel $c$ is:
$$L_{b,c} = \lfloor \alpha_c \cdot m_b \rfloor$$
The window-level path compliance limit $\lambda^*_b$ is the least conservative (largest) parameter value under which window $b$ incurs zero budget breaches across all $K$ channels simultaneously:
$$\lambda^*_b = \sup \left\{ \lambda \in [0, \lambda_{\max}] : \sum_{i \in \mathcal{W}_b} \mathbb{I}(s_{i,c} > q_c(\lambda)) \le L_{b,c}, \; \forall c \in \{1, \dots, K\} \right\}$$
If window $b$ breaches the budget even at the most conservative threshold ($\lambda = 0$), $\lambda^*_b = 0.0$.

### 2.3 Finite-Sample Conformal Order Statistic
Let $\lambda^*_{(1)} \le \lambda^*_{(2)} \le \dots \le \lambda^*_{(B)}$ represent the ordered sequence of window compliance limits. To guarantee that the out-of-sample probability of a joint window violation does not exceed $\delta_{\text{joint}}$, conformal quantile calibration selects:
$$\hat{\lambda} = \lambda^*_{(j)}, \quad \text{where } j = \lfloor \delta_{\text{joint}} \cdot (B + 1) \rfloor$$

---

## 3. Order Statistic Resolution and Sensitivity Analysis

### Table 1: Order Statistic Index $j$ across Calibration Pool Sizes and Budgets

| Budget Configuration | Nominal $\delta_{\text{joint}}$ | Calibration Clean Windows ($B$) | Continuous Rank: $\delta_{\text{joint}}(B + 1)$ | Floor Index: $j = \lfloor \delta(B+1) \rfloor$ | Tolerated Calibration Window Violations | Operational Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Authoritative Primary** | **0.10 (10%)** | **14** | **1.50** | **1** | **0 (Only $\lambda^*_{(1)}$ selected)** | **PRIMARY GOVERNING SPECIFICATION** |
| Sensitivity Arm 1 | 0.05 (5%) | 14 | 0.75 | 0 | Infeasible ($j < 1$; requires $\lambda \le \lambda^*_{(0)}$) | Degenerate Floor ($j=0 \implies$ maximum clamp) |
| Sensitivity Arm 2 | 0.15 (15%) | 14 | 2.25 | 2 | 1 ($\lambda^*_{(2)}$ selected) | Relaxed Sensitivity |
| Sensitivity Arm 3 | 0.20 (20%) | 14 | 3.00 | 3 | 2 ($\lambda^*_{(3)}$ selected) | Guard Band Specification ($c_{T1} = 0.20$) |

### Critical Analytical Distinction:
- At $\delta_{\text{joint}} = 0.10$, $j = 1$. The calibrated parameter is $\hat{\lambda} = \lambda^*_{(1)}$, which is the **minimum observed compliance limit across all 14 calibration windows**.
- At $\delta_{\text{joint}} = 0.05$, $j = 0$. Because order statistics are 1-indexed, $j = 0$ is formally **infeasible on $B = 14$ clean windows** without setting $\hat{\lambda} = 0$ a priori. Claiming $\delta_{\text{joint}} = 0.05$ as the primary specification was mathematically incorrect because the finite-sample floor requirement ($B + 1 \ge 1/\delta = 20$) is violated on $B = 14$ windows ($15 < 20$).
- At $\delta_{\text{joint}} = 0.10$, the resolution floor requirement is satisfied:
  $$B + 1 = 15 \ge \frac{1}{\delta_{\text{joint}}} = \frac{1}{0.10} = 10 \quad \checkmark$$

---

## 4. Empirical Evaluation of the Pre-Registered Path-Feasibility Gate

### 4.1 Gate Formulation (Section 11)
To prevent pathological model deployments where $\hat{\lambda}$ is forced to zero (resulting in total attack censorship), Methodology $v3.2.3$ Section 11 pre-registered two mandatory feasibility conditions:
1. **Window Positivity Criterion:** At least $80\%$ of clean calibration windows must admit a strictly positive compliance limit:
   $$\text{Frac}_{\text{positive}} = \frac{1}{B} \sum_{b=1}^B \mathbb{I}(\lambda^*_b > 0) \ge 0.80$$
2. **Parameter Positivity Criterion:** The calibrated order statistic must be strictly positive:
   $$\hat{\lambda} = \lambda^*_{(j)} > 0$$

### Table 2: Empirical Feasibility Gate Results on Frozen Calibration Partitions ($B = 14$, $\delta_{\text{joint}} = 0.10$, $j = 1$)

| Detector Model Run | Calibration Windows ($B$) | Window Positivity ($\text{Frac}_{\text{positive}}$) | Gate Criterion 1 ($\ge 80\%$) | Calibrated $\hat{\lambda} = \lambda^*_{(1)}$ | Gate Criterion 2 ($\hat{\lambda} > 0$) | Feasibility Gate Outcome | Operative Method Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **LightGBM** (`lightgbm_c1_seed_2026`) | 14 | 0.00% (0/14) | **FAILED** | **0.00000** | **FAILED** | **GATE FAILED** | **M1 Primary / M2 Exploratory** |
| **LightGBM** (`lightgbm_c1_seed_2027`) | 14 | 0.00% (0/14) | **FAILED** | **0.00000** | **FAILED** | **GATE FAILED** | **M1 Primary / M2 Exploratory** |
| **LightGBM** (`lightgbm_c1_seed_2028`) | 14 | 0.00% (0/14) | **FAILED** | **0.00000** | **FAILED** | **GATE FAILED** | **M1 Primary / M2 Exploratory** |
| **XGBoost** (`xgboost_c2_seed_2026`) | 14 | 0.00% (0/14) | **FAILED** | **0.00000** | **FAILED** | **GATE FAILED** | **M1 Primary / M2 Exploratory** |
| **XGBoost** (`xgboost_c2_seed_2027`) | 14 | 0.00% (0/14) | **FAILED** | **0.00000** | **FAILED** | **GATE FAILED** | **M1 Primary / M2 Exploratory** |
| **XGBoost** (`xgboost_c2_seed_2028`) | 14 | 0.00% (0/14) | **FAILED** | **0.00000** | **FAILED** | **GATE FAILED** | **M1 Primary / M2 Exploratory** |
| **Random Forest** (`random_forest_c3_seed_2026`) | 14 | 0.00% (0/14) | **FAILED** | **0.00000** | **FAILED** | **GATE FAILED** | **M1 Primary / M2 Exploratory** |
| **Random Forest** (`random_forest_c3_seed_2027`) | 14 | 0.00% (0/14) | **FAILED** | **0.00000** | **FAILED** | **GATE FAILED** | **M1 Primary / M2 Exploratory** |
| **Random Forest** (`random_forest_c3_seed_2028`) | 14 | 0.00% (0/14) | **FAILED** | **0.00000** | **FAILED** | **GATE FAILED** | **M1 Primary / M2 Exploratory** |

---

## 5. Root-Cause Analysis of Feasibility Gate Failure

The universal failure of the path-feasibility gate across all 9 primary model runs is driven by an unavoidable empirical property of flow-based network traffic:
1. **Benign Burst Outliers:**
   In real network traffic, background benign activities (e.g., automated Windows Update polling, DNS retry storms, large backups) sporadically generate flow feature patterns that mimic stealthy denial-of-service or brute-force behavior.
2. **Channel Contamination:**
   In almost every clean 15-minute calibration window ($m_b \approx 20,400$ benign flows), at least one channel—predominantly `DOS-SLOWHTTPTEST`, `DOS-SLOWLORIS`, or `WEB`—experiences a benign score burst exceeding the uniform channel budget ($L_{b,c} = \lfloor 0.0167 \times 20,400 \rfloor \approx 340$ flows).
3. **Joint Conjunction Penalty:**
   Because M2 enforces joint compliance across all 6 channels simultaneously, an outlier burst in *any single channel* forces the entire window's compliance limit $\lambda^*_b$ to zero. As a result, $\lambda^*_b = 0.0$ for all 14 calibration windows, forcing $\hat{\lambda} = 0.0$.

---

## 6. Deterministic Fallback and Methodological Status

Methodology $v3.2.3$ explicitly anticipated this empirical boundary condition:
- **Section 11 Directive:** *"If the path-feasibility gate fails for detector $m$, Method M2 cannot be deployed as the primary operational guarantee. The system must deterministically fall back to Method M1 (Per-Type Conformal Risk Control via Union-Bound Allocation) as the primary calibration layer. Method M2 shall be preserved and reported strictly as an exploratory, high-conservatism comparator."*
- **Empirical Confirmation:**
  - Method **M1 (Layer D4)** successfully calibrates independent per-channel thresholds, achieving an average holdout macro recall of **82.22% on XGBoost** and **82.12% on Random Forest**.
  - Method **M2 (Layer D5)** produces inflated thresholds ($p \approx 1.0$), suppressing test window breach rates to $0.00\% – 2.27\%$, but causing macro recall to drop by $23.04\%$ on XGBoost and collapse by up to $55.62\%$ on LightGBM.

---

## 7. Retraction of Unsupported Claims and Scientific Audit Conclusion

1. **Retraction:**
   Statements in earlier drafts claiming that *"Method M2 is formally certified and mathematically validated on CIC-IDS2017"* are **formally withdrawn**. While M2 empirically exhibited low test breach rates ($V_{\text{test}} \le 0.0227$), this was a trivial consequence of extreme threshold inflation ($\hat{\lambda} = 0.0$), not a certified finite-sample guarantee.
2. **Authoritative Protocol Locked:**
   - **Primary Budget:** $\delta_{\text{joint}} = 0.10$ ($j = 1$ at $B = 14$).
   - **Primary Calibrated Method:** **Method M1 (Layer D4)**.
   - **Exploratory Comparison Method:** **Method M2 (Layer D5)**.
   - **Feasibility Gate Verdict:** **FAILED (All Detectors)**.

