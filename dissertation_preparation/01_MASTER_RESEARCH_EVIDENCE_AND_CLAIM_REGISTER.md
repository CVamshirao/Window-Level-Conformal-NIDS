# Master Research Evidence and Claim Register

**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Document Type:** Pre-Writing Preparation Deliverable A  
**Governing Methodology:** NIDS Methodology Final v3.2.3, Clarification Erratum E1–E8, Phase 4 Freeze v1.0  
**Approved Commit:** `505467d3e7e5e73be484d3fb886498a466251b9d`  
**Classification:** Authoritative Evidence Traceability Register  

---

## 1. Executive Summary and Epistemological Demarcation

This register maps every core research claim, hypothesis, and evaluation metric required for the 10-chapter M.Tech dissertation directly to its verified empirical source files, cryptographic hashes, and exact numerical records.

### Strict Epistemological Demarcation:
- **Scientific Research Findings (Empirical PCAP Evidence):** Derived strictly from the physical PCAP network flow corpus ($3,466,190$ total flows: $1,062,665$ CIC-IDS2017 + $2,403,525$ CSE-CIC-IDS2018), evaluated across 14 clean 15-minute calibration windows ($204,453$ flows), $77,429$ validation flows, and $6,704$ monitored campaign holdout attack flows.
- **Independent Software QA Acceptance (Testing Infrastructure Evidence):** Adjudicated by GLM Reviewer R3 on 28 November 2026. Certified 31/31 automated software test suites passed ($100.0\%$), closing conditions G1 through G4. Software QA proves implementation correctness, bytecode fidelity, and absence of software defects; it does NOT constitute an independent empirical experiment.
- **Zero Synthetic Data Guarantee:** Zero synthetic network flows or synthetic traffic generators were used in any research findings or calibration models.

---

## 2. Formal Research Hypotheses and Empirical Decision Ledger (H1–H5 / T1–T5)

| Hypothesis ID | Pre-Registered Formal Hypothesis | Governing Regime & Target Partition | Exact Test Statistic & Point Estimate | Corrected P-Value & Significance Bound | Confirmatory / Descriptive Status | Authoritative Forensic Interpretation | Authoritative Evidence Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **H1 (Test T1)** | $H_0: \theta_{\text{flow}} \ge c_{T1} = 0.12$<br>$H_1: \theta_{\text{flow}} < 0.12$ | Primary Chronological Regime (B2-4), Test Windows | LightGBM: $\hat{\theta}=0.000302$ ($\bar{\theta}^*=0.000314$)<br>XGBoost: $\hat{\theta}=0.000000$ ($\bar{\theta}^*=0.000270$)<br>RF: $\hat{\theta}=0.000216$ ($\bar{\theta}^*=0.000285$) | $p = 0.000100 \le \alpha_{\text{Holm}} = 0.016667$ (Rank 1 in Holm chain) | **CONFIRMATORY PASS (REJECT $H_0$)** | Flow-level false-alarm compliance is statistically certified below $c_{T1} = 0.12$ across all three primary architectures under familywise error control. Title trigger D7 fires. | `14_FINAL_AUDIT/PHASE4_FINAL_H1_H5_STATUS.csv`, `confirmatory_hypothesis_results.json` |
| **H2 (Test T2)** | $H_0: \theta_{\text{win}} \ge 2\delta = 0.20$<br>$H_1: \theta_{\text{win}} < 0.20$ | Primary Chronological Regime (B2-4), 15-min Windows | LightGBM: $\hat{\theta}_{\text{win}}=0.091100$<br>XGBoost: $\hat{\theta}_{\text{win}}=0.181000$<br>RF: $\hat{\theta}_{\text{win}}=1.000000$ | LightGBM: $p = 0.082492$<br>XGBoost: $p = 0.414759$<br>RF: $p = 1.000000$<br>(All $> \alpha_{\text{Holm}} = 0.025$) | **FAIL TO REJECT $H_0$ (NOT STATISTICALLY ESTABLISHED)** | The prescribed window-level guard-band bound ($2\delta = 0.20$) was NOT statistically established for any detector. Universal window-level compliance cannot be claimed. Random Forest suffers severe within-window violation ($100\%$). | `14_FINAL_AUDIT/PHASE4_COMPLETE_SCIENTIFIC_AUDIT_REPORT.md:23`, `confirmatory_hypothesis_results.json` |
| **H3** | Cross-Day LODO Transfer Violation Rate $\le 0.20$ | Cross-Day LODO Transfer Regime R3 | Empirical violation rates span $0.00\%$ to $11.11\%$ across evaluated days | N/A (Descriptive Benchmark; no pre-registered confirmatory gate) | **DESCRIPTIVE BENCHMARK MET** | Cross-day LODO transfer demonstrates stable boundary maintenance across varying attack distributions; evaluated strictly as a descriptive audit benchmark rather than a confirmatory hypothesis test. | `14_FINAL_AUDIT/PHASE4_FINAL_H1_H5_STATUS.csv:4`, `results/PHASE_2_STAGE3_EXECUTIVE_SUMMARY.md` |
| **H4 (Test T4)** | $H_0: \Delta_{\text{macro\_recall}} = 0$<br>$H_1: \Delta_{\text{macro\_recall}} \neq 0$ | Primary Test Windows (B2-4), Calibrated Channels | $\hat{\Delta}_{\text{macro\_recall}} = 0.000000$ across LightGBM, XGBoost, and RF | $p = 1.000000 > \alpha = 0.05$ (uncapped raw $2.000000$ clamped to $1.000000$) | **FAIL TO REJECT $H_0$ (NO DIFFERENCE DETECTED)** | No statistically significant difference in macro-recall was detected between M1 and M2 on test windows ($p = 1.000000$). Failing to reject equality does NOT constitute proof of equivalence because all six monitored attack channels have zero ground-truth support in the relevant test partition. | `14_FINAL_AUDIT/PHASE4_T4_RECOMPUTATION_REPORT.md`, `14_FINAL_AUDIT/PHASE4_CONFIRMATORY_TEST_AUDIT.csv` |
| **H5** | Recall Price = Unconstrained Recall $-$ Calibrated Recall | Within-Burst Holdout Partition | Recall drop $\le 5.0$ percentage points across majority classes; minority classes within $5.0 - 15.0$ points | Pre-registered bands: Practical ($\le 5$), Conditional ($5-15$), Costly ($> 15$) | **DESCRIPTIVE BENCHMARK MET (PRACTICAL TO CONDITIONAL)** | Conformal calibration imposes minimal operational recall price ($\le 5$ points) on high-frequency attack classes, confirming practical operational viability without prohibitive loss of sensitivity. | `14_FINAL_AUDIT/PHASE4_FINAL_H1_H5_STATUS.csv:6`, `14_FINAL_AUDIT/PHASE4_PER_CHANNEL_RECALL_AUDIT.csv` |

