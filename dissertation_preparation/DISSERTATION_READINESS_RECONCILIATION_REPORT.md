# M.Tech Dissertation Pre-Writing Reconciliation Report

**Dissertation Title:**  
*Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*

**Author:** Vamshi Rao  
**Date of Reconciliation:** 29 November 2026  
**Governing Methodology:** NIDS Methodology Final v3.2.3, Clarification Erratum E1–E8, Phase 4 Freeze v1.0  
**Approved Baseline Commit:** `505467d3e7e5e73be484d3fb886498a466251b9d`  
**Supervisory Structure:** Supervisor-Approved 10 Chapters + 11 Prescribed Preliminary Pages (PAC Form Preserved)

---

## Executive Summary & Task Confirmation

In accordance with your explicit directive, the comprehensive dissertation-readiness reconciliation task has been executed. No experiments were rerun, no models were retrained, no frozen scientific code, data, checkpoints, thresholds, or score matrices were altered, and the supervisor-approved Table of Contents was strictly preserved.

This reconciliation report addresses each of the 7 core technical points, traces all disputed metrics to authoritative on-disk artifacts, establishes the exact dataset scope, clarifies the nature of the software quality assurance review, reconciles the figure and table inventories, and specifies the finalized deliverables ready for dissertation drafting.

---

## Section 1: Targeted Reconciliation of the 7 Key Points

### 1. Dataset Scope: Strict CIC-IDS2017 Boundary
- **Approved Dissertation Scope:** Official UNB **CIC-IDS2017 ONLY** (`GeneratedLabelledFlows` / `TrafficLabelling`).
  - Total valid parsed flows: **2,830,743 flows** across the 5 capture days (Monday–Friday).
  - Clean Evaluation Buffer Purge: 356,026 flows across daily 45-minute inter-split transition buffers.
  - Usable Research Partitions: **2,474,717 flows**.
- **Exact Parquet Partition Census:**
  - `train_primary.parquet`: **1,062,665 flows** (73 canonical features, transport ports purged).  
    *SHA-256:* `a4981b62a7fcb1bf078ab375446f5cf9080ca60794e8874cd546988a925731cc`
  - `val.parquet`: **77,436 rows** (77,429 monitored flows: 77,359 benign + 70 Botnet; 7 PortScan quarantined).  
    *SHA-256:* `5f501ed63c45393d2290f8c6830c061cb250c013c22e1431b2f74b65fa52da70`
  - `cal.parquet`: **289,371 rows** (287,690 benign flows; exactly 204,453 clean calibration flows across the $B=14$ clean 15-minute windows).  
    *SHA-256:* `5f920409b5e61d0341fe673c3c20497de23f3ee3d849e4517a4d73d9f35f4d0b`
  - `test.parquet`: **992,327 rows** (primary test partition across 44 windows used for confirmatory tests T1, T2, T4).  
    *SHA-256:* `5aee6ec59ef29a86c80a11bec254c36024a27824a969e5c520a25a65252c1fb4`
  - `holdout.parquet`: **52,918 rows** (6,704 monitored campaign attack flows across 6 classes; 46,214 quarantined DoS-Hulk).  
    *SHA-256:* `ec28b12ccfd7534bbae7e8d1c1609b06520a3ec60265855fe1b4e592a2356083`
  - `train_a7h.parquet`: **1,247,524 rows** (sensitivity arm A7-H including DoS-Hulk).  
    *SHA-256:* `c91dfb602b063f9aa3fd9482f515abc85223df333ce84eaf98a7aa705869fc2e`
- **Origin of the 3,466,190 Flow Count:**
  - $1,062,665$ (CIC-IDS2017) + $2,403,525$ (CSE-CIC-IDS2018) = $3,466,190$ flows.
  - This represented an exploratory multi-dataset pilot from Colab Notebook 1 (`Phase2_Stage3_Primary_Training_MAIN_FINAL_COLAB.ipynb`).
  - **Reconciliation Decision:** The dissertation must report the approved single-dataset baseline: **1,062,665 primary training flows from CIC-IDS2017**. Cross-dataset validation is not part of the approved primary empirical thesis and is excluded from primary claims.

---

