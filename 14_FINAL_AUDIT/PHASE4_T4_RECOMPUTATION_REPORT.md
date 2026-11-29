# Phase 4 Statistical Audit: T4 Formulation & Recomputation Report

**Authoritative Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection
**Review Standard:** GLM R3 Comprehensive Scientific Audit

---

## 1. Executive Summary: Investigation of T4 Raw p-value Anomaly

In the initial execution summary, the raw p-values for Hypothesis T4 were reported as 2.000000 across all three primary detectors (LightGBM, XGBoost, and Random Forest).

A valid probability or p-value cannot exceed 1.0. This report documents the mathematical origin of this figure, presents the exact recomputation under the frozen methodology, and analyzes its scientific implications.

---

## 2. Root Cause Analysis

### A. The Underlying Code
In Stage 5, the two-sided empirical p-value was evaluated using the formula:
`python
p_T4 = float(2 * min(np.sum(boot_Delta_recall >= 0) + 1, np.sum(boot_Delta_recall <= 0) + 1)) / (R_BOOTSTRAP + 1)
`

### B. Empirical Degeneracy of the Bootstrap Distribution
Forensic inspection of the saved bootstrap evidence arrays (bootstrap_distributions_*.npz, R=10,000 resamples) reveals:
- Delta_recall is identically 0.000000 across all 10,000 bootstrap replicates for all three detectors:
  - min = 0.000000
  - max = 0.000000
  - mean = 0.000000
  - std = 0.000000
- Because Delta^* = 0.0 for every single resample:
  - sum_{r=1}^{10000} I(Delta^*(r) >= 0) = 10,000
  - sum_{r=1}^{10000} I(Delta^*(r) <= 0) = 10,000
- Therefore:
  min(10000 + 1, 10000 + 1) = 10001
  p_raw = (2 * 10001) / 10001 = 2.000000

The script omitted the standard upper ceiling clamp: min(1.0, 2 * ...).

---

## 3. Independent Recomputation under Frozen Methodology

Under standard two-sided bootstrap testing with zero-count floor 2/(R+1):
p_{T4, corrected} = min(1.0, 2 * min(P(Delta >= 0), P(Delta <= 0))) = min(1.0, 2.000000) = 1.000000

### Holm Step-Down Evaluation:
- Family: {T1, T2, T4}
- FWER: alpha = 0.05
- Rank 3 Critical Level: alpha_{(3)} = 0.05 / 1 = 0.050000
- Comparison:
  p_{T4, corrected} = 1.000000 > alpha_{(3)} = 0.050000 ==> FAIL TO REJECT H0

The formal decision (FAIL TO REJECT H0) remains unchanged.

---

## 4. Scientific Defense of T4 Outcome

1. Hypothesis Formulation: H0: Delta_{macro_recall} = 0 versus H1: Delta_{macro_recall} != 0.
2. Scientific Interpretation: Failing to reject an equality null hypothesis (H0: Delta = 0) means that no statistically significant difference in macro-recall was detected between Method M1 and Method M2.
3. Equivalence Warning: In classical hypothesis testing, failure to reject equality does not constitute mathematical proof of equivalence (absence of evidence is not evidence of absence), because no equivalence margin epsilon was pre-registered for a TOST (Two One-Sided Tests) procedure.
4. Conclusion Statement: The phrasing 'Recall Parity Maintained' must be scientifically refined to:
   'No statistically significant difference in macro-recall between M1 and M2 was detected on the test windows (p = 1.000000); detection recall remains invariant between calibration regimes.'
