# Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection

**M.Tech Dissertation Research Project — Comprehensive Progress and Repository Documentation**

- **Candidate:** Vamshi Rao
- **Degree:** Master of Technology (M.Tech) in Computer Science & Engineering
- **Dissertation Title:** *Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*
- **Governing Standard:** NIDS Methodology Final v3.2.3, Clarification Erratum E1–E8, Phase 4 Freeze v1.0
- **Baseline Git Commit:** `505467d3e7e5e73be484d3fb886498a466251b9d`
- **Adjudication Authority:** Independent Software QA & Methodological Review (GLM Reviewer R3 Approved)
- **Current Project Status:** All experimental phases (Phases A–D), statistical testing, software QA adjudication, interactive visualization dashboard, and dissertation pre-writing preparation deliverables are **100% complete, verified, and locked**.

---

## 1. Executive Research Summary

### 1.1 The Operational Problem
Traditional machine learning-based network intrusion detection systems (ML-NIDS) are evaluated on isolated flow records using aggregate accuracy or macro-averaged F1-scores. In high-throughput Security Operations Centers (SOCs) monitoring millions of flows daily, a nominal 99% accuracy rate is catastrophic: due to the extreme class imbalance ($>99.9\%$ benign network traffic), the base-rate fallacy causes the vast majority of generated alarms to be false positives, inducing severe analyst alert fatigue. 

Crucially, **flow-level false-alarm compliance does not guarantee operational window-level budget compliance**. Real-world network traffic is non-stationary and autocorrelated, exhibiting bursty traffic dynamics that violate the exchangeability assumptions required by standard conformal risk control.

### 1.2 Proposed Framework
This dissertation investigates **Window-Level Conformal Calibration (Method M2)** operating over 15-minute operational monitoring intervals:
- **Canonical Telemetry:** 73-dimensional continuous flow statistics extracted from the official UNB CIC-IDS2017 benchmark.
- **Anti-Leakage Mandate:** Permanent excision of `Source Port` and `Destination Port` across all partitions to prevent shortcut learning and socket memorization.
- **Decoupled Architecture:** Parallel execution of supervised tree ensembles (Phase 2 backbones) and an auxiliary metric projector (Phase 3 representation) feeding a downstream conformal calibration gate (Phase 4).
- **Per-Attack-Type Risk Budgeting:** Formally calibrates non-conformity thresholds across 6 monitored attack categories under an aggregate operational false-alarm budget $\alpha \le 1.0\%$ per clean 15-minute window.
- **Budget Allocation Policies:** Evaluates both **Uniform** allocation ($\approx 0.167\%$ per channel) and **Severity-Weighted** allocation (prioritizing stealthy vectors like Botnet and Slowloris).

### 1.3 Key Confirmatory Findings
1. **Flow-Level Compliance Certified (Test T1 — PASS):** Under pre-registered Holm step-down familywise error rate (FWER) control, all three detector architectures rigorously satisfy the flow-level tolerance of 12% ($p = 0.000100 \le \alpha_{\text{Holm}} = 0.0167$). Point estimates: LightGBM $0.000302$, XGBoost $0.000000$, Random Forest $0.000216$.
2. **Window-Level Guard-Band Bound Not Established (Test T2 — FAIL TO REJECT $H_0$):** Under Method M2, the prescribed window-level guard-band bound ($2\delta = 0.20$) was not statistically established ($p \ge 0.0825 > 0.025$). Across the $B=14$ clean calibration windows ($204,453$ benign flows), empirical false-alarm rates ranged between $2.0\%$ and $15.1\%$, exceeding the $1.0\%$ budget cap in 14 of 14 windows (Outcome B: 100% empirical window breach).
3. **Macro-Recall Difference (Test T4 — FAIL TO REJECT $H_0$):** No statistically significant difference in macro-recall was detected between Method M1 and Method M2 on the primary test partition ($p = 1.000000$). Because monitored attack classes had zero flow support in the unmonitored test windows, this result reflects partition support characteristics and does not constitute proof of statistical equivalence.
4. **Descriptive Benchmarks (H3 & H5):** Leave-One-Day-Out (LODO) transfer confirmed stable cross-day boundary maintenance (violation rates $0.0\% - 11.1\%$), and conformal calibration imposed minimal operational recall price ($\le 5$ percentage points) on high-frequency attack classes on campaign holdout traffic.
5. **Software Quality Assurance (Outcome A):** All 31 automated test suites passed with a $100.0\%$ pass rate in the project verification harness, reviewed and accepted by GLM Reviewer R3 under conditions G1–G4.

