# PHASE 2: GOVERNING METHODOLOGY COMPLIANCE AUDIT

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Authoritative Methodology Compliance Audit  
**Date:** November 2026  

---

## 1. Executive Summary & Audit Mandate

This document formally aligns the Phase 2 multi-dataset experimental design with the authoritative specifications of **NIDS Methodology Final v3.2.3** and its **Final Clarification Erratum**. 

Recent preliminary draft documents introduced two terminological and conceptual deviations from the governing methodology:
1. Conflating the two-tier risk parameterization ($\alpha_{\text{joint}}$ and $\delta_{\text{joint}}$) with a single maximum-score, zero-false-alarm ($k^* = 0$) rule.
2. Stating that Method M2 is certified prior to training and evaluating the real models through the pre-registered feasibility gate.

This audit definitively corrects these deviations, restores the exact mathematical formulation of window false-alarm fractions, re-establishes the distinct roles of $\alpha_{\text{joint}} = 0.01$ and $\delta_{\text{joint}} = 0.10$, details the $(k_{b,c} + 1)$-th score compliance onset, and locks the primary training constraints.

---

## 2. Restoration of the Governing False-Alarm Definition

Under NIDS Methodology Final v3.2.3 Section 8, the intrusion detection system enforces a **two-tier conformal false-alarm budget**:
- **Tier 1 (Within-Window False-Alarm Fraction $\alpha$):** Limits the proportion of benign flows in an operational window that may trigger an alarm.
- **Tier 2 (Window Violation Probability $\delta$):** Limits the probability that an operational window exceeds its Tier 1 budget.

```
+-------------------------------------------------------------------------------------------------------+
|                                    TWO-TIER CONFORMAL RISK PARAMETERS                                 |
+-------------------------------------------------------------------------------------------------------+
| Parameter          | Mathematical Meaning                                  | Pre-Registered Value     |
+--------------------+-------------------------------------------------------+--------------------------+
| alpha_joint        | Maximum allowable joint within-window false alarm rate| 0.01 (1.0% of benign flows)|
| alpha_c (Uniform)  | Per-channel within-window false alarm budget (M1)     | alpha_joint / 6 = 0.001667|
| delta_joint        | Maximum allowable probability of window-level breach  | 0.10 (10% of windows)    |
| delta_c (Uniform)  | Per-channel window violation budget (M1)              | delta_joint / 6 = 0.016667|
+-------------------------------------------------------------------------------------------------------+
```

### 2.1 The Per-Channel Window False-Alarm Fraction $F_{b,c}(\theta)$
Let $\mathcal{W}_b = \{x_1^{(b)}, \dots, x_{m_b}^{(b)}\}$ denote the set of $m_b$ benign flows in 15-minute operational window $b$. For channel $c \in \{1, \dots, K\}$ and classification threshold $\theta \in [0, 1]$, the **empirical within-window false-alarm fraction** is defined strictly as:
$$F_{b,c}(\theta) = \frac{1}{m_b} \sum_{i=1}^{m_b} \mathbb{I}\{p_c(x_i^{(b)}) > \theta\}$$

A window $b$ is compliant with channel budget $\alpha_c$ if and only if:
$$F_{b,c}(\theta) \le \alpha_c$$

### 2.2 The Compliance Count $k_{b,c}$ and the $(k_{b,c} + 1)$-th Largest Score Onset
The condition $F_{b,c}(\theta) \le \alpha_c$ is equivalent to bounding the absolute number of false alarms in window $b$:
$$\sum_{i=1}^{m_b} \mathbb{I}\{p_c(x_i^{(b)}) > \theta\} \le k_{b,c}, \quad \text{where } k_{b,c} = \lfloor \alpha_c \cdot m_b \rfloor$$

Let $s_{(1), c}^{(b)} \ge s_{(2), c}^{(b)} \ge \dots \ge s_{(m_b), c}^{(b)}$ denote the benign scores of window $b$ sorted in **descending order**.
- The number of flows with score strictly greater than threshold $\theta$ is at most $k_{b,c}$ if and only if:
  $$\theta \ge s_{(k_{b,c} + 1), c}^{(b)}$$
- Therefore, the **exact compliance onset** for channel $c$ in window $b$ is:
  $$\Omega_{b,c} = s_{(k_{b,c} + 1), c}^{(b)}$$
- Any threshold $\theta \ge \Omega_{b,c}$ guarantees that at most $k_{b,c}$ benign flows trigger false alarms, satisfying $F_{b,c}(\theta) \le \alpha_c$.

### 2.3 Refutation of the Conflated Maximum-Score Rule ($k^* = 0$)
In preliminary scratchpad notes, setting $\theta = \max s_i$ was referenced as a zero-false-alarm rule ($k^* = 0$). 
- Under v3.2.3, when $m_b < 1/\alpha_c = 600$, $\lfloor \alpha_c \cdot m_b \rfloor = 0$, meaning $k_{b,c} = 0$, in which case the $(k_{b,c} + 1)$-th score coincides with the 1st largest score (the window maximum).
- However, for large windows where $m_b \ge 600$ (e.g. typical 15-minute windows containing $10,000$ to $50,000$ benign flows), $k_{b,c} = \lfloor 0.001667 \times m_b \rfloor \ge 16$.
- In those windows, the compliance onset is **strictly the $(k_{b,c} + 1)$-th score**, NOT the maximum.
- Replacing the governing definition with a maximum-score rule violates v3.2.3. The governing definition $F_{b,c}(\theta) \le \alpha_c$ and onset $\Omega_{b,c} = s_{(k_{b,c} + 1), c}^{(b)}$ are hereby formally restored.

