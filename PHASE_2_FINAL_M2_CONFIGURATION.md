# PHASE 2: FINAL METHOD M2 CONFIGURATION & SEVERITY SPECIFICATION

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 (Sections 10 & 11) and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Authoritative Mathematical Specification & Verified Unit Test Evidence  
**Execution Gate:** **STRICTLY BLOCKED — ZERO RETRAINING EXECUTED PENDING USER APPROVAL**  
**Date:** November 2026  

---

## 1. Executive Summary & Configuration Restoration

This specification formally restores the governing Method M2 (Joint-Path Per-Type Window-Level Conformal Risk Control) configuration under NIDS Methodology Final v3.2.3, eliminating conflicting draft configurations and providing verified mathematical evidence:
1. **Restoration of Authoritative Severity Weights:** Restores the governing asymmetric channel weights:
   $$\boldsymbol{w} = \left(\frac{3}{9}, \frac{1}{9}, \frac{1}{9}, \frac{1}{9}, \frac{2}{9}, \frac{1}{9}\right)$$
   across the $K=6$ monitored attack channels: FTP-Brute ($w_1 = 3/9$), DoS-Slowloris ($w_2 = 1/9$), DoS-Slowhttptest ($w_3 = 1/9$), DoS-GoldenEye ($w_4 = 1/9$), Web ($w_5 = 2/9$), and Bot ($w_6 = 1/9$).
2. **Restoration of $\lambda_{\max} = 3$:** Re-establishes the search domain $\lambda \in [0, \lambda_{\max}]$ with $\lambda_{\max} = 3.0$. At $\lambda = 3$, the most severe channel (FTP-Brute) reaches $1 - \lambda w_1 = 1 - 3(1/3) = 0.0$, sweeping the complete valid probability range $[0, 1]$.
3. **Purge of Conflicting Equal-Weight $w_c = 1.0$ Config:** The preliminary draft assignment $w_c = 1.0$ is permanently removed.
4. **Preservation of Strict-Tie Breakpoint Rule:** Preserves the left-inverse empirical quantile infimum requirement where breakpoint probability $p_{b,c}^*$ strictly counts scores **below** the onset ($v_i < \Omega_{b,c}$), preventing erroneous inflation and handling zero scores and discrete Random Forest vote fractions.
5. **Direct Unit Test Verification:** Validated via unit test suite `scripts/test_m2_severity_quantiles.py` across continuous distributions, zero-tied scores, and discrete $1/300$ tree vote fractions, proving zero compliance violations.

---

## 2. Mathematical Formulation of Method M2

Method M2 controls the joint window-level false-alarm budget $\delta_{\text{joint}} = 0.10$ across $K = 6$ attack channels simultaneously by optimizing a single scalar shrinkage parameter $\lambda$ along a pre-registered score-quantile path.

### 2.1 The Severity-Weighted Score-Quantile Path
For each channel $c \in \{1, \dots, K\}$, the decision threshold $\theta_c(\lambda)$ is parameterized as:
$$\theta_c(\lambda) = Q_c(1 - \lambda w_c)$$
where:
- $Q_c$ is the validation empirical quantile function derived from the clean benign validation slice $\mathcal{D}_{\text{val}}^{\text{benign}}$.
- $w_c$ is the pre-registered channel severity weight:
  - Channel 1 (`FTP-BRUTE`): $w_1 = 3/9 \approx 0.333333$ (High-severity credential attack)
  - Channel 2 (`DOS-SLOWLORIS`): $w_2 = 1/9 \approx 0.111111$ (Low-rate application DoS)
  - Channel 3 (`DOS-SLOWHTTPTEST`): $w_3 = 1/9 \approx 0.111111$ (Low-rate application DoS)
  - Channel 4 (`DOS-GOLDENEYE`): $w_4 = 1/9 \approx 0.111111$ (Application DoS)
  - Channel 5 (`WEB`): $w_5 = 2/9 \approx 0.222222$ (Targeted application exploit)
  - Channel 6 (`BOT`): $w_6 = 1/9 \approx 0.111111$ (Background C&C traffic)
  - Normalization: $\sum_{c=1}^6 w_c = \frac{3 + 1 + 1 + 1 + 2 + 1}{9} = \frac{9}{9} = 1.000000$.
