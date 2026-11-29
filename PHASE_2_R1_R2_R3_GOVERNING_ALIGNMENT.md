# PHASE 2: GOVERNING ALIGNMENT FOR REGIMES R1, R2, AND R3

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Authoritative Protocol and Epistemic Alignment  
**Date:** November 2026  

---

## 1. Executive Summary & Epistemic Reconciliation

This document formally restores the governing evaluation regimes **R1, R2, and R3** under NIDS Methodology Final v3.2.3, resolving critical architectural questions regarding window durations, chronological precedence, cross-day calibration assignments, and statistical epistemology.

### Core Reconciliations:
1. **Regime R1 (Permutation Benchmark):** Benign windows are randomly assigned within each recording day. This serves strictly as a **permutation and implementation benchmark** to determine whether breaking chronological order alters empirical calibration; it does **not** constitute proof of future operational exchangeability.
2. **Regime R2 (5-Minute Chronological Within-Day Regime):** Restored to the governing **5-minute window granularity**. Calibration windows **strictly precede** evaluation windows in chronological sequence within each recording day. 5-minute pre/post attack purge windows are strictly preserved.
3. **Regime R2 Calendar Assignment for CSE-CIC-IDS2018:** Calibration windows on calendar day $D_{\text{cal}}$ must never be used to calibrate earlier evaluation windows on day $D_{\text{test}} < D_{\text{cal}}$. Cross-day evaluation strictly preserves historical calendar progression.
4. **Regime R3 (Cross-Day Generalization):** Preserves the canonical 5-fold leave-one-day-out cross-validation across the 5 recording days of CIC-IDS2017 (Monday through Friday). The 10-day cross-day evaluation on CSE-CIC-IDS2018 is documented as an empirical multi-day adaptation.
5. **Statistical Epistemology on Exchangeability vs Autocorrelation:** Exchangeability does **not** imply zero correlation. An exchangeable sequence of random variables is invariant under permutations, implying **equicorrelation** ($\text{Corr}(X_i, X_j) = \rho \ge -\frac{1}{N-1}$ for all $i \ne j$), which can be strictly positive. Therefore, the Ljung-Box test or any test against zero serial autocorrelation is **not a test of exchangeability**.

---

## 2. Epistemic Clarification: Exchangeability vs Serial Autocorrelation

A fundamental statistical correction is mandated regarding the relationship between exchangeability, equicorrelation, and empirical time-series diagnostics.

### 2.1 Formal Definition of Exchangeability
A sequence of random vectors $\boldsymbol{M}_1, \boldsymbol{M}_2, \dots, \boldsymbol{M}_N$ taking values in $[0, 1]^K$ (representing the per-channel compliance onsets $\Omega_{b,c}$ or window false-alarm fractions $F_{b,c}(\theta)$ across $N$ operational windows) is **exchangeable** if for every permutation $\pi$ of the indices $\{1, \dots, N\}$, the joint probability distribution satisfies:
$$P(\boldsymbol{M}_1, \boldsymbol{M}_2, \dots, \boldsymbol{M}_N) = P(\boldsymbol{M}_{\pi(1)}, \boldsymbol{M}_{\pi(2)}, \dots, \boldsymbol{M}_{\pi(N)})$$

### 2.2 Why Exchangeability Does Not Imply Zero Autocorrelation
In standard time-series analysis, zero autocorrelation ($\rho_k = 0$ for all lags $k \ge 1$) describes a sequence of uncorrelated random variables (white noise). In contrast, exchangeability describes distributional invariance under relabeling:
1. **Constant Pairwise Covariance (Equicorrelation):**  
   If $(X_1, \dots, X_N)$ is an exchangeable sequence with finite second moments $\text{Var}(X_i) = \sigma^2$, then for any pair $i \ne j$:
   $$\text{Cov}(X_i, X_j) = \text{Cov}(X_{\pi(i)}, X_{\pi(j)}) = \gamma$$
   $$\text{Corr}(X_i, X_j) = \rho = \frac{\gamma}{\sigma^2}$$
   By the positive semidefiniteness of covariance matrices:
   $$\text{Var}\left(\sum_{i=1}^N X_i\right) = N \sigma^2 + N(N-1)\gamma \ge 0 \implies \rho \ge -\frac{1}{N-1}$$
   Thus, an exchangeable sequence can have a **strictly positive correlation** $\rho > 0$ that is identical across all window pairs.