---

## 3. Restoration of the Governing Method M2 Formulation

### 3.1 Validation-Derived Quantile Path $\boldsymbol{\theta}(\lambda)$
In accordance with v3.2.3 Section 11, Method M2 constructs a parameterized joint threshold vector on the **validation partition benign flows** ($\mathcal{D}_{\text{val}}^{\text{benign}}$):
$$\theta_c(\lambda) = Q_c(1 - \lambda \cdot w_c), \quad c \in \{1, \dots, K\}$$
where:
- $Q_c(p)$ is the empirical quantile function of channel $c$ scores across all validation benign flows.
- $w = (w_1, \dots, w_K)$ are the pre-registered channel severity weights:
  $$w = \left(\frac{3}{9}, \frac{1}{9}, \frac{1}{9}, \frac{1}{9}, \frac{2}{9}, \frac{1}{9}\right)$$
  for `FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, `WEB`, and `BOT`.
- $\lambda \in [0, \lambda_{\max}]$ is the scalar joint path parameter, with:
  $$\lambda_{\max} = \min_{c} \frac{1}{w_c} = \frac{1}{3/9} = 3.0$$

### 3.2 Calibration Window Compliance $\lambda_b^*$ via Breakpoint Method
For each clean calibration window $b \in \{1, \dots, B\}$:
1. Compute the per-channel compliance onset $\Omega_{b,c} = s_{(k_{b,c} + 1), c}^{(b)}$.
2. A calibration window is compliant with joint budget $\boldsymbol{\alpha}$ at parameter $\lambda$ if and only if:
   $$\theta_c(\lambda) \ge \Omega_{b,c} \quad \forall c \in \{1, \dots, K\}$$
3. Because $\theta_c(\lambda)$ is monotonically non-increasing in $\lambda$, the maximum allowable parameter for window $b$ is:
   $$\lambda_b^* = \max \{\lambda \in [0, \lambda_{\max}] : \theta_c(\lambda) \ge \Omega_{b,c} \quad \forall c \in \{1, \dots, K\}\}$$
   If no $\lambda \ge 0$ satisfies the condition, $\lambda_b^* = 0$.

### 3.3 Calibrated Operating Point $\hat{\lambda}$
Let $\lambda_{(1)}^* \le \lambda_{(2)}^* \le \dots \le \lambda_{(B)}^*$ denote the sorted calibration compliance parameters.
Under Tier 2 window budget $\delta_{\text{joint}} = 0.10$, the index is chosen via:
$$j = \lfloor \delta_{\text{joint}} \cdot (B + 1) \rfloor$$
The calibrated operating point is the $j$-th smallest parameter:
$$\hat{\lambda} = \lambda_{(j)}^*$$
(For $B = 14$, $j = \lfloor 0.10 \times 15 \rfloor = 1 \implies \hat{\lambda} = \lambda_{(1)}^*$; for $B = 53$, $j = \lfloor 0.10 \times 54 \rfloor = 5 \implies \hat{\lambda} = \lambda_{(5)}^*$).

### 3.4 The Pre-Registered Feasibility Gate
To prevent deploying degenerate or over-relaxed threshold paths, Methodology v3.2.3 enforces a mandatory three-part **Feasibility Gate**:
1. **Calibration Feasibility Proportion:** At least $80\%$ of clean calibration windows must satisfy $\lambda_b^* > 0$.
2. **Strict Positivity:** The calibrated parameter must satisfy $\hat{\lambda} > 0$.
3. **Mandatory Fallback:** If a detector fails either condition:
   - Method M2 is designated as **FAILED / EXPLORATORY** for that detector.
   - Method M1 (Layer D4) automatically becomes the **authoritative primary calibrated detector**.
   - M2 must NEVER be reported as certified where the feasibility gate failed.
   - M2 validity cannot be declared before fitting models and evaluating calibration scores.

---

## 4. Preservation of the Closed-World $K=6$ Structure

The primary multi-class models (LightGBM, XGBoost, Random Forest) are trained across exactly $C=7$ classes:
- Class 0: `BENIGN`
- Class 1: `FTP-BRUTE`
- Class 2: `DOS-SLOWLORIS`
- Class 3: `DOS-SLOWHTTPTEST`
- Class 4: `DOS-GOLDENEYE`
- Class 5: `WEB`
- Class 6: `BOT`

All additional attack classes present in the source files are **strictly excluded from the primary training loss**:
- `DOS-HULK` ($231,073$ in 2017; $461,912$ in 2018): Evaluated out-of-distribution (A7-H sensitivity arm only).
- `DDOS` (LOIC / HOIC): Evaluated out-of-session in test partitions.
- `PORTSCAN`: Evaluated in 2017 Friday test partition.
- `SSH-BRUTE`: Evaluated in test partitions.
- `INFILTRATION` & `HEARTBLEED`: Excluded-Tiny / multi-day test evaluation.

---

## 5. Summary of Compliance Actions

1. **Restored Equations:** Formula $F_{b,c}(\theta) \le \alpha_c$ and onset $\Omega_{b,c} = s_{(k_{b,c}+1), c}^{(b)}$ are locked into all project specifications.
2. **Restored Parameters:** $\alpha_{\text{joint}} = 0.01$ (within-window false alarm fraction) and $\delta_{\text{joint}} = 0.10$ (window breach probability) are formally decoupled.
3. **Restored Feasibility Gate:** M2 feasibility gate (80% rule, $\hat{\lambda} > 0$, fallback to M1) is reinstated.
4. **Frozen Training Gate:** Zero model training is launched until all compliance checks are verified.