---

## 2. Completed Milestones & Phase Progress

| Phase | Milestone Title | Primary Scope & Technical Objectives | Verification Deliverable | Status |
| :---: | :--- | :--- | :--- | :---: |
| **Phase A** | Dataset Ingestion & Split Protocol | Acquired official CIC-IDS2017 ($2,830,743$ flows); implemented B2 chronological within-day split with 45-min daily purge buffers; executed permanent port purge; passed 33 unit tests. | `NIDS_PhaseA_Complete_Evidence_Package.zip`<br>`PHASE1_VALIDATION_REPORT.md` | **COMPLETED & AUDITED** |
| **Phase B** | Primary Tree Ensemble Training | Trained 9 primary model checkpoints across Seeds 2026, 2027, 2028 (LightGBM, XGBoost, Random Forest) on $1,062,665$ flows; 11 total runs; full hyperparameter logging. | `model_training_manifest.csv`<br>`14_FINAL_AUDIT/PHASE4_MODEL_TRAINING_AUDIT.csv` | **COMPLETED & AUDITED** |
| **Phase C** | Decoupled Metric Projector | Designed $73 \to 64 \to 32$ neural projector ($6,944$ parameters); implemented S-BTW-PCO loss and cosine non-conformity metric $s(x) \in [0, 2]$; documented as auxiliary representation. | `deliverables/phase_3/`<br>`projector_theta_best.pt` | **COMPLETED & AUDITED** |
| **Phase D** | Conformal Calibration Engine | Computed 72 frozen calibration thresholds ($\tau_c$); executed M1 vs. M2 across $B=14$ clean calibration windows; ran 10,000-replicate moving-block bootstrap testing with Holm correction. | `calibration_thresholds.json`<br>`phase4_confirmatory/confirmatory_hypothesis_results.json` | **COMPLETED & AUDITED** |
| **Phase E** | Independent Audit & R3 Adjudication | Formal software QA adjudication by GLM Reviewer R3; closed Conditions G1–G4 and Adjudication Errata C1–C9; packaged historical and modular score matrices. | `PHASE4_GLM_R3_FINAL_STATUS.md`<br>`14_FINAL_AUDIT/PHASE4_FINAL_H1_H5_STATUS.csv` | **COMPLETED & ACCEPTED** |
| **Phase F** | Interactive Research Dashboard | Built high-performance React + Vite SOC research dashboard on port 3000; 6 interactive screens; responsive navigation; zero console errors; live browser verified. | `frontend/` directory<br>`http://localhost:3000` | **OPERATIONAL & VERIFIED** |
| **Phase G** | Dissertation Pre-Writing Package | Formatted supervisor-approved 10 chapters; mapped 11 preliminary pages (PAC Form preserved); compiled evidence registers, 13 figures, 16 tables, and final Abstract & Keywords. | `dissertation_preparation/`<br>`ABSTRACT_AND_KEYWORDS_FINAL.md` | **COMPLETED & DEFENSE-READY** |

---

## 3. Authoritative Dataset & Partition Census

The primary confirmatory dissertation scope is strictly restricted to **CIC-IDS2017** (`GeneratedLabelledFlows`). All partitions use the 73 canonical features with transport ports permanently excised:

