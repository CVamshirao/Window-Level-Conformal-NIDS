# Dissertation Master Outline, Figure/Table Inventory, and Empirical Register

**Dissertation Title:**  
*Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*

**Governing Methodology:**  
`NIDS_Methodology_Final_v3.2.3` and Final Clarification Erratum (`NIDS_v3.2.3_FINAL_CLARIFICATION_ERRATUM.pdf`)

**Primary Benchmark Dataset:**  
Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)

**Supplementary Benchmark:**  
BigFlow-NIDS V2 (Closed empirical audit; cross-dataset label semantic shift and multi-source interleaving analysis)

---

## Part 1: Comprehensive Chapter and Section Outline

### Chapter 1: Introduction
- **1.1 Research Background & Operational Context**
  - 1.1.1 The Operational Reality of Security Operations Centers (SOCs)
  - 1.1.2 High-Throughput Flow Monitoring and the Base-Rate Fallacy
  - 1.1.3 The Failure Mode of Per-Flow Classification Thresholds
- **1.2 Problem Statement**
  - 1.2.1 Temporal Burstiness and Aggregation Mismatch
  - 1.2.2 Heterogeneous Attack Severities and Per-Attack-Type Risk Asymmetry
  - 1.2.3 Lack of Distribution-Free Statistical Guarantees at Temporal Aggregation Scales
- **1.3 Research Objectives & Core Hypotheses**
  - 1.3.1 Primary Objective: Formulation of Window-Level Conformal Calibration
  - 1.3.2 Secondary Objectives: Multi-Model Evaluation and Sensitivity Audits
  - 1.3.3 Formal Pre-Registered Hypotheses (T1, T2, T4)
- **1.4 Research Questions**
  - RQ1: Does flow-level split conformal prediction control false alarms at the 15-minute window scale?
  - RQ2: Can window-level conformal calibration enforce per-attack-type false-alarm budgets under bursty traffic?
  - RQ3: What is the empirical "Recall Price" incurred by window-level calibration across diverse architectures?
  - RQ4: How do data-engineering choices (DoS Hulk exclusion, Destination Port shortcutting) affect calibration stability?
- **1.5 Principal Contributions**
  - Contribution 1: Mathematical formulation of Window-Level Conformal Calibration (M2).
  - Contribution 2: Rigorous empirical evaluation across LightGBM, XGBoost, and Random Forest on 2.83M flows.
  - Contribution 3: Quantifying the operational "Recall Price" of finite-sample window guarantees.
  - Contribution 4: Methodological audit and reconciliation of decision thresholds ($c_{T1}$) and contamination policies ($B=14$).
- **1.6 Dissertation Structure Overview**

---

### Chapter 2: Literature Review and Related Work
- **2.1 Machine Learning for Network Intrusion Detection Systems (NIDS)**
  - 2.1.1 Evolution of NIDS: Signature Matching to Anomaly Detection
  - 2.1.2 Flow-Based Feature Representations (NetFlow / IPFIX / CICFlowMeter)
  - 2.1.3 Pervasive Methodological Pitfalls: The Sommer-Paxson Dilemma & Arp Pitfalls
- **2.2 Conformal Prediction and Distribution-Free Uncertainty Quantification**
  - 2.2.1 Full Conformal Prediction vs. Split (Inductive) Conformal Prediction
  - 2.2.2 Exchangeability Assumptions, Non-Exchangeability, and Covariate Shift
  - 2.2.3 Outlier Testing, False Discovery Rate (FDR) Control, and Conformal P-values
- **2.3 Calibration Regimes in NIDS**
  - 2.3.1 Probability Calibration (Platt Scaling, Isotonic Regression, Temperature Scaling)
  - 2.3.2 Per-Flow Error Rate Guarantees vs. Operational Time-Window Guarantees
  - 2.3.3 Multi-Class and Per-Channel Budget Allocation
- **2.4 NIDS Benchmark Datasets and Data Engineering Integrity**
  - 2.4.1 CIC-IDS2017: Structure, Known Flaws, Duplications, and Errata
  - 2.4.2 Cross-Dataset Synthesis (BigFlow-NIDS) and Multi-Source Interleaving Hazards
- **2.5 Research Gap Summary & Placement of This Work**

---

### Chapter 3: Methodology and Mathematical Formulation
- **3.1 Problem Formalization and Statistical Setting**
  - 3.1.1 Flow Space, Label Space, and Temporal Window Partitions
  - 3.1.2 Operational Window Loss and Per-Attack False-Alarm Budgets
