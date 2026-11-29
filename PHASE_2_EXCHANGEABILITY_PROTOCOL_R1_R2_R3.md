# PHASE 2: EXCHANGEABILITY PROTOCOL AND REGIMES R1, R2, R3

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Authoritative Exchangeability and Evaluation Protocol Specification  
**Date:** November 2026  

---

## 1. Executive Summary & Epistemic Corrections

Conformal prediction provides distribution-free finite-sample guarantees on prediction sets under the assumption of **exchangeability**. This document resolves critical epistemic clarifications required by the governing methodology:
1. **Mathematical Correction on Autocorrelation:** Exchangeability does **not** imply zero autocorrelation. An exchangeable sequence of random variables is invariant under permutation, which implies that all pairwise correlations are equal ($\text{Corr}(X_i, X_j) = \rho \ge -\frac{1}{N-1}$ for $i \ne j$), but $\rho$ is not required to be zero.
2. **Epistemic Limits of Statistical Diagnostics:** Failing to reject the null hypothesis in an autocorrelation function (ACF) test, Ljung-Box test, or Kolmogorov-Smirnov (KS) test **does not prove exchangeability**. It only establishes the absence of gross detectable non-stationarities along the tested dimensions.
3. **Formal Preservation of Evaluation Regimes (R1, R2, R3):** The three canonical evaluation regimes from Methodology v3.2.3 are formally defined and adapted to the combined CIC-IDS2017 and CSE-CIC-IDS2018 architectures.
4. **Treatment of the $B=67$ Combined Pool:** Combining calibration windows across 2017 ($B=14$) and 2018 ($B=53$) is designated strictly as an **exploratory descriptive metric**. Formal conformal certification is restricted exclusively to in-domain evaluations.

---

## 2. Statistical Epistemology: Exchangeability and Autocorrelation

### 2.1 The Definition of Exchangeability
A finite sequence of random vectors $\boldsymbol{M}_1, \boldsymbol{M}_2, \dots, \boldsymbol{M}_N$ taking values in $[0, 1]^K$ (representing the per-channel compliance onsets or maximum scores of 15-minute operational windows) is **exchangeable** if their joint probability measure is invariant under every permutation $\pi \in \mathcal{S}_N$:
$$P(\boldsymbol{M}_1, \boldsymbol{M}_2, \dots, \boldsymbol{M}_N) = P(\boldsymbol{M}_{\pi(1)}, \boldsymbol{M}_{\pi(2)}, \dots, \boldsymbol{M}_{\pi(N)})$$

### 2.2 Why Exchangeability Does Not Imply Zero Autocorrelation
In time-series literature, uncorrelatedness ($\rho_k = 0$) and exchangeability are distinct mathematical concepts:
- **Exchangeability implies equicorrelation, not zero correlation:**
  For any exchangeable sequence with finite second moments:
  $$\text{Cov}(\boldsymbol{M}_i, \boldsymbol{M}_j) = \gamma \quad \forall i \ne j$$
  By the properties of positive semidefinite covariance matrices:
  $$\rho = \text{Corr}(\boldsymbol{M}_i, \boldsymbol{M}_j) \ge -\frac{1}{N - 1}$$
- **De Finetti's Representation Theorem:**
  Any infinitely exchangeable sequence is a mixture of independent and identically distributed (i.i.d.) sequences conditioned on an underlying latent parameter $\Theta$:
  $$P(\boldsymbol{M}_1, \dots, \boldsymbol{M}_N) = \int \prod_{i=1}^N P(\boldsymbol{M}_i \mid \Theta = \theta) \, d\mu(\theta)$$
  Consequently, the unconditional correlation is non-negative: $\text{Cov}(\boldsymbol{M}_i, \boldsymbol{M}_j) = \text{Var}_{\Theta}(\mathbb{E}[\boldsymbol{M} \mid \Theta]) \ge 0$.
- **Correction:** The prior assertion that "exchangeability implies zero autocorrelation" is mathematically inaccurate. What exchangeability strictly implies is that the **serial lag structure is absent** (i.e. the correlation between lag 1, lag 2, and lag $k$ must be identical: $\rho_1 = \rho_2 = \dots = \rho_k$). A decaying autocorrelation structure ($\rho_1 > \rho_2 > \rho_3 \to 0$) demonstrates serial time-dependence and refutes exchangeability.

### 2.3 Epistemic Bounds of Empirical Diagnostics
Diagnostic tests (ACF tests, KS tests, Ljung-Box tests) are **falsification tools**, not verification tools:
- Rejecting $H_0$ ($p < 0.05$) provides empirical evidence **against exchangeability**.
- Failing to reject $H_0$ ($p \ge 0.05$) indicates only that the sample was compatible with the null hypothesis at the specified statistical power.
- **Mandatory Policy:** In the dissertation manuscript, passing diagnostic tests must be described strictly as:
  > *"Empirical diagnostics did not detect significant serial lag structure or distribution drift between calibration and test windows; however, exchangeability remains a theoretical working hypothesis rather than an empirically proven fact."*