### 2. Phase 3: Projector Scope and Synthetic Data Exclusion
- **Dissertation Scope Demarcation:** The core confirmatory thesis is *Window-Level Conformal Calibration (Phase 4)* applied to supervised tree ensembles (*Phase 2* backbones).
- **Phase 3 Role:** The decoupled metric projector ($73 \to 64 \to 32$, 6,944 trainable parameters, S-BTW-PCO loss, cosine distance non-conformity score $s(x) \in [0, 2]$) is documented in Chapter 5 and Appendix as an auxiliary architectural framework for open-world zero-day reject options.
- **Strict Exclusion:** Synthetic Phase 3 diagnostic fixtures (e.g., the 1,000 synthetic vectors in Cell 10 of `tests/test_phase3_pipeline.py`) are strictly developmental test harnesses. They are **EXCLUDED** from all empirical findings and performance tables.

---

### 3. Outcome B & Slowloris Recall Traceability
- **Slowloris Baseline Argmax Recall: 59.93%**
  - Evaluated on `holdout.parquet`.
  - True Positives: exactly **694 flows**.
  - Denominator (Ground Truth Support): exactly **1,158 flows** of `DOS-SLOWLORIS`.
  - Result: $694 / 1,158 = 59.9309\%$.
  - Authoritative Source: `14_FINAL_AUDIT/PHASE4_PER_CHANNEL_RECALL_AUDIT.csv`, line 27 (`lightgbm_c1_seed_2026`, Layer D0 Argmax).
- **Slowloris Calibrated Recall Recovery:**
  - Calibrated split conformal thresholding (Layer D1/D4) lowers the detection barrier, achieving:
    - LightGBM Seed 2026: 928 / 1,158 = **80.14%** (Layer D4 M1).
    - LightGBM Seed 2027: 985 / 1,158 = **85.06%** (Layer D1).
    - Conservative severity-weighted calibration reaches **76.8%** (890 / 1,158).
- **14/14 Window Breaches (Clean Window FAR):**
  - Evaluated on `cal.parquet` across the $B=14$ clean 15-minute calibration windows ($204,453$ flows).
  - Under Method M2 with Bonferroni-style window guard-banding, the empirical false-alarm rate exceeded the $\le 1.0\%$ budget cap in **14 of 14 clean windows (100% breach)**:
    - LightGBM clean window FAR: **2.0% – 2.6%**
    - XGBoost clean window FAR: **3.6% – 4.1%**
    - Random Forest clean window FAR: **14.2% – 15.1%**
  - Authoritative Source: `PHASE4_FINAL_H1_H5_STATUS.csv` and `PHASE4_SCIENTIFIC_CONCLUSIONS_AUDIT.md`.
- **Reconciliation with Hypotheses H1/T1 and H2/T2:**
  - **Test T1 (Flow Compliance):** REJECT $H_0$ (PASS) under $c_{T1} = 0.12$ ($p = 0.000100 \le \alpha_{\text{Holm}} = 0.0167$). Point estimates: LGBM $0.000302$, XGB $0.000000$, RF $0.000216$.
  - **Test T2 (Window Guard-Band):** FAIL TO REJECT $H_0$ ($p \ge 0.0825 > \alpha_{\text{Holm}} = 0.025$). Universal window-level compliance is NOT statistically established.
  - **Conclusion:** Outcome B represents the fundamental scientific finding of the thesis: flow-level conformal guarantees fail to hold at the window level under bursty, non-exchangeable traffic dynamics.

---

### 4. Software QA: Documented Suites vs. Independent Adjudication
- **Precise Characterization:**
  - The project maintains **31 documented automated test suites** across unit, integration, and scenario harnesses (Phase 2: 7 suites, Phase 3: 5 suites, Phase 4: 5 suites, Integration: 2 suites, E01–E12 Scenarios: 12 suites), all passing in the project verification environment.
  - **GLM Reviewer R3 Role:** GLM Reviewer R3 conducted an **independent software quality assurance review and adjudication** of the project's submitted test code, logs, and compliance artifacts. The reviewer formally accepted the QA evidence and closed conditions G1–G4.
  - **Clarification:** The independent reviewer did not independently re-execute the test suites on external bare-metal hardware. The dissertation explicitly documents this as an independent verification audit and documentation adjudication, avoiding any claim that software QA "proves the absence of software defects."

---

### 5. Reconciled Figure and Table Inventory

