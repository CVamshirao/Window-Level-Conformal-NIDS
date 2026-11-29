# PHASE 2: EXACT M1 AND M2 MATHEMATICAL IMPLEMENTATION SPECIFICATION

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 (Sections 10 and 11) and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Frozen Calibration Algorithm Specification  
**Date:** November 2026  

---

## 1. Executive Summary & Algorithmic Scope

This document provides the exact mathematical and algorithmic implementation specification for:
1. **Method M1 (Layer D4):** Per-Type Window-Level Conformal Risk Control using the Boole-Fréchet Union-Bound Allocation.
2. **Method M2 (Layer D5):** Joint-Path Per-Type Window-Level Conformal Risk Control using the Validation-Derived Quantile Path and Feasibility Gate.

Both methods operate on 15-minute operational windows $\mathcal{W}_b$, evaluate non-conformity scores across the $K = 6$ monitored attack channels:
$$\mathcal{C} = \{\text{FTP-BRUTE}, \text{DOS-SLOWLORIS}, \text{DOS-SLOWHTTPTEST}, \text{DOS-GOLDENEYE}, \text{WEB}, \text{BOT}\}$$
and enforce the two-tier risk parameterization:
- **Tier 1 (Within-Window Budget):** $\alpha_{\text{joint}} = 0.01$ (with uniform allocation $\alpha_c = \alpha_{\text{joint}} / 6 \approx 0.001667$).
- **Tier 2 (Window Breach Probability):** $\delta_{\text{joint}} = 0.10$ (with uniform allocation $\delta_c = \delta_{\text{joint}} / 6 \approx 0.016667$).

---

## 2. Mathematical Definition of Window Quantities

Let $\mathcal{W}_b = \{x_1^{(b)}, \dots, x_{m_b}^{(b)}\}$ denote the $m_b$ benign flows present in operational window $b$.
For each monitored channel $c \in \{1, \dots, K\}$, flow $x_i^{(b)}$ produces a posterior non-conformity score $s_{i,c}^{(b)} = p_c(x_i^{(b)})$.

### 2.1 Compliance Onset $\Omega_{b,c}$
For channel $c$ with budget $\alpha_c$:
1. Compute the maximum allowable false alarm count in window $b$:
   $$k_{b,c} = \lfloor \alpha_c \cdot m_b \rfloor$$
2. Sort the $m_b$ benign scores in descending order:
   $$s_{(1), c}^{(b)} \ge s_{(2), c}^{(b)} \ge \dots \ge s_{(m_b), c}^{(b)}$$
3. The **compliance onset** $\Omega_{b,c}$ is defined as the $(k_{b,c} + 1)$-th largest score:
   $$\Omega_{b,c} = s_{(k_{b,c} + 1), c}^{(b)}$$
   (If $m_b = 0$, the window is skipped; if $k_{b,c} \ge m_b$, $\Omega_{b,c} = 0.0$).

### 2.2 Mathematical Property of the Onset
For any classification threshold $\theta \in [0, 1]$:
$$F_{b,c}(\theta) \le \alpha_c \iff \sum_{i=1}^{m_b} \mathbb{I}\{s_{i,c}^{(b)} > \theta\} \le k_{b,c} \iff \theta \ge \Omega_{b,c}$$
Thus, $\Omega_{b,c}$ is the exact infimum of the set of compliant thresholds for channel $c$ on window $b$.

---

## 3. Method M1: Union-Bound Window Calibration

Method M1 calibrates an independent threshold $\tau_c^{\text{M1}}$ for each monitored channel $c \in \{1, \dots, K\}$ using $B$ clean benign calibration windows.