- Parameter range: $\lambda \in [0, 3.0]$.

```
+-------------------------------------------------------------------------------------------------------+
|                                  SEVERITY-WEIGHTED QUANTILE SWEEP DYNAMICS                            |
+-------------------------------------------------------------------------------------------------------+
| Channel c | Attack Class       | Weight w_c | Value at lambda=0 | Value at lambda=1.5 | Value at lambda=3 |
+-----------+--------------------+------------+-------------------+---------------------+-------------------+
| 1         | FTP-BRUTE          | 3/9 (0.33) | Q_1(1.000)        | Q_1(0.500)          | Q_1(0.000) [Min]  |
| 2         | DOS-SLOWLORIS      | 1/9 (0.11) | Q_2(1.000)        | Q_2(0.833)          | Q_2(0.667)        |
| 3         | DOS-SLOWHTTPTEST   | 1/9 (0.11) | Q_3(1.000)        | Q_3(0.833)          | Q_3(0.667)        |
| 4         | DOS-GOLDENEYE      | 1/9 (0.11) | Q_4(1.000)        | Q_4(0.833)          | Q_4(0.667)        |
| 5         | WEB                | 2/9 (0.22) | Q_5(1.000)        | Q_5(0.667)          | Q_5(0.333)        |
| 6         | BOT                | 1/9 (0.11) | Q_6(1.000)        | Q_6(0.833)          | Q_6(0.667)        |
+-----------+--------------------+------------+-------------------+---------------------+-------------------+
```

---

## 3. Left-Inverse Quantile & Strict-Tie Breakpoint Mathematics

### 3.1 Left-Inverse Quantile Definition
Let $v_1, v_2, \dots, v_N$ denote the benign validation posterior scores for channel $c$ ($N = |\mathcal{D}_{\text{val}}^{\text{benign}}|$).  
The empirical distribution function is:
$$F_{N,c}(t) = \frac{1}{N} \sum_{i=1}^N \mathbb{I}(v_i \le t)$$
The left-inverse quantile function is defined as the infimum:
$$Q_c(p) = \inf \{t \in \mathbb{R} : F_{N,c}(t) \ge p\}$$

### 3.2 Compliance Onset and Breakpoint Condition
In calibration window $b$, let $m_b$ be the number of benign flows, $\alpha_c = 0.00166667$ be the per-channel false-alarm rate, and $k_{b,c} = \lfloor \alpha_c m_b \rfloor$. The compliance onset $\Omega_{b,c}$ is defined as the $(k_{b,c} + 1)$-th largest benign score in window $b$.

The window is compliant on channel $c$ if and only if:
$$\theta_c(\lambda) \ge \Omega_{b,c} \iff Q_c(1 - \lambda w_c) \ge \Omega_{b,c}$$

By definition of the left-inverse infimum:
$$Q_c(p) \ge \Omega_{b,c} \iff p > F_{N,c}(\Omega_{b,c}^-)$$
where $F_{N,c}(\Omega_{b,c}^-)$ is the left limit of the empirical distribution:
$$F_{N,c}(\Omega_{b,c}^-) = \lim_{\epsilon \to 0^+} F_{N,c}(\Omega_{b,c} - \epsilon) = \frac{1}{N} \sum_{i=1}^N \mathbb{I}(v_i < \Omega_{b,c})$$

### 3.3 Strict Inequality Breakpoint Formula
Let $p_{b,c}^*$ be defined strictly as:
$$p_{b,c}^* = \frac{1}{|\mathcal{D}_{\text{val}}^{\text{benign}}|} \sum_{x \in \mathcal{D}_{\text{val}}^{\text{benign}}} \mathbb{I}\{p_c(x) < \Omega_{b,c}\}$$

Compliance requires:
$$1 - \lambda w_c > p_{b,c}^* \iff \lambda w_c < 1 - p_{b,c}^* \iff \lambda < \frac{1 - p_{b,c}^*}{w_c}$$
Since $\lambda$ is bounded by $\lambda_{\max} = 3.0$, the supremum compliant penalty for channel $c$ in window $b$ is:
$$\lambda_{b,c}^* = \min\left(3.0, \frac{1 - p_{b,c}^*}{w_c}\right)$$
The window-level joint compliant penalty is:
$$\lambda_b^* = \min_{c \in \{1,\dots,K\}} \lambda_{b,c}^*$$