2. **De Finetti's Representation:**  
   By de Finetti's Theorem, every infinitely exchangeable sequence is conditionally i.i.d. given a latent parameter $\Theta$:
   $$\text{Cov}(X_i, X_j) = \text{Var}_{\Theta}(\mathbb{E}[X \mid \Theta]) \ge 0$$
   Whenever network traffic experiences shared baseline environmental conditions (e.g. ambient background activity levels driven by latent state $\Theta$), the pairwise correlation between benign windows is strictly positive ($\rho > 0$), yet the sequence remains exchangeable conditional on $\Theta$.
3. **The Ljung-Box Test Fallacy:**  
   The Ljung-Box test tests the null hypothesis $H_0: \rho_1 = \rho_2 = \dots = \rho_m = 0$.
   - A non-zero constant equicorrelation ($\rho_1 = \rho_2 = \dots = \rho_m = \rho > 0$) causes the Ljung-Box test to reject $H_0$, even though the sequence is fully exchangeable!
   - Conversely, a sequence with zero serial autocorrelation ($\rho_k = 0$) can violate exchangeability if higher moments, conditional variances (e.g. GARCH effects), or marginal distributions vary across windows.
   - **Conclusion:** The Ljung-Box test is an autocorrelation test, **not a test of exchangeability**.

### 2.3 Role of Diagnostics in the Dissertation
Empirical diagnostics (ACF decay plots, Kolmogorov-Smirnov two-sample tests, Wilcoxon rank-sum tests) serve as **falsification checks** against strong non-stationarities and decaying serial dependence:
- A decaying autocorrelation function ($\rho_1 > \rho_2 > \rho_3 \to 0$) demonstrates serial time-dependence, which refutes exchangeability.
- In the dissertation manuscript, passing diagnostic checks must never be described as "proving exchangeability". It must be stated as:
  > *"Diagnostic checks showed no detectable serial lag structure or distribution drift between calibration and test windows; exchangeability is maintained as a theoretical modeling hypothesis under which conformal coverage guarantees are derived."*

---

## 3. Specification of Governing Evaluation Regimes: R1, R2, R3

```
+---------------------------------------------------------------------------------------------------------------+
|                                    NIDS EVALUATION REGIMES SPECIFICATION                                      |
+---------------------------------------------------------------------------------------------------------------+
| Regime | Granularity | Calibration / Evaluation Allocation Policy       | Epistemic Purpose                   |
+--------+-------------+--------------------------------------------------+-------------------------------------+
| R1     | 5 minutes   | Random assignment of eligible benign windows     | Permutation benchmark               |
|        |             | within each recording day                        | (evaluates impact of ordering)      |
+--------+-------------+--------------------------------------------------+-------------------------------------+
| R2     | 5 minutes   | Strict chronological within-day sequence;        | Realistic operational deployment;   |
|        |             | calibration strictly precedes test evaluation    | temporal causal consistency         |
+--------+-------------+--------------------------------------------------+-------------------------------------+
| R3     | Full Day    | Leave-One-Day-Out (5 folds 2017; 10 days 2018);  | Cross-day generalization and out-of-|
|        |             | train/calibrate on D \ {d}, test on day d        | distribution diurnal robustness     |
+--------+-------------+--------------------------------------------------+-------------------------------------+
```

### 3.1 Regime R1: Random-Window Within-Day Permutation Benchmark
- **Operational Definition:** Within each calendar day of benign traffic, eligible 5-minute windows (excluding 5-minute pre/post attack purge zones) are randomly partitioned into calibration ($70\%$) and evaluation ($30\%$) sets.
- **Epistemic Standing:** R1 serves as an empirical verification of whether breaking temporal ordering affects conformal empirical coverage. If empirical false-alarm rates under R1 match those under R2, it indicates that within-day serial dependencies do not dominate the calibration quantile. R1 is **not** an operational deployment mode, nor does it guarantee future operational exchangeability.

