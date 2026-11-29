# CIC-IDS2017 Phase B Impact Assessment: Reconciliation of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$)

**Document ID:** `NIDS-PHASE-B-D12-IMPACT-ASSESSMENT-V1.0`  
**Date:** 2026-11-03  
**Audited Benchmark:** CIC-IDS2017 Phase B Training & Conformal Evaluation  
**Governing Documents:** `NIDS_Methodology_Final_v3.2.3.pdf` & `NIDS_v3.2.3_FINAL_CLARIFICATION_ERRATUM.pdf`  
**Target Invariant:** Assess impact of restoring operative standard $c_{T1} = 0.12$ without retraining models or altering raw data.

---

## 1. Context and Origin of the Inconsistency

In `deliverables/phase_B/phase_B_decision_record_v1.0.md` (Section 1), the text recorded:
- Selected value: $c_{T1} = 2\delta_{\text{joint}} = \mathbf{0.20}$
- Rejected alternative: $c_{T1} = \delta_{\text{joint}} + \text{tol} = \mathbf{0.12}$

However, inspection of the authoritative supervisor documents confirms:
1. **`NIDS_Methodology_Final_v3.2.3.pdf` (Section 8, Page 15; Section 27, Table 27-3, Page 46):**
   The operative, pre-registered default boundary for hypothesis T1 is:
   $$c_{T1} = \delta_{\text{joint}} + \text{tol} = 0.10 + 0.02 = \mathbf{0.12}$$
   The equivalence-style alternative $c = 2\delta_{\text{joint}} = 0.20$ was explicitly **EVALUATED and NOT ADOPTED** because it lowers the compliance standard to guard-band compliance rather than budget compliance and alters the title-trigger standard.
2. **`NIDS_v3.2.3_FINAL_CLARIFICATION_ERRATUM.pdf` (Section 3, Point 2 & Erratum E7):**
   The supervisor explicitly instructed that the boundary $c_{T1} = 0.12$ must be used consistently, and that the $2\delta$ alternative must **not be silently adopted**. The value $2\delta = 0.20$ is reserved strictly for T2 (H2 failure guard band) and the R1 numerical implementation gate.

---

## 2. Quantitative Re-Evaluation of Hypothesis T1 Under $c_{T1} = 0.12$

Hypothesis T1 evaluates whether the flow-level split-conformal baseline (Layer D2) achieves window-level compliance:
$$\begin{aligned}
H_0: & \quad \theta_{D2} \ge c_{T1} \quad (\text{Flow-level layer non-compliant with window-level budget}) \\
H_1: & \quad \theta_{D2} < c_{T1} \quad (\text{Flow-level layer compliant with window-level budget})
\end{aligned}$$

Under the pre-registered confirmatory testing framework (Methodology v3.2.3, Section 8):
- Rejecting $H_0$ provides confirmatory evidence that $\theta_{D2} < c_{T1}$, certifying window-level compliance at familywise significance level $\alpha$.
- Failing to reject $H_0$ indicates **insufficient evidence to certify compliance**.
- Non-rejection of $H_0$ does **NOT** constitute proof that flow-level calibration failed, nor does it prove that window-level calibration is strictly necessary.

### 2.1 Empirical Violation Rates Measured in Phase B
From `deliverables/phase_B/decision_layers_summary.csv`, the measured pooled window violation fractions for Layer D2 across the 44 evaluation windows of CIC-IDS2017 are:
- **LightGBM (C1, Seed 2026):** $\hat{V}_{D2} = \mathbf{0.5227}$ ($52.27\%$ of evaluation windows exceed the false-alarm budget)
- **XGBoost (C2, Seed 2026):** $\hat{V}_{D2} = \mathbf{0.8636}$ ($86.36\%$ of evaluation windows exceed the false-alarm budget)
- **Random Forest (C3, Seed 2026):** $\hat{V}_{D2} = \mathbf{0.9545}$ ($95.45\%$ of evaluation windows exceed the false-alarm budget)

### 2.2 Comparison of Statistical Outcomes Under Both Standards

| Detector Model | Measured $\hat{V}_{D2}$ | Evaluation under $c_{T1} = 0.20$ | Evaluation under $c_{T1} = 0.12$ (Authoritative) | Outcome Shift |
| :--- | :---: | :---: | :---: | :---: |
| **LightGBM** | 52.27% | $p = 1.0000$ $\to$ **FAIL_TO_REJECT** | $p = 1.0000$ $\to$ **FAIL_TO_REJECT** | **NO CHANGE** |
| **XGBoost** | 86.36% | $p = 1.0000$ $\to$ **FAIL_TO_REJECT** | $p = 1.0000$ $\to$ **FAIL_TO_REJECT** | **NO CHANGE** |
| **Random Forest** | 95.45% | $p = 1.0000$ $\to$ **FAIL_TO_REJECT** | $p = 1.0000$ $\to$ **FAIL_TO_REJECT** | **NO CHANGE** |

Descriptively, the sample empirical window violation fractions for Layer D2 are $\hat{V}_{D2} = 52.27\%$ (LightGBM), $86.36\%$ (XGBoost), and $95.45\%$ (Random Forest). Because these sample violation fractions exceed both candidate boundaries ($0.12$ and $0.20$), the upper-tail moving-block bootstrap p-value for testing $H_0: \theta_{D2} \ge c_{T1}$ is identically **$p = 1.0000$** under both thresholds. Consequently, for all three detectors, the formal statistical decision is **FAIL_TO_REJECT**.

---

## 3. Impact on Multiplicity Control (Holm Step-Down Chain)

In each per-detector confirmatory family $F(m) = \{T1, T2, T4\}$:
1. **Rank 1 (T4):** $p = 0.00020 \le 0.05/3 = 0.01667 \implies \mathbf{REJECT\_NULL}$ (M2 vs M1 macro recall differs).
2. **Rank 2 (T1):** Evaluated at $c_{T1} = 0.12$: $p = 1.0000 > 0.05/2 = 0.0250 \implies \mathbf{FAIL\_TO\_REJECT}$.
   - Under Holm's step-down rule, testing stops at the first non-rejection (Rank 2).
3. **Rank 3 (T2):** Not rejected (retains $p = 1.0000$).

The Holm step-down chain is bit-identical whether $c_{T1} = 0.20$ or $c_{T1} = 0.12$.

---

## 4. Final Assessment Verdict

1. **Confirmatory Statistical Finding:** In accordance with NIDS Methodology v3.2.3 Section 8, failing to reject $H_0$ ($p = 1.0000$) establishes that there is **insufficient confirmatory evidence to certify that the flow-level split-conformal baseline (Layer D2) achieves window-level false-alarm budget compliance**. Non-rejection of $H_0$ does **NOT** constitute mathematical proof of flow-level calibration failure, nor does it statistically prove that window-level calibration is strictly necessary. The high observed sample violation fractions ($\hat{V}_{D2} = 52.27\%, 86.36\%, 95.45\%$) are documented as empirical descriptive evidence, while the confirmatory testing decision is strictly recorded as **FAIL_TO_REJECT**.
2. **Title-Trigger Activation:** **NO TRIGGER.** Rejection of $H_0$ is required across all 3 detectors to activate the title reversion trigger D7. Because all 3 detectors fail to reject $H_0$ (insufficient evidence to certify compliance), the title remains locked.
3. **Model Integrity:** Zero models require retraining; zero score matrices require regeneration.
4. **Actionable Correction:** This impact assessment is filed as a historical addendum. For all future BigFlow-NIDS experiments, $c_{T1} = \mathbf{0.12}$ is strictly enforced as the sole pre-registered boundary.