| Partition File | Physical Filename | Physical Flows | Evaluated Flows | Quarantined / Buffer Flows | Partition Role & Research Allocation | Exact SHA-256 Checksum |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **Primary Training** | `train_primary.parquet` | **1,062,665** | **1,062,665** | 0 | Official CIC-IDS2017 training baseline. | `a4981b62a7fcb1bf078ab375446f5cf9080ca60794e8874cd546988a925731cc` |
| **Validation** | `val.parquet` | **77,436** | **77,429** | 7 | 77,359 Benign + 70 Botnet (1,105:1 imbalance); 7 PortScan quarantined. | `5f501ed63c45393d2290f8c6830c061cb250c013c22e1431b2f74b65fa52da70` |
| **Calibration** | `cal.parquet` | **289,371** | **204,453** | 84,918 | 287,690 Benign flows; 204,453 flows reside in $B=14$ clean 15-min windows. | `5f920409b5e61d0341fe673c3c20497de23f3ee3d849e4517a4d73d9f35f4d0b` |
| **Primary Test** | `test.parquet` | **992,327** | **992,327** | 0 | Evaluated across 44 test windows for confirmatory tests T1, T2, and T4. | `5aee6ec59ef29a86c80a11bec254c36024a27824a969e5c520a25a65252c1fb4` |
| **Campaign Holdout** | `holdout.parquet` | **52,918** | **6,704** | 46,214 | 6,704 monitored attack flows (6 classes); 46,214 DoS-Hulk quarantined. | `ec28b12ccfd7534bbae7e8d1c1609b06520a3ec60265855fe1b4e592a2356083` |
| **Sensitivity Arm A7-H** | `train_a7h.parquet` | **1,247,524** | **1,247,524** | 0 | Training sensitivity arm incorporating DoS-Hulk attack flows. | `c91dfb602b063f9aa3fd9482f515abc85223df333ce84eaf98a7aa705869fc2e` |

*Note on Multi-Dataset Scope:* An exploratory multi-dataset pilot of $3,466,190$ flows ($1,062,665$ CIC-IDS2017 + $2,403,525$ CSE-CIC-IDS2018) was investigated during initial exploratory work in Colab. In accordance with supervisory directives, all primary confirmatory claims and thesis results are strictly anchored to the single-dataset **CIC-IDS2017** baseline ($1,062,665$ primary training flows).

---

## 4. Confirmatory Hypothesis Evaluation Summary

Statistical evaluation was performed across $B = 10,000$ moving-block bootstrap resamples with 1-hour temporal blocks ($L=4$ consecutive 15-minute windows), evaluated under the pre-registered **Holm Step-Down FWER Procedure**:

| Hypothesis | Formal Test Form | Test Statistic | P-Value | Holm Alpha $\alpha_i$ | Statistical Verdict | Empirical Operational Reality |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **H1 / T1** | $\theta_{\text{flow}} < c_{T1} = 0.12$ | $\hat{\theta} \le 0.000302$ | **$0.000100$** | $0.016667$ | **REJECT $H_0$ (PASS)** | Flow false-alarm rates certified $<0.030\%$ across all detectors. Title trigger fired. |
| **H2 / T2** | $\theta_{\text{win}} < 2\delta = 0.20$ | $\hat{\theta} \in [0.091, 1.000]$ | **$\ge 0.0825$** | $0.025000$ | **FAIL TO REJECT $H_0$** | Guard-band bound not statistically established. 14/14 clean windows breached $\le 1.0\%$ budget. |
| **H4 / T4** | $H_0: \Delta_{\text{recall}} = 0$ | $\hat{\Delta} = 0.000000$ | **$1.000000$** | $0.050000$ | **FAIL TO REJECT $H_0$** | No significant difference detected. Absence of test attack support precludes equivalence claim. |
| **H3** | LODO Cross-Day Violation $\le 0.20$ | Rate: $0.0\% - 11.1\%$ | Descriptive | Benchmark | **BENCHMARK MET** | Demonstrates stable cross-day boundary maintenance under distribution shift. |
| **H5** | Recall Price $\le 5\%$ maj, $5–15\%$ min | Margin $\le 5\%$ (maj) | Descriptive | Benchmark | **BENCHMARK MET** | Conformal calibration imposes minimal sensitivity penalty on operational attack detection. |

---

## 5. Repository Directory Architecture