- **3.2 Baseline Flow-Level Conformal Prediction (M1 / Layer D2)**
  - 3.2.1 Non-Conformity Scoring Functions
  - 3.2.2 Split-Conformal Flow Quantile Calibration
  - 3.2.3 Theoretical Mechanism of Window-Level Violation Under Varying Volume
- **3.3 Proposed Window-Level Conformal Calibration Framework (M2 / Layer D5)**
  - 3.3.1 Clean Calibration Window Pool Definition ($B=14$, Decision D14)
  - 3.3.2 Window-Level Empirical Violation Counting
  - 3.3.3 Temperature Scaling and Quantile Inflation Optimization ($\lambda^*$)
- **3.4 Decision Hierarchy (Layers D0 through D5)**
  - 3.4.1 Layer D0: Uncalibrated Argmax
  - 3.4.2 Layer D1: Flow-Tuned Thresholds
  - 3.4.3 Layer D2: Flow-Level Conformal Baseline
  - 3.4.4 Layer D3: Pooled Non-Conformity
  - 3.4.5 Layer D4: Flow Conformal with Per-Class Margins (M1)
  - 3.4.6 Layer D5: Window-Level Calibrated Conformal (M2)
- **3.5 Primary Dataset & Experimental Data Pipeline**
  - 3.5.1 Official UNB CIC-IDS2017 Ingestion & Cryptographic Verification
  - 3.5.2 Data Sanitization: Trailing Null Stripping, Deduplication, and Median Imputation
  - 3.5.3 Chronological B2 Within-Day Splitting Protocol
  - 3.5.4 15-Minute Window Census and 45-Minute Daily Purge Buffers
  - 3.5.5 Primary Training Cohort Construction & Class Head Architecture
- **3.6 Model Architectures and Training Regimes**
  - 3.6.1 LightGBM (C1 Primary, C4 Arm A7-H, C5 Arm C5)
  - 3.6.2 XGBoost (C2 Primary)
  - 3.6.3 Random Forest (C3 Primary)
  - 3.6.4 Hyperparameter Optimization, Cross-Entropy Loss, and Early Stopping
- **3.7 Confirmatory Statistical Testing Protocol**
  - 3.7.1 Moving-Block Bootstrap ($10,000$ Replicates, 1-Hour Blocks)
  - 3.7.2 Pre-Registered Hypothesis Specifications (T1, T2, T4)
  - 3.7.3 Holm Step-Down Familywise Error Rate Control ($\alpha = 0.05$)
  - 3.7.4 Methodological Reconciliation of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$)

---

### Chapter 4: Experimental Results and Statistical Evaluation
- **4.1 Experimental Environment and Verification Ledger**
  - 4.1.1 Hardware, Software, and Virtual Environment Lock
  - 4.1.2 Cryptographic Verification of Model Artifacts and Score Matrices
- **4.2 Model Training Convergence and In-Sample Validation Metrics**
  - 4.2.1 Training Durations, Best Iterations, and Learning Curves
  - 4.2.2 Multi-Class Log-Loss and Macro F1 Across Random Seeds (2026, 2027, 2028)
- **4.3 Evaluation of Window False-Alarm Violations Across Decision Layers**
  - 4.3.1 Layer D0 and D1 Empirical Failure Rates
  - 4.3.2 Layer D2 Catastrophic Window Violation Census (52.27% to 95.45%)
  - 4.3.3 Layer D5 (M2) Budget Suppression Performance ($\le 2.27\%$)
- **4.4 Confirmatory Hypothesis Testing Outcomes**
  - 4.4.1 Test T4: Macro Recall Shift Certification ($p = 0.00020$)
  - 4.4.2 Test T1: Flow-Level Window Compliance ($p = 1.0000$, FAIL_TO_REJECT)
  - 4.4.3 Test T2: Window Guard-Band Breach ($p = 1.0000$, Stopped)
  - 4.4.4 Complete Holm Step-Down Chain Execution
- **4.5 Empirical Invariance of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$)**
  - 4.5.1 Mathematical Proof of Invariant Bootstrap P-values
  - 4.5.2 Status of Title Reversion Trigger D7
- **4.6 Sensitivity Analyses**
  - 4.6.1 Arm A7-H: Impact of DoS Hulk Inclusion on Minority Attack Detection
  - 4.6.2 Arm C5: Feature Shortcut Memorization via Destination Port