### 3.2 Regime R2: 5-Minute Chronological Within-Day Deployment
- **Window Duration:** Exactly **5 minutes** ($300$ seconds) per window.
- **Strict Chronological Precedence:** For any recording day:
  $$\forall b \in \mathcal{B}_{\text{cal}}, \forall t \in \mathcal{B}_{\text{test}}: \quad \text{timestamp}(b) < \text{timestamp}(t)$$
  The calibration window collection $\mathcal{B}_{\text{cal}}$ is drawn strictly from the morning / initial benign recording hours. Evaluation windows $\mathcal{B}_{\text{test}}$ are drawn strictly from subsequent hours.
- **Purge Zone Enforcement:** A 5-minute buffer zone ($300$ seconds immediately preceding and $300$ seconds immediately following any attack execution) is completely purged from both calibration and benign evaluation windows to prevent transient flow spillover or mislabeling.
- **Calendar Consistency for CSE-CIC-IDS2018:**
  In multi-day evaluations, calibration windows on a given day $D_i$ must **never** be used to evaluate an earlier calendar day $D_j$ where $j < i$.
  - Example: Calibration windows from Thursday 22-02 or Friday 02-03 must **never** calibrate test traffic from Wednesday 14-02 or Thursday 15-02.
  - Cross-day R2 evaluations must strictly maintain the unidirectional arrow of time: calibration is derived from days $\{D_1, \dots, D_{k-1}\}$ to evaluate day $D_k$.

### 3.3 Regime R3: Leave-One-Day-Out Cross-Validation
- **CIC-IDS2017 (5 Folds):**
  - Fold 1: Test on Monday (Benign baseline), Train/Cal on Tue–Fri.
  - Fold 2: Test on Tuesday (FTP/SSH), Train/Cal on Mon, Wed–Fri.
  - Fold 3: Test on Wednesday (DoS/Heartbleed), Train/Cal on Mon–Tue, Thu–Fri.
  - Fold 4: Test on Thursday (Web/Infiltration), Train/Cal on Mon–Wed, Fri.
  - Fold 5: Test on Friday (Botnet/PortScan/DDoS), Train/Cal on Mon–Thu.
- **CSE-CIC-IDS2018 (10-Day Adaptation):**
  - Extended across the 10 capture days (14-Feb through 02-Mar).
  - Documented explicitly as an **empirical adaptation** to evaluate multi-day macro-drift across distinct infrastructure environments.

---

## 4. Architectural Rules for the Combined $B = 67$ Calibration Pool

When combining calibration windows from CIC-IDS2017 ($B = 14$) and CSE-CIC-IDS2018 ($B = 53$) into a pooled set of $B = 67$ windows:
1. **Designation:** The combined $B = 67$ pool is designated strictly as an **exploratory descriptive benchmark**.
2. **Exchangeability Boundary:** Formal exchangeability cannot be assumed across two distinct enterprise datasets generated on different network topographies, in different years, with different background traffic generators.
3. **Formal In-Domain Certification:** Conformal finite-sample coverage guarantees are certified strictly **within-domain**:
   - In-domain 2017: $B = 14$ calibration windows.
   - In-domain 2018: $B = 53$ calibration windows.
4. **Finite-Sample Resolution Limitations:**
   As established in Methodology v3.2.3 and the Clarification Erratum:
   - For $B = 14$, the minimum one-sided rank resolution is $\frac{1}{B+1} = \frac{1}{15} \approx 0.0667$. The union bound across $K = 6$ channels yields a maximum certified coverage budget of $\delta_{\text{joint}} \le 0.40$. It cannot mathematically certify $\delta_{\text{joint}} = 0.10$ without conservative inflation or path-based M2 calibration.
   - For $B = 53$, the minimum resolution is $\frac{1}{54} \approx 0.0185$, yielding a 6-channel union bound of $\approx 0.1111$.
   - The manuscript must explicitly report these finite-sample resolution limits rather than making unsubstantiated claims of exact $\delta_{\text{joint}} = 0.10$ certification under discrete empirical quantiles.

---

## 5. Audit & Sign-Off

The evaluation regimes R1, R2, and R3 are formally harmonized with NIDS Methodology Final v3.2.3. All notebook cells and evaluation scripts must strictly execute against these specifications.