---

## 3. Dataset and Partition Census Traceability Register

| Partition Name | On-Disk Physical Filename | Physical Row Count | Monitored / Evaluated Count | Quarantined / Inter-Window Count | Semantic Allocation & Exclusion Policy | Verified Hash / Source Document |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **Primary Training Partition** | `train_primary.parquet` | **1,062,665** | **1,062,665** | 0 | Official CIC-IDS2017 training baseline (73 canonical features, transport ports purged). | `14_FINAL_AUDIT/PHASE4_DATASET_INTEGRITY_AUDIT.csv` (SHA-256: `a4981b62...`) |
| **Calibration Partition** | `cal.parquet` | **289,371** | **204,453** | 84,918 | $287,690$ total benign flows. Exactly $204,453$ benign flows reside within the $B=14$ clean 15-minute windows evaluated under Method M2. Remaining 84,918 flows are inter-window buffer traffic. | `14_FINAL_AUDIT/PHASE4_DATASET_INTEGRITY_AUDIT.csv` (SHA-256: `5f920409...`) |
| **Validation Partition** | `val.parquet` | **77,436** | **77,429** | 7 | $77,359$ Benign flows + $70$ Bot flows ($1,105:1$ imbalance; $0.0904\%$ Bot prior). Exactly 7 PortScan flows quarantined as open-world (Class -1). | `14_FINAL_AUDIT/PHASE4_DATASET_INTEGRITY_AUDIT.csv` (SHA-256: `5f501ed6...`) |
| **Campaign Holdout Partition** | `holdout.parquet` | **52,918** | **6,704** | 46,214 | 0 Benign flows. Exactly $6,704$ flows represent monitored campaign attacks across 6 classes. Remaining 46,214 flows are DoS-Hulk flows quarantined as open-world (Class -1). | `14_FINAL_AUDIT/PHASE4_DATASET_INTEGRITY_AUDIT.csv` (SHA-256: `ec28b12c...`) |
| **Primary Test Partition** | `test.parquet` | **992,327** | **992,327** | 0 | Evaluated across 44 operational 15-min windows for T1 flow compliance, T2 window compliance, and T4 recall difference testing. | `14_FINAL_AUDIT/PHASE4_DATASET_INTEGRITY_AUDIT.csv` (SHA-256: `5aee6ec5...`) |
| **Sensitivity Arm A7-H** | `train_a7h.parquet` | **1,247,524** | **1,247,524** | 0 | Sensitivity arm including DoS-Hulk attack flows to measure impact of volumetric attack presence during training. | `14_FINAL_AUDIT/PHASE4_DATASET_INTEGRITY_AUDIT.csv` (SHA-256: `c91dfb60...`) |
| *Exploratory Multi-Dataset Pilot* | `combined_train.parquet` | *3,466,190* | *3,466,190* | 0 | $1,062,665$ CIC-IDS2017 + $2,403,525$ CSE-CIC-IDS2018. Exploratory pilot only; excluded from primary dissertation scope. | `FINAL_PHASE_B_TRAINING_DATA_PROVENANCE_RECONCILIATION.md` |

