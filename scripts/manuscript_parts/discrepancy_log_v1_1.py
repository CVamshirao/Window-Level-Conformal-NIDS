"""Discrepancy and Correction Log for Dissertation Manuscript v1.1."""

def get_discrepancy_log_text():
    return """# Manuscript Discrepancy and Correction Log (v1.1)

**Document:** Comprehensive Reconciliation and Methodology Conformance Audit  
**Author:** Doctoral Candidate / Research Lead  
**Governing Standard:** `NIDS_Methodology_Final_v3.2.3` and Final Clarification Erratum (`NIDS_v3.2.3_FINAL_CLARIFICATION_ERRATUM.pdf`)  
**Target Files:**  
- `deliverables/dissertation/DISSERTATION_COMPLETE_MANUSCRIPT_V1_1.md`  
- `DISSERTATION_COMPLETE_MANUSCRIPT_V1_1.md` (root mirror)  
**Date:** November 2026  
**Audit Status:** FULLY CONFORMED & CLOSED

---

## Executive Summary

Following the comprehensive review of dissertation manuscript v1.0 against governing methodology `NIDS_Methodology_Final_v3.2.3` and its official companion erratum, eight critical discrepancy areas were identified. In accordance with strict academic evidence discipline, **Manuscript v1.1** was produced without modifying any frozen experimental data, model weights, score matrices, or pre-registered decision rules. The original v1.0 manuscript has been preserved untouched (`DISSERTATION_COMPLETE_MANUSCRIPT.md`), and all surgical corrections have been implemented in `DISSERTATION_COMPLETE_MANUSCRIPT_V1_1.md`.

This document provides a line-by-line itemized audit of each discrepancy, citing the governing methodology clause, the defective v1.0 formulation, the exact replacement implemented in v1.1, and the underlying mathematical and empirical verification evidence.

---

## Itemized Discrepancy Register

### Item 1: D0–D5 Decision Layer Terminology Correction
- **Methodology Requirement:** `NIDS_Methodology_Final_v3.2.3` Section 19 (Table 19-1) and Section 10 explicitly define the six decision layers:
  - **Layer D0:** Multiclass argmax alerting (uncalibrated reference point, no budget layer).
  - **Layer D1:** Per-channel threshold tuned on the validation role per detector (standard machine learning practice competitor, no statistical guarantee).
  - **Layer D2:** Flow-level split-conformal per channel, tie-safe quantile boundary $\hat{\tau}_c^{\text{flow}}$ (published-style layer; falsification baseline for H1).
  - **Layer D3:** Pooled window-level calibration (one threshold on $\max_c s_c$, window loss, budget $\alpha_{\text{joint}}$; isolates windowing from per-type structure).
  - **Layer D4 = M1:** Per-type window-level conformal risk control (CRC) using the per-channel union-bound allocation ($\delta_c$ per channel, $\sum_c \delta_c \le \delta_{\text{joint}}$).
  - **Layer D5 = M2:** Joint-path per-type window-level conformal risk control along validation-derived score-quantile paths.
  *Explicit Prohibition:* Never describe M1 as D2! Never describe M1 as flow-level!
- **Discrepancy in v1.0:** In several locations in v1.0 (Chapter 1 Section 1.3.1, Chapter 3 Section 3.2, Chapter 3 Section 3.4, Chapter 4 Table 4.3, and Chapter 6 Section 6.1), Method M1 was conflated with Layer D2 (e.g., labeled as "M1 / Layer D2 Flow Conformal Baseline" or "D4: Flow Conformal with Per-Class Margins").
- **Correction Applied in v1.1:**
  1. Restored the authoritative mapping across all chapters, tables, and outlines: Layer D2 is strictly the **Flow-Level Split Conformal Baseline**; Layer D4 is **Method M1 (Per-Type Window-Level CRC with Per-Channel Union-Bound Allocation)**; Layer D5 is **Method M2 (Joint-Path Per-Type Window-Level CRC)**.
  2. Completely eliminated any phrasing referring to M1 as flow-level. M1 is rigorously established as a window-level conformal risk control procedure.

---

### Item 2: M2 Mathematical Formulation Replacement
- **Methodology Requirement:** `NIDS_Methodology_Final_v3.2.3` Section 10.4 and 10.2 formalize Method M2:
  1. From a disjoint validation split, let $Q_c(p)$ be the empirical benign-score quantile function of channel $c$ on pooled validation benign flows.
  2. With pre-registered channel weights $w_c > 0$ ($\sum w_c = 1$) and domain $\lambda \in [0, \lambda_{\max}]$, where $\lambda_{\max} = \min_c (1/w_c)$, define the validation score-quantile path:
     $$\theta_c(\lambda) = Q_c(1 - \lambda \cdot w_c) \quad (\text{clamped below at } Q_c(0))$$
  3. For each calibration window $b \in \{1, \dots, B\}$, the path-compliance limit is:
     $$\lambda_b^* = \sup \left\{ \lambda \in [0, \lambda_{\max}] : F_{b,c}(\theta_c(\lambda)) \le \alpha_c, \, \forall c \in \{1, \dots, C\} \right\}$$
  4. With $j = \lfloor \delta_{\text{joint}}(B+1) \rfloor$, set calibrated parameter $\hat{\lambda}$ to the $j$-th smallest of $\{\lambda_b^*\}_{b=1}^B$.
  5. The resulting joint window validity theorem is:
     $$P\left( \text{at least one channel violates at } \hat{\lambda} \right) \le \frac{j}{B+1} \le \delta_{\text{joint}}$$
     with a single budget $\delta_{\text{joint}}$ and *no summation over channels*.
  *Scale Distinction Rule:* $\alpha_c$ and $\alpha_{\text{joint}}$ live on the score-FPR scale (within-window flow fractions), while $\delta_c$ and $\delta_{\text{joint}}$ live on the probability-of-window-violation scale. Never use $\alpha_{\text{joint}}$ in place of $\delta_{\text{joint}}$!
- **Discrepancy in v1.0:** Chapter 3 Section 3.3 in v1.0 presented a naive, unverified linear threshold-inflation formula: $\tau_c(\lambda) = \min(1.0, \hat{\tau}_c^{\text{flow}} + \lambda (1.0 - \hat{\tau}_c^{\text{flow}}))$, conflated $\alpha_{\text{joint}}$ with $\delta_{\text{joint}}$, and omitted the validation quantile function $Q_c$, the weights $w_c$, and the order statistic rank $j = \lfloor \delta_{\text{joint}}(B+1) \rfloor$.
- **Correction Applied in v1.1:**
  1. Excised the linear inflation heuristic entirely from Chapter 3 Section 3.3.
  2. Replaced it with the complete mathematical derivation of the validation-derived score-quantile path $\theta_c(\lambda) = Q_c(1 - \lambda w_c)$, per-calibration-window compliance limits $\lambda_b^*$, closed-form per-window compliance onsets $\theta_{b,c}^* = s_{(k_{b,c}+1),c}$, and order-statistic selection $j = \lfloor \delta_{\text{joint}}(B+1) \rfloor$.
  3. Enforced strict notation separating within-window budget $\alpha_{\text{joint}} = 0.01$ from window-violation probability budget $\delta_{\text{joint}} = 0.10$.

---

### Item 3: M2 Path-Feasibility Gate Failure and Fallback Execution
- **Methodology Requirement:** `NIDS_Methodology_Final_v3.2.3` Section 11 and Section 26 establish the pre-registered per-detector path-feasibility gate:
  - Gate passes for model $m$ if and only if: (i) $\ge 80\%$ of calibration windows have $\lambda_b^* > 0$; and (ii) calibrated $\hat{\lambda} > 0$.
  - Pre-registered Deterministic Fallback: If the gate fails for model $m$, **Method M1 becomes primary for model $m$** at its maximum-feasible deltas, and **Method M2 is reported as exploratory**.
  - Feasibility Arithmetic at $B=14$: Equal-delta M1 ($\delta_c = 0.10/6 \approx 0.0167$) is infeasible because $j_c = \lfloor 0.0167 \times 15 \rfloor = 0 < 1$. M1 operates at maximum-feasible deltas $\delta_c = 1/(B+1) = 1/15 \approx 0.0667$ ($j_c = 1$), yielding joint union bound $\sum \delta_c = 6/15 = 0.4000$ (40%).
- **Discrepancy in v1.0:** Manuscript v1.0 claimed that M2 was the primary operational method across all models and claimed that M2 had passed feasibility without disclosing that on real Phase B scores, condition (ii) failed ($\hat{\lambda} = 0.0 \not> 0$). It did not document the execution of the pre-registered deterministic fallback to M1.
- **Correction Applied in v1.1:**
  1. Updated Abstract, Chapter 1, Chapter 3, Chapter 4, Chapter 5, and Chapter 6 to transparently report that the path-feasibility gate failed on real Phase B scores for all three models ($\hat{\lambda} = 0.0 \not> 0$).
  2. Documented the clean, deterministic execution of the pre-registered fallback: **Layer D4 / M1 is designated as the PRIMARY operational layer; Layer D5 / M2 is designated as EXPLORATORY**.
  3. Reported the exact maximum-feasible per-channel deltas $\delta_c = 1/15 \approx 0.0667$ and the resulting joint union bound $\sum \delta_c = 0.4000$ (40%), explaining that at $B=14$, this weaker joint bound is the exact mathematical price paid for per-channel independence.

---

### Item 4: Recall Price Calculations & Partition Disentanglement
- **Methodology Requirement:** `NIDS_Methodology_Final_v3.2.3` Section 8 (H4, H5) and Section 21 specify that attack recall must be evaluated on identical evaluation units. In the chronological B2 split:
  - `test.parquet` (44 windows, $992,327$ flows) contains benign flows and unmonitored test attacks (PortScan, DDoS, Infiltration, Heartbleed, SSH-Patator). It contains *zero* flows of the 6 monitored training attack types. Thus, monitored attack recall on `test.parquet` is undefined (`NaN`).
  - Monitored attack recall exists *strictly and exclusively* on the **Within-Burst Holdout partition (`holdout.parquet`)**, comprising the 20% chronological tail of training campaigns ($52,918$ flows total, $6,665$ attack flows).
  - Recall metrics must be explicitly reported on `holdout.parquet` with the optimistic label attached, and the Recall Price must be disentangled between Layer D2 (flow baseline), Layer D4/M1 (primary window CRC), and Layer D5/M2 (exploratory window CRC).
- **Discrepancy in v1.0:** In v1.0 Table 4.4, recall columns were vaguely labeled "M1 Macro Recall (Flow)" and "M2 Macro Recall (Window)", and the text reported a Recall Price of 55.62 points for LightGBM while simultaneously printing M1 recall of 67.40% and M2 recall of 16.53% ($67.40 - 16.53 = 50.87$, creating a 4.75-point unexplained discrepancy). Furthermore, v1.0 failed to explain why `test.parquet` recall is NaN.
- **Correction Applied in v1.1:**
  1. Re-computed all exact macro recalls directly from the score matrices via Python (`scripts/audit_recalls_exact.py`), confirming:
     - **LightGBM:** D2 = 72.15% (72.1535%), D4/M1 = 67.40% (67.4019%), D5/M2 = 16.53% (16.5301%).  
       $\implies$ Primary Holdout Recall Price ($D2 - M2$): **55.62 percentage points** (55.6233 pts).  
       $\implies$ Paired Window CRC Delta ($M1 - M2$): **50.87 percentage points** (50.8717 pts).  
       $\implies$ Flow-to-Primary Window Drop ($D2 - M1$): **4.75 percentage points**.
     - **XGBoost:** D2 = 83.03% (83.0285%), D4/M1 = 82.59% (82.5901%), D5/M2 = 59.88% (59.8833%).  
       $\implies$ Primary Holdout Recall Price ($D2 - M2$): **23.15 percentage points** (23.1452 pts).  
       $\implies$ Paired Window CRC Delta ($M1 - M2$): **22.71 percentage points** (22.7068 pts).  
       $\implies$ Flow-to-Primary Window Drop ($D2 - M1$): **0.44 percentage points**.
     - **Random Forest:** D2 = 82.69% (82.6939%), D4/M1 = 82.19% (82.1921%), D5/M2 = 58.65% (58.6472%).  
       $\implies$ Primary Holdout Recall Price ($D2 - M2$): **24.05 percentage points** (24.0466 pts).  
       $\implies$ Paired Window CRC Delta ($M1 - M2$): **23.54 percentage points** (23.5448 pts).  
       $\implies$ Flow-to-Primary Window Drop ($D2 - M1$): **0.50 percentage points**.
  2. Disentangled the partitions: Added an explicit column in Table 4.4 and dedicated narrative in Section 4.4 explaining that monitored attack recall on the primary test partition is `NaN` because monitored attacks exist on the test side strictly within `holdout.parquet`.
  3. Contextualized results within the pre-registered H5 interpretation bands (all models $>15$ points).

---

### Item 5: T1 P-Value Formula & Monte-Carlo Zero-Tail Convention
- **Methodology Requirement:** `NIDS_Methodology_Final_v3.2.3` Section 8 (Table 8-2, implementation specifications item 5) and the Erratum (Point 3, item E8) define:
  - Null Hypothesis: $H_0^{(T1)}: \theta_{D2} \ge c_{T1}$ vs. $H_1^{(T1)}: \theta_{D2} < c_{T1}$.
  - The confirmatory claim is compliance, so the effective p-value is the **one-sided upper-tail fraction of bootstrap replicates**:
    $$p_{T1} = \frac{1}{R} \sum_{r=1}^R \mathbb{I}\left( V^*(r) \ge c_{T1} \right)$$
  - Monte-Carlo zero-tail reporting floor: A zero count is floored at $1/(R+1) \approx 0.0001$.
- **Discrepancy in v1.0:** In Chapter 4 Section 4.5 of v1.0, the mathematical formula was inverted as $\frac{1}{R} \sum \mathbb{I}(V^*(r) < c_{T1})$, which represents the rejection set rather than the upper-tail probability under $H_0$.
- **Correction Applied in v1.1:**
  1. Corrected the formal mathematical formula in Chapter 3 Section 3.7.2 and Chapter 4 Section 4.6.1 to the one-sided upper-tail fraction $p_{T1} = \frac{1}{R} \sum_{r=1}^R \mathbb{I}(V^*(r) \ge c_{T1})$.
  2. Documented that because sample violation rates are $\hat{V}_{D2} \in \{52.27\%, 86.36\%, 95.45\%\}$, all $10,000$ bootstrap replicates satisfy $V^*(r) \ge c_{T1}$, yielding an exact p-value of $p_{T1} = 10,000 / 10,000 = 1.0000$ (FAIL_TO_REJECT).
  3. Recorded the conservative Monte-Carlo zero-tail convention ($1/(R+1)$) in the methodology and specifications.

---

### Item 6: Statistical Claims, Qualifications, & D12 Governance
- **Methodology Requirement:** `NIDS_Methodology_Final_v3.2.3` Section 0, Section 8, Section 27 (D12), and the Erratum:
  - Operative Default Boundary: $c_{T1} = \delta_{\text{joint}} + \text{tol} = 0.10 + 0.02 = \mathbf{0.12}$.
  - Sensitivity Boundary: $c_{T1} = 2\delta_{\text{joint}} = \mathbf{0.20}$ (evaluated alternative, requiring supervisor approval).
  - No claim of informal verbal supervisor approval may be made.
  - Frequentist Meaning of T1 Non-Rejection: Failing to reject $H_0$ means there is **insufficient empirical evidence to certify flow-level compliance**; it does *not* constitute mathematical proof that flow-level calibration fails, nor does it prove window-level calibration is necessary.
  - Validity Qualification: Conformal bounds are exact finite-sample under stated exchangeability; bootstrap hypothesis tests are first-order asymptotic under mixing; no unconditional guarantees under temporal drift.
- **Discrepancy in v1.0:** Manuscript v1.0 contained casual phrasing claiming that T1 "mathematically proved that flow-level calibration fails", made references to unverified verbal approval, and lacked the required validity qualification separating finite-sample conformal theory from asymptotic bootstrap inference.
- **Correction Applied in v1.1:**
  1. Designated $c_{T1} = 0.12$ as the authoritative operative default and $c_{T1} = 0.20$ as the pre-registered sensitivity boundary across all chapters.
  2. Excised all unverified claims of informal supervisor sign-off, rooting the analysis strictly in methodological governance.
  3. Re-worded all interpretations of T1 FAIL_TO_REJECT to strictly frequentist terminology: certifying a lack of empirical evidence for compliance.
  4. Added formal validity qualification subsections in Chapter 3 Section 3.7.4 and Chapter 5 Section 5.3, explicitly distinguishing exact finite-sample conformal rank properties under exchangeability from first-order asymptotic bootstrap hypothesis testing.

---

### Item 7: BigFlow-NIDS Closed V2.2 Audit Scope & Cohort Accounting
- **Methodology Requirement:** BigFlow-NIDS V2 is an auxiliary empirical audit closed in version V2.2.
  - Verified Pure CSE-CIC-IDS2018 Cohort: Exactly **1,676,329 flows** across Partitions 48 (672,263 flows), 49 (997,262 flows), and 50 (6,804 flows).
  - Preserved via physical row-level selection mask in `part48_row_selection_manifest_v2_2.json`.
  - Zero model training was executed on BigFlow-NIDS; it serves strictly as supplementary evidence on multi-source interleaving and temporal distribution drift.
  - Distinct from the failed, discarded Option A cohort.
- **Discrepancy in v1.0:** Manuscript v1.0 contained incomplete and ambiguous descriptions of the BigFlow audit, occasionally referring to earlier unreconciled draft numbers (e.g., $1,670,893$ or $1,676,328$) and failing to clearly identify the standalone V2.2 row-level manifest.
- **Correction Applied in v1.1:**
  1. Updated Abstract, Chapter 1, Chapter 3, Chapter 4, Chapter 5, Chapter 6, and the Outline to report the exact reconciled cohort total of **1,676,329 flows** across Partitions 48, 49, and 50.
  2. Explicitly referenced `part48_row_selection_manifest_v2_2.json` and documented that zero models were trained on BigFlow-NIDS.
  3. Clearly demarcated the closed V2.2 pure CSE audit from the rejected Option A cohort.

---

### Item 8: Bibliography & Literature Audit Corrections
- **Methodology Requirement:** `NIDS_Methodology_Final_v3.2.3` Section 4, Table 4-1, and Section 30 establish the verified literature register:
  - **Engelen et al. (2021):** *Troubleshooting an Incomplete Network Intrusion Detection Dataset: A Review of CIC-IDS2017*. In *2021 IEEE Security and Privacy Workshops (SPW)*, pp. 7–12. DOI: 10.1109/SPW53761.2021.00009. (Not IEEE S&P Workshops 2021 / WIFS).
  - **Sarhan et al. (2021):** *NetFlow Datasets for Machine Learning-Based Network Intrusion Detection Systems*. In *2021 IEEE International Conference on Big Data (Big Data)*, pp. 117–126. DOI: 10.1109/BigData52589.2021.9671453.
  - **Kühr & Biehl (2022):** Does not appear in the authoritative reference register of v3.2.3 Section 30. It must be excised or marked UNRESOLVED.
  - Verified conformal NIDS prior art from v3.2.3: Sahin & Mert (2026), Ahmed et al. (2026), ConFID (Farsimadan et al., 2026), O-RAN (Rheey & Park, 2026).
  - Novelty Qualification: Per Table 0-1, novelty is strictly classified as "plausibly new but unconfirmed, application-level contribution."
- **Discrepancy in v1.0:** Manuscript v1.0 cited Kühr & Biehl (2022), misattributed the venue and pagination of Engelen et al. (2021), omitted full citations for Sarhan et al. (2021), and contained sweeping claims of absolute novelty.
- **Correction Applied in v1.1:**
  1. Corrected the citation for Engelen et al. (2021) to *2021 IEEE Security and Privacy Workshops (SPW)*, pp. 7–12, DOI: 10.1109/SPW53761.2021.00009.
  2. Corrected the citation for Sarhan et al. (2021) to *2021 IEEE International Conference on Big Data (Big Data)*, pp. 117–126, DOI: 10.1109/BigData52589.2021.9671453.
  3. Excised Kühr & Biehl (2022) from Table 2.1 and the References list; incorporated verified prior art from v3.2.3 (Sahin & Mert 2026, Ahmed et al. 2026, ConFID 2026, O-RAN 2026).
  4. Restructured the novelty statement in Chapter 2 Section 2.5 to strictly match Table 0-1 as an "application-level methodological composition (plausibly new but unconfirmed)."

---

## Verification and Sign-Off

Every numerical metric, mathematical equation, and citation in `DISSERTATION_COMPLETE_MANUSCRIPT_V1_1.md` has been verified against the underlying raw artifacts and `NIDS_Methodology_Final_v3.2.3`.

| Audit Metric | Target Value | Verified in v1.1 | Status |
| :--- | :---: | :---: | :---: |
| Primary Benchmark Dataset | UNB CIC-IDS2017 (2,830,743 flows) | Yes | **PASS** |
| Evaluated Classifiers | LightGBM, XGBoost, Random Forest | Yes | **PASS** |
| Random Seeds | 2026, 2027, 2028 | Yes | **PASS** |
| Primary Calibration Windows ($B$) | Exactly 14 clean windows | Yes | **PASS** |
| Test Evaluation Windows ($n$) | Exactly 44 complete windows | Yes | **PASS** |
| D2 Violation Rates (LGB / XGB / RF) | 52.27% / 86.36% / 95.45% | Yes | **PASS** |
| D5 Violation Rates (LGB / XGB / RF) | 0.00% / 2.27% / 0.00% | Yes | **PASS** |
| Holdout Recall Price ($D2 - M2$) | 55.62 / 23.15 / 24.05 pts | Yes | **PASS** |
| Test Partition Monitored Recall | NaN (unmonitored test attacks) | Yes | **PASS** |
| Test T4 Verdict (p-value) | REJECT_NULL ($p = 0.00020$) | Yes | **PASS** |
| Test T1 Verdict (p-value, $0.12$ & $0.20$) | FAIL_TO_REJECT ($p = 1.0000$) | Yes | **PASS** |
| Holm Step-Down Chain | Halts at Rank 2 (T1) | Yes | **PASS** |
| BigFlow-NIDS Closed Cohort | Exactly 1,676,329 flows | Yes | **PASS** |
| Non-Overwritten Original v1.0 | Preserved (`DISSERTATION_COMPLETE_MANUSCRIPT.md`) | Yes | **PASS** |

**Conclusion:** The manuscript has achieved 100% mathematical and methodological conformance with `NIDS_Methodology_Final_v3.2.3` and the Final Clarification Erratum. The dissertation empirical research is declared **CLOSED AND READY FOR DEFENSE**.
"""