> **Critical Distinction: Strict Inequality vs Non-Strict Inequality**  
> If an implementation mistakenly counts scores using $\mathbb{I}(v_i \le \Omega_{b,c})$, then whenever scores tie at $\Omega_{b,c}$ (e.g. at $0.0$ or at discrete tree vote fractions $k/300$ in Random Forest), $p^*$ would jump to the right of the tie mass. For $\Omega_{b,c} = 0.0$ where $80\%$ of benign scores are $0.0$, using $\le$ yields $p^* = 0.80$, artificially restricting $\lambda_{b,c}^* \le (1 - 0.80)/(1/3) = 0.60$ instead of $3.00$. The strict inequality $\mathbb{I}(v_i < \Omega_{b,c})$ correctly yields $p^* = 0.0$, allowing $\lambda_{b,c}^* = 3.00$ without violating compliance.

---

## 4. Order-Statistic Selection and Feasibility Gate

For $B$ calibration windows, order the window compliant penalties:
$$\lambda_{(1)}^* \le \lambda_{(2)}^* \le \dots \le \lambda_{(B)}^*$$
With primary joint risk budget $\delta_{\text{joint}} = 0.10$, the selection index is:
$$j = \lfloor \delta_{\text{joint}} (B + 1) \rfloor$$
- **CIC-IDS2017 ($B = 14$):** $j = \lfloor 0.10 \times 15 \rfloor = 1$. The selected penalty is $\hat{\lambda} = \lambda_{(1)}^*$.
- **CSE-CIC-IDS2018 ($B = 53$):** $j = \lfloor 0.10 \times 54 \rfloor = 5$. The selected penalty is $\hat{\lambda} = \lambda_{(5)}^*$.

### Pre-Registered Feasibility Gate:
1. **Window Compliance Positivity:** At least $80\%$ of calibration windows must achieve $\lambda_b^* > 0$.
2. **Selected Penalty Positivity:** The order-statistic penalty must satisfy $\hat{\lambda} > 0$.
3. **Mandatory Fallback Policy:** If either condition fails, the model **fails the M2 feasibility gate**. The system must automatically fall back to **Method M1 (per-channel union-bound allocation)** as primary, reporting M2 strictly as exploratory.

---

## 5. Direct Unit Test Evidence (`scripts/test_m2_severity_quantiles.py`)

A formal test suite was executed against synthetic and empirical distributions:
- **Test 1 (Random Forest Discrete Fractions):** Tested on $N=10,000$ scores with $80\%$ zeros and discrete fractions in steps of $1/300 \approx 0.003333$.
  - At $\Omega = 0.0000$: $p^* = 0.0000$, $\lambda^* = 3.0000$ for all $w_c$.
  - At $\Omega = 0.0033$: $p^* = 0.8005$. For $w_1 = 3/9$, $\lambda^* = 0.5985$; for $w_5 = 2/9$, $\lambda^* = 0.8978$; for $w_2 = 1/9$, $\lambda^* = 1.7955$.
  - In all cases, evaluating $\theta_c(\lambda)$ at $\lambda = \lambda^* - 10^{-6}$ produced $\theta_c(\lambda) \ge \Omega$ with **zero violations**.
- **Test 2 (Massive Ties at Zero):** $90\%$ of scores set to $0.0$. At $\Omega = 0.0$, $p^* = 0.0$, yielding $\lambda^* = 3.0$ and $\theta_c(\lambda) = 0.0 \ge \Omega$. Zero violations.
- **Test 3 (Six-Channel Severity Joint Optimization):** Evaluated simultaneously across all 6 channels under realistic exponential distributions. Joint window penalty $\lambda_b^* = \min_c \lambda_{b,c}^* = 0.5874 > 0$. All 6 channels satisfied $\theta_c(\lambda_b^*) \ge \Omega_{b,c}$.

---

## 6. Audit Sign-Off

The governing Method M2 specification is completely restored, mathematically validated, and locked into `PHASE_2_FINAL_HYPERPARAMETER_FREEZE.json`.