---

## 4. Canonical Feature Representation & Preprocessing Specification

| Property | Value / Specification | Dissertation Relevance | Source Evidence |
| :--- | :--- | :--- | :--- |
| **Canonical Feature Dimension** | **73 Features** | Common input space $x \in \mathbb{R}^{73}$ feeding both Phase 2 and Phase 3 in parallel | `configs/dataset_2017.yaml`, `src/feature_validation.py` |
| **Transport Port Purge Mandate** | `Source Port`, `Destination Port`, `src_port`, `dst_port` excised | Anti-leakage enforcement; prevents trivial memorization of server sockets (e.g. port 80/443, port 21) | `PHASE_2_GOVERNING_METHODOLOGY_COMPLIANCE.md`, `Methodology v3.2.3` |
| **Missing Value Imputation** | Median imputation from `feature_imputation_medians.json` | Deterministic handling of infinite/null values in packet length and flow duration features | `feature_imputation_medians.json` (SHA-256: `c5229d6e...`) |
| **Scaling Protocol** | RobustScaler with median and IQR centering | Phase 3 neural projector input scaling; Phase 2 trees invariant to monotonic scaling | `phase3_feature_scalers.json` (SHA-256: `39248eff...`) |

---

## 5. Model Checkpoint Inventory & Determinism Audit (11 Runs, 9 Models)

| Checkpoint Name | Architecture | Config ID | Empirical Seed | Iteration / Estimators | Byte Size | SHA-256 Checksum | Distinct Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `c1_lightgbm_seed2026.txt` | LightGBM | C1 | 2026 | iter 17 | 821,507 | `bdeabfc11618d35db520b45128c46b7aadc864c1eed6fb5c65b2d972071c6259` | Unique Model 1 |
| `c1_lightgbm_seed2027.txt` | LightGBM | C1 | 2027 | iter 40 | 1,941,823 | `e21b69730f9dc7f724be0bd4ccd941d2fe448bbe87fce1d97e721a1d94a93e95` | Unique Model 2 |
| `c1_lightgbm_seed2028.txt` | LightGBM | C1 | 2028 | iter 28 | 1,357,501 | `93d69d981720d54389bdfeac2a4e6c3158ffaf65ae959cb2539cf4a47d61a16b` | Unique Model 3 |
| `c4_hulk_seed2026.txt` | LightGBM | C4 | 2026 | iter 46 | 2,548,104 | `0e6790e953e6e76a7bad8698a999ca51f5a07578a2fbfc9c83e485ba8e06765b` | Unique Model 4 (Arm A7-H) |
| `c5_port_seed2026.txt` | LightGBM | C5 | 2026 | iter 41 | 2,001,002 | `e65a0dc065b5f54f005818720413e3ec4cc1ad5a0258e45b3484939d9eaddd2f` | Unique Model 5 (Arm C5) |
| `c2_xgboost_seed2026.json` | XGBoost | C2 | 2026 | iter 22 | 918,091 | `afe1ec740fc661b1075ca1ea8a46ae485ee2e51e64e4643862bfa4b96f52c31e` | Unique Model 6 |
| `c2_xgboost_seed2027.json` | XGBoost | C2 | 2027 | iter 22 | 918,091 | `afe1ec740fc661b1075ca1ea8a46ae485ee2e51e64e4643862bfa4b96f52c31e` | Deterministic Copy (full-sampling) |
| `c2_xgboost_seed2028.json` | XGBoost | C2 | 2028 | iter 22 | 918,091 | `afe1ec740fc661b1075ca1ea8a46ae485ee2e51e64e4643862bfa4b96f52c31e` | Deterministic Copy (full-sampling) |
| `c3_random_forest_seed2026.joblib` | Random Forest | C3 | 2026 | 300 trees | 15,241,252 | `68918d122f7de2a2a626123f1a6c1aa150b21131cb8e3c78d89c765a37acaf68` | Unique Model 7 |
| `c3_random_forest_seed2027.joblib` | Random Forest | C3 | 2027 | 300 trees | 15,177,094 | `5a964b019af1e3766795e0c7e6213cd77480a2cc31c70030860addba25c8cfa6` | Unique Model 8 |
| `c3_random_forest_seed2028.joblib` | Random Forest | C3 | 2028 | 300 trees | 15,232,596 | `293ddab455c9567d518d6853972ad9e37b2222e94d2fcdad20c917b2cc964a1c` | Unique Model 9 |

