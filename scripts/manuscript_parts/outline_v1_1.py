"""Outline and Master Inventory for Dissertation Manuscript v1.1."""

def get_outline_text():
    return """# Dissertation Master Outline, Figure/Table Inventory, and Empirical Register (v1.1)

**Dissertation Title:**  
*Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*

**Governing Methodology:**  
`NIDS_Methodology_Final_v3.2.3` and Final Clarification Erratum (`NIDS_v3.2.3_FINAL_CLARIFICATION_ERRATUM.pdf`)

**Primary Benchmark Dataset:**  
Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)

**Supplementary Benchmark:**  
BigFlow-NIDS V2 (Closed empirical audit; multi-source interleaving, label provenance, and temporal distribution drift analysis; zero model training)

---

## Part 1: Comprehensive Chapter and Section Outline

### Chapter 1: Introduction
- **1.1 Research Background & Operational Context**
  - 1.1.1 The Operational Reality of Security Operations Centers (SOCs)
  - 1.1.2 High-Throughput Flow Monitoring and the Base-Rate Fallacy
  - 1.1.3 The Failure Mode of Per-Flow Classification Thresholds
- **1.2 Problem Statement**
  - 1.2.1 Temporal Burstiness and Aggregation Scale Mismatch
  - 1.2.2 Heterogeneous Attack Severities and Per-Attack-Type Risk Asymmetry
  - 1.2.3 Lack of Distribution-Free Statistical Guarantees at Temporal Aggregation Scales
- **1.3 Research Objectives & Core Hypotheses**
  - 1.3.1 Primary Objective: Formulation and Evaluation of Window-Level Conformal Calibration
  - 1.3.2 Secondary Objectives: Multi-Model Evaluation, Sensitivity Audits, and Decision Layer Scoping
  - 1.3.3 Formal Pre-Registered Confirmatory Hypotheses (T1, T2, T4)
- **1.4 Research Questions**
  - RQ1: Does flow-level split conformal prediction (Layer D2) control false alarms at the 15-minute window scale?
  - RQ2: Can window-level conformal calibration (Layer D4/M1 primary, Layer D5/M2 exploratory) enforce per-attack-type false-alarm budgets under bursty traffic?
  - RQ3: What is the empirical "Recall Price" incurred by window-level calibration across diverse architectures on the within-burst holdout?
  - RQ4: How do data-engineering choices (DoS Hulk exclusion, Destination Port shortcutting) affect classifier calibration and score stability?
- **1.5 Principal Contributions**
  - Contribution 1: Mathematical formulation of Window-Level Conformal Risk Control (M1 union-bound allocation and M2 joint-path calibration).
  - Contribution 2: Rigorous empirical evaluation across LightGBM, XGBoost, and Random Forest on 2.83M flows under chronological B2 protocol.
  - Contribution 3: Discovery and quantification of the operational "Recall Price" across model architectures.
  - Contribution 4: Methodological audit and reconciliation of decision boundaries ($c_{T1}$), path-feasibility gates, and contamination policies ($B=14$).
- **1.6 Dissertation Structure Overview**

---

### Chapter 2: Literature Review and Related Work
- **2.1 Machine Learning for Network Intrusion Detection Systems (NIDS)**
  - 2.1.1 Evolution of NIDS: Signature Matching to Statistical Learning
  - 2.1.2 Flow-Based Feature Representations (NetFlow / IPFIX / CICFlowMeter)
  - 2.1.3 Pervasive Methodological Pitfalls: The Sommer-Paxson Dilemma & Arp Pitfalls
- **2.2 Conformal Prediction and Distribution-Free Uncertainty Quantification**
  - 2.2.1 Classical Full Conformal Prediction vs. Split (Inductive) Conformal Prediction
  - 2.2.2 Conformal Risk Control for Monotone Losses and Group-Structured Exchangeability
  - 2.2.3 Non-Exchangeability, Covariate Shift, and Temporal Drift in Operational Telemetry
  - 2.2.4 Outlier Testing, False Discovery Rate (FDR) Control, and Conformal P-values
- **2.3 Calibration Regimes in NIDS**
  - 2.3.1 Probability Calibration (Platt Scaling, Isotonic Regression, Temperature Scaling) vs. Decision Threshold Calibration
  - 2.3.2 The Aggregation Scale Mismatch: Why Marginal Per-Flow Guarantees Fail at Window Scales
  - 2.3.3 Multi-Class and Per-Channel Budget Allocation
- **2.4 NIDS Benchmark Datasets and Data Engineering Integrity**
  - 2.4.1 Official UNB CIC-IDS2017: Structure, Known Flaws, Duplications, and Errata
  - 2.4.2 Cross-Dataset Synthesis (BigFlow-NIDS) and Multi-Source Interleaving Hazards
- **2.5 Systematic Comparison with Related Work and Research Gap**
  - 2.5.1 Placement Against Closest Prior Art (Sahin & Mert, 2026; Ahmed et al., 2026; ConFID, 2026)
  - 2.5.2 Precise, Defensible Novelty Statement (Application-Level Composition)

---

### Chapter 3: Methodology and Mathematical Formulation
- **3.1 Problem Formalization and Statistical Setting**
  - 3.1.1 Flow Space, Label Space, and Operational Time Window Partitions
  - 3.1.2 Multi-Class Classifier Output and Decision Rules
  - 3.1.3 Operational Window False-Alarm Budgets ($K_c$, $\alpha_c$) and Window Loss ($V_{b,c}$)
- **3.2 Baseline Flow-Level Split Conformal Prediction (Layer D2)**
  - 3.2.1 Non-Conformity Scoring Functions
  - 3.2.2 Marginal Split-Conformal Flow Quantile Calibration
  - 3.2.3 The Mathematical Inevitability of Window-Level Budget Violations Under Variable Volume
- **3.3 Window-Level Conformal Calibration Frameworks (M1 and M2)**
  - 3.3.1 Clean Calibration Window Pool Definition ($B=14$, Decision D14)
  - 3.3.2 Closed-Form Per-Window Compliance Onset ($\theta_{b,c}^*$)
  - 3.3.3 Layer D4 / M1: Per-Channel Window-Level CRC with Union-Bound Allocation
  - 3.3.4 Layer D5 / M2: Joint-Path Per-Type Compliance Along a Validation Quantile Path
  - 3.3.5 Distinction Between Budget Scales ($\alpha$ vs. $\delta$)
  - 3.3.6 Pre-Registered Per-Detector Feasibility Gate and Deterministic Fallback Logic
  - 3.3.7 Marginal vs. Calibration-Conditional Validity and Certificate Floor
  - 3.3.8 Assumptions Ledger and Exclusions
- **3.4 Rigorous Decision Hierarchy (Layers D0 through D5)**
  - 3.4.1 Layer D0: Reference Multiclass Argmax Alerting
  - 3.4.2 Layer D1: Validation-Tuned Per-Channel Thresholds
  - 3.4.3 Layer D2: Flow-Level Split Conformal Baseline
  - 3.4.4 Layer D3: Pooled Window-Level Calibration
  - 3.4.5 Layer D4 / M1: Per-Type Window-Level CRC (Per-Channel Union Bound)
  - 3.4.6 Layer D5 / M2: Joint-Path Per-Type Window-Level CRC
- **3.5 Primary Dataset & Experimental Data Pipeline**
  - 3.5.1 Official UNB CIC-IDS2017 Ingestion & Cryptographic Verification
  - 3.5.2 Data Sanitization: Trailing Null Stripping, Deduplication, and Median Imputation
  - 3.5.3 Chronological B2 Within-Day Splitting Protocol
  - 3.5.4 15-Minute Window Census and 45-Minute Daily Purge Buffers
  - 3.5.5 Primary Training Cohort Construction & Class Head Architecture
- **3.6 Model Architectures and Training Regimes**
  - 3.6.1 Fair-Comparison Training Contract Across Distinct Libraries
  - 3.6.2 LightGBM (C1 Primary, C4 Arm A7-H, C5 Arm C5)
  - 3.6.3 XGBoost (C2 Primary)
  - 3.6.4 Random Forest (C3 Primary)
  - 3.6.5 Training Seeds and Reproducibility Freezing
- **3.7 Confirmatory Statistical Testing Protocol**
  - 3.7.1 Moving-Block Bootstrap ($10,000$ Replicates, 1-Hour Blocks, Circular Sampling)
  - 3.7.2 Pre-Registered Hypothesis Specifications (T1, T2, T4) and p-Value Formulations
  - 3.7.3 Holm Step-Down Familywise Error Rate Control ($\alpha = 0.05$)
  - 3.7.4 Methodological Reconciliation of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$)
  - 3.7.5 Validity Qualification: First-Order Bootstrap vs. Finite-Sample Conformal Guarantees

---

### Chapter 4: Experimental Results and Statistical Evaluation
- **4.1 Experimental Environment and Verification Ledger**
  - 4.1.1 Computational Environment and Library Version Pinning
  - 4.1.2 Cryptographic Verification of Model Artifacts and Score Matrices
- **4.2 Model Training Convergence and In-Sample Validation Metrics**
  - 4.2.1 Training Durations, Best Iterations, and Learning Curves
  - 4.2.2 Multi-Class Log-Loss and Macro F1 Across Random Seeds (2026, 2027, 2028)
- **4.3 Evaluation of Window False-Alarm Violations Across Decision Layers**
  - 4.3.1 Layer D0 and D1 Empirical Failure Rates
  - 4.3.2 Layer D2 Catastrophic Window Violation Census (52.27% to 95.45%)
  - 4.3.3 Layer D4 (M1) and Layer D5 (M2) Budget Suppression Performance
  - 4.3.4 Execution of the Pre-Registered Feasibility Gate and Deterministic Fallback
- **4.4 Disentangling Attack Recall: Within-Burst Holdout vs. Primary Test Partition**
  - 4.4.1 Partition Architecture: Why Test Partition Monitored Attack Recall is Undefined (NaN)
  - 4.4.2 Within-Burst Holdout Macro Recall Performance Across Layers D2, M1, and M2
  - 4.4.3 Empirical Quantification of the Holdout Recall Price
- **4.5 Confirmatory Statistical Hypothesis Testing Outcomes**
  - 4.5.1 Test T4: Macro Recall Shift Certification ($p = 0.00020$)
  - 4.5.2 Test T1: Flow-Level Window Compliance ($p = 1.0000$, FAIL_TO_REJECT)
  - 4.5.3 Test T2: Window Guard-Band Breach ($p = 1.0000$, Descriptive Status)
  - 4.5.4 Complete Holm Step-Down Chain Execution and Stopping Logic
- **4.6 Empirical Invariance of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$)**
  - 4.6.1 Mathematical Proof of Invariant Bootstrap P-values Under Both Standards
  - 4.6.2 Status of Title Reversion Trigger D7
- **4.7 Controlled Sensitivity Analyses**
  - 4.7.1 Arm A7-H: Impact of DoS Hulk Inclusion on Minority Attack Detection
  - 4.7.2 Arm C5: Feature Shortcut Memorization via Destination Port
- **4.8 Robustness Regimes: R1 (Random-Window) and R3 (Leave-One-Day-Out)**
- **4.9 Supplementary Benchmark Findings: BigFlow-NIDS V2 Closed Audit**
  - 4.9.1 Multi-Source Interleaving in Physical Parquet Partitions
  - 4.9.2 Verified Pure CSE-CIC-IDS2018 Cohort (1,676,329 Flows, Partitions 48–50)
  - 4.9.3 Zero Model Training Mandate and Temporal Drift Findings

---

### Chapter 5: Discussion, Trade-Offs, and Limitations
- **5.1 The Fundamental Trade-Off: The "Recall Price" of Conformal Guarantees**
  - 5.1.1 Mathematical Mechanics of Threshold Inflation Along Quantile Paths
  - 5.1.2 Empirical Dissection of the Recall Penalty (23.15 to 55.62 Points on Holdout)
  - 5.1.3 Asymmetric Vulnerability: Minority vs. Volumetric Attack Classes
  - 5.1.4 H5 Interpretation Bands: Operational Consequences of Exceeding 15 Points
- **5.2 Operational Implications for Modern Security Operations Centers (SOCs)**
  - 5.2.1 Resolving the Operational Dilemma: The Base-Rate Fallacy in Practice
  - 5.2.2 Proposed Tiered SOC Deployment Architecture (Layer D2 Telemetry + Layer D4/D5 Containment)
- **5.3 Statistical Validity and the Non-Exchangeability Dilemma**
  - 5.3.1 Diurnal Cyclicity and Temporal Covariate Drift
  - 5.3.2 Why Finite-Sample Guarantees Cannot Be Claimed Under Arbitrary Shift
  - 5.3.3 The Distinct Roles of Conformal Finite-Sample Theory and Bootstrap Asymptotic Inference
- **5.4 Methodological Lessons: Benchmark Hygiene and Dataset Design**
  - 5.4.1 The Critical Necessity of Dropping Contaminated Windows ($B=14$, Decision D14)
  - 5.4.2 The Hazards of Naive Multi-Dataset Amalgamation (Lessons from BigFlow-NIDS)
  - 5.4.3 Feature Sanitization: Banning Service Port Leakage
- **5.5 Threats to Validity and Limitations**
  - 5.5.1 Emulated Testbed Constraints
  - 5.5.2 Window Resolution Constraints (15-Minute Granularity)
  - 5.5.3 Single-Campus Topology and Class Map Boundaries

---

### Chapter 6: Conclusion and Future Work
- **6.1 Summary of Findings and Resolution of Research Questions**
  - 6.1.1 Synthesis of Findings for RQ1–RQ4
- **6.2 Definitive Answers to Methodological Dilemmas**
  - 6.2.1 Final Disposition on Flow vs. Window Conformal Calibration
  - 6.2.2 Fallback Execution: Primary D4 / M1 vs. Exploratory D5 / M2
  - 6.2.3 Transparent Alignment on Decision D12 and D14
- **6.3 Actionable Recommendations for NIDS Practitioners**
- **6.4 Future Research Directions**
  - 6.4.1 Adaptive Online Conformal Calibration Under Non-Stationary Drift
  - 6.4.2 Pareto-Optimal Budget Allocation via Constrained Optimization
  - 6.4.3 Graph-Structured and Host-Correlated Conformal Calibration
- **6.5 Concluding Remarks**

---

## Part 2: Master Inventory of Tables, Figures, and Empirical Results

### Master Table Inventory

| Table ID | Title | Relevant Chapter / Section | Source Artifact / File on Disk |
| :--- | :--- | :--- | :--- |
| **Table 1.1** | Mapping of Research Questions to Empirical Hypotheses and Metrics | Ch. 1, Sec. 1.4 | Methodology v3.2.3, Sec. 6–8 |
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
| **Table 4.4** | Within-Burst Holdout Recall Performance and Recall Price (D2, M1, M2) | Ch. 4, Sec. 4.4.2 | `deliverables/phase_B/decision_layers_summary.csv` |
| **Table 4.5** | Confirmatory Statistical Hypothesis Test Results and Holm Step-Down Chain | Ch. 4, Sec. 4.5.1 | `deliverables/phase_B/confirmatory_tests_summary.csv` |
| **Table 4.6** | D12 Robustness Matrix: Moving-Block Bootstrap P-Values Under $0.12$ vs. $0.20$ | Ch. 4, Sec. 4.6.1 | `deliverables/phase_B/impact_assessment_d12_reconciliation.md` |
| **Table 4.7** | Sensitivity Arm A7-H: Impact of DoS Hulk on Minority Class Probability | Ch. 4, Sec. 4.7.1 | `deliverables/phase_B/sensitivity_arms_summary.csv` |
| **Table 4.8** | Sensitivity Arm C5: Feature Shortcut Memorization via Destination Port | Ch. 4, Sec. 4.7.2 | `deliverables/phase_B/sensitivity_arms_summary.csv` |
| **Table 4.9** | Robustness Evaluation Under Alternative Regimes: R1 (Random) and R3 (LODO) | Ch. 4, Sec. 4.8 | `deliverables/phase_B/regimes_evaluation_summary.csv` |
| **Table 4.10** | BigFlow-NIDS V2 Closed Supplementary Audit: Reconciled Pure CSE Cohort | Ch. 4, Sec. 4.9 | `deliverables/bigflow_cohort_design/` manifests |

---

### Master Figure Inventory

| Figure ID | Diagram / Chart Type | Content / Caption | Relevant Chapter |
| :--- | :--- | :--- | :--- |
| **Figure 1.1** | Conceptual Workflow | Alert Generation in Modern SOCs and the Base-Rate Fallacy Avalanche | Ch. 1, Sec. 1.1 |
| **Figure 1.2** | Block Diagram | Aggregation Scale Mismatch: Marginal Flows vs. 15-Minute Windows | Ch. 1, Sec. 1.2 |
| **Figure 2.1** | Schematic Flowchart | Taxonomy of Conformal Prediction and Uncertainty Quantification in Security | Ch. 2, Sec. 2.2 |
| **Figure 3.1** | Architecture Flowchart | End-to-End System Pipeline: Ingestion, B2 Split, Training, M1/M2 Calibration | Ch. 3, Sec. 3.1 |
| **Figure 3.2** | Timeline Diagram | Chronological B2 Split with 45-Minute Daily Purge Isolation Buffers | Ch. 3, Sec. 3.5.3 |
| **Figure 3.3** | Window Map | Calibration Window Contamination Map & Isolation of $B=14$ Clean Windows | Ch. 3, Sec. 3.3.1 |
| **Figure 3.4** | State Diagram | Decision Hierarchy State Flow: D0 $\to$ D1 $\to$ D2 $\to$ D3 $\to$ D4 (M1) $\to$ D5 (M2) | Ch. 3, Sec. 3.4 |
| **Figure 3.5** | Sampling Schematic | Moving-Block Bootstrap Mechanism with Circular Wrap-Around ($L=4$) | Ch. 3, Sec. 3.7.1 |
| **Figure 4.1** | Bar Chart / Comparison | Window Violation Rate Across Decision Layers: Catastrophic D2 vs. Safe M1/M2 | Ch. 4, Sec. 4.3 |
| **Figure 4.2** | Scatter / Trade-Off Plot | Macro Recall vs. Window Violation Rate: Visualizing the "Recall Price" | Ch. 4, Sec. 4.4 |
| **Figure 4.3** | Logic Tree | Holm Step-Down Testing Chain Execution and Stopping Logic | Ch. 4, Sec. 4.5 |
| **Figure 4.4** | Probability Density Shift | Arm A7-H Probability Suppression on Minority Classes | Ch. 4, Sec. 4.7.1 |
| **Figure 5.1** | Analytical Diagram | The Conformal Quantile Path: Why Window Guarantees Compress Recall | Ch. 5, Sec. 5.1 |
| **Figure 5.2** | Operational Architecture | Tiered SOC Deployment Model Combining D2 Telemetry with D4/D5 Escalation | Ch. 5, Sec. 5.2 |

---

## Part 3: Verified Empirical Data Register

Every quantitative metric reported across this dissertation is mathematically locked to this registry:
1. **Raw Dataset Lines:** $3,119,345$ lines across 8 files in `data/raw/*.csv`.
2. **Trailing Null Lines Stripped:** $288,602$ lines (Thursday Morning Web Attacks).
3. **Valid Flow Records:** $2,830,743$ flows.
4. **Duplicate Flows Identified:** $203$ flows ($39$ in Train, $164$ in remaining partitions). Deduplicated corpus: $2,830,540$ flows.
5. **Non-Finite Value Flows:** $2,867$ flows (all median-imputed; zero rows discarded).
6. **Primary Feature Count:** $74$ baseline features (excluding Destination Port, IP addresses, and timestamps).
7. **Primary Training Flows:** $1,062,665$ flows ($1,035,835$ benign + $26,830$ attack flows across 6 monitored classes).
8. **Validation Flows:** $77,436$ flows ($77,359$ benign + $77$ attack flows).
9. **Calibration Flows:** $289,371$ flows ($287,690$ benign + $1,681$ attack flows).
10. **Test Flows:** $992,327$ flows ($702,570$ benign + $289,757$ attack flows).
11. **Purge Buffer Flows:** $149,914$ flows across 15 windows ($3$ windows/day $\times$ 5 days).
12. **Incomplete Tail Flows:** $21,112$ flows across 5 windows ($1$ per day).
13. **Within-Burst Holdout Flows:** $52,918$ flows (20% chronological tail of training campaigns).
14. **Clean Calibration Windows ($B$):** Exactly $B = 14$ clean windows ($6$ contaminated windows dropped per Decision D14).
15. **Test Evaluation Windows ($n$):** Exactly $44$ complete 15-minute windows across 5 days (Mon 9, Tue 9, Wed 8, Thu 9, Fri 9).
16. **Layer D2 (Flow Conformal Baseline) Window Violation Fractions:**
    - LightGBM: $\mathbf{52.27\%}$ ($23/44$ windows)
    - XGBoost: $\mathbf{86.36\%}$ ($38/44$ windows)
    - Random Forest: $\mathbf{95.45\%}$ ($42/44$ windows)
17. **Layer D4 (M1 Per-Type Window CRC) Window Violation Fractions:**
    - LightGBM: $\mathbf{13.64\%}$ ($6/44$ windows)
    - XGBoost: $\mathbf{34.09\%}$ ($15/44$ windows)
    - Random Forest: $\mathbf{34.09\%}$ ($15/44$ windows)
18. **Layer D5 (M2 Joint-Path Window CRC) Window Violation Fractions:**
    - LightGBM: $\mathbf{0.00\%}$ ($0/44$ windows)
    - XGBoost: $\mathbf{2.27\%}$ ($1/44$ windows)
    - Random Forest: $\mathbf{0.00\%}$ ($0/44$ windows)
19. **M2 Feasibility Gate Outcome on Real Data:**
    - Calibrated $\hat{\lambda} = 0.0 \not> 0$ for LightGBM, XGBoost, and Random Forest $\implies$ **Feasibility Gate Failed**.
    - Pre-registered deterministic fallback triggered: **Layer D4 / M1 is PRIMARY; Layer D5 / M2 is EXPLORATORY**.
    - At $B=14$, M1 operates at max-feasible per-channel reliability $\delta_c = 1/(B+1) = 1/15 \approx 0.0667$ ($j_c = 1$), yielding joint union bound $\sum \delta_c = 6/15 = 0.4000$.
20. **Within-Burst Holdout Macro Recall Performance:**
    - **LightGBM:**
      - Layer D2 (Flow-Level Baseline): **72.15%** (72.1535%)
      - Layer D4 / M1 (Primary Window CRC): **67.40%** (67.4019%)
      - Layer D5 / M2 (Exploratory Window CRC): **16.53%** (16.5301%)
      - Holdout Recall Price ($D2 - M2$): **55.62 percentage points** (55.6233 pts)
      - Paired Difference ($M1 - M2$): **50.87 percentage points** (50.8717 pts)
      - D2 to M1 Drop ($D2 - M1$): **4.75 percentage points**
    - **XGBoost:**
      - Layer D2 (Flow-Level Baseline): **83.03%** (83.0285%)
      - Layer D4 / M1 (Primary Window CRC): **82.59%** (82.5901%)
      - Layer D5 / M2 (Exploratory Window CRC): **59.88%** (59.8833%)
      - Holdout Recall Price ($D2 - M2$): **23.15 percentage points** (23.1452 pts)
      - Paired Difference ($M1 - M2$): **22.71 percentage points** (22.7068 pts)
      - D2 to M1 Drop ($D2 - M1$): **0.44 percentage points**
    - **Random Forest:**
      - Layer D2 (Flow-Level Baseline): **82.69%** (82.6939%)
      - Layer D4 / M1 (Primary Window CRC): **82.19%** (82.1921%)
      - Layer D5 / M2 (Exploratory Window CRC): **58.65%** (58.6472%)
      - Holdout Recall Price ($D2 - M2$): **24.05 percentage points** (24.0466 pts)
      - Paired Difference ($M1 - M2$): **23.54 percentage points** (23.5448 pts)
      - D2 to M1 Drop ($D2 - M1$): **0.50 percentage points**
    - **Primary Test Partition Monitored Recall:** **NaN** (Monitored training attacks exist on the test side strictly within `holdout.parquet`; `test.parquet` contains unmonitored test-role attacks and benign traffic).
21. **Confirmatory Test P-Values (10,000 Bootstrap Replicates):**
    - **Test T4 (Macro Recall Shift):** Effective $p = 0.00020 \le 0.01667 \implies \mathbf{REJECT\_NULL}$ (Certifies significant recall shift).
    - **Test T1 (Flow-Level Compliance):** Effective $p = 1.0000 > 0.02500 \implies \mathbf{FAIL\_TO\_REJECT}$ under both operative default $c_{T1} = 0.12$ and sensitivity threshold $c_{T1} = 0.20$ (Certifies insufficient evidence for flow compliance).
    - **Test T2 (Window Guard Band):** Stopped by Holm step-down chain at Rank 2. Descriptive observed violation $\le 2.27\% \le 20\%$.
22. **BigFlow-NIDS V2 Closed Audit Reconciled Census:**
    - Selected CSE-CIC-IDS2018 Cohort: Exactly **1,676,329 flows** across Partitions 48 (672,263 flows), 49 (997,262 flows), and 50 (6,804 flows).
    - Preserved in standalone manifest `part48_row_selection_manifest_v2_2.json` with exact row-level masks.
    - Zero model training executed; audit strictly closed as supplementary evidence on multi-source interleaving and temporal drift.
"""