```
Dissertation_Project/
├── dissertation_preparation/                # AUTHORITATIVE PRE-WRITING PREPARATION DELIVERABLES
│   ├── ABSTRACT_AND_KEYWORDS_FINAL.md       # Final 243-word dissertation abstract & 6 keywords
│   ├── DISSERTATION_READINESS_RECONCILIATION_REPORT.md  # 7-point pre-writing reconciliation audit
│   ├── FINAL_PRE_WRITING_READINESS_AUDIT_REPORT.txt    # Master readiness report across all 10 chapters
│   ├── 01_MASTER_RESEARCH_EVIDENCE_AND_CLAIM_REGISTER.md  # Bitwise evidence & partition registry
│   ├── 02_FIGURE_AND_TABLE_READINESS_REGISTER.md        # 13 publication figures & 16 tables register
│   ├── 03_RESEARCH_METHODOLOGY_DOCUMENTATION_PACK.md    # Dual-branch math, M1/M2, & 73 features
│   ├── 04_STATISTICAL_FINDINGS_AND_INTERPRETATION_REGISTER.md # Confirmatory H1–H5 decision ledger
│   ├── 05_LITERATURE_AND_REFERENCE_READINESS_REGISTER.md      # 35+ verified primary literature citations
│   ├── 06_REPRODUCIBILITY_AND_PROVENANCE_PACK.md        # Checkpoint hashes, seeds & runtime specs
│   ├── 07_PRELIMINARY_PAGES_MASTER_SPECIFICATION.md     # 11 preliminary pages (PAC Form on Page 5)
│   └── 08_SUPERVISOR_10_CHAPTER_ALIGNMENT_AND_MAPPING_MATRIX.md # Chapter-by-chapter mapping matrix
│
├── 14_FINAL_AUDIT/                          # AUTHORITATIVE AUDIT & ADJUDICATION RECORDS
│   ├── PHASE4_FINAL_H1_H5_STATUS.csv        # Confirmatory test results and statistical decisions
│   ├── PHASE4_DATASET_INTEGRITY_AUDIT.csv   # Exact partition row counts, sizes, and SHA-256 hashes
│   ├── PHASE4_MODEL_TRAINING_AUDIT.csv      # Model training manifests, runtimes, and parameters
│   ├── PHASE4_PER_CHANNEL_RECALL_AUDIT.csv  # 271-row recall matrix across D0–D5 decision layers
│   ├── PHASE4_COMPLETE_SCIENTIFIC_AUDIT_REPORT.md # Master scientific audit report
│   └── PHASE4_FINAL_AUDIT_SHA256SUMS.txt    # Cryptographic hashes of all deliverables
│
├── 13_FINAL_SUBMISSION_PACKAGE/             # GLM REVIEWER R3 ARCHIVE BUNDLES
│   ├── PHASE4_GLM_R3_SUBMISSION.zip         # Historical submission archive (380.4 MB, untouched)
│   ├── PHASE4_SCORE_MATRICES.zip            # Modular 34 score matrices archive (205.4 MB)
│   └── PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip # Audit supplement with C1–C9 corrections
│
├── frontend/                                # INTERACTIVE RESEARCH MONITORING DASHBOARD
│   ├── src/
│   │   ├── components/                      # UI Views: Overview, Models, Classes, Datasets, Figures, Audit
│   │   └── data/nidsData.js                 # Certified empirical data constants
│   ├── public/figures/                      # Publication figures served to UI
│   ├── package.json                         # React 18, Vite 6, Lucide-React
│   └── vite.config.js                       # Configured for http://localhost:3000
│
├── configs/                                 # EXPERIMENT AND MODEL CONFIGURATIONS
│   ├── dataset_2017.yaml                    # CIC-IDS2017 B2 split parameters and channel tiers
│   ├── calibration.yaml                     # Conformal calibration budgets (alpha=0.01, delta=0.10)
│   ├── models.yaml                          # GBDT and RF hyperparameter specifications
│   └── temporal.yaml                        # 15-minute window definitions and purge buffers
│
├── results/                                 # GENERATED FIGURES AND RESULT ARTIFACTS
│   ├── figures/                             # High-resolution publication plots (600 DPI)
│   └── confirmatory_hypothesis_results.json # Raw bootstrap distributions and p-values
│
├── src/                                     # REUSABLE PIPELINE MODULES
│   ├── chronological_split.py               # B2 within-day chronological partition generator
│   ├── feature_validation.py                # 73-feature schema auditor and port purge validator
│   ├── calibration_m1.py                    # Method M1 split conformal baseline
│   └── calibration_m2.py                    # Method M2 window-level calibration engine
│
├── tests/                                   # AUTOMATED SOFTWARE QA TEST SUITES (31 SUITES)
│   ├── test_phase2_*.py                     # Phase 2 ensemble training tests (7 suites)
│   ├── test_phase3_*.py                     # Phase 3 metric projector tests (5 suites)
│   ├── test_phase4_*.py                     # Phase 4 conformal calibration tests (5 suites)
│   ├── test_integration_*.py               # Cross-phase integration tests (2 suites)
│   └── scenarios/                           # Operational scenarios E01–E12 (12 suites)
│
├── MODEL_CONFUSION_MATRICES/                # Multi-class confusion matrices across all 9 models
├── Phase3_SBTWPCO_Baseline_V1_Evaluation_Report.docx # Word evaluation report deliverable
└── README.md                                # This authoritative repository documentation
```