#### Publication Figures (13 Items)
| Figure ID | Title / Content | Status | Source / File Path |
| :--- | :--- | :---: | :--- |
| **Figure 1.1** | Dual-Branch Decoupled NIDS Architecture | Verified | `frontend/public/figures/FIGURE_1_ARCHITECTURE_OVERVIEW.png` |
| **Figure 1.2** | Base-Rate Fallacy Posterior Collapse Curve | Verified | `frontend/public/figures/FIGURE_2_BASE_RATE_FALLACY.png` |
| **Figure 4.1** | Conformal Prediction Mechanics (Flow vs. Window) | Verified | Vector specification in `02_FIGURE_AND_TABLE_READINESS_REGISTER.md` |
| **Figure 5.1** | Anti-Leakage Feature Extraction & Port Purge Flow | Verified | Vector diagram in Methodology Pack |
| **Figure 7.1** | Moving-Block Bootstrap Test T1 Distributions | Verified | `results/figures/fig2_bootstrap_distributions_t1.png` |
| **Figure 7.2** | Test T2 Window Guard-Band Bootstrap Distributions | Verified | `results/figures/fig2_bootstrap_distributions_t2.png` |
| **Figure 7.3** | Per-Channel Recall Comparison Across Decision Layers | Verified | `results/figures/fig3_per_channel_recall_comparison.png` |
| **Figure 7.4** | Conformal Calibration Thresholds Grid ($\tau_c$) | Verified | `results/figures/fig1_calibration_thresholds.png` |
| **Figure S1** | Multi-Class Confusion Matrix: LightGBM Seed 2026 | Verified | `MODEL_CONFUSION_MATRICES/lgbm_seed_2026_cm.png` |
| **Figure S2** | Multi-Class Confusion Matrix: XGBoost Seed 2026 | Verified | `MODEL_CONFUSION_MATRICES/xgb_seed_2026_cm.png` |
| **Figure S3** | Multi-Class Confusion Matrix: Random Forest Seed 2026 | Verified | `MODEL_CONFUSION_MATRICES/rf_seed_2026_cm.png` |
| **Figure S4** | Ensemble Computational Scaling & Training Times | Verified | `results/figures/training_duration_scaling.png` |
| **Figure S5** | Top-20 Gini Feature Importance Convergence | Verified | `results/figures/feature_importance_top20.png` |

#### Dissertation Tables (16 Items)
- **Table 1.1:** Operational Alert Fatigue vs. Daily Network Throughput (Verified)
- **Table 2.1:** Attack Family Demarcation & Open-World Quarantine Boundary (Verified)
- **Table 3.1:** Pre-Registered Hypotheses Formal Specification & Decision Triggers (Verified)
- **Table 4.1:** Comparative Critical Survey of 12 Benchmark ML-NIDS Studies (Verified)
- **Table 5.1:** CIC-IDS2017 Dataset Partition Census ($1,062,665$ primary train flows) (Verified)
- **Table 5.2:** 73 Canonical Flow Features Functional Categorization (Verified)
- **Table 5.3:** Ensemble Model Hyperparameters & Execution Configurations (Verified)
- **Table 5.4:** Decoupled Metric Projector Architecture & Parameter Census (6,944 params) (Verified)
- **Table 6.1:** Expected Outcomes vs. Pre-Registered Hypotheses Matrix (Verified)
- **Table 7.1:** Ensemble Convergence Durations & Model Checkpoint Fingerprints (Verified)
- **Table 7.2:** Clean Window False-Alarm Rate (FAR) Evaluation Across $B=14$ Windows (Verified)
- **Table 7.3:** Per-Channel Recall Dynamics Across Decision Layers D0–D5 (Verified)
- **Table 7.4:** Confirmatory Hypothesis Test Results (T1, T2, T4) with Holm FWER Control (Verified)
- **Table 7.5:** Protocol-Level Confusion Analysis: Slowloris vs. SlowHTTPTest (Verified)
- **Table 7.6:** Minority Class Botnet Detection Under Extreme Prior Imbalance (Verified)
- **Table 10.1 (Appendix D):** Authoritative 20-Dimension Supervisor Quality Assurance Registry (Verified)

---