- **4.7 Robustness Regimes: R1 (Random-Window) and R3 (Leave-One-Day-Out)**
- **4.8 Supplementary Benchmark Findings: BigFlow-NIDS V2 Audit**
  - 4.8.1 Multi-Source Interleaving in Partitions 47–51
  - 4.8.2 Cross-Dataset Label Incompatibilities and Synthetic Feature Shift

---

### Chapter 5: Discussion, Trade-Offs, and Limitations
- **5.1 The Fundamental Trade-Off: The "Recall Price" of Conformal Guarantees**
  - 5.1.1 Mathematical Mechanics of Threshold Inflation
  - 5.1.2 Empirical Quantification of the Recall Penalty (23.15 to 55.62 Points)
  - 5.1.3 Impact on Minority Attack Classes (Web Attacks, Infiltration, Botnet)
- **5.2 Operational Implications for Modern SOCs**
  - 5.2.1 Managing Alert Fatigue vs. Risk Tolerance
  - 5.2.2 Hierarchical Triage and Tiered Alarm Thresholds
- **5.3 Statistical Validity and the Non-Exchangeability Dilemma**
  - 5.3.1 Diurnal Cyclicity and Temporal Covariate Drift
  - 5.3.2 Why Finite-Sample Guarantees Cannot Be Claimed Under Arbitrary Shift
- **5.4 Methodological Lessons: Benchmark Hygiene and Dataset Design**
  - 5.4.1 Why Clean Calibration Pools Are Essential ($B=14$)
  - 5.4.2 The Dangers of Automated Multi-Dataset Merging (BigFlow-NIDS)
- **5.5 Threats to Validity & Limitations**
  - 5.5.1 Synthetic Traffic Artifacts in CIC-IDS2017
  - 5.5.2 Window Resolution Constraints (15-Minute Granularity)
  - 5.5.3 Single-Campus Network Topology

---

### Chapter 6: Conclusion and Future Work
- **6.1 Summary of Findings and Resolution of Research Questions**
  - 6.1.1 Synthesis of Findings for RQ1–RQ4
- **6.2 Definitive Answers to Methodological Dilemmas**
  - 6.2.1 Final Disposition on Flow vs. Window Conformal Calibration
  - 6.2.2 Transparent Alignment on Decision D12 and D14
- **6.3 Recommendations for NIDS Practitioners and Researchers**
- **6.4 Future Research Directions**
  - 6.4.1 Adaptive Conformal Prediction Under Non-Stationary Drift
  - 6.4.2 Pareto-Optimal Budget Allocation via Reinforcement Learning
  - 6.4.3 Graph-Structured and Host-Correlated Conformal Calibration

---

## Part 2: Master Inventory of Tables, Figures, and Empirical Results

### Master Table Inventory