---

## 6. Verification and Reproduction Guide

### 6.1 Running Software Quality Assurance Tests
To execute the automated unit and integration test harness (verifying the 31 software QA suites):
```bash
# Using Python virtual environment
.venv/Scripts/pytest tests/ -v
```

### 6.2 Launching the Research Monitoring Dashboard
The interactive cybersecurity SOC console visualizes all empirical findings, architecture diagrams, and dataset provenances:
```bash
# Navigate to the frontend directory
cd frontend

# Install dependencies (if not already installed)
npm install

# Start local development server
npm run dev
```
Open **`http://localhost:3000`** in your browser. All 6 primary views are active:
- **Executive Overview:** High-level KPI telemetry, Outcome B findings, and dual-branch architecture.
- **Model Benchmarks:** Side-by-side matrices for LightGBM, XGBoost, and RF across Seeds 2026–2028; Phase 3 projector parameter census; Phase 4 conformal threshold grid.
- **Attack Dynamics:** Minority Botnet detection mechanics under 1,105:1 imbalance; protocol analysis.
- **Dataset Provenance:** Partition row accounting, cryptographic SHA-256 hashes, and port-purge verification.
- **Publication Figures:** High-resolution vector and 600-DPI publication plots with scientific captions.
- **Software QA Audit:** 31 automated test suite breakdown, Outcome B mathematical root-cause analysis, and the 20-dimension supervisor assessment table.

### 6.3 Verifying Cryptographic Checksums
All parquet partitions and binary checkpoints match bitwise against the audit ledger:
```powershell
# In PowerShell: verify primary training partition
Get-FileHash -Path "data/processed/train_primary.parquet" -Algorithm SHA256
# Expected: a4981b62a7fcb1bf078ab375446f5cf9080ca60794e8874cd546988a925731cc
```

---

## 7. Dissertation Pre-Writing Deliverables

The research project is prepared for the writing phase. All materials in `dissertation_preparation/` align with the supervisor-approved 10 chapters and 11 preliminary pages:
1. **Abstract and Keywords:** Strictly finalized at **243 words** with 6 academic keywords in [`ABSTRACT_AND_KEYWORDS_FINAL.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/dissertation_preparation/ABSTRACT_AND_KEYWORDS_FINAL.md).
2. **Preliminary Pages Specification:** Preserves the official **PAC Form** on Page 5 in [`07_PRELIMINARY_PAGES_MASTER_SPECIFICATION.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/dissertation_preparation/07_PRELIMINARY_PAGES_MASTER_SPECIFICATION.md).
3. **Supervisor 10-Chapter Matrix:** Detailed section-by-section breakdown in [`08_SUPERVISOR_10_CHAPTER_ALIGNMENT_AND_MAPPING_MATRIX.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/dissertation_preparation/08_SUPERVISOR_10_CHAPTER_ALIGNMENT_AND_MAPPING_MATRIX.md).
4. **Publication Visuals & Tables:** Complete inventory of 13 publication figures and 16 tables in [`02_FIGURE_AND_TABLE_READINESS_REGISTER.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/dissertation_preparation/02_FIGURE_AND_TABLE_READINESS_REGISTER.md).
5. **Reconciliation Report:** Forensic 7-point audit resolving dataset boundaries and software QA characterization in [`DISSERTATION_READINESS_RECONCILIATION_REPORT.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/dissertation_preparation/DISSERTATION_READINESS_RECONCILIATION_REPORT.md).

*The repository is fully reconciled, audited, and ready for supervisor review.*