```
+-------------------------------------------------------------------------------------------------------+
|                                    METHOD M1 ALGORITHM SPECIFICATION                                  |
+-------------------------------------------------------------------------------------------------------+
| Input: Clean calibration windows {W_1, ..., W_B}; Tier 1 budget alpha_c; Tier 2 budget delta_c        |
| Output: Calibrated per-channel threshold vector tau^M1 = (tau_1^M1, ..., tau_K^M1)                     |
+-------------------------------------------------------------------------------------------------------+
| Step 1: For each channel c in {1, ..., K}:                                                            |
|           For each calibration window b in {1, ..., B}:                                               |
|             Compute onset Omega_{b,c} = s_{(k_{b,c} + 1), c}^{(b)}                                    |
|           Collect calibration onset vector: Omega_c = (Omega_{1,c}, ..., Omega_{B,c})                 |
| Step 2: Sort calibration onsets in ascending order: Omega_{(1),c} <= ... <= Omega_{(B),c}             |
| Step 3: Compute rank index: j_c = floor(delta_c * (B + 1))                                            |
|         If j_c == 0 (as in B=14 or B=53 with delta_c = 0.01667):                                      |
|           tau_c^M1 = Omega_{(B),c} = max_{b=1..B} Omega_{b,c}                                         |
|         Else:                                                                                         |
|           tau_c^M1 = Omega_{(B - j_c + 1), c}                                                         |
| Step 4: Return tau^M1                                                                                 |
+-------------------------------------------------------------------------------------------------------+
```

### 3.1 Decision Rule and Alarm Condition
A test flow $x \in \mathcal{W}_{\text{test}}$ triggers an alarm on channel $c$ under M1 if and only if:
$$p_c(x) > \tau_c^{\text{M1}} + \epsilon_{\text{tol}}, \quad \text{where } \epsilon_{\text{tol}} = 10^{-12}$$

### 3.2 Finite-Sample Union Bound Guarantee
By the Boole-Fréchet inequality:
$$\mathbb{P}\left(\bigcup_{c=1}^K \{F_{\text{test}, c}(\tau_c^{\text{M1}}) > \alpha_c\}\right) \le \sum_{c=1}^K \mathbb{P}(F_{\text{test}, c}(\tau_c^{\text{M1}}) > \alpha_c) \le \sum_{c=1}^K \frac{\max(1, j_c)}{B + 1}$$
- For **CIC-IDS2017 ($B = 14$):** $j_c = 0 \implies \delta_{\text{joint}} \le 6 \times \frac{1}{15} = \mathbf{0.4000}$.
- For **CSE-CIC-IDS2018 ($B = 53$):** $j_c = 0 \implies \delta_{\text{joint}} \le 6 \times \frac{1}{54} = \mathbf{0.1111}$.

---

## 4. Method M2: Joint-Path Conformal Risk Control

Method M2 parameterizes the $K$-dimensional threshold space along a 1D quantile path constructed from the **validation partition benign flows** ($\mathcal{D}_{\text{val}}^{\text{benign}}$).

```
+-------------------------------------------------------------------------------------------------------+
|                                    METHOD M2 ALGORITHM SPECIFICATION                                  |
+-------------------------------------------------------------------------------------------------------+
| Input: Validation benign flows D_val^benign; Clean calibration windows {W_1, ..., W_B};                |
|        Pre-registered weights w = (3/9, 1/9, 1/9, 1/9, 2/9, 1/9); Tier 2 budget delta_joint = 0.10    |
| Output: Calibrated threshold vector tau^M2 = (tau_1^M2, ..., tau_K^M2); Feasibility Status            |
+-------------------------------------------------------------------------------------------------------+
| Step 1: Compute empirical quantile function Q_c(p) on D_val^benign for each channel c.                |
| Step 2: Define path: theta_c(lambda) = Q_c(1 - lambda * w_c) for lambda in [0, lambda_max],           |
|         where lambda_max = min_c (1 / w_c) = 3.0.                                                     |
| Step 3: For each clean calibration window b in {1, ..., B}:                                           |
|           Compute compliance onsets Omega_{b,c} for all c in {1, ..., K}.                             |
|           Compute window compliance limit via Breakpoint Method:                                      |
|             lambda_b* = max {lambda in [0, lambda_max] : theta_c(lambda) >= Omega_{b,c}  forall c}    |
|             If no lambda >= 0 satisfies condition: lambda_b* = 0.0.                                   |
| Step 4: Feasibility Gate Check 1:                                                                     |
|           feasibility_rate = (1 / B) * sum_{b=1}^B I{lambda_b* > 0.0}                                 |
|           If feasibility_rate < 0.80:                                                                 |
|             DECLARE M2 FEASIBILITY GATE FAILED -> FALLBACK TO M1 (M2 remains exploratory).            |
| Step 5: Compute order statistic index: j = floor(delta_joint * (B + 1))                               |
|         Sort lambda_b*: lambda_{(1)}* <= lambda_{(2)}* <= ... <= lambda_{(B)}*                        |
|         lambda_hat = lambda_{(j)}*                                                                    |
| Step 6: Feasibility Gate Check 2:                                                                     |
|           If lambda_hat <= 0.0:                                                                       |
|             DECLARE M2 FEASIBILITY GATE FAILED -> FALLBACK TO M1 (M2 remains exploratory).            |
| Step 7: Compute final operating thresholds:                                                           |
|           tau_c^M2 = theta_c(lambda_hat) = Q_c(1 - lambda_hat * w_c)                                  |
|         DECLARE M2 FEASIBILITY GATE PASSED -> M2 CERTIFIED PRIMARY.                                   |
+-------------------------------------------------------------------------------------------------------+
```