---

## 3. Formal Multi-Dataset Evaluation Regimes: R1, R2, and R3

To measure the impact of temporal sequencing and cross-day non-stationarity, Methodology v3.2.3 defines three formal evaluation regimes, adapted here for the multi-dataset framework:

```
+-------------------------------------------------------------------------------------------------------+
|                                    NIDS EVALUATION REGIMES (R1, R2, R3)                               |
+-------------------------------------------------------------------------------------------------------+
| Regime ID | Regime Name                    | Calibration / Test Assignment Rule   | Purpose                   |
+-----------+--------------------------------+--------------------------------------+---------------------------+
| R1        | Random-Window Conformal        | Uniformly random partition of windows| Permutation Benchmark     |
| R2        | Chronological Within-Day       | Strict temporal order (Cal < Test)   | Forward Operational Eval. |
| R3        | Leave-One-Day-Out (LODO)       | Calibrate on N-1 days, test on Day N | Inter-Day Robustness      |
+-------------------------------------------------------------------------------------------------------+
```

### 3.1 Regime R1: Random-Window Split Conformal (Permutation Benchmark)
- **Design:** The clean benign calibration and test windows within a dataset are pooled and randomly partitioned into a calibration set ($B$ windows) and an evaluation set ($N_{\text{eval}}$ windows) using fixed seeds.
- **Purpose:** In Regime R1, uniform random split-conformal sampling enforces exchangeability by construction.
- **Role:** R1 serves as the **theoretical gold standard benchmark**. Any gap between R1 performance and chronological R2 performance directly isolates and measures the empirical cost of temporal drift.

### 3.2 Regime R2: Chronological Within-Day Split Conformal (Primary Operational Evaluation)
- **Design:** Calibration windows strictly precede test windows in calendar time ($T_{\text{cal}} < T_{\text{test}}$), separated by mandatory 15-minute purge buffer zones to prevent TCP connection straddling.
- **Application:**
  - In CIC-IDS2017: Calibrate on Thursday/Friday clean morning windows ($B=14$); evaluate on Friday afternoon uncapped test windows ($44$ windows).
  - In CSE-CIC-IDS2018: Calibrate on clean intervals from 14-Feb, 15-Feb, 22-Feb, 02-Mar ($B=53$); evaluate on held-out test windows from 21-Feb, 23-Feb, 01-Mar.
- **Role:** Represents the **authoritative real-world operational evaluation** of the intrusion detection system.

### 3.3 Regime R3: Leave-One-Day-Out Cross-Validation (LODO)
- **Design:** Multi-day rotation where the model is calibrated on $D - 1$ recording days and evaluated on the held-out $D$-th day.
  - In CIC-IDS2017 ($D = 5$ days: Monday through Friday).
  - In CSE-CIC-IDS2018 ($D = 10$ days: 14-Feb through 02-Mar).
- **Purpose:** Assesses sensitivity to diurnal schedule shifts, background daemon maintenance cycles, and cross-day baseline variations.
- **Role:** Directly stress-tests the stability of calibrated thresholds across full calendar day transitions.

---

## 4. Status of the Combined Calibration Pool ($B = 67$)

In preliminary notes, pooling the 14 clean calibration windows from 2017 with the 53 clean calibration windows from 2018 ($B = 14 + 53 = 67$) was discussed.

### 4.1 Epistemic and Statistical Limitations
1. **Network Heterogeneity:** CIC-IDS2017 was recorded on a Canadian university campus network (`192.168.10.0/24`), whereas CSE-CIC-IDS2018 was recorded on an Amazon AWS EC2 cloud VPC (`172.31.0.0/16`).
2. **Violation of Cross-Environment Exchangeability:**
   $$P_{2017}(\boldsymbol{M}) \ne P_{2018}(\boldsymbol{M})$$
   Because the underlying network architectures, background traffic generators, and host configurations differ fundamentally, non-conformity scores across the two datasets are **not exchangeable**.
3. **Formal Determination:**
   - The combined $B = 67$ calibration pool is designated strictly as an **exploratory descriptive metric**.
   - **No formal conformal validity or certification is asserted for the $B=67$ pool.**

### 4.2 Strict In-Domain Calibration Boundary
All formal conformal finite-sample certifications must be conducted **strictly in-domain**:
- **CIC-IDS2017 Suite:** Primary calibration on 2017 clean windows ($B=14$); evaluated on 2017 test windows.
- **CSE-CIC-IDS2018 Suite:** Primary calibration on 2018 clean windows ($B=53$); evaluated on 2018 test windows.
- **Cross-Dataset Transfer:** 2017 models evaluated on 2018 data (or vice versa) are explicitly categorized as **uncertified empirical generalization stress-tests**. Conformal guarantees do not transfer across domain shifts.