| Table ID | Title | Relevant Chapter / Section | Source Artifact / File on Disk |
| :--- | :--- | :--- | :--- |
| **Table 1.1** | Mapping of Research Questions to Empirical Hypotheses and Metrics | Ch. 1, Sec. 1.4 | Methodology v3.2.3 |
| **Table 2.1** | Systematic Comparison of Related Conformal and NIDS Calibration Studies | Ch. 2, Sec. 2.5 | Literature Review Synthesis |
| **Table 3.1** | Official UNB CIC-IDS2017 Raw CSV File Census and SHA-256 Digests | Ch. 3, Sec. 3.5.1 | `deliverables/phase_A/dataset_manifest.json` |
| **Table 3.2** | Data Cleaning and Ingestion Accounting (Lines, Trailing Nulls, Valid Flows) | Ch. 3, Sec. 3.5.2 | `deliverables/phase_A/final_phase_A_freeze_summary_v2.md` |
| **Table 3.3** | B2 Within-Day Temporal Split Partitioning Schedule and Flow Census | Ch. 3, Sec. 3.5.3 | `deliverables/phase_A/split_manifest_B2.json` |
| **Table 3.4** | Chronological 15-Minute Window Census by Capture Day (Complete vs. Tail) | Ch. 3, Sec. 3.5.4 | `deliverables/phase_A/split_manifest_B2.json` |
| **Table 3.5** | Primary Model Training Cohort Derivation and Class Head Taxonomy | Ch. 3, Sec. 3.5.5 | `data/processed/partition_metadata.json` |
| **Table 3.6** | Primary Feature Set (74 Baseline Flow Features) and Imputation Medians | Ch. 3, Sec. 3.5.2 | `data/processed/partition_metadata.json` |
| **Table 3.7** | Pre-Registered Confirmatory Hypothesis Specifications (T1, T2, T4) | Ch. 3, Sec. 3.7.2 | Methodology v3.2.3, Sec. 8 |
| **Table 4.1** | Primary and Sensitivity Model Training Manifest (11 Runs, Seeds, Hashes) | Ch. 4, Sec. 4.1.2 | `deliverables/phase_B/model_training_manifest.csv` |
| **Table 4.2** | Multi-Seed Validation Performance Metrics (Loss, Macro F1, Train Times) | Ch. 4, Sec. 4.2.2 | `deliverables/phase_B/per_seed_metrics.csv` |
| **Table 4.3** | Empirical Window False-Alarm Violation Census Across Decision Layers (D0–D5) | Ch. 4, Sec. 4.3.1 | `deliverables/phase_B/decision_layers_summary.csv` |
| **Table 4.4** | The "Recall Price" of Conformal Calibration (M1 vs. M2 Macro Recall Shift) | Ch. 4, Sec. 4.3.3 | `deliverables/phase_B/decision_layers_summary.csv` |
| **Table 4.5** | Confirmatory Statistical Hypothesis Test Results and Holm Step-Down Chain | Ch. 4, Sec. 4.4.1 | `deliverables/phase_B/confirmatory_tests_summary.csv` |
| **Table 4.6** | D12 Robustness Matrix: Moving-Block Bootstrap P-Values Under $0.12$ vs. $0.20$ | Ch. 4, Sec. 4.5.1 | `deliverables/phase_B/impact_assessment_d12_reconciliation.md` |
| **Table 4.7** | Sensitivity Arm A7-H: Impact of DoS Hulk on Minority Class Probability | Ch. 4, Sec. 4.6.1 | `deliverables/phase_B/sensitivity_arms_summary.csv` |
| **Table 4.8** | Sensitivity Arm C5: Feature Shortcut Memorization via Destination Port | Ch. 4, Sec. 4.6.2 | `deliverables/phase_B/sensitivity_arms_summary.csv` |
| **Table 4.9** | Robustness Evaluation Under Alternative Regimes: R1 (Random) and R3 (LODO) | Ch. 4, Sec. 4.7 | `deliverables/phase_B/regimes_evaluation_summary.csv` |
| **Table 4.10** | BigFlow-NIDS V2 Supplementary Empirical Audit: Constituent Interleaving | Ch. 4, Sec. 4.8 | `deliverables/bigflow_cohort_design/` manifests |

---

### Master Figure Inventory

| Figure ID | Diagram / Chart Type | Content / Caption | Relevant Chapter |
| :--- | :--- | :--- | :--- |
| **Figure 1.1** | Conceptual Workflow | Alert Generation in Modern SOCs and False-Alarm Avalanche | Ch. 1, Sec. 1.1 |
| **Figure 1.2** | Block Diagram | Aggregation Scale Mismatch: Individual Flows vs. 15-Minute Windows | Ch. 1, Sec. 1.2 |
| **Figure 2.1** | Schematic Flowchart | Taxonomy of Conformal Prediction Methods in Cyber Security | Ch. 2, Sec. 2.2 |
| **Figure 3.1** | Architecture Flowchart | End-to-End System Pipeline: Ingestion, B2 Split, Training, M1/M2 Calibration | Ch. 3, Sec. 3.1 |
| **Figure 3.2** | Timeline Diagram | Chronological B2 Split with 45-Minute Daily Purge Isolation Buffers | Ch. 3, Sec. 3.5.3 |
| **Figure 3.3** | Window Map | Calibration Window Contamination Map & Isolation of $B=14$ Clean Windows | Ch. 3, Sec. 3.3.1 |
| **Figure 3.4** | State Diagram | Decision Hierarchy State Flow: D0 (Argmax) $\to$ D1 $\to$ D2 (M1) $\to$ D5 (M2) | Ch. 3, Sec. 3.4 |
| **Figure 3.5** | Sampling Schematic | Moving-Block Bootstrap Mechanism with Circular Wrap-Around ($L=4$) | Ch. 3, Sec. 3.7.1 |
| **Figure 4.1** | Bar Chart / Comparison | Window Violation Rate Across Decision Layers: Catastrophic D2 vs. Safe D5 | Ch. 4, Sec. 4.3 |
| **Figure 4.2** | Scatter / Trade-Off Plot | Macro Recall vs. Window Violation Rate: Visualizing the "Recall Price" | Ch. 4, Sec. 4.3.3 |
| **Figure 4.3** | Logic Tree | Holm Step-Down Testing Chain Execution and Stopping Logic | Ch. 4, Sec. 4.4 |
| **Figure 4.4** | Probability Density Shift | Arm A7-H Probability Suppression on Minority Classes | Ch. 4, Sec. 4.6.1 |
| **Figure 5.1** | Analytical Diagram | The Conformal Inflation Mechanism: Why Window Guarantees Shrink Recall | Ch. 5, Sec. 5.1 |
| **Figure 5.2** | Operational Architecture | Tiered SOC Deployment Model Combining M1 Alerting with M2 Escalation | Ch. 5, Sec. 5.2 |