### 4.1 The Exact Breakpoint Method for $\lambda_b^*$
To evaluate $\lambda_b^*$ continuously without grid discretization errors:
1. For each channel $c \in \{1, \dots, K\}$, find the smallest probability level $p_{b,c}^*$ such that the validation quantile covers the window onset:
   $$p_{b,c}^* = \inf \{p \in [0, 1] : Q_c(p) \ge \Omega_{b,c}\} = \frac{1}{|\mathcal{D}_{\text{val}}^{\text{benign}}|} \sum_{x \in \mathcal{D}_{\text{val}}^{\text{benign}}} \mathbb{I}\{p_c(x) \le \Omega_{b,c}\}$$
2. Convert $p_{b,c}^*$ to the maximum channel parameter:
   $$\lambda_{b,c}^* = \frac{1 - p_{b,c}^*}{w_c}$$
3. The joint compliance parameter for window $b$ is the bottleneck across all $K$ channels:
   $$\lambda_b^* = \max\left(0.0, \min_{c \in \{1, \dots, K\}} \lambda_{b,c}^*\right)$$

### 4.2 Mathematical Basis of M2 Finite-Sample Coverage
Because $\lambda_b^*$ is a single scalar summary statistic per calibration window:
$$\mathbb{P}\left(\exists c \in \{1, \dots, K\} : F_{\text{test}, c}(\theta_c(\hat{\lambda})) > \alpha_c\right) = \mathbb{P}\left(\lambda_{\text{test}}^* < \hat{\lambda}\right) \le \frac{j}{B + 1}$$
- For **CIC-IDS2017 ($B = 14$):** $j = \lfloor 0.10 \times 15 \rfloor = 1 \implies \delta_{\text{joint}} \le \frac{1}{15} \approx \mathbf{0.0667} \le 0.10$.
- For **CSE-CIC-IDS2018 ($B = 53$):** $j = \lfloor 0.10 \times 54 \rfloor = 5 \implies \delta_{\text{joint}} \le \frac{5}{54} \approx \mathbf{0.0926} \le 0.10$.

---

## 5. Feasibility Gate Governance and Fallback Protocol

Method M2 provides tighter operating thresholds than M1 only when the validation quantile path generalizes well to the calibration windows.
- **Pre-Registered Gate Requirements:**
  1. Condition G1: At least 80% of calibration windows must achieve $\lambda_b^* > 0$.
  2. Condition G2: The calibrated operating parameter $\hat{\lambda}$ must be strictly positive ($\hat{\lambda} > 0$).
- **Mandatory Fallback Policy:**
  - If a trained detector fails Condition G1 or G2, **Method M1 is designated as the primary certified method**.
  - Method M2 is marked as **FEASIBILITY GATE FAILED** and reported strictly as an exploratory ablation.
  - **Prohibition:** No claim of M2 validity or certification can be made prior to fitting the actual models and verifying gate conditions on real score matrices.