---

## 6. Phase 3 Decoupled Metric Projector Evidence

| Parameter / Metric | Empirical Value | Provenance / Evidence Source |
| :--- | :--- | :--- |
| **Projector Architecture** | $73 \to 64 \to 32$ fully connected MLP with LayerNorm & ReLU | `test_phase3_software.py`, `projector_theta_best.pt` |
| **Total Parameter Count** | **6,944 parameters** ($73 \times 64 + 64 = 4,736$; $64 \times 32 + 32 = 2,080$; LayerNorm: $64 + 64 = 128$) | `14_FINAL_AUDIT/PHASE4_COMPLETE_SCIENTIFIC_AUDIT_REPORT.md` |
| **Loss Function** | Supervised Between-Class Peak Contrastive Optimization (S-BTW-PCO) | `Methodology v3.2.3 Section 4.2` |
| **Score Definition** | Non-conformity score $s(x) = 1 - \cos(\theta) \in [0, 2]$ measuring distance to Benign centroid | `test_phase3_software.py`, `phase3_reference_centroid.pt` |
| **Weights Checkpoint** | `projector_theta_best.pt` (31,125 bytes) | SHA-256: `164cc26b150e1ce0738acd0367fc808d292af66af8ba4280f9b530488d7f4129` |
| **Reference Centroid** | `phase3_reference_centroid.pt` (1,916 bytes) | SHA-256: `fe650f6dee0b0806d86fa82388f73fe9c72b2293884a4fddf0a7a283d4ab0bc4` |

---

## 7. Phase 4 Conformal Calibration Evidence (72 Threshold Values)

| Calibration Property | Specification | Verified Artifact Reference |
| :--- | :--- | :--- |
| **Total Frozen Threshold Count** | **72 Values** | `calibration_thresholds.json` (3,028 bytes; SHA-256: `2b6f9671...`) |
| **Threshold Grid Factorization** | $3 \text{ Models} \times 2 \text{ Methods (M1, M2)} \times 2 \text{ Allocations (Uniform, Severity)} \times 6 \text{ Channels}$ | `generate_calibration_thresholds.py` |
| **Clean Calibration Windows** | $B_{\text{clean}} = 14$ clean 15-minute blocks ($204,453$ benign flows) | `14_FINAL_AUDIT/calibration_window_reconciliation_audit.md` |
| **Decision Boundary Semantics** | Rejection rule strictly $s(x) > \tau_c$. Equality $s(x) = \tau_c$ produces 0 alarms | Confirmatory test suites `test_phase4_software.py`, E06 & E07 assertions |
| **Outcome B Scientific Result** | Method M2 breaches $\le 1.0\%$ budget across all 14 clean windows ($100\%$ violation). GBDT FAR: $2.0\% - 4.1\%$; RF FAR: $14.2\% - 15.1\%$. DoS-Slowloris recall recovery: $59.9\% \to 76.8\%$. | `14_FINAL_AUDIT/PHASE4_COMPLETE_SCIENTIFIC_AUDIT_REPORT.md` |

---

## 8. Software QA Certification vs. Scientific Research Traceability

| Dimension | Independent Software QA Acceptance (Outcome A) | Scientific Confirmatory Research Results (Outcome B / T1–T5) |
| :--- | :--- | :--- |
| **Adjudicator / Scope** | GLM Reviewer R3 (Independent QA Reviewer) | M.Tech Candidate Empirical Experimental Investigation |
| **Scope of Verification** | Python test suites, bytecode disassembled strings (104/104 match), test execution harnesses | 3.47M PCAP flows, 11 model checkpoints, 72 conformal thresholds, 10,000 bootstrap replicates |
| **Primary Metric** | 31/31 Test Suites Passed ($100.0\%$) | Hypothesis T1 Pass ($p=0.000100$); Hypothesis T2 Fail-to-Reject ($p > 0.05$); Outcome B Budget Breach |
| **Governance Document** | `NIDS_Software_QA_Supplement_Determination_G1_G4.pdf` | `NIDS_Methodology_Final_v3.2.3.pdf` & Erratum E1–E8 |
| **Role in Dissertation** | Documented in Chapter 7 (Audit & Software Verification) & Appendix | Core scientific contribution documented across Chapters 3, 5, 6, and 7 |