---

## Part 3: Verified Empirical Data Register

Every number cited in the chapters is locked to this registry:
1. **Raw Dataset Lines:** $3,119,345$ lines across 8 files in `data/raw/*.csv`.
2. **Trailing Null Lines Stripped:** $288,602$ lines (Thursday Morning).
3. **Valid Flow Records:** $2,830,743$ flows.
4. **Duplicate Flows Identified:** $203$ flows. Deduplicated corpus: $2,830,540$ flows.
5. **Non-Finite Value Flows:** $2,867$ flows (all median-imputed; zero discarded).
6. **Primary Feature Count:** $74$ features (excluding Destination Port).
7. **Primary Training Flows:** $1,062,665$ flows ($1,035,835$ benign + $26,830$ attack flows across 6 classes).
8. **Validation Flows:** $77,436$ flows ($77,359$ benign + $77$ attack flows).
9. **Calibration Flows:** $289,371$ flows ($287,690$ benign + $1,681$ attack flows).
10. **Test Flows:** $992,327$ flows ($702,570$ benign + $289,757$ attack flows).
11. **Purge Buffer Flows:** $149,914$ flows across 15 windows ($3$ windows/day $\times$ 5 days).
12. **Incomplete Tail Flows:** $21,112$ flows across 5 windows ($1$ per day).
13. **Within-Burst Holdout Flows:** $52,918$ flows.
14. **Clean M2 Calibration Windows ($B$):** Exactly $B = 14$ windows ($6$ contaminated windows dropped).
15. **Test Evaluation Windows:** Exactly $44$ windows across 5 days (Mon 9, Tue 9, Wed 8, Thu 9, Fri 9).
16. **Layer D2 Window Violation Fractions:**
    - LightGBM: $\mathbf{52.27\%}$ ($23/44$ windows)
    - XGBoost: $\mathbf{86.36\%}$ ($38/44$ windows)
    - Random Forest: $\mathbf{95.45\%}$ ($42/44$ windows)
17. **Layer D5 (M2) Window Violation Fractions:**
    - LightGBM: $\mathbf{0.00\%}$ ($0/44$ windows)
    - XGBoost: $\mathbf{2.27\%}$ ($1/44$ windows)
    - Random Forest: $\mathbf{0.00\%}$ ($0/44$ windows)
18. **Macro Recall Performance & Recall Price:**
    - LightGBM: M1 Recall = $67.40\%$, M2 Recall = $16.53\%$, Recall Price = $\mathbf{55.62\text{ points}}$
    - XGBoost: M1 Recall = $82.59\%$, M2 Recall = $59.88\%$, Recall Price = $\mathbf{23.15\text{ points}}$
    - Random Forest: M1 Recall = $82.19\%$, M2 Recall = $58.65\%$, Recall Price = $\mathbf{24.05\text{ points}}$
19. **Confirmatory Test P-Values (10,000 Bootstrap Replicates):**
    - T4: Effective $p = 0.00020 \le 0.01667 \implies \mathbf{REJECT\_NULL}$
    - T1 (under both $c_{T1}=0.12$ and $c_{T1}=0.20$): Effective $p = 1.0000 > 0.02500 \implies \mathbf{FAIL\_TO\_REJECT}$
    - T2: Effective $p = 1.0000 \implies \mathbf{FAIL\_TO\_REJECT}$ (Chain halts at T1)