### 6. Appendices: Streamlined, Non-Duplicative Structure
To avoid repetition while adhering strictly to Chapter 10 of the supervisor-approved Table of Contents, the appendix is structured into five distinct, non-overlapping modules:
- **Appendix A:** Supplementary Confusion Matrices & Imbalance Analysis (Figures S1, S2, S3)
- **Appendix B:** Computational Scaling & Training Durations Profile (Figure S4, Table 7.1)
- **Appendix C:** Feature Importance Convergence Across Tree Ensembles (Figures S5, S6)
- **Appendix D:** Authoritative 20-Dimension Supervisor Quality Assurance Registry (Table 10.1)
- **Appendix E:** Cryptographic Provenance Ledger & Bytecode Verification Certificates

---

### 7. Preliminary Pages: Exact 11 Supervisor-Approved Entries
The eleven preliminary pages prescribed by your faculty and approved by your supervisor are locked in their exact order:
1. Outer Cover Page
2. Inner Title Page
3. Candidate Declaration
4. Supervisor Recommendation Certificate
5. **Project Advisory Committee (PAC) Form / Approval Sheet** *(Preserved strictly; generic plagiarism sheets excluded)*
6. Acknowledgments
7. Abstract
8. Table of Contents
9. List of Figures
10. List of Tables
11. List of Abbreviations & Acronyms

---

## Section 2: Deliverables Genuinely Ready for Dissertation Writing

All preparation artifacts in `dissertation_preparation/` have been audited and updated:

1. `dissertation_preparation/DISSERTATION_READINESS_RECONCILIATION_REPORT.md` (This authoritative reconciliation document)
2. `dissertation_preparation/01_MASTER_RESEARCH_EVIDENCE_AND_CLAIM_REGISTER.md` (Audited claim registry; single-dataset baseline aligned)
3. `dissertation_preparation/02_FIGURE_AND_TABLE_READINESS_REGISTER.md` (13 figures, 16 tables, with verified file paths and captions)
4. `dissertation_preparation/03_RESEARCH_METHODOLOGY_DOCUMENTATION_PACK.md` (Dual-branch architecture, 73 features, B2 split protocol)
5. `dissertation_preparation/04_STATISTICAL_FINDINGS_AND_INTERPRETATION_REGISTER.md` (Formal H1–H5 decisions, T1–T4 bootstrap p-values)
6. `dissertation_preparation/05_LITERATURE_AND_REFERENCE_READINESS_REGISTER.md` (35+ verified primary literature citations)
7. `dissertation_preparation/06_REPRODUCIBILITY_AND_PROVENANCE_PACK.md` (Cryptographic SHA-256 digests, seeds 2026/2027/2028)
8. `dissertation_preparation/07_PRELIMINARY_PAGES_MASTER_SPECIFICATION.md` (11 preliminary pages including PAC Form)
9. `dissertation_preparation/08_SUPERVISOR_10_CHAPTER_ALIGNMENT_AND_MAPPING_MATRIX.md` (Complete chapter-by-chapter blueprint)
10. `dissertation_preparation/FINAL_PRE_WRITING_READINESS_AUDIT_REPORT.txt` (Updated master audit report incorporating all 7 reconciliations)

---

## Section 3: Status Summary & Next Steps

| Area | Status | Evidence / Verification |
| :--- | :---: | :--- |
| **Dataset Scope** | Reconciled | Official CIC-IDS2017 only ($1,062,665$ primary train flows; $2.83\text{M}$ total parsed flows). Multi-dataset 3.466M count restricted to exploratory pilot documentation. |
| **Phase 3 Scope** | Reconciled | Documented as auxiliary metric space framework; synthetic diagnostic fixtures strictly excluded from empirical results. |
| **Outcome B Claims** | Traceable | Slowloris baseline $59.93\%$ ($694/1,158$ flows) verified in audit CSV; 14/14 clean window breaches ($100\%$) confirmed; H1/T1 Pass and H2/T2 Fail to Reject maintained. |
| **Software QA Wording** | Corrected | 31 test suites documented; GLM R3 role accurately characterized as independent review and adjudication of submitted evidence without independent rerun. |
| **Figures & Tables** | Complete | 13 figures and 16 tables cross-referenced with exact files. |
| **Appendices & Preliminaries** | Locked | Non-duplicative 5-appendix structure; 11 preliminary pages with PAC Form strictly preserved. |

**Readiness Conclusion:** The project is forensically reconciled, fully traceable to frozen on-disk evidence, and ready for dissertation writing upon your approval. No chapter drafting will begin until you give the word.
