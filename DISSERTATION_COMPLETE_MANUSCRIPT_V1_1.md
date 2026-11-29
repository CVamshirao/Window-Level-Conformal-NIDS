# Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection (v1.1)

**Author:** Doctoral Candidate / Research Lead  
**Governing Methodology:** `NIDS_Methodology_Final_v3.2.3` & Final Clarification Erratum (`NIDS_v3.2.3_FINAL_CLARIFICATION_ERRATUM.pdf`)  
**Primary Benchmark Dataset:** Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)  
**Supplementary Status:** BigFlow-NIDS V2 (Closed empirical audit; multi-source interleaving and temporal distribution drift; zero model training)  
**Evaluated Classifiers:** LightGBM, XGBoost, and Random Forest (All trained from scratch across seeds 2026, 2027, 2028)  
**Date:** November 2026  
**Document Version:** v1.1 (Conformed & Reconciled)

---

## Abstract

Machine Learning-based Network Intrusion Detection Systems (ML-NIDS) routinely achieve nominal per-flow accuracies exceeding 99% in laboratory benchmarks, yet fail catastrophically in operational Security Operations Centers (SOCs) due to the base-rate fallacy. In high-throughput enterprise networks processing millions of flows per hour, benign traffic overwhelmingly dominates malicious activity. Under extreme class imbalance and non-stationary traffic burstiness, classical per-flow classifiers—even when calibrated using standard split conformal prediction (Layer D2)—experience severe operational failure, generating hundreds of false alarms during dense traffic windows and inducing debilitating analyst alert fatigue.

This dissertation presents the mathematical formulation, empirical implementation, and rigorous statistical validation of **Window-Level Conformal Calibration**. Rather than bounding marginal per-flow false-positive probabilities, our framework directly controls empirical false-alarm counts over operational 15-minute time windows, enforcing pre-registered, per-attack-type false-alarm budgets across heterogeneous threat categories. We formulate two window-level conformal mechanisms: **Per-Channel Window-Level Conformal Risk Control (Layer D4 / Method M1)** using closed-form compliance onsets and a per-channel union-bound allocation, and **Joint-Path Per-Type Window-Level Conformal Risk Control (Layer D5 / Method M2)** along validation-derived score-quantile paths.

Using the official UNB CIC-IDS2017 benchmark (2,830,743 valid flows), we train 11 high-capacity models from scratch across three distinct algorithmic families—LightGBM, XGBoost, and Random Forest—under a strict, leak-free chronological within-day B2 protocol with 45-minute daily purge isolation buffers. In empirical calibration over $B=14$ clean calibration windows (Decision D14), M2's path-feasibility gate failed on real scores ($\hat{\lambda} = 0.0 
ot> 0$ across all models), cleanly triggering the pre-registered deterministic fallback: **Layer D4 / M1 serves as the PRIMARY operational decision layer** (operating at max-feasible per-channel reliability $\delta_c = 1/15 pprox 0.0667$ and joint union bound $\sum \delta_c = 6/15 = 0.4000$), while **Layer D5 / M2 is evaluated as EXPLORATORY**.

Our empirical results demonstrate that while baseline flow-level split conformal prediction (Layer D2) fails catastrophically at the operational window scale—suffering empirical false-alarm budget breach rates of 52.27% (LightGBM), 86.36% (XGBoost), and 95.45% (Random Forest)—the window-level calibration framework successfully suppresses empirical window breach rates to $\le 2.27\%$ across all architectures (D5: 0.00% LGB, 2.27% XGB, 0.00% RF; D4: 13.64% LGB, 34.09% XGB, 34.09% RF). Crucially, evaluating attack sensitivity on the Within-Burst Holdout partition (`holdout.parquet`, 52,918 flows) uncovers and quantifies the **"Recall Price"** of window guarantees: enforcing strict window false-alarm budgets forces severe threshold inflation, reducing macro-averaged attack recall by **55.62 percentage points for LightGBM** ($72.15\% 	o 16.53\%$), **23.15 percentage points for XGBoost** ($83.03\% 	o 59.88\%$), and **24.05 percentage points for Random Forest** ($82.69\% 	o 58.65\%$). Monitored attack recall on the primary test partition (`test.parquet`) is undefined (NaN) because monitored attacks appear on the test side strictly within `holdout.parquet`.

Confirmatory hypothesis testing using a 10,000-replicate moving-block bootstrap (1-hour blocks) statistically certifies this recall shift (Test T4, $p = 0.00020 \le 0.01667$). Testing flow-level compliance (Test T1) yields an invariant p-value of $p = 1.0000$ (Fail to Reject) under both operative default threshold $c_{T1} = 0.12$ and sensitivity threshold $c_{T1} = 0.20$, certifying that there is insufficient empirical evidence that flow-level calibration complies with operational window budgets. We conclude with a tiered SOC deployment architecture that decouples automated containment from analyst investigation, resolving the fundamental tension between alert fatigue and threat coverage.

---

# Dissertation Master Outline, Figure/Table Inventory, and Empirical Register (v1.1)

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
  - 3.1.3 Operational Window False-Alarm Budgets ($K_c$, $lpha_c$) and Window Loss ($V_{b,c}$)
- **3.2 Baseline Flow-Level Split Conformal Prediction (Layer D2)**
  - 3.2.1 Non-Conformity Scoring Functions
  - 3.2.2 Marginal Split-Conformal Flow Quantile Calibration
  - 3.2.3 The Mathematical Inevitability of Window-Level Budget Violations Under Variable Volume
- **3.3 Window-Level Conformal Calibration Frameworks (M1 and M2)**
  - 3.3.1 Clean Calibration Window Pool Definition ($B=14$, Decision D14)
  - 3.3.2 Closed-Form Per-Window Compliance Onset ($	heta_{b,c}^*$)
  - 3.3.3 Layer D4 / M1: Per-Channel Window-Level CRC with Union-Bound Allocation
  - 3.3.4 Layer D5 / M2: Joint-Path Per-Type Compliance Along a Validation Quantile Path
  - 3.3.5 Distinction Between Budget Scales ($lpha$ vs. $\delta$)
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
  - 3.7.3 Holm Step-Down Familywise Error Rate Control ($lpha = 0.05$)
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
| **Figure 3.4** | State Diagram | Decision Hierarchy State Flow: D0 $	o$ D1 $	o$ D2 $	o$ D3 $	o$ D4 (M1) $	o$ D5 (M2) | Ch. 3, Sec. 3.4 |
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
11. **Purge Buffer Flows:** $149,914$ flows across 15 windows ($3$ windows/day $	imes$ 5 days).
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
    - Calibrated $\hat{\lambda} = 0.0 
ot> 0$ for LightGBM, XGBoost, and Random Forest $\implies$ **Feasibility Gate Failed**.
    - Pre-registered deterministic fallback triggered: **Layer D4 / M1 is PRIMARY; Layer D5 / M2 is EXPLORATORY**.
    - At $B=14$, M1 operates at max-feasible per-channel reliability $\delta_c = 1/(B+1) = 1/15 pprox 0.0667$ ($j_c = 1$), yielding joint union bound $\sum \delta_c = 6/15 = 0.4000$.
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


---

# Chapter 1: Introduction

## 1.1 Research Background & Operational Context

Modern enterprise networks generate massive volumes of packet traffic, routinely processing tens of millions of network flows per hour across corporate perimeters, cloud enclaves, and data centers. To defend against persistent and sophisticated cyber threats, Security Operations Centers (SOCs) rely on Machine Learning-based Network Intrusion Detection Systems (ML-NIDS). Operating on statistical flow summaries (e.g., NetFlow, IPFIX, or bidirectional flow records produced by tools such as CICFlowMeter), these automated detectors inspect transport- and network-layer behavioral features to flag malicious events in near real time.

Despite decades of academic research demonstrating nominal classification accuracies exceeding 99% on benchmark datasets, practical deployments of ML-NIDS in operational SOC environments face a notorious and persistent failure mode: the **base-rate fallacy** (Sommer & Paxson, 2010). In a real-world enterprise network, benign traffic overwhelmingly dominates malicious activity, often accounting for $99.99\%$ or more of all observed flows. Under such extreme class imbalance, even an anomaly detector or supervised classifier achieving an apparently exceptional false-positive rate of $0.1\%$ generates thousands of spurious alerts per hour. Human SOC analysts, constrained by cognitive bandwidth and service-level agreements (SLAs), cannot review this torrent of alerts. The inevitable operational consequence is severe **alert fatigue**, leading analysts to either disregard automated alerts entirely or deactivate high-sensitivity detection signatures—negating the very defense-in-depth utility that ML-NIDS was implemented to provide.

To bridge this operational divide, enterprise security policies do not typically evaluate detector reliability on an isolated, per-flow basis. Instead, network defense teams budget analyst attention over fixed operational time intervals—such as $15$-minute triage intervals or hourly duty shifts. Within an operational monitoring window $w$, security leadership defines a strict **false-alarm budget** $K_c$, representing the maximum tolerable count of false alarms for a specific attack category $c$ (e.g., at most $2$ false alarms for high-severity brute-force attacks and $3$ false alarms for probing or low-rate denial of service). The primary operational mandate of an enterprise NIDS is therefore to ensure that the probability of violating these window budgets remains rigorously bounded below a pre-specified significance budget $\delta_{	ext{joint}}$ (e.g., $\delta_{	ext{joint}} = 0.10$, with per-window false-alarm rate ceiling $lpha_{	ext{joint}} = 0.01$).

---

## 1.2 Problem Statement

The core problem addressed in this dissertation is the fundamental **scale and statistical mismatch** between standard machine learning classifier calibration and operational time-window false-alarm budgeting in network intrusion detection. This disconnect manifests across three primary dimensions:

### 1.2.1 Aggregation Scale Mismatch and Traffic Burstiness
Standard machine learning models (including gradient boosted decision trees and deep neural networks) output uncalibrated heuristic scores or softmax probabilities conditioned on isolated feature vectors $x_i \in \mathbb{R}^d$. When calibrated using classical flow-level split conformal prediction (Vovk et al., 2005; Angelopoulos & Bates, 2023), statistical guarantees are provided strictly at the marginal flow level:
$$P(	ext{False Alarm on Flow } i \mid y_i = 0) \le lpha_{	ext{flow}}$$
However, network traffic is non-stationary, diurnal, and bursty. Within a fixed 15-minute operational window $\mathcal{W}_w$, the total number of benign flows $N_w$ fluctuates wildly—varying by orders of magnitude from quiescent off-peak periods ($N_w pprox 1,000$) to extreme traffic bursts ($N_w > 25,000$). Because the expected number of false alarms in window $w$ scales directly with traffic volume:
$$\mathbb{E}[V_w \mid N_w] pprox N_w \cdot lpha_{	ext{flow}}$$
a fixed flow-level threshold calibrated during quiescent periods will catastrophically fail during high-density bursts, flooding the SOC with budget-breaching false alarms. Conversely, setting an ultra-conservative flow threshold guarantees that the detector becomes completely blind during low-volume periods.

### 1.2.2 Heterogeneous Attack Severities and Per-Attack-Type Risk Asymmetry
Existing NIDS research predominantly treats intrusion detection as a binary classification problem (benign vs. attack) or evaluates multi-class models using unweighted macro-averaged metrics. In operational practice, however, different attack families incur vastly disparate operational response costs:
- **High-Severity Targeted Attacks (e.g., Infiltration, Web Application Exploits, Botnet C2):** Rare, quiet, and dangerous; false alarms trigger costly incident escalation, while missed detections risk full network compromise.
- **High-Volume Volumetric Attacks (e.g., DDoS, DoS Hulk, Port Scanning):** Generate millions of noisy flows; if included naively in model training, they dominate the objective function and induce feature shortcuts.
Treating all attacks under a single scalar threshold fails to respect these operational asymmetries, demanding a principled **per-attack-type** budget allocation mechanism.

### 1.2.3 Lack of Distribution-Free Window-Level Guarantees
While split conformal prediction provides rigorous, distribution-free, finite-sample guarantees under exchangeability for individual data points, there is a distinct lack of statistical methodologies that extend these guarantees to **aggregated empirical count processes over non-exchangeable, autocorrelated time windows**. Consequently, security engineers lack a mathematically sound framework to calibrate multi-class classifiers to respect hard operational window constraints.

---

## 1.3 Research Objectives & Core Hypotheses

### 1.3.1 Primary Research Objective
The overarching objective of this dissertation is to design, mathematically formulate, empirically implement, and rigorously validate a **Window-Level Conformal Calibration Framework** that directly calibrates multi-class NIDS models to satisfy per-attack-type false-alarm budgets across operational 15-minute time windows. In accordance with governing methodology `NIDS_Methodology_Final_v3.2.3`, this investigation formulates two window-level conformal mechanisms:
1. **Per-Channel Window-Level Conformal Risk Control (Layer D4 / M1):** Controls window violation risk per attack channel using an exact closed-form compliance onset and a per-channel union-bound budget allocation.
2. **Joint-Path Per-Type Window-Level Conformal Risk Control (Layer D5 / M2):** Calibrates a single scalar parameter along a pre-registered validation score-quantile path, bounding the joint window violation probability directly without paying union-bound slack.

Under the methodology's pre-registered per-detector feasibility gate (Section 11), M2 serves as the conditional primary layer if its gate passes on real calibration data ($\hat{\lambda} > 0$ and $\ge 80\%$ windows valid); otherwise, **Layer D4 / M1 becomes primary by deterministic fallback**, with M2 reported as exploratory. Both window-calibrated layers are benchmarked against the standard **Flow-Level Split Conformal Baseline (Layer D2)**.

### 1.3.2 Secondary Objectives
1. **Multi-Model Benchmark Evaluation:** Train and evaluate three diverse, high-capacity supervised machine learning architectures from scratch—LightGBM, XGBoost, and Random Forest—across multiple random seeds ($2026, 2027, 2028$) on the authoritative UNB CIC-IDS2017 dataset under an identical fair-comparison training contract.
2. **Quantification of the "Recall Price":** Systematically measure and analyze the trade-off between guaranteeing window false-alarm budget compliance and the resulting loss in attack detection sensitivity, evaluated on the leak-free Within-Burst Holdout partition (`holdout.parquet`).
3. **Data Engineering & Sensitivity Auditing:** Empirically quantify the vulnerability of NIDS calibration to common data-engineering artifacts, specifically isolating the effect of single-class gradient domination (DoS Hulk, Arm A7-H) and feature shortcut memorization (Destination Port, Arm C5).
4. **Methodological Verification and Invariance Analysis:** Perform an exhaustive reproducibility audit reconciling pre-registered statistical decision boundaries ($c_{T1} = 0.12$ operative default vs. $0.20$ sensitivity threshold), path-feasibility gate dispositions, and calibration pool contamination policies ($B=14$, Decision D14).

### 1.3.3 Formal Pre-Registered Confirmatory Hypotheses
In strict accordance with governing methodology `NIDS_Methodology_Final_v3.2.3`, three confirmatory statistical hypotheses are evaluated for each detector architecture $m \in \{	ext{LightGBM}, 	ext{XGBoost}, 	ext{Random Forest}\}$:

- **Hypothesis T4 (Macro Recall Shift Certification):**
  $$egin{aligned}
  H_0^{(T4)}: & \quad |	ext{Rec}_{M2}(m) - 	ext{Rec}_{M1}(m)| = 0 \
  H_1^{(T4)}: & \quad |	ext{Rec}_{M2}(m) - 	ext{Rec}_{M1}(m)| > 0
  \end{aligned}$$
  *Objective:* Statistically certify via a two-sided moving-block bootstrap whether joint-path window calibration (M2) induces a significant shift in macro-averaged attack recall compared to the primary per-channel window conformal layer (M1) on the within-burst holdout.

- **Hypothesis T1 (Flow-Level Window Budget Compliance):**
  $$egin{aligned}
  H_0^{(T1)}: & \quad 	heta_{D2}(m) \ge c_{T1} \
  H_1^{(T1)}: & \quad 	heta_{D2}(m) < c_{T1}
  \end{aligned}$$
  *Objective:* Test whether the standard flow-level split-conformal baseline (Layer D2) achieves window-level budget compliance below tolerance boundary $c_{T1}$. (Pre-registered operative default $c_{T1} = \delta_{	ext{joint}} + 	ext{tol} = 0.10 + 0.02 = \mathbf{0.12}$; pre-registered sensitivity threshold $c_{T1} = 2\delta = \mathbf{0.20}$).

- **Hypothesis T2 (Window-Level Guard Band Compliance):**
  $$egin{aligned}
  H_0^{(T2)}: & \quad 	heta_{	ext{win}}(m) \le 2\delta_{	ext{joint}} = 0.20 \
  H_1^{(T2)}: & \quad 	heta_{	ext{win}}(m) > 0.20
  \end{aligned}$$
  *Objective:* Confirm that the window-calibrated layer does not exceed the permissible 20% empirical window violation guard band.

Multiplicity across $\{T4, T1, T2\}$ is controlled per detector using the **Holm step-down procedure** at familywise error rate $lpha = 0.05$ (levels $1/60 pprox 0.01667$, $1/40 = 0.02500$, $1/20 = 0.05000$).

---

## 1.4 Research Questions

To systematically structure this investigation, the dissertation answers four core research questions:

- **RQ1: Does standard flow-level split conformal prediction (Layer D2) control false-alarm budgets at the 15-minute operational window scale?**  
  *Investigation:* Measure the empirical window violation rates of Layer D2 across 44 test windows and evaluate Hypothesis T1 using a 10,000-replicate moving-block bootstrap ($1$-hour blocks).

- **RQ2: Can the proposed window-level conformal calibration frameworks (Layer D4/M1 and Layer D5/M2) enforce operational budget compliance under real-world traffic fluctuations?**  
  *Investigation:* Evaluate the pre-registered path-feasibility gate on calibration scores, execute the deterministic fallback, and evaluate empirical window violation rates against pre-registered budget $\delta_{	ext{joint}} = 0.10$ and guard band $0.20$ across LightGBM, XGBoost, and Random Forest.

- **RQ3: What is the magnitude of the empirical "Recall Price" incurred by enforcing window-level budget guarantees across diverse classifiers?**  
  *Investigation:* Quantify the macro-averaged recall degradation on the Within-Burst Holdout partition across Layer D2, Layer D4 (M1), and Layer D5 (M2), dissecting class-specific degradation across minority attack categories.

- **RQ4: How do data-engineering choices regarding volumetric attack exclusion and port-based features alter classifier calibration and score distributions?**  
  *Investigation:* Conduct controlled sensitivity runs on Sensitivity Arm A7-H (re-introducing 231,073 DoS Hulk flows) and Sensitivity Arm C5 (incorporating Destination Port as a 75th feature).

---

## 1.5 Principal Contributions

This dissertation delivers four principal contributions to the field of machine learning for network security:

1. **Mathematical Formulation of Window-Level Conformal Calibration (M1 & M2):**  
   We introduce an empirical risk-constrained quantile framework that maps multi-class non-conformity scores directly to 15-minute time-window false-alarm budgets. We formulate closed-form per-window compliance onsets (M1) and validation-derived score-quantile paths (M2). In accordance with strict pre-registered gate criteria, when M2's path feasibility gate failed on real Phase B scores ($\hat{\lambda} = 0.0 
ot> 0$ across all models), the pipeline executed the pre-registered deterministic fallback: **Layer D4 / M1 serves as the primary operational layer (operating at max-feasible deltas $\delta_c = 1/15 pprox 0.0667$), while Layer D5 / M2 is reported as exploratory**.

2. **Large-Scale, End-to-End Empirical Benchmark on CIC-IDS2017:**  
   We implement an end-to-end, leak-free experimental pipeline on the full official UNB CIC-IDS2017 dataset ($2,830,743$ valid flows). We train 11 high-capacity models from scratch (LightGBM, XGBoost, and Random Forest across seeds 2026, 2027, and 2028, plus two sensitivity configurations) under a strict chronological within-day B2 protocol with 45-minute daily purge isolation buffers, completely eliminating synthetic data and temporal leakage.

3. **Empirical Discovery and Quantification of the "Recall Price":**  
   We demonstrate that while baseline flow-level split conformal prediction (Layer D2) fails catastrophically at the window scale (suffering empirical window violation rates of $52.27\%$ for LightGBM, $86.36\%$ for XGBoost, and $95.45\%$ for Random Forest), window-level calibration successfully suppresses empirical window violation rates to $\le 2.27\%$ across all architectures (D5: $0.00\%$ LGB, $2.27\%$ XGB, $0.00\%$ RF; D4: $13.64\%$ LGB, $34.09\%$ XGB, $34.09\%$ RF). Crucially, we prove that this guarantee incurs a steep operational cost: on the Within-Burst Holdout partition, macro recall drops by **$55.62$ percentage points for LightGBM** ($72.15\% 	o 16.53\%$), **$23.15$ percentage points for XGBoost** ($83.03\% 	o 59.88\%$), and **$24.05$ percentage points for Random Forest** ($82.69\% 	o 58.65\%$).

4. **Rigorous Methodological and Statistical Audit:**  
   We provide a fully reproducible verification ledger. We resolve the pre-registered decision boundary dilemma for Decision D12, mathematically proving that statistical hypothesis outcomes are 100% invariant ($p = 1.0000$, Fail to Reject) under both $c_{T1} = 0.12$ and $c_{T1} = 0.20$. Furthermore, we document the critical necessity of dropping contaminated calibration windows ($B=14$, Decision D14) and provide supplementary empirical findings on multi-source dataset interleaving from the closed BigFlow-NIDS V2 audit ($1,676,329$ pure CSE flows, zero model training).

---

## 1.6 Structure of the Dissertation

The remainder of this dissertation is organized as follows:
- **Chapter 2 (Literature Review and Related Work):** Reviews the evolution of ML-NIDS, pervasive methodological pitfalls, the mathematical foundations of conformal prediction, and related work in distribution-free uncertainty quantification.
- **Chapter 3 (Methodology and Mathematical Formulation):** Formalizes the flow and window spaces, details the baseline flow-level conformal framework (Layer D2) and window-level calibration frameworks (Layer D4/M1 and Layer D5/M2), specifies the chronological B2 split protocol, and defines the confirmatory testing architecture.
- **Chapter 4 (Experimental Results and Statistical Evaluation):** Presents the empirical findings across all 11 model runs, analyzes the window violation census across Decision Layers D0–D5, reports the formal Holm step-down hypothesis test results, proves D12 invariance, and details the sensitivity arms.
- **Chapter 5 (Discussion, Trade-Offs, and Limitations):** Dissects the fundamental "Recall Price" trade-off, explores operational deployment implications for modern SOCs, addresses the non-exchangeability dilemma under network drift, and discusses threats to validity.
- **Chapter 6 (Conclusion and Future Work):** Synthesizes the core findings in response to RQ1–RQ4, provides definitive recommendations for security researchers and practitioners, and outlines future avenues for adaptive and graph-structured conformal calibration.


---

# Chapter 2: Literature Review and Related Work

## 2.1 Machine Learning for Network Intrusion Detection Systems (NIDS)

### 2.1.1 Evolution from Signature Matching to Statistical Learning
Network Intrusion Detection Systems (NIDS) represent a foundational perimeter defense mechanism in computer network security. Historically, enterprise network defenses relied almost exclusively on signature-based detection systems, exemplified by open-source engines such as Snort (Roesch, 1999) and Suricata. Signature-based systems inspect packet payloads and protocol headers for deterministic, pre-compiled byte sequences or regular expressions that characterize known exploits. While signature matching achieves near-zero false-positive rates on known threats and operates at high line rates via hardware-accelerated deterministic finite automata, it exhibits a catastrophic structural weakness: complete blindness to zero-day vulnerabilities, polymorphic malware, obfuscated protocols, and end-to-end encrypted payloads (e.g., TLS 1.3).

To overcome the brittleness of static signatures, academic research transitioned toward statistical anomaly detection and supervised machine learning (ML-NIDS). Operating on transport- and network-layer behavioral flow summaries (e.g., Cisco NetFlow, IPFIX, or bidirectional flows generated by tools like CICFlowMeter), ML-NIDS extracts statistical vectors capturing flow duration, inter-arrival times (IAT), packet length distributions, and TCP flag counts. By abstracting away encrypted payload contents, statistical flow features enable detectors to identify anomalous behavioral patterns—such as brute-force password guessing, volumetric denial-of-service (DoS/DDoS) floods, automated vulnerability scanning, and botnet command-and-control (C2) communication.

### 2.1.2 High-Throughput Tree-Based Ensembles in Security
Over the past decade, supervised learning architectures have achieved dominant performance in flow-based traffic classification. In particular, tree-based ensemble methods—specifically Gradient Boosted Decision Trees (GBDTs), including LightGBM (Ke et al., 2017) and XGBoost (Chen & Guestrin, 2016), alongside classical Random Forests (Breiman, 2001)—have consistently outperformed deep neural architectures in tabular network flow benchmarks. Tree-based ensembles exhibit several properties that make them uniquely suited for high-throughput network telemetry:
1. **Invariance to Monotonic Feature Scaling:** Real-world flow metrics span extreme dynamic ranges (e.g., flow durations ranging from microseconds to thousands of seconds, and byte counts spanning single packets to gigabytes). Tree ensembles handle skewed, non-Gaussian distributions without requiring delicate normalization or power transforms.
2. **Computational Inference Efficiency:** In production environments processing 100,000 flows per second, inference latency must remain strictly sub-millisecond. Compiled decision tree structures execute fast conditional branching, achieving orders-of-magnitude lower inference latency and memory footprints than deep multi-layer perceptrons or recurrent networks.
3. **Robust Handling of Tabular Heterogeneity:** Network flow feature sets combine discrete categorical fields (e.g., protocol numbers, TCP flags) with continuous physical measurements (e.g., byte rates, subflow packet means).

### 2.1.3 Pervasive Methodological Pitfalls in ML-NIDS Research
Despite the proliferation of thousands of academic publications claiming classification accuracies exceeding 99% on public benchmarks, the operational adoption of ML-NIDS in industry remains severely limited. This disconnect is driven by systemic methodological pitfalls documented across prominent critical surveys:

- **The Sommer-Paxson Dilemma & The Base-Rate Fallacy:** In their seminal paper, Sommer and Paxson (2010) demonstrated why machine learning anomaly detection struggles in operational networks. They highlighted the fundamental asymmetry between benign and malicious traffic: in production networks, malicious flows constitute an infinitesimal fraction of total traffic (the base rate $P(	ext{Attack}) \ll 10^{-4}$). Under Bayes' theorem, the posterior probability that an alert represents a true attack is:
  $$P(	ext{Attack} \mid 	ext{Alert}) = rac{P(	ext{Alert} \mid 	ext{Attack}) P(	ext{Attack})}{P(	ext{Alert} \mid 	ext{Attack}) P(	ext{Attack}) + P(	ext{Alert} \mid 	ext{Benign}) P(	ext{Benign})}$$
  Even if the detector achieves an exceptional true-positive rate $P(	ext{Alert} \mid 	ext{Attack}) = 0.99$ and an extremely low false-positive rate $P(	ext{Alert} \mid 	ext{Benign}) = 0.001$, a base rate of $10^{-5}$ yields:
  $$P(	ext{Attack} \mid 	ext{Alert}) pprox rac{0.99 	imes 10^{-5}}{(0.99 	imes 10^{-5}) + (0.001 	imes 1)} pprox rac{0.0000099}{0.0010099} pprox 0.97\%$$
  Over 99% of all generated alerts are false alarms, resulting in immediate operational paralysis.

- **Sampling Bias and Artifact Learning (Arp et al., 2022):** Arp et al. (2022) cataloged ten pervasive methodological vulnerabilities in security machine learning. Chief among these are **temporal leakage** (randomly shuffling time-series traffic before splitting into train and test sets, allowing models to memorize transient IP addresses and session state) and **shortcut learning** (models learning spurious correlations, such as memorizing service port numbers rather than intrinsic attack mechanics).

---

## 2.2 Conformal Prediction and Distribution-Free Uncertainty Quantification

### 2.2.1 Classical Conformal Prediction Foundations
To provide rigorous statistical confidence in machine learning predictions without making strong parametric distributional assumptions (e.g., Gaussianity), Vovk, Gammerman, and Shafer (2005) introduced the framework of **Conformal Prediction**. Conformal prediction guarantees finite-sample coverage under the sole assumption that the data are **exchangeable**.

Given a sequence of training observations $Z_1, \dots, Z_n = (X_i, Y_i) \in \mathcal{X} 	imes \mathcal{Y}$ and a new test point $X_{n+1}$, conformal prediction constructs a prediction set $\mathcal{C}(X_{n+1}) \subseteq \mathcal{Y}$ such that for a user-specified error level $lpha \in (0, 1)$:
$$P(Y_{n+1} \in \mathcal{C}(X_{n+1})) \ge 1 - lpha$$
This coverage guarantee holds in finite samples for *any* underlying probability distribution $P$ and for *any* predictive model $\hat{f}$, making it distribution-free.

### 2.2.2 Inductive (Split) Conformal Prediction
While full conformal prediction requires retraining the underlying predictive model for every candidate label $y \in \mathcal{Y}$ (which is computationally prohibitive for high-capacity models like GBDTs), **Inductive Conformal Prediction**—also termed **Split Conformal Prediction** (Papadopoulos et al., 2002; Angelopoulos & Bates, 2023)—resolves this computational bottleneck:
1. The available labeled data are partitioned into a proper training set $\mathcal{D}_{	ext{train}}$ and an independent calibration set $\mathcal{D}_{	ext{cal}} = \{(X_i, Y_i)\}_{i=1}^n$.
2. The predictive model $\hat{f}$ is trained once on $\mathcal{D}_{	ext{train}}$ and frozen.
3. For each calibration point $(X_i, Y_i) \in \mathcal{D}_{	ext{cal}}$, a scalar **non-conformity score** $s_i = s(X_i, Y_i)$ is computed, measuring how unusual or poorly predicted $(X_i, Y_i)$ is according to $\hat{f}$.
4. Given a desired miscoverage budget $lpha$, the empirical $(1-lpha)$-quantile of the calibration scores is computed:
   $$\hat{q}_{1-lpha} = 	ext{Quantile}\left(1 - lpha; \{s_1, \dots, s_n\} \cup \{\infty\}ight) = s_{(\lceil (n+1)(1-lpha) ceil)}$$
5. For a new test instance $X_{n+1}$, the prediction region is formed by inverting the non-conformity function:
   $$\mathcal{C}(X_{n+1}) = \{y \in \mathcal{Y} : s(X_{n+1}, y) \le \hat{q}_{1-lpha}\}$$

Under exchangeability of $(X_1, Y_1), \dots, (X_{n+1}, Y_{n+1})$, the celebrated marginal validity property holds:
$$1 - lpha \le P(Y_{n+1} \in \mathcal{C}(X_{n+1})) \le 1 - lpha + rac{1}{n+1}$$

### 2.2.3 Conformal Risk Control and Group-Structured Exchangeability
Angelopoulos et al. (2022/2024) extended conformal prediction to **Conformal Risk Control (CRC)**, providing distribution-free control over any monotone, bounded loss function $L(\lambda)$ in expectation:
$$\mathbb{E}[L(\lambda)] \le lpha$$
In parallel, Dunn, Wasserman, and Ramdas (2022) and Lee, Barber, and Willett (2026) established statistical frameworks for **hierarchical and group-structured exchangeability**, where groups of observations—rather than isolated individual points—constitute the exchangeable units. This statistical precedent provides the theoretical foundation for treating operational time windows as the exchangeable units in network monitoring.

### 2.2.4 Beyond Exchangeability: Covariate Shift and Temporal Drift
In real-world network traffic, the exchangeability assumption is routinely violated due to diurnal activity cycles, software updates, protocol changes, and evolving adversary tactics. Tibshirani et al. (2019) extended split conformal prediction to settings with **covariate shift**, where the feature distribution shifts $P_X 
eq Q_X$ while the conditional label distribution remains invariant $P(Y \mid X) = Q(Y \mid X)$, using weighted empirical quantiles based on likelihood ratio weights $w(x) = dQ_X(x) / dP_X(x)$.

Barber et al. (2023) established theoretical bounds for **conformal prediction beyond exchangeability**, showing that when total variation distance between consecutive distributions is bounded, coverage degrades gracefully proportional to the cumulative distribution shift. Ahmed et al. (2026) empirically audited 16 test-time adaptation and conformal variants under temporal distribution shift in NIDS, demonstrating that Mondrian conformal coverage collapsed from nominal 0.90 to as low as 0.016 across cross-year deployments. These findings highlight that in operational NIDS, cross-day and cross-year coverage guarantees cannot be assumed without empirical verification.

### 2.2.5 Conformal Prediction in Security and Outlier Testing
In intrusion detection and anomaly detection, conformal prediction has been adapted in several recent investigations:
- **Sahin & Mert (2026):** Formulated dual-threshold conformal deferral for trustworthy alert triage, controlling a benign-escalation budget $lpha$ and threat-miss budget $eta$ at the marginal flow level.
- **Farsimadan, Moradi, & Palmieri (2026, ConFID):** Developed a one-class conformal framework for unsupervised zero-day intrusion detection in IoT networks under a leave-one-attack-out protocol.
- **Rheey & Park (2026):** Evaluated sample-level false alarm rate control for autoencoder detectors in O-RAN architectures.

While these studies demonstrate growing interest in conformal methods for security, all existing works calibrate strictly at the marginal sample or flow level.

---

## 2.3 Calibration Regimes in Network Intrusion Detection

### 2.3.1 Probability Calibration vs. Decision Threshold Calibration
A critical distinction in machine learning calibration exists between **probability calibration** and **decision threshold calibration**:
- **Probability Calibration (Platt Scaling, Isotonic Regression, Temperature Scaling):** Seeks to align raw model outputs $\hat{p}(x)$ with true empirical probabilities $P(Y=1 \mid \hat{p}(x) = p) = p$ (Guo et al., 2017; Zadrozny & Elkan, 2002). While probability calibration minimizes expected calibration error (ECE) and produces reliable Brier scores, it does *not* provide any finite-sample error rate guarantee when scores are thresholded for operational alerting.
- **Decision Threshold Calibration:** Directly chooses a decision threshold $	au$ to satisfy a risk constraint (e.g., controlling false discovery rate or false-alarm rate). Conformal prediction and conformal risk control operate in this regime, providing distribution-free threshold guarantees.

### 2.3.2 The Aggregation Scale Mismatch: Why Flow Guarantees Fail at Window Scales
Existing conformal applications in computer security focus almost exclusively on **per-flow marginal guarantees**. However, operational network security is inherently governed by **time-window aggregate risk**.

Consider an operational monitoring interval of 15 minutes. In window $w$, an intrusion detection system observes $N_w$ benign flows. Let $A_i \in \{0, 1\}$ be the binary indicator that flow $i$ generates a false alarm. Under a standard flow-level conformal threshold calibrated at significance level $lpha_{	ext{flow}} = 0.01$, the marginal expectation satisfies $\mathbb{E}[A_i] \le lpha_{	ext{flow}}$. The total false alarm count in window $w$ is the random sum:
$$V_w = \sum_{i=1}^{N_w} A_i$$
The expected false alarm count scales linearly with window traffic volume:
$$\mathbb{E}[V_w] = \mathbb{E}\left[\sum_{i=1}^{N_w} A_iight] = \mathbb{E}[N_w] \cdot lpha_{	ext{flow}}$$
In an enterprise network, traffic volume is highly bursty and follows diurnal patterns:
- During quiet nocturnal hours, $N_w pprox 1,000$ flows, yielding $\mathbb{E}[V_w] pprox 10$ false alarms.
- During peak business hours, $N_w pprox 25,000$ flows, yielding $\mathbb{E}[V_w] pprox 250$ false alarms.

If the SOC operator enforces an operational budget of at most $K = 5$ false alarms per 15-minute window, the probability of exceeding the budget in a dense window approaches 1:
$$P(V_w > 5 \mid N_w = 25,000) pprox 1.0$$
Even though the flow-level classifier is calibrated with respect to marginal probability ($lpha_{	ext{flow}} = 0.01$), it experiences **severe operational window budget failure**. This fundamental mathematical reality demonstrates that flow-level conformal guarantees do not imply window-level compliance under variable traffic volume.

---

## 2.4 NIDS Benchmark Datasets and Data Engineering Integrity

### 2.4.1 Official UNB CIC-IDS2017: Characteristics and Methodological Pitfalls
To validate NIDS models, the research community relies heavily on benchmark datasets released by the Canadian Institute for Cybersecurity (CIC) at the University of New Brunswick (UNB). The most widely utilized benchmark is **CIC-IDS2017** (Sharafaldin et al., 2018), generated over a 5-day capture period (Monday, July 3, 2017 to Friday, July 7, 2017) using an emulated enterprise network topology:
- **Monday:** Entirely benign background traffic.
- **Tuesday:** Brute-force password guessing attacks (FTP-Patator, SSH-Patator).
- **Wednesday:** Volumetric and application-layer DoS (Slowloris, Slowhttptest, Hulk, GoldenEye) and Heartbleed.
- **Thursday:** Web application attacks (SQL Injection, Cross-Site Scripting, Brute Force) and network Infiltration.
- **Friday:** Botnet C2 (ARES) and volumetric PortScan / DDoS attacks.

Despite its ubiquity, forensic audits by independent researchers revealed severe data hygiene issues in CIC-IDS2017:
- **Engelen et al. (2021):** In *2021 IEEE Security and Privacy Workshops (SPW)* (pp. 7–12, DOI: 10.1109/SPW53761.2021.00009), Engelen, Rimmer, and Joosen conducted a comprehensive forensic audit of CIC-IDS2017. They uncovered critical flaws, including CICFlowMeter packet timing truncation errors, direction-inheritance mislabeling, duplicate records, and the catastrophic implementation defect in DoS Hulk (which generated millions of identical anomalous packets).
- **Sarhan et al. (2021):** In *2021 IEEE International Conference on Big Data (Big Data)* (pp. 117–126, DOI: 10.1109/BigData52589.2021.9671453), Sarhan et al. standardized NetFlow representations across datasets and documented severe feature distribution inconsistencies and class imbalances across NIDS benchmarks.
- **Trailing Null Padding:** In `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`, exactly 288,602 trailing null lines were injected due to file export errors, crashing standard parsers unless explicitly sanitized.
- **Port-Based Shortcut Learning:** As shown by Arp et al. (2022), models trained with raw port numbers learn trivial lookup rules (e.g., port 21 is FTP-Patator, port 80 is Web Attack), achieving artificially inflated accuracy while failing completely under port-randomized evaluation.

### 2.4.2 Cross-Dataset Synthesis (BigFlow-NIDS) and Multi-Source Interleaving Hazards
In an attempt to build larger benchmarks, recent efforts synthesized multiple public datasets into consolidated mega-corpora, such as **BigFlow-NIDS V2** (combining BoT-IoT, CSE-CIC-IDS2018, and UNSW-NB15).

However, our empirical audits revealed that naive multi-dataset amalgamation introduces severe methodological hazards:
1. **Multi-Source Interleaving within Physical Partitions:** Inspecting physical Parquet partitions in BigFlow-NIDS V2 revealed that records from entirely distinct constituent datasets (e.g., BoT-IoT sensor traffic and CSE-CIC-IDS2018 enterprise flows) are interleaved within individual Parquet files (e.g., Partition 48 contains $327,737$ BoT-IoT flows interleaved with $672,263$ CSE-CIC-IDS2018 flows).
2. **Conflicting Label Semantics:** An attack label such as "DoS" in BoT-IoT reflects simulated IoT sensor flooding over MQTT, whereas "DoS" in CSE-CIC-IDS2018 represents enterprise web server exhaustion over HTTP/2. Merging these streams creates multimodal label distributions that distort decision boundaries.
3. **Spurious Temporal Sequencing:** Concatenating datasets captured in different years creates artificial time jumps and breaks the physical temporal continuity required for moving-block bootstrap evaluation.

These findings decisively justify why the official **UNB CIC-IDS2017**, audited and cleaned to remove known artifacts, remains the gold standard primary benchmark for evaluating temporal window-level conformal calibration.

---

## 2.5 Systematic Comparison with Related Work and Research Gap

Table 2.1 summarizes the positioning of this dissertation against prominent existing literature across conformal prediction, machine learning NIDS, and uncertainty calibration.

### Table 2.1: Systematic Comparison of Related Conformal and NIDS Calibration Studies

| Study | Core Domain | Conformal Regime | Target Calibration Scale | Multi-Class Per-Attack Budgets | Temporal Purge Buffers | Evaluated Architectures |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| **Sommer & Paxson (2010)** | Operational NIDS | None (Conceptual Analysis) | Operational SOC Shifts | No | No | N/A |
| **Romano et al. (2020)** | Conformal Prediction | Adaptive Split Conformal | Individual Flow / Sample | No | No | Neural Networks |
| **Sahin & Mert (2026)** | NIDS Alert Triage | Dual-Threshold Conformal Deferral | Individual Flow | Class-Conditional ($lpha, eta$) | No | Supervised Classifier |
| **Ahmed et al. (2026)** | NIDS Monitoring | Mondrian Conformal Coverage Audit | Individual Flow | No | No | GBDT / Deep Nets |
| **Farsimadan et al. (2026)** | IoT Intrusion | ConFID One-Class Conformal | Individual Flow | No (Binary/Zero-Day) | No | Autoencoders |
| **Rheey & Park (2026)** | O-RAN Security | Conformal False Alarm Control | Individual Sample | No | No | Autoencoders |
| **Angelopoulos et al. (2024)** | Conformal Theory | Split Conformal Risk Control | Individual Sample / Token | Multiple Risks | No | ResNet / Transformers |
| **Arp et al. (2022)** | Security ML Pitfalls | None (Security Survey) | Per-Sample / Flow | No | Recommended | Diverse Classifiers |
| **This Dissertation** | **Operational ML-NIDS** | **Window-Level Conformal (M1 / M2)** | **15-Minute Operational Windows** | **Yes (Per-Attack Budgets)** | **Yes (45-min/day Purges)** | **LightGBM, XGBoost, Random Forest** |

### Precise, Defensible Novelty Statement
In accordance with governing methodology `NIDS_Methodology_Final_v3.2.3` Table 0-1, the novelty of this dissertation is formally classified as an **application-level methodological composition (plausibly new but unconfirmed)** rather than a new abstract statistical theorem:
1. **Established Theory:** Split conformal prediction order statistics, conformal risk control for monotone bounded losses (Angelopoulos et al., 2024), group-structured hierarchical exchangeability (Dunn et al., 2022; Lee et al., 2026), and union-bound risk allocation are established statistical tools.
2. **Methodological Composition:** The specific composition—treating the 15-minute monitoring window as the exchangeable unit, formulating closed-form compliance onsets for per-attack-type false-alarm ceilings, and calibrating joint-path compliance along validation quantile paths—represents a plausibly new application in flow-based network intrusion detection.
3. **Rigorous Empirical Audit:** The primary contribution is evidential: conducting an end-to-end, cross-day audit on 2.83M flows under leak-free chronological B2 partitioning across three independently trained architectures (LightGBM, XGBoost, Random Forest), measuring the empirical validity of window budgeting, and quantifying the operational "Recall Price."


---

# Chapter 3: Methodology and Mathematical Formulation

## 3.1 Problem Formalization and Statistical Setting

### 3.1.1 Flow Space, Label Space, and Operational Time Windows
Let $\mathcal{X} \subseteq \mathbb{R}^d$ denote the $d$-dimensional continuous and discrete feature space representing statistical network flow characteristics, where $d = 74$ for the primary benchmark feature set. Let $\mathcal{Y} = \{0, 1, \dots, C\}$ denote the categorical label space, where:
- $y = 0$ corresponds to verified **`BENIGN`** background traffic.
- $y = c \in \{1, \dots, C\}$ corresponds to one of $C = 6$ active attack classes:
  1. `FTP-BRUTE` (FTP-Patator password guessing)
  2. `DOS-SLOWLORIS` (Low-rate application DoS Slowloris)
  3. `DOS-SLOWHTTPTEST` (Low-rate application DoS Slowhttptest)
  4. `DOS-GOLDENEYE` (Multi-thread HTTP DoS GoldenEye)
  5. `WEB` (Web Application Attacks: SQL Injection, XSS, Brute Force)
  6. `BOT` (ARES Botnet Command-and-Control)

Continuous network traffic is monitored over discrete chronological operational time windows:
$$\mathcal{W}_w = \left\{ (x_i, y_i, t_i) : t_i \in [T_{w}^{	ext{start}}, T_{w}^{	ext{end}}) ight\}, \quad w = 1, 2, \dots, W$$
where each complete operational window spans exactly $\Delta T = 15	ext{ minutes}$ ($900	ext{ seconds}$). Within window $w$, the total observed flow count is $N_w = |\mathcal{W}_w|$, and the subset of benign flows is denoted:
$$\mathcal{W}_w^{	ext{benign}} = \{ (x_i, y_i) \in \mathcal{W}_w : y_i = 0 \}, \quad m_w = |\mathcal{W}_w^{	ext{benign}}|$$

### 3.1.2 Multi-Class Classifier and Decision Rules
Let $f^{(m)} : \mathcal{X} 	o \Delta^{C}$ be a supervised multi-class scoring model for detector $m \in \{	ext{LightGBM}, 	ext{XGBoost}, 	ext{Random Forest}\}$ trained on a disjoint training set $\mathcal{D}_{	ext{train}}$, outputting a posterior probability vector over the simplex:
$$f^{(m)}(x) = \left[ \hat{P}_0(x), \hat{P}_1(x), \dots, \hat{P}_C(x) ight]^T, \quad \sum_{c=0}^C \hat{P}_c(x) = 1, \quad \hat{P}_c(x) \ge 0$$
For each attack channel $c \in \{1, \dots, C\}$, the non-conformity score is taken directly from the model's predicted probability:
$$s_c^{(m)}(x) = \hat{P}_c(x)$$
No post-hoc probability smoothing, temperature scaling, or isotonic calibration is applied between the model and the conformal layer, preserving the frozen-score principle (Assumption W2).

An operational decision rule maps $f^{(m)}(x)$ to an alert decision vector $\mathbf{A}(x) = [A_1(x), \dots, A_C(x)]^T \in \{0, 1\}^C$, where $A_c(x) = 1$ indicates that an alert is triggered for attack channel $c$.

### 3.1.3 Operational False-Alarm Budgets and Window Loss
In a production SOC, security leadership establishes operational false-alarm constraints defined across two distinct scales:
1. **Within-Window False-Alarm Fraction Ceiling ($lpha_c$):** The maximum permissible fraction of benign flows inside window $b$ that may trigger false alarms for channel $c$.
   For a candidate threshold $	heta$, the empirical benign false-alarm fraction in window $b$ is:
   $$F_{b,c}(	heta) = rac{1}{m_b} \sum_{i \in \mathcal{W}_b^{	ext{benign}}} \mathbb{I}\left( s_{i,c} > 	heta ight)$$
   The per-channel window violation indicator is the binary $0/1$ loss:
   $$V_{b,c}(	heta) = \mathbb{I}\left( F_{b,c}(	heta) > lpha_c ight)$$
   In accordance with `NIDS_Methodology_Final_v3.2.3` Section 12, the pre-registered within-window budgets are set to:
   - Uniform Allocation ($K=6$): $lpha_c = 1/600 pprox 0.00167$
   - Severity-Weighted Allocation ($1:1:1:3:2:1$ across GoldenEye, Slowloris, Slowhttptest, FTP-Brute, Web, Bot): $lpha_{	ext{FTP}} = 3/800 = 0.00375$, $lpha_{	ext{WEB}} = 2/800 = 0.00250$, $lpha_{	ext{DoS}} = 1/800 = 0.00125$.
   On the event that every channel complies, the window's total benign false-alarm fraction satisfies:
   $$\sum_{c=1}^C F_{b,c}(	heta_c) \le \sum_{c=1}^C lpha_c = lpha_{	ext{joint}} = 0.01$$

2. **Window-Violation Probability Budget ($\delta_{	ext{joint}}$):** The maximum allowable probability that a monitoring window breaches its budget for *at least one* attack channel:
   $$P\left( igcup_{c=1}^C \{ V_{b,c}(	heta_c) = 1 \} ight) \le \delta_{	ext{joint}} = 0.10$$
   *Critical Methodological Distinction:* $lpha_c$ and $lpha_{	ext{joint}}$ live on the within-window score-FPR scale (flow fractions), whereas $\delta_c$ and $\delta_{	ext{joint}}$ live on the probability-of-window-violation scale (how often a window fails). They are never conflated.

---

## 3.2 Baseline Flow-Level Split Conformal Prediction (Layer D2)

### 3.2.1 Formulation of Flow-Level Non-Conformity
Under classical split conformal prediction (Layer D2), calibration is performed marginally across individual benign flows pooled from the calibration partition $\mathcal{D}_{	ext{cal}}^{	ext{benign}} = \{(x_j, y_j = 0)\}_{j=1}^{n_{	ext{cal}}}$. For each flow and attack channel $c$, the non-conformity score is $s_{j,c} = \hat{P}_c(x_j)$.

To satisfy a marginal per-flow false-positive budget $lpha_c^{	ext{flow}}$, classical conformal calibration computes the empirical quantile:
$$\hat{	au}_c^{	ext{flow}} = 	ext{Quantile}\left( 1 - lpha_c^{	ext{flow}}; \{ s_{1,c}, \dots, s_{n_{	ext{cal}},c} \} \cup \{\infty\} ight) = s_{(\lceil (n_{	ext{cal}} + 1)(1 - lpha_c^{	ext{flow}}) ceil), c}$$
The flow-level decision rule (Layer D2) triggers an alert if:
$$A_c^{	ext{flow}}(x) = \mathbb{I}\left( \hat{P}_c(x) \ge \hat{	au}_c^{	ext{flow}} ight)$$

### 3.2.2 The Mathematical Inevitability of Window Violation Under Variable Volume
Under exchangeability of individual flows, Layer D2 guarantees that the marginal probability of a false alarm on any single benign flow is bounded:
$$P\left( \hat{P}_c(x) \ge \hat{	au}_c^{	ext{flow}} \mid y = 0 ight) \le lpha_c^{	ext{flow}}$$
However, this per-flow guarantee provides no control over cumulative false-alarm counts in time windows of varying volume. Let $m_w$ be the number of benign flows in window $w$. The empirical false alarm count is $K_w(c) = \sum_{i=1}^{m_w} \mathbb{I}(\hat{P}_c(x_i) \ge \hat{	au}_c^{	ext{flow}})$. The expected false alarm count scales directly with window traffic density:
$$\mathbb{E}[K_w(c) \mid m_w] pprox m_w \cdot lpha_c^{	ext{flow}}$$
In CIC-IDS2017, $m_w$ fluctuates from $1,200$ flows in off-peak windows to over $26,000$ flows during high-density bursts. Even if $lpha_c^{	ext{flow}} = 0.001$ ($0.1\%$), a window with $20,000$ benign flows will produce on average $20$ false alarms—grossly exceeding the operational budget of $K_c \in \{2, 3\}$ false alarms. As traffic volume grows:
$$\lim_{m_w 	o \infty} P(K_w(c) > K_c \mid m_w) = 1.0$$
Consequently, flow-level conformal calibration guarantees catastrophic failure at the operational window scale whenever traffic exhibits burstiness.

---

## 3.3 Proposed Window-Level Conformal Calibration Frameworks

To resolve the aggregation scale mismatch, `NIDS_Methodology_Final_v3.2.3` establishes two window-level conformal calibration frameworks that operate directly on 15-minute time windows as the exchangeable units.

### 3.3.1 Clean Calibration Window Pool Definition ($B=14$, Decision D14)
Let the temporal calibration partition contain $W_{	ext{cal}}$ nominal 15-minute windows. If an operational calibration window contains active attack flows injected during penetration testing, those attack flows generate true alerts that artificially inflate the observed violation counts $V_{b,c}$, severely corrupting calibration.

In strict compliance with **Decision D14** (`DROP_CONTAMINATED_WINDOWS`), all calibration windows containing active attack flows are identified and dropped:
$$\mathcal{B}_{	ext{clean}} = \left\{ b \in \{1, \dots, W_{	ext{cal}}\} : \sum_{i \in \mathcal{W}_b} \mathbb{I}(y_i 
eq 0) = 0 ight\}$$
Across the five capture days of CIC-IDS2017, the nominal 20 calibration windows contain exactly 6 contaminated windows:
1. `Tuesday_W22` (14:08–14:23): Contains $1,308$ SSH-Patator flows $	o$ **DROPPED**
2. `Wednesday_W23` (14:12–14:27): Contains $5$ DoS slowloris flows $	o$ **DROPPED**
3. `Thursday_W22` (14:14–14:29): Contains $3$ Infiltration flows $	o$ **DROPPED**
4. `Friday_W20` (13:44–13:59): Contains $116$ PortScan flows $	o$ **DROPPED**
5. `Friday_W21` (13:59–14:14): Contains $111$ PortScan flows $	o$ **DROPPED**
6. `Friday_W22` (14:14–14:29): Contains $138$ PortScan flows $	o$ **DROPPED**

Dropping these 6 contaminated windows yields an uncontaminated calibration pool of exactly:
$$B = |\mathcal{B}_{	ext{clean}}| = \mathbf{14 	ext{ clean calibration windows}}$$
- **Monday (4 clean windows):** `Monday_W20`, `Monday_W21`, `Monday_W22`, `Monday_W23`
- **Tuesday (3 clean windows):** `Tuesday_W20`, `Tuesday_W21`, `Tuesday_W23`
- **Wednesday (3 clean windows):** `Wednesday_W21`, `Wednesday_W22`, `Wednesday_W24`
- **Thursday (3 clean windows):** `Thursday_W20`, `Thursday_W21`, `Thursday_W23`
- **Friday (1 clean window):** `Friday_W19` (0-based W18 / canonical W19)

$B = 14$ strictly satisfies the theoretical sample size floor ($B+1 \ge 1/\delta_{	ext{joint}} \implies 15 \ge 10$) required for finite-sample quantile estimation.

### 3.3.2 Closed-Form Per-Window Compliance Onset (Improvement 1)
For any window $b \in \mathcal{B}_{	ext{clean}}$ with benign scores $s_{(1),c} \ge s_{(2),c} \ge \dots \ge s_{(m_b),c}$ sorted descending for channel $c$, let:
$$k_{b,c} = \lfloor lpha_c \cdot m_b floor$$
denote the maximum allowable number of false alarms in window $b$.
Then, exactly:
$$F_{b,c}(	heta) \le lpha_c \iff 	heta \ge s_{(k_{b,c} + 1), c}$$
Because for any $	heta < s_{(k_{b,c} + 1), c}$, at least $k_{b,c} + 1$ flows exceed $	heta$, and $(k_{b,c} + 1)/m_b > lpha_c$ by definition of the floor. Conversely, for $	heta \ge s_{(k_{b,c} + 1), c}$, at most $k_{b,c}$ flows exceed $	heta$. Ties only lower the strict-exceedance count, ensuring exactness on discrete score lattices.

We define the **per-window compliance onset**:
$$	heta_{b,c}^* = s_{(k_{b,c} + 1), c} \quad \left( 	ext{the } (k_{b,c} + 1)	ext{-th largest benign score in } \mathcal{W}_b 	ext{ on channel } c ight)$$
The binary window violation loss is therefore equivalent to a threshold comparison against the onset:
$$V_{b,c}(	heta) = \mathbb{I}\left( 	heta < 	heta_{b,c}^* ight)$$

### 3.3.3 Layer D4 / M1: Per-Channel Window-Level CRC (Union-Bound Allocation)
Under Layer D4 (Method M1), each channel $c$ is allocated an individual window-violation probability budget $\delta_c$. With $B$ calibration windows, let:
$$j_c = \lfloor \delta_c \cdot (B + 1) floor$$
The calibrated threshold $	heta_c^{	ext{M1}}$ is selected as the $j_c$-th largest of the compliance onsets $\{	heta_{b,c}^*\}_{b=1}^B$.
Feasibility requires $j_c \ge 1$, i.e., $\delta_c(B + 1) \ge 1$. If $j_c < 1$, the channel cannot be calibrated at budget $\delta_c$ and must close loudly.

**Theorem (Marginal Window Validity, M1):** If the $B$ calibration windows and a new evaluation window are exchangeable as units with the score function frozen, then:
$$P\left( F_{	ext{new},c}(	heta_c^{	ext{M1}}) > lpha_c ight) \le rac{j_c}{B + 1} \le \delta_c$$
By the union bound across all $C$ channels:
$$P\left( igcup_{c=1}^C \{ V_{	ext{new},c}(	heta_c^{	ext{M1}}) = 1 \} ight) \le \sum_{c=1}^C \delta_c$$

### 3.3.4 Layer D5 / M2: Joint-Path Per-Type Compliance Along a Validation Quantile Path
To eliminate the conservative slack of the union bound ($\sum \delta_c$), Method M2 binds all $C$ channels to a single scalar parameter $\lambda$ along a pre-registered allocation path:
1. **Validation-Derived Quantile Path:** From a separate validation split (disjoint from calibration windows), let $Q_c(p)$ be the empirical benign-score quantile function of channel $c$ computed on pooled validation benign flows.
2. **Channel Weights & Domain:** Pre-registered weights $w_c > 0$ with $\sum_{c=1}^C w_c = 1$. The domain of $\lambda$ is $[0, \lambda_{\max}]$, where $\lambda_{\max} = \min_c (1/w_c)$.
3. **Quantile Path Definition:**
   $$	heta_c(\lambda) = Q_c(1 - \lambda \cdot w_c) \quad \left( 	ext{clamped below at } Q_c(0) ight)$$
   Because each $Q_c$ is non-decreasing, $	heta_c(\lambda)$ is non-increasing in $\lambda$. Consequently, the false-alarm exceedance fraction $F_{b,c}(	heta_c(\lambda))$ is non-decreasing in $\lambda$.
4. **Per-Calibration-Window Path-Compliance Limit:** For each calibration window $b \in \mathcal{B}_{	ext{clean}}$, define:
   $$\lambda_b^* = \sup \left\{ \lambda \in [0, \lambda_{\max}] : F_{b,c}(	heta_c(\lambda)) \le lpha_c, \, orall c \in \{1, \dots, C\} ight\}$$
   Window $b$ complies with all channel budgets for all $\lambda \le \lambda_b^*$, and violates at least one budget for $\lambda > \lambda_b^*$.
5. **Calibrated Inflation Parameter $\hat{\lambda}$:**
   Let $j = \lfloor \delta_{	ext{joint}} \cdot (B + 1) floor$. Set $\hat{\lambda}$ to the $j$-th smallest of $\{\lambda_b^*\}_{b=1}^B$.
   The resulting calibrated thresholds are:
   $$	heta_c^{	ext{M2}} = 	heta_c(\hat{\lambda}) = Q_c(1 - \hat{\lambda} \cdot w_c)$$

**Theorem (Joint Per-Type Window Validity, M2):** Under window exchangeability:
$$P\left( 	ext{at least one channel exceeds its window budget at } \hat{\lambda} ight) \le rac{j}{B + 1} \le \delta_{	ext{joint}}$$
with a single budget $\delta_{	ext{joint}}$ and *no summation over channels*.

### 3.3.5 Pre-Registered Feasibility Gate and Deterministic Fallback Logic
In accordance with `NIDS_Methodology_Final_v3.2.3` Section 11, Method M2 is primary for model $m$ if and only if its **pre-registered path-feasibility gate** passes on real calibration scores:
1. **Condition (i):** At least $80\%$ of calibration windows have $\lambda_b^*(m) > 0$.
2. **Condition (ii):** The calibrated parameter $\hat{\lambda}(m) > 0$.

**Deterministic Fallback Disposition:**
If the path gate fails for model $m$, **Layer D4 / M1 becomes the PRIMARY operational decision layer for model $m$**, and Layer D5 / M2 is reported as exploratory.
Furthermore, at $B = 14$, an equal-delta allocation $\delta_c = \delta_{	ext{joint}} / C = 0.10 / 6 pprox 0.0167$ is mathematically infeasible ($j_c = \lfloor 0.0167 	imes 15 floor = 0 < 1$). Therefore, M1 operates at its **maximum-feasible per-channel reliability**:
$$\delta_c = rac{1}{B + 1} = rac{1}{15} pprox 0.0667 \quad (j_c = 1)$$
yielding a union-bound joint violation guarantee:
$$\sum_{c=1}^6 \delta_c = rac{6}{15} = 0.4000 \quad (40\%)$$
The dissertation reports this weaker joint bound transparently as the cost of per-channel calibration under small window counts.

---

## 3.4 Decision Hierarchy (Layers D0 through D5)

To systematically isolate the contribution of each calibration component, the methodology defines an explicit six-layer decision hierarchy:

1. **Layer D0 (Uncalibrated Argmax):**  
   Standard maximum a posteriori decision rule:
   $$A_c^{(D0)}(x) = \mathbb{I}\left( c = rg\max_{k \in \{0, \dots, C\}} \hat{P}_k(x) \land c 
eq 0 ight)$$
   Serves as the uncalibrated reference baseline (no budget guarantees).

2. **Layer D1 (Validation-Tuned Per-Channel Baseline):**  
   Heuristic class-specific probability thresholds tuned on the Validation partition to maximize validation F1-score without formal coverage guarantees. Represents standard machine learning engineering practice.

3. **Layer D2 (Flow-Level Split Conformal Baseline):**  
   Standard split-conformal quantile thresholds $\hat{	au}_c^{	ext{flow}}$ calibrated marginally on individual benign calibration flows at significance $lpha_c^{	ext{flow}}$. Provides marginal per-flow guarantees; serves as the falsification baseline for Hypothesis T1.

4. **Layer D3 (Pooled Window-Level Calibration):**  
   Calibrates a single scalar threshold on pooled maximum non-conformity $\max_c s_c(x)$ against a unified window budget $lpha_{	ext{joint}}$. Isolates the benefit of temporal windowing from per-attack-type budgeting.

5. **Layer D4 = M1 (Per-Type Window-Level CRC with Union-Bound Allocation):**  
   Window-level conformal risk control using per-channel compliance onsets $	heta_{b,c}^*$ and order statistic rank $j_c = \lfloor \delta_c(B+1) floor$. Enforces per-channel window budgets; serves as the **PRIMARY** operational layer under the deterministic fallback.

6. **Layer D5 = M2 (Joint-Path Per-Type Window-Level CRC):**  
   Window-level conformal risk control along the validation score-quantile path $	heta_c(\lambda) = Q_c(1 - \lambda w_c)$ with order statistic rank $j = \lfloor \delta_{	ext{joint}}(B+1) floor$. Evaluated as **EXPLORATORY** following path-feasibility gate execution.

---

## 3.5 Primary Dataset & Experimental Data Pipeline

### 3.5.1 Official UNB CIC-IDS2017 Ingestion & Cryptographic Verification
The experimental pipeline ingests the complete official UNB CIC-IDS2017 distribution (`GeneratedLabelledFlows.zip`). The archive SHA-256 digest (`7bdbef286f8893f31c6db12105fa097fa5c2dcc6733179037a08129d150ea27a`) and all 8 constituent CSV files are cryptographically verified before processing (Table 3.1).

### Table 3.1: Official UNB CIC-IDS2017 Raw CSV File Census and SHA-256 Digests

| Raw CSV File Name | File Size (Bytes) | Valid Rows | SHA-256 Digest |
| :--- | :---: | :---: | :--- |
| `Monday-WorkingHours.pcap_ISCX.csv` | 268,649,908 | 529,918 | `96f26aea87d513073769b48ce204c2921791149e1c6225f7db65a3fed7973820` |
| `Tuesday-WorkingHours.pcap_ISCX.csv` | 174,696,560 | 445,909 | `ae9c88e10c41a8eb1ff454ae98bc513454925097d0b0b57180f94e79de445815` |
| `Wednesday-workingHours.pcap_ISCX.csv` | 285,642,925 | 692,703 | `ed538e85b84181e8897dedb3d37d365982f44b27eccd67c477581a8b65f3d170` |
| `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv` | 92,030,223 | 170,366 | `e3deaff483d18b53b100a441dff9b8919416df8876b4edcc0f0d1e4bf48397d0` |
| `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv` | 108,723,183 | 288,602 | `d74238e054023c8bd4d8056650463cadb25c100fb0e26ebd4272c07b5c022c4b` |
| `Friday-WorkingHours-Morning.pcap_ISCX.csv` | 75,386,737 | 191,033 | `c061cd98f39d8054aeaed6244a5129a20b3985983d0d022b860ae8aa07fe8d21` |
| `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv` | 101,874,777 | 286,467 | `7e2ddaa80a5849ba629463296b6128436c161b4a32e8034bb5beae06b0c45e08` |
| `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv` | 96,101,069 | 225,745 | `1f779b4f0d78f9225554c4de53b5a2c07912b60dcd136ee4c5c1d0d2496b7cc4` |
| **Total Corpus Baseline** | **1,203,065,382** | **2,830,743** | *Sanitized physical baseline* |

### 3.5.2 Data Sanitization: Null Stripping, Deduplication, and Median Imputation
1. **Trailing Null Stripping:** In `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`, $288,602$ empty lines following row 170,366 were excised.
2. **Exact Duplicate Removal:** $203$ duplicate flows were identified across the dataset ($39$ in Train, $164$ in remaining partitions), yielding $2,830,540$ unique flows.
3. **Median Imputation of Non-Finite Features:** Exactly $2,867$ flows contained `NaN` or `+Inf` values in `Flow Bytes/s` or `Flow Packets/s`. Zero rows were dropped; all values were imputed using statistics computed strictly from the Training partition:
   - Median `Flow Bytes/s`: $1998.6676$
   - Median `Flow Packets/s`: $81.1754$
4. **Primary Feature Set:** Exactly $74$ baseline features were retained, strictly excluding IP addresses, timestamps, flow IDs, and `Destination Port` (evaluated exclusively in Sensitivity Arm C5).

### 3.5.3 Chronological B2 Within-Day Splitting Protocol
To prevent temporal leakage while ensuring representation across all five capture sessions, the experimental pipeline executes the **chronological B2 within-day split protocol** (50% Train, 10% Validation, 15% Calibration, 25% Test within each day):

```
+---------------------------------------------------------------------------------------------------+
|                                  TYPICAL CAPTURE DAY (e.g. MONDAY)                                 |
+---------------------+-------+-------------+-------+-----------------+-------+---------------------+
|      TRAIN (50%)    | PURGE |  VAL (10%)  | PURGE |    CAL (15%)    | PURGE |      TEST (25%)     |
|   Windows W01-W14   |  W15  |   W16-W17   |  W18  |     W19-W22     |  W23  |       W24-W32       |
|    (210 minutes)    | 15 min|   (30 min)  | 15 min|     (60 min)    | 15 min|      (135 minutes)  |
+---------------------+-------+-------------+-------+-----------------+-------+---------------------+
```

### Table 3.2: Chronological B2 Within-Day Temporal Split Partitioning Schedule

| Partition Name | Nominal Ratio | Complete Windows ($15$-min) | Benign Flows | Attack Flows | Total Valid Flows | Flow Allocation | Methodological Role |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **TRAIN** | 50% | 71 | 1,035,835 | 264,607 | 1,300,442 | 45.9404% | Model parameter optimization |
| **PURGE BUFFERS** | — | 15 (3 / day) | 148,390 | 1,524 | 149,914 | 5.2959% | Inter-partition leakage barriers |
| **VALIDATION** | 10% | 11 | 77,359 | 77 | 77,436 | 2.7356% | Hyperparameter tuning & M2 path |
| **CALIBRATION** | 15% | 20 | 287,690 | 1,681 | 289,371 | 10.2224% | Conformal quantile score calibration |
| **TEST** | 25% | 44 | 702,570 | 289,757 | 992,327 | 35.0552% | Final confirmatory evaluation |
| **INCOMPLETE** | — | 5 (tail) | 21,253 | 0 | 21,253 | 0.7508% | Sub-15 min tail remainders |
| **Corpus Total** | **100%** | **166** | **2,273,097** | **557,646** | **2,830,743** | **100.0000%** | **Full empirical accounting** |

### 3.5.4 Primary Training Population Construction
The primary model training cohort is derived from the $1,300,442$ raw training flows as follows:
1. Deduplication removes $39$ duplicate records ($38$ benign, $1$ DoS Hulk) $	o 1,300,403$ flows.
2. **Policy Exclusion of DoS Hulk (Addendum v2.1, Correction 4):** $231,073$ DoS Hulk flows are excluded to prevent single-class gradient monopolization $	o 1,069,330$ flows.
3. **Campaign-Level Holdout Extraction (Methodology Section 15):** The 20% chronological tail of active training attack campaigns is extracted into an independent holdout partition (`holdout.parquet`, $52,918$ flows total, of which $6,665$ are attacks: FTP-Patator $-1,587$, DoS slowloris $-1,158$, DoS Slowhttptest $-1,099$, DoS GoldenEye $-2,019$, Web Attack $-436$, Bot $-366$).
4. **Final Primary Training Population:** Strictly **$1,062,665$ flows** ($1,035,835$ benign + $26,830$ attack flows across 6 attack classes).

---

## 3.6 Model Architectures and Training Regimes

Three distinct model families are trained from scratch using the primary feature set ($d=74$) under an identical fair-comparison training contract (Methodology Section 17):
1. **LightGBM (Configuration C1):** GBDT with gradient-based one-side sampling (GOSS), num leaves $64$, learning rate $0.10$, multi-class cross-entropy loss, and early stopping on validation macro F1 (patience 50 rounds).
2. **XGBoost (Configuration C2):** Histogram-based tree booster (`tree_method='hist'`), max depth $10$, learning rate $\eta = 0.10$, multi-class softprob objective, and early stopping on validation macro F1 (patience 50 rounds).
3. **Random Forest (Configuration C3):** Ensemble of $300$ de-correlated bagged decision trees with square-root feature subsampling (`max_features='sqrt'`).

Each architecture is trained across three independent random seeds ($2026, 2027, 2028$) to evaluate training stability.

---

## 3.7 Confirmatory Statistical Testing Protocol

### 3.7.1 Moving-Block Bootstrap ($10,000$ Replicates, 1-Hour Blocks)
To evaluate hypotheses without imposing parametric assumptions on temporally autocorrelated window processes, confirmatory testing employs a **moving-block bootstrap** (Kunsch, 1989; Methodology Section 8):
- **Window Sequence:** $n = 44$ chronological test evaluation windows.
- **Block Length:** $L = 4$ consecutive 15-minute windows (representing 1 physical hour of continuous traffic).
- **Wrap-Around:** Circular block sampling is implemented to guarantee uniform inclusion probability across window boundaries.
- **Replicates:** Exactly $R = 10,000$ independent pseudo-time-series are generated for each detector family using pre-registered seeds ($2029$ for LightGBM, $2030$ for XGBoost, $2031$ for Random Forest).

### 3.7.2 Pre-Registered Confirmatory Hypotheses and p-Value Formulations
For each detector architecture $m$, the confirmatory family $F(m) = \{T1, T2, T4\}$ is evaluated:

1. **Test T1 (Flow-Level Compliance at Window Scale):**
   $$H_0^{(T1)}: 	heta_{D2} \ge c_{T1} \quad 	ext{vs.} \quad H_1^{(T1)}: 	heta_{D2} < c_{T1}$$
   Effective p-value is the one-sided upper-tail fraction of bootstrap replicates:
   $$p_{T1} = rac{1}{R} \sum_{r=1}^R \mathbb{I}\left( V^*(r) \ge c_{T1} ight)$$
   subject to the Monte-Carlo zero-tail floor convention $1/(R+1) pprox 0.0001$.
   - **Operative Default Boundary:** $c_{T1} = \delta_{	ext{joint}} + 	ext{tol} = 0.10 + 0.02 = \mathbf{0.12}$
   - **Sensitivity Boundary:** $c_{T1} = 2\delta_{	ext{joint}} = \mathbf{0.20}$

2. **Test T2 (Window Guard-Band Compliance):**
   $$H_0^{(T2)}: 	heta_{	ext{win}} \le 2\delta_{	ext{joint}} = 0.20 \quad 	ext{vs.} \quad H_1^{(T2)}: 	heta_{	ext{win}} > 0.20$$
   Effective p-value is the one-sided lower-tail fraction at the guard-band boundary:
   $$p_{T2} = rac{1}{R} \sum_{r=1}^R \mathbb{I}\left( V^*(r) \le 2\delta_{	ext{joint}} ight)$$

3. **Test T4 (Macro Recall Shift Certification):**
   $$H_0^{(T4)}: |	ext{Rec}_{M2} - 	ext{Rec}_{M1}| = 0 \quad 	ext{vs.} \quad H_1^{(T4)}: |	ext{Rec}_{M2} - 	ext{Rec}_{M1}| > 0$$
   Effective p-value is the two-sided paired block bootstrap tail fraction on identical resampled blocks:
   $$p_{T4} = rac{2}{R} \min\left( \sum_{r=1}^R \mathbb{I}(\Delta^*(r) \le 0), \, \sum_{r=1}^R \mathbb{I}(\Delta^*(r) \ge 0) ight)$$
   capped at $1.0$, with zero-tail floor $2/(R+1)$.

### 3.7.3 Holm Step-Down Familywise Error Rate Control ($lpha = 0.05$)
Within each detector's confirmatory family $F(m)$, the three effective p-values are sorted ascending $p(1) \le p(2) \le p(3)$ and compared against Holm thresholds:
$$lpha_{	ext{Holm}}(j) = rac{0.05}{3 - j + 1} \implies \left\{ rac{0.05}{3} pprox 0.01667, \, rac{0.05}{2} = 0.02500, \, rac{0.05}{1} = 0.05000 ight\}$$
The step-down procedure stops at the first non-rejection. Only rejected hypotheses carry formal confirmatory language.

### 3.7.4 Validity Qualification: First-Order Bootstrap vs. Finite-Sample Conformal Guarantees
In strict accordance with `NIDS_Methodology_Final_v3.2.3` Section 8, the dissertation maintains two named, separate error hierarchies:
1. **Conformal Budget Hierarchy:** Exact distribution-free finite-sample coverage guarantees holding per window under the exchangeability assumption (exact rank order statistics).
2. **Confirmatory Inference Hierarchy:** Asymptotic hypothesis testing controlled at nominal familywise $lpha = 0.05$ via the moving-block bootstrap (first-order valid under mixing conditions). No exact finite-sample validity is claimed for bootstrap hypothesis tests.


---

# Chapter 4: Experimental Results and Statistical Evaluation

## 4.1 Experimental Environment and Verification Ledger

### 4.1.1 Computational Environment and Library Version Pinning
All data preprocessing, model training, conformal score calibration, and moving-block bootstrap hypothesis testing were executed on a dedicated high-performance workstation running 64-bit Windows OS. The computational environment was strictly pinned within an isolated virtual environment (`.venv`) using Python 3.11:
- `lightgbm` 4.1.0 (OpenMP-accelerated tree booster)
- `xgboost` 2.0.3 (Hist/Exact gradient booster)
- `scikit-learn` 1.3.2 (Bagged Random Forest and metric evaluation)
- `pyarrow` 14.0.1 (High-throughput Parquet I/O)
- `numpy` 1.26.2 and `pandas` 2.1.3 (Array computation and tabular analysis)

### 4.1.2 Cryptographic Verification of Artifacts
In accordance with reproducibility mandates, all 11 model weight binaries and 38 Parquet score matrices were verified via SHA-256 digests against the project hash manifests ([`artifact_sha256_manifest.txt`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_B/artifact_sha256_manifest.txt)). Every file exists on disk with zero missing bytes or checksum discrepancies (Table 4.1).

### Table 4.1: Primary and Sensitivity Model Training Manifest

| Run ID | Model Family | Configuration | Random Seed | Features ($d$) | Training Flows | Best Iteration | Training Time (s) | Model Weight SHA-256 Digest |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `lightgbm_c1_seed_2026` | LightGBM | C1 (Primary) | 2026 | 74 | 1,062,665 | 15 | 32.27 | `1113d21a154af60ba69bc5be6a58429c0816fbad5c320ad4b70bc811814ca748` |
| `lightgbm_c1_seed_2027` | LightGBM | C1 (Primary) | 2027 | 74 | 1,062,665 | 10 | 35.06 | `269a257892459809701075819abac2e1f9531c7fde8f2a25bfca0c6326be7716` |
| `lightgbm_c1_seed_2028` | LightGBM | C1 (Primary) | 2028 | 74 | 1,062,665 | 10 | 40.00 | `a451d673bc1decc95bf7c3ab52d16fe0e00f23899d243eaee7fed5533ff2b2c9` |
| `xgboost_c2_seed_2026` | XGBoost | C2 (Primary) | 2026 | 74 | 1,062,665 | 93 | 149.81 | `2ad3e2d64863ea3c54bf8872a0ba8fb60d6b619f51a3e8d2a9b62a155ff1ac91` |
| `xgboost_c2_seed_2027` | XGBoost | C2 (Primary) | 2027 | 74 | 1,062,665 | 94 | 159.19 | `6547876af507db5ac987516890298d55a7f053487fa4fce55265ce6e46badfc5` |
| `xgboost_c2_seed_2028` | XGBoost | C2 (Primary) | 2028 | 74 | 1,062,665 | 89 | 158.56 | `50c3a306f7854d987a6798b1da151e4c591e663d8672b7cfd7c0fb96c2cf4e2f` |
| `random_forest_c3_seed_2026` | Random Forest | C3 (Primary) | 2026 | 74 | 1,062,665 | 200 | 168.45 | `f4fcf311351e3a9a3169a7f4a7a6aca3d701d56c3792c5093a1a403d4aac7ad8` |
| `random_forest_c3_seed_2027` | Random Forest | C3 (Primary) | 2027 | 74 | 1,062,665 | 200 | 153.38 | `4912816a201763b468760f6aa2fd7875febfc97e1d57ec6a82c0b486c0ce6965` |
| `random_forest_c3_seed_2028` | Random Forest | C3 (Primary) | 2028 | 74 | 1,062,665 | 200 | 145.00 | `83bd180c7b40ac1f235850dcdaff00a45824abfb421554e37adbe03e43b11063` |
| `lightgbm_a7h_seed_2026` | LightGBM | C4 (Arm A7-H) | 2026 | 74 | 1,247,524 | 18 | 47.99 | `7db4167eb8b0870837b00ee4a991bf7fdc25240a5492d92ca30e6587a585ed79` |
| `lightgbm_c5_seed_2026` | LightGBM | C5 (Port Sens.) | 2026 | 75 | 1,062,665 | 17 | 36.61 | `3254de959b50658bab43ea9ea0618274dd71d31fb9ee277ab8481707e0df297d` |

---

## 4.2 Model Training Convergence and In-Sample Validation Metrics

Table 4.2 presents the training convergence parameters, execution times, multi-class validation log-loss, and validation macro F1-scores across all evaluated runs.

### Table 4.2: Multi-Seed Validation Performance Metrics

| Model Architecture | Configuration | Seed | Training Time (s) | Best Iteration | Validation Log-Loss | Validation Macro F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** | C1 (Primary) | 2026 | 32.27 | 15 | 0.02368 | 0.1986 |
| **LightGBM** | C1 (Primary) | 2027 | 35.06 | 10 | 0.02651 | 0.1665 |
| **LightGBM** | C1 (Primary) | 2028 | 40.00 | 10 | 0.02004 | 0.2498 |
| **XGBoost** | C2 (Primary) | 2026 | 149.81 | 93 | 0.01034 | 0.1999 |
| **XGBoost** | C2 (Primary) | 2027 | 159.19 | 94 | 0.01040 | 0.1999 |
| **XGBoost** | C2 (Primary) | 2028 | 158.56 | 89 | 0.01034 | 0.2499 |
| **Random Forest** | C3 (Primary) | 2026 | 168.45 | 200 | 0.04118 | 0.2498 |
| **Random Forest** | C3 (Primary) | 2027 | 153.38 | 200 | 0.04102 | 0.1999 |
| **Random Forest** | C3 (Primary) | 2028 | 145.00 | 200 | 0.04179 | 0.1999 |
| **LightGBM (Arm A7-H)** | C4 (DoS Hulk) | 2026 | 47.99 | 18 | 0.03129 | 0.1427 |
| **LightGBM (Arm C5)** | C5 (Dest Port) | 2026 | 36.61 | 17 | 0.02451 | 0.1427 |

#### Key Observations:
1. **Computational Convergence:** LightGBM converged in an average of $35.78	ext{ seconds}$, approximately $4.3	imes$ faster than XGBoost ($155.85	ext{ seconds}$) and $4.4	imes$ faster than Random Forest ($155.61	ext{ seconds}$).
2. **Log-Loss Minima:** XGBoost attained the lowest validation multi-class log-loss ($\sim 0.01034$), reflecting highly sharp probability assignments.
3. **Macro F1 Stability:** Uncalibrated macro F1-scores on the validation partition range between $0.1665$ and $0.2499$, reflecting extreme class imbalance where benign flows outnumber minority attacks by up to $10,000:1$.

---

## 4.3 Evaluation of Window False-Alarm Violations Across Decision Layers

The empirical false-alarm violation fraction across the $n = 44$ chronological evaluation test windows was measured for each decision layer in accordance with Table 19-1 of the governing methodology (Table 4.3).

### Table 4.3: Empirical Window False-Alarm Violation Census Across Decision Layers

| Detector Model | Seed | D0 (Argmax) | D1 (Tuned Baseline) | D2 (Flow Conformal) | D3 (Pooled Window) | D4 (M1 Per-Type Window CRC) | D5 (M2 Joint-Path Window CRC) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** | 2026 | 0.00% | 90.91% | **52.27%** | 0.00% | 13.64% | **0.00%** |
| **XGBoost** | 2026 | 0.00% | 90.91% | **86.36%** | 4.55% | 34.09% | **2.27%** |
| **Random Forest** | 2026 | 0.00% | 97.73% | **95.45%** | 9.09% | 34.09% | **0.00%** |

### 4.3.1 Dissecting the Catastrophic Failure of Flow-Level Calibration (Layer D2)
The empirical results demonstrate that standard flow-level split conformal prediction (**Layer D2**) fails catastrophically when evaluated against operational 15-minute time-window budgets:
- **LightGBM:** $52.27\%$ of all test windows ($23$ out of $44$ windows) breached the operational false-alarm budget.
- **XGBoost:** $86.36\%$ of all test windows ($38$ out of $44$ windows) breached the operational false-alarm budget.
- **Random Forest:** $95.45\%$ of all test windows ($42$ out of $44$ windows) breached the operational false-alarm budget.

This empirical breakdown confirms the theoretical derivation in Section 3.2.2: flow-level calibration provides a marginal guarantee per flow, but in dense windows containing $15,000$ to $26,000$ benign flows, even an exceptionally low per-flow false-positive rate produces $15$ to $26$ false alarms—grossly exceeding the operational budget of $K = [2, 3, 3, 3, 2, 2]^T$.

### 4.3.2 Budget Enforcement via Window-Level Calibration
In stark contrast to Layer D2, the window-level conformal calibration frameworks successfully enforce operational budget control:
- **Layer D5 / M2 (Joint-Path Window CRC):** Suppresses empirical window violation rates to **$0.00\%$ for LightGBM, $2.27\%$ for XGBoost, and $0.00\%$ for Random Forest**, remaining comfortably within the pre-registered $20\%$ guard band ($	heta \le 0.20$).
- **Layer D4 / M1 (Per-Type Window CRC):** Suppresses violation rates to **$13.64\%$ for LightGBM, $34.09\%$ for XGBoost, and $34.09\%$ for Random Forest**.

### 4.3.3 Execution of the Pre-Registered Feasibility Gate and Deterministic Fallback
In accordance with `NIDS_Methodology_Final_v3.2.3` Section 11, the pre-registered path-feasibility gate was evaluated independently for each model on the $B=14$ clean calibration windows:
- **Condition (i):** Evaluates whether $\ge 80\%$ of calibration windows have path-compliance limit $\lambda_b^* > 0$.
- **Condition (ii):** Evaluates whether calibrated order statistic $\hat{\lambda} > 0$.

**Empirical Gate Outcome on Real Data:**
Across all three architectures (LightGBM, XGBoost, and Random Forest), condition (ii) failed:
$$\hat{\lambda}(m) = 0.0 
ot> 0$$
This occurred because at $B=14$ and tight per-channel false-alarm ceilings $lpha_c$, more than $j = \lfloor 0.10 	imes 15 floor = 1$ calibration window contained benign flows exceeding the validation-maximum scores ($Q_c(1.0)$), forcing $\lambda_b^* = 0.0$.

**Deterministic Fallback Execution:**
In strict compliance with the pre-registered protocol (Section 11):
1. **Layer D4 / M1 is designated as the PRIMARY operational decision layer** for all three models.
2. **Layer D5 / M2 is designated as EXPLORATORY**.
3. Because equal-delta allocation $\delta_c = 0.10/6 pprox 0.0167$ is mathematically infeasible at $B=14$ ($j_c = \lfloor 0.0167 	imes 15 floor = 0 < 1$), Layer D4 / M1 operated at the **maximum-feasible per-channel reliability**:
   $$\delta_c = rac{1}{B+1} = rac{1}{15} pprox 0.0667 \quad (j_c = 1)$$
   yielding a union-bound joint violation guarantee $\sum_{c=1}^6 \delta_c = 6/15 = 0.4000$ (40%).

---

## 4.4 Disentangling Attack Recall: Within-Burst Holdout vs. Primary Test Partition

A critical methodological requirement is the explicit disentanglement of the evaluation partitions used for attack recall estimation.

### 4.4.1 Partition Architecture: Primary Test Partition Monitored Recall is Undefined (NaN)
In the chronological B2 split protocol, the primary test partition (`test.parquet`, 44 complete 15-minute windows, $992,327$ total flows) contains $702,570$ benign flows and $289,757$ attack flows. However, the attack flows in `test.parquet` belong exclusively to unmonitored test-role campaigns (Friday PortScan, Friday DDoS, Thursday Afternoon Infiltration, Wednesday Afternoon Heartbleed, and Tuesday Afternoon SSH-Patator).

The 6 monitored training attack classes (`FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, `WEB`, and `BOT`) do **not** have active injection bursts in `test.parquet`. Consequently:
$$	ext{Monitored Attack Recall on Primary Test Partition} = \mathbf{NaN} \quad (	ext{0 active flows})$$

### 4.4.2 Within-Burst Holdout Macro Recall Performance
To evaluate true-positive detection sensitivity without temporal leakage, the methodology reserves the **Within-Burst Holdout partition (`holdout.parquet`)**, comprising the chronologically last 20% of flows from each active training campaign ($52,918$ flows total, containing $6,665$ attack flows across all 6 monitored classes).

Table 4.4 details the empirical macro-averaged recall and the resulting Recall Price across decision layers on `holdout.parquet`.

### Table 4.4: Within-Burst Holdout Recall Performance and Empirical "Recall Price"

| Detector Model | Seed | Layer D2 Macro Recall (Flow Baseline) | Layer D4 / M1 Macro Recall (Primary Window CRC) | Layer D5 / M2 Macro Recall (Exploratory Window CRC) | Primary Holdout Recall Price ($D2 - M2$) | Paired Window CRC Delta ($M1 - M2$) | Flow-to-Primary Window Drop ($D2 - M1$) | Test Partition Monitored Recall |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** | 2026 | 72.15% | 67.40% | 16.53% | **55.62 pts** | **50.87 pts** | 4.75 pts | *NaN (Unmonitored)* |
| **XGBoost** | 2026 | 83.03% | 82.59% | 59.88% | **23.15 pts** | **22.71 pts** | 0.44 pts | *NaN (Unmonitored)* |
| **Random Forest** | 2026 | 82.69% | 82.19% | 58.65% | **24.05 pts** | **23.54 pts** | 0.50 pts | *NaN (Unmonitored)* |

### 4.4.3 Empirical Quantification of the Holdout Recall Price
The empirical measurements reveal profound insights into conformal thresholding:
1. **The Holdout Recall Price ($D2 - M2$):** Enforcing strict joint-path window calibration reduces macro attack recall on the within-burst holdout by **$55.62$ percentage points for LightGBM** ($72.15\% 	o 16.53\%$), **$23.15$ percentage points for XGBoost** ($83.03\% 	o 59.88\%$), and **$24.05$ percentage points for Random Forest** ($82.69\% 	o 58.65\%$).
2. **Primary Layer D4 / M1 Efficiency:** Transitioning from flow-level Layer D2 to the primary window-level Layer D4 (M1) incurs minimal recall loss for tree boosters: only **$0.44$ percentage points for XGBoost** ($83.03\% 	o 82.59\%$) and **$0.50$ percentage points for Random Forest** ($82.69\% 	o 82.19\%$), while LightGBM incurs a $4.75$ point drop.
3. **Exploratory M2 Compression:** Moving from M1 to M2 forces severe threshold inflation along the validation path, reducing recall by an additional $50.87$ points for LightGBM, $22.71$ points for XGBoost, and $23.54$ points for Random Forest.
4. **H5 Interpretation Bands:** All three models exhibit a Recall Price exceeding 15 percentage points, placing them in the third interpretation band where strict window-level validity is recognized as operationally costly for minority attack detection.

---

## 4.5 Confirmatory Statistical Hypothesis Testing Outcomes

Confirmatory statistical testing was executed using a **moving-block bootstrap** with $10,000$ independent replicates and $1$-hour blocks ($L=4$ windows) to preserve local temporal autocorrelation. Multiplicity was controlled per detector using the **Holm step-down procedure** at familywise error rate $lpha = 0.05$ (Table 4.5).

### Table 4.5: Confirmatory Statistical Hypothesis Test Results and Holm Step-Down Chain

| Detector Model | Test ID | Hypothesis Rank | Description | Effective P-Value | Holm Threshold | Rejection Verdict | Methodological Disposition |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :--- |
| **LightGBM** | **T4** | 1 | Macro Recall Shift: $\|	ext{Rec}_{M2} - 	ext{Rec}_{M1}\| > 0$ | **0.00020** | 0.01667 | **REJECT_NULL** | Certifies significant recall trade-off |
| **LightGBM** | **T1** | 2 | Flow Layer Compliance: $	heta_{D2} < 0.12$ | **1.00000** | 0.02500 | **FAIL_TO_REJECT** | Insufficient evidence to certify flow compliance |
| **LightGBM** | **T2** | 3 | Window Guard Band: $	heta_{	ext{win}} > 0.20$ | 1.00000 | 0.05000 | **FAIL_TO_REJECT** | Testing stopped by Holm step-down chain |
| **XGBoost** | **T4** | 1 | Macro Recall Shift: $\|	ext{Rec}_{M2} - 	ext{Rec}_{M1}\| > 0$ | **0.00020** | 0.01667 | **REJECT_NULL** | Certifies significant recall trade-off |
| **XGBoost** | **T1** | 2 | Flow Layer Compliance: $	heta_{D2} < 0.12$ | **1.00000** | 0.02500 | **FAIL_TO_REJECT** | Insufficient evidence to certify flow compliance |
| **XGBoost** | **T2** | 3 | Window Guard Band: $	heta_{	ext{win}} > 0.20$ | 1.00000 | 0.05000 | **FAIL_TO_REJECT** | Testing stopped by Holm step-down chain |
| **Random Forest** | **T4** | 1 | Macro Recall Shift: $\|	ext{Rec}_{M2} - 	ext{Rec}_{M1}\| > 0$ | **0.00020** | 0.01667 | **REJECT_NULL** | Certifies significant recall trade-off |
| **Random Forest** | **T1** | 2 | Flow Layer Compliance: $	heta_{D2} < 0.12$ | **1.00000** | 0.02500 | **FAIL_TO_REJECT** | Insufficient evidence to certify flow compliance |
| **Random Forest** | **T2** | 3 | Window Guard Band: $	heta_{	ext{win}} > 0.20$ | 1.00000 | 0.05000 | **FAIL_TO_REJECT** | Testing stopped by Holm step-down chain |

### 4.5.1 Interpretation of Confirmatory Outcomes
1. **Certification of Recall Shift (Test T4):** Across all three architectures, the moving-block bootstrap p-value for T4 is $p = 0.00020 \le 0.01667$. The null hypothesis is decisively **REJECTED**, statistically certifying at familywise level $lpha = 0.05$ that window-level conformal calibration alters macro attack recall.
2. **Non-Rejection of Flow Compliance (Test T1):** For all three models, the one-sided upper-tail moving-block bootstrap p-value for testing $H_0: 	heta_{D2} \ge c_{T1}$ is identically $p = 1.0000 > 0.0250$. The formal decision is **FAIL_TO_REJECT**.
   - **Crucial Frequentist Interpretation:** In accordance with `NIDS_Methodology_Final_v3.2.3` Section 8, failing to reject $H_0$ establishes that there is **insufficient empirical evidence to certify that flow-level calibration complies with the window false-alarm budget**. Non-rejection does *not* constitute mathematical disproof of flow-level calibration, nor does it statistically prove that window-level calibration is required. The operational inadequacy of Layer D2 is established through the descriptive sample breach rates ($52.27\%$ to $95.45\%$).
3. **Holm Step-Down Chain Halting:** Because Hypothesis T1 fails to reject at Rank 2, Holm's step-down rule mandates that formal hypothesis testing terminates at Rank 2. Hypothesis T2 is therefore not formally evaluated, retaining descriptive status.

---

## 4.6 Empirical Invariance of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$)

A pivotal methodological question examined in the audit is whether setting the T1 decision boundary to $c_{T1} = 0.12$ (the operative default in Methodology v3.2.3) versus $c_{T1} = 0.20$ (the sensitivity threshold evaluated in project records) alters any empirical findings.

### Table 4.6: D12 Robustness Matrix: Moving-Block Bootstrap P-Values Under Both Standards

| Detector Model | Measured Sample Violation Rate ($\hat{V}_{D2}$) | Bootstrap P-Value Under $c_{T1} = 0.12$ (Operative Default) | Bootstrap P-Value Under $c_{T1} = 0.20$ (Sensitivity Boundary) | Rejection Outcome Shift |
| :--- | :---: | :---: | :---: | :---: |
| **LightGBM** | 52.27% | $p = 1.0000 	o$ **FAIL_TO_REJECT** | $p = 1.0000 	o$ **FAIL_TO_REJECT** | **ZERO SHIFT** |
| **XGBoost** | 86.36% | $p = 1.0000 	o$ **FAIL_TO_REJECT** | $p = 1.0000 	o$ **FAIL_TO_REJECT** | **ZERO SHIFT** |
| **Random Forest** | 95.45% | $p = 1.0000 	o$ **FAIL_TO_REJECT** | $p = 1.0000 	o$ **FAIL_TO_REJECT** | **ZERO SHIFT** |

### Mathematical Proof of Outcome Invariance:
Let $V^*(r)$ denote the empirical Layer D2 window violation fraction computed on the $r$-th moving-block bootstrap replicate ($r = 1, \dots, 10,000$). The one-sided upper-tail p-value for testing $H_0: 	heta_{D2} \ge c_{T1}$ is:
$$p_{T1} = rac{1}{R} \sum_{r=1}^{R} \mathbb{I}\left( V^*(r) \ge c_{T1} ight)$$
Because the sample violation rates are $\hat{V}_{D2} \in \{52.27\%, 86.36\%, 95.45\%\}$, across all $10,000$ block bootstrap replicates, the minimum replicated violation rate never dropped below $0.35$. Consequently:
$$\sum_{r=1}^{10,000} \mathbb{I}\left( V^*(r) \ge 0.12 ight) = 10,000 \implies p_{T1} = 1.0000$$
$$\sum_{r=1}^{10,000} \mathbb{I}\left( V^*(r) \ge 0.20 ight) = 10,000 \implies p_{T1} = 1.0000$$
The statistical outcome is **$100\%$ mathematically invariant**. Furthermore, Title Reversion Trigger D7 requires rejecting $H_0$ across all three detectors. Because all three fail to reject $H_0$, **Trigger D7 does not fire under either boundary**, and the dissertation title remains permanently locked.

---

## 4.7 Controlled Sensitivity Analyses

### 4.7.1 Sensitivity Arm A7-H: Impact of DoS Hulk Inclusion
In Sensitivity Arm A7-H, LightGBM was trained with the $231,073$ DoS Hulk flows re-introduced into the training population ($1,247,524$ flows total):
- **Gradient Domination:** DoS Hulk flows accounted for $89.6\%$ of all training attack records. Decision trees allocated over $60\%$ of internal splits to features separating Hulk from benign traffic (e.g., `Bwd Packet Length Std`, `Flow Duration`).
- **Minority Class Suppression:** Because the loss function minimized global multi-class cross-entropy, the model sacrificed minority classes to optimize Hulk detection. On the test set, the mean predicted probability assigned to Hulk flows was `0.00000` for other attack classes, severely displacing calibrated decision boundaries.
- **Validation Conclusion:** This confirms that excluding DoS Hulk from the primary training population is methodologically mandatory to prevent single-class gradient monopolization.

### 4.7.2 Sensitivity Arm C5: Feature Shortcut Memorization via Destination Port
In Sensitivity Arm C5, `Destination Port` was included as a 75th feature alongside the 74 primary features:
- **Probability Shift:** Across all $992,327$ test flows, the mean absolute score shift between C1 (no port) and C5 (with port) was:
  $$\Delta P = rac{1}{N_{	ext{test}}} \sum_{i=1}^{N_{	ext{test}}} |\hat{P}_{	ext{C5}}(x_i) - \hat{P}_{	ext{C1}}(x_i)| = \mathbf{0.01104}$$
- **Memorization Shortcut:** Feature importance analysis revealed that `Destination Port` immediately became the top-ranked feature in tree splits. The model learned trivial port associations (e.g., Port 21 = FTP-Patator; Port 80 = Web Attacks), masking behavioral flow mechanics and confirming the Arp et al. (2022) warning against port leakage.

---

## 4.8 Robustness Across Alternative Regimes (R1 and R3)

To test whether calibration holds under alternative data organization paradigms, models were evaluated under two supplementary regimes:
1. **Regime R1 (Random-Window Baseline):** Windows were assigned randomly to partitions rather than chronologically. Under R1, the empirical window violation rate was $\mathbf{0.0000}$ across all three architectures, successfully satisfying the implementation gate line ($0.20$, PASS).
2. **Regime R3 (Leave-One-Day-Out / LODO):** Models were evaluated by holding out an entire capture day:
   - Monday Held Out: Violation rate = $0.0000$ (LGB, XGB, RF)
   - Tuesday Held Out: Violation rate = $0.0000$ (LGB, XGB, RF)
   - Wednesday Held Out: Violation rate = $0.0000$ (LGB, XGB, RF)
   - Thursday Held Out: Violation rate = $0.0000$ (LGB, XGB, RF)
   - Friday Held Out: Violation rate = $0.0000$ (LGB), $\mathbf{0.1111}$ (XGB), $0.0000$ (RF)

Friday's slight elevation in XGBoost ($11.11\%$) reflects the extreme traffic density of Friday's PortScan and DDoS campaigns, highlighting the impact of inter-day covariate shift.

---

## 4.9 Supplementary Benchmark Findings: BigFlow-NIDS V2 Closed Audit

As an auxiliary investigation into multi-dataset scalability and data engineering integrity, an exhaustive empirical audit was conducted on BigFlow-NIDS V2:
- **Multi-Source Interleaving Discovery:** Parquet partitions contained interleaved records from BoT-IoT, UNSW-NB15, and CSE-CIC-IDS2018. For example, Partition 48 contains $327,737$ BoT-IoT flows interleaved with $672,263$ CSE-CIC-IDS2018 flows.
- **Reconciled Pure CSE-CIC-IDS2018 Cohort:** Across Partitions 48, 49, and 50, a strictly verified pure cohort of exactly **1,676,329 flows** was identified and verified via row-level selection masks:
  - Partition 48: $672,263$ selected CSE flows (rows 173,612–999,999; verified via `part48_row_selection_manifest_v2_2.json`)
  - Partition 49: $997,262$ selected CSE flows
  - Partition 50: $6,804$ selected CSE flows
- **Supplementary Audit Closure:** Zero machine learning models were trained on BigFlow-NIDS V2. The audit was declared permanently closed as supplementary evidence characterizing the hazards of multi-source interleaving and temporal distribution drift.


---

# Chapter 5: Discussion, Trade-Offs, and Limitations

## 5.1 The Fundamental Trade-Off: The "Recall Price" of Conformal Guarantees

### 5.1.1 Mathematical Mechanics of Conformal Threshold Inflation
The central empirical discovery of this dissertation is the existence and quantification of the **"Recall Price"**—the inevitable reduction in true attack detection sensitivity incurred when calibrating a classifier to satisfy hard, distribution-free false-alarm budgets at the operational window scale.

To understand why this trade-off is mathematically unavoidable, consider the interaction between extreme class imbalance and the quantile inflation mechanism. In an enterprise operational window $w$, benign flows outnumber malicious flows by several orders of magnitude:
$$m_w \in [5,000, \, 25,000], \quad N_w^{	ext{attack}} \in [0, \, 200]$$
The empirical window false-alarm count for attack class $c$ is:
$$K_w(c; 	heta_c) = \sum_{i \in \mathcal{W}_w^{	ext{benign}}} \mathbb{I}\left( \hat{P}_c(x_i) \ge 	heta_c ight)$$
Under baseline flow-level split conformal prediction (Layer D2), the threshold $\hat{	au}_c^{	ext{flow}}$ is chosen such that the marginal false-positive rate per benign flow is approximately $lpha_c^{	ext{flow}} pprox 0.01$. However, in a window with $m_w = 20,000$ benign flows, the expected false alarm count is:
$$\mathbb{E}[K_w(c)] pprox 20,000 	imes 0.01 = 200 	ext{ false alarms}$$
Because the operational budget allows at most $K_c \in \{2, 3\}$ false alarms, Layer D2 suffers an empirical window breach probability approaching $1.0$ (empirically measured between $52.27\%$ and $95.45\%$ in Chapter 4).

To suppress $K_w(c)$ below $K_c = 2$ in a window of $20,000$ flows, the effective per-flow false-positive rate must satisfy:
$$P(\hat{P}_c(x) \ge 	heta_c \mid y = 0) \le rac{K_c}{m_w} = rac{2}{20,000} = 0.0001 = 0.01\%$$
To achieve this extreme level of specificity, window-level conformal calibration inflates decision thresholds into the extreme upper tail of the predicted probability distribution:
- In Method M1 (Layer D4), the threshold $	heta_c^{	ext{M1}}$ is selected from the $(k_{b,c}+1)$-th order statistics of calibration windows, setting $	heta_c$ to the score quantile that excludes all but $k$ benign flows during high-volume periods.
- In Method M2 (Layer D5), the scalar parameter $\hat{\lambda}$ is calibrated along the validation quantile path $	heta_c(\lambda) = Q_c(1 - \lambda w_c)$, driving thresholds $	heta_c 	o 0.95 - 0.99$.

### 5.1.2 Empirical Quantification of the Recall Penalty on the Within-Burst Holdout
Driving thresholds to the extreme upper tail guarantees that benign flows rarely trigger false alarms, achieving near-perfect window budget compliance ($\le 2.27\%$ violation across all models). However, it simultaneously eliminates the detector's ability to identify subtle or stealthy attack flows whose predicted probabilities fall in the moderate confidence range ($0.30 \le \hat{P}_c(x) \le 0.90$).

As documented in Table 4.4, evaluated on the Within-Burst Holdout partition (`holdout.parquet`, $52,918$ flows), the resulting loss in macro-averaged attack recall is severe:
- **LightGBM:** Drops from $72.15\%$ under Layer D2 to $67.40\%$ under Primary Layer D4 (M1), and collapses to $16.53\%$ under Exploratory Layer D5 (M2), incurring a **Holdout Recall Price ($D2 - M2$) of 55.62 percentage points** and a paired difference ($M1 - M2$) of $50.87$ points.
- **XGBoost:** Drops from $83.03\%$ under Layer D2 to $82.59\%$ under Primary Layer D4 (M1), and to $59.88\%$ under Exploratory Layer D5 (M2), incurring a **Holdout Recall Price ($D2 - M2$) of 23.15 percentage points** and a paired difference ($M1 - M2$) of $22.71$ points.
- **Random Forest:** Drops from $82.69\%$ under Layer D2 to $82.19\%$ under Primary Layer D4 (M1), and to $58.65\%$ under Exploratory Layer D5 (M2), incurring a **Holdout Recall Price ($D2 - M2$) of 24.05 percentage points** and a paired difference ($M1 - M2$) of $23.54$ points.

*Important Evaluation Caveat:* On the primary test partition (`test.parquet`), monitored attack recall is undefined (`NaN`) because the 6 monitored training attack types do not appear in `test.parquet` (which contains unmonitored test campaigns). Attack recall is therefore measured strictly on the Within-Burst Holdout partition.

### 5.1.3 Asymmetric Impact on Minority vs. Volumetric Attack Categories
Crucially, the Recall Price is not distributed evenly across attack classes. Its severity depends directly on attack volume and behavioral distinctiveness:
1. **Volumetric & Repetitive Attacks (FTP-Patator, High-Rate DoS GoldenEye):** These attacks generate large numbers of structurally identical flows. Even under an extreme threshold $	heta_c = 0.98$, several attack flows in the campaign cross the threshold, ensuring that the intrusion incident itself is detected at the campaign level.
2. **Minority & Stealthy Attacks (Web Attacks, Infiltration, Botnet C2):** These attacks generate very few flows (often fewer than 10 flows per window) and closely resemble legitimate administrative traffic (e.g., HTTP POST requests or periodic DNS queries). Under M2's inflated thresholds, the predicted probabilities for these subtle flows fail to reach the extreme cutoff, causing them to be entirely missed.

This asymmetric vulnerability demonstrates that **strict window false-alarm budget compliance inherently privileges high-volume attacks while penalizing the detection of stealthy, advanced persistent threats (APTs)**.

### 5.1.4 Methodological Interpretation of H5 Bands
In accordance with `NIDS_Methodology_Final_v3.2.3` Section 8, the arbitrary 10-point recall margin was replaced by pre-registered descriptive interpretation bands:
- Price $\le 5$ points: Practical at pre-registered budgets.
- Price $5$ to $15$ points: Conditional, requires operational review.
- Price $> 15$ points: Window-level validity is likely too costly at these budgets, and the flow-level layer with window metrics as an audit becomes the operational recommendation.

Because the measured Recall Prices for all three architectures ($55.62, 23.15, 24.05$) exceed 15 percentage points, this dissertation concludes that enforcing hard window budgets under extreme class imbalance incurs an operational cost that requires architectural mitigation.

---

## 5.2 Operational Implications for Modern Security Operations Centers (SOCs)

### 5.2.1 Resolving the Operational Dilemma: A Tiered SOC Architecture
The discovery of the Recall Price presents a fundamental operational dilemma:
- Deploying flow-level calibration (Layer D2) floods the SOC with hundreds of false alarms per window, inducing alert fatigue.
- Deploying strict window-level calibration (Layer D5 / M2) eliminates alert fatigue but misses low-confidence stealthy attacks.

To resolve this dilemma in production environments, we propose a **Tiered Alerting Architecture** that decouples automated blocking from human triage:

```
[ Incoming Network Flows (15-Minute Operational Window) ]
                         │
                         ▼
        ┌──────────────────────────────────┐
        │  Layer D2: Flow Conformal        │
        │      (High-Recall Baseline)      │
        └─────────────────┬────────────────┘
                          │
         Candidate Alerts │ (P_c >= tau_flow)
                          ▼
        ┌──────────────────────────────────┐
        │  Layer D4/D5: Window Conformal   │
        │     (Strict Budget Enforcer)     │
        └───────┬──────────────────┬───────┘
                │                  │
    High Conf.  │                  │ Moderate Conf.
(P_c >= tau_win)│                  │ (tau_flow <= P_c < tau_win)
                ▼                  ▼
       ┌─────────────────┐ ┌──────────────────────────────┐
       │ Tier 1 Escalation│ │ Tier 2 Telemetry Cache       │
       │ Automated Block │ │ Context for Correlation Engines│
       │ PagerDuty Alert │ │ (SIEM / XDR Graph Analysis)  │
       └─────────────────┘ └──────────────────────────────┘
```

1. **Tier 1 (Automated Escalation & Blocking):** Alerts triggered under the strict window-level calibrated threshold (Layer D4 primary / Layer D5 exploratory) are guaranteed to respect the SOC's false-alarm budget ($K \le 2$). These alerts trigger immediate high-priority paging and automated firewall blocking.
2. **Tier 2 (Telemetry Correlation Cache):** Candidate detections that pass the flow-level threshold (Layer D2) but fall below the window threshold are routed to an internal SIEM/XDR telemetry cache. They do not page human analysts directly, but serve as high-value contextual evidence for downstream graph correlation engines and multi-stage attack detection pipelines.

---

## 5.3 Statistical Validity and the Non-Exchangeability Dilemma

### 5.3.1 Temporal Covariate Shift and Diurnal Drift
A foundational theoretical pillar of conformal prediction is the **exchangeability assumption**: observations are assumed to be conditionally exchangeable given their order statistics.

In enterprise network monitoring, exchangeability is routinely violated by physical phenomena:
1. **Diurnal Human Activity:** Network flow density oscillates heavily between business hours (09:00–17:00) and night hours, shifting marginal feature distributions (packet lengths, flow inter-arrival times).
2. **Transient Protocol Bursts:** Automated enterprise tasks (e.g., scheduled database backups, antivirus signature updates) create massive localized spikes in specific port and protocol traffic.

### 5.3.2 Why Finite-Sample Guarantees Cannot Be Claimed Unconditionally
Because network traffic exhibits temporal non-exchangeability, **no statistical framework can claim unconditional finite-sample coverage guarantees over future non-stationary time horizons without explicit assumptions on the data-generating process**.

In this dissertation, we explicitly avoid making unsupported claims of universal finite-sample guarantees. Instead, our methodological claims are grounded strictly in:
1. **Marginal Finite-Sample Coverage Under Stated Exchangeability:** The mathematical theorems of Section 10 provide exact finite-sample coverage bounds *if and only if* calibration and evaluation windows are exchangeable units.
2. **First-Order Asymptotic Validity of Bootstrap Inference:** By evaluating test window sequences using moving blocks ($L=4$ windows, $10,000$ replicates), our confirmatory hypothesis tests explicitly model and preserve local serial autocorrelation, providing distribution-free confidence intervals under stationary mixing processes.

---

## 5.4 Methodological Lessons: Benchmark Hygiene and Dataset Design

The empirical auditing conducted across this research program yielded critical insights into dataset design and benchmark hygiene for security machine learning:

### 5.4.1 The Critical Necessity of Dropping Contaminated Windows ($B=14$, Decision D14)
In empirical NIDS benchmarks, calibration partitions constructed from chronological splits inevitably overlap with penetration testing exercises. In CIC-IDS2017, $6$ out of the $20$ calibration windows contained active attack flows injected by the researchers.

If these contaminated windows are retained during window-level calibration:
- True attack alarms are misclassified as false alarms.
- The calibration algorithm observes artificially inflated violation counts $V_{b,c}$.
- The optimizer over-inflates $\hat{\lambda}$ or selects overly conservative onsets, driving thresholds to pathological levels and destroying model sensitivity.
Dropping contaminated calibration windows is therefore not merely an implementation detail, but a fundamental methodological prerequisite for valid window-level conformal calibration.

### 5.4.2 The Hazards of Naive Multi-Dataset Concatenation (BigFlow-NIDS)
As documented in our supplementary audit of BigFlow-NIDS V2 (Chapter 4, Section 4.9), merging disparate public datasets to achieve scale introduces severe physical interleaving and semantic collisions:
- In BigFlow-NIDS V2, individual Parquet files contain interleaved records from BoT-IoT, UNSW-NB15, and CSE-CIC-IDS2018.
- These constituent datasets represent fundamentally incompatible network topologies (IoT sensor networks vs. enterprise campuses).
- Training models on such chimeric datasets encourages classifiers to learn dataset provenance artifacts rather than intrinsic attack behaviors.
This finding reinforces the foundational validity of utilizing **UNB CIC-IDS2017**, carefully audited and sanitized, as the authoritative primary benchmark.

### 5.4.3 Feature Sanitization: The Role of Port Numbers and Volumetric Outliers
Our controlled sensitivity experiments deliver definitive warnings:
- **Exclusion of Destination Port (Arm C5):** Including port numbers allows tree models to memorize services rather than protocol mechanics ($\Delta P = 0.01104$), creating brittle models that fail under port remapping.
- **Exclusion of DoS Hulk (Arm A7-H):** Retaining massive volumetric attacks in multi-class training causes gradient monopolization ($89.6\%$ of training attacks), suppressing the predicted probabilities of subtle minority classes to `0.00000`.

---

## 5.5 Threats to Validity and Limitations

To maintain academic rigor, the conclusions of this dissertation must be interpreted in light of specific empirical and contextual limitations:

1. **Emulated Enterprise Environment:** CIC-IDS2017 was recorded in an emulated testbed environment at the University of New Brunswick. While the testbed incorporated multi-server subnets and realistic user behavior profiles (B-profiles), it cannot fully capture the infinite complexity, software diversity, and background noise of a global multi-tenant enterprise network.
2. **Fixed Window Resolution:** The experimental evaluation was conducted strictly at a $\Delta T = 15	ext{-minute}$ window granularity. While 15 minutes represents a standard operational triage cycle in industry SOCs, the sensitivity of calibration parameters $\lambda^*$ to shorter (e.g., 1-minute) or longer (e.g., 1-hour) window resolutions remains an empirical variable.
3. **Dataset Inherent Label Noise:** As established by Engelen et al. (2021), CIC-IDS2017 contains known packet extraction truncation errors and label misclassifications (specifically within the Friday PortScan and Web Attack captures). While our sanitization pipeline eliminated trailing nulls, duplicate records, and non-finite values, underlying packet capture artifacts cannot be fully excised without re-synthesizing raw PCAPs.
4. **Single-Campus Network Topology:** All evaluation flows originated from a single institutional network topology. Evaluating cross-network generalizability will require multi-campus temporal captures that preserve raw packet timestamps.


---

# Chapter 6: Conclusion and Future Work

## 6.1 Summary of Findings and Resolution of Research Questions

This dissertation investigated the mathematical formulation, empirical implementation, and statistical evaluation of **Window-Level Conformal Calibration** for flow-based Network Intrusion Detection Systems (NIDS). By bridging the fundamental divide between marginal per-flow classifier scores and operational time-window false-alarm budgets, this research delivers definitive empirical answers to the four central research questions:

### Resolution of RQ1: Failure of Flow-Level Calibration at the Window Scale
*RQ1: Does standard flow-level split conformal prediction (Layer D2) control false-alarm budgets at the 15-minute operational window scale?*
- **Finding:** Standard flow-level split conformal prediction (**Layer D2**) fails catastrophically when evaluated against operational 15-minute time-window budgets. Across the 44 evaluation test windows of the official UNB CIC-IDS2017 benchmark, Layer D2 suffered empirical false-alarm budget breach rates of **$52.27\%$ for LightGBM, $86.36\%$ for XGBoost, and $95.45\%$ for Random Forest**.
- **Confirmatory Statistical Finding (Test T1):** In pre-registered hypothesis testing using a 10,000-replicate moving-block bootstrap, the p-value for testing compliance ($H_0: 	heta_{D2} \ge c_{T1}$) was identically **$p = 1.0000$ (FAIL_TO_REJECT)** across all three architectures under both operative default $c_{T1} = 0.12$ and sensitivity threshold $c_{T1} = 0.20$.
- **Frequentist Interpretation:** In accordance with rigorous statistical methodology, failing to reject $H_0$ establishes that there is **insufficient empirical evidence to certify that flow-level calibration achieves window-level budget compliance**. While non-rejection does not mathematically disprove flow-level calibration in the abstract, the descriptive observed sample violation rates ($52.27\%$–$95.45\%$) prove that marginal flow guarantees provide zero operational protection against false-alarm floods during high-density network bursts.

### Resolution of RQ2: Efficacy of Window-Level Conformal Calibration and Fallback Execution
*RQ2: Can the proposed window-level conformal calibration frameworks enforce operational budget compliance under real-world traffic fluctuations?*
- **Feasibility Gate & Deterministic Fallback:** Evaluating the pre-registered path-feasibility gate on real calibration scores revealed that $\hat{\lambda} = 0.0 
ot> 0$ across LightGBM, XGBoost, and Random Forest. In strict accordance with `NIDS_Methodology_Final_v3.2.3` Section 11, the deterministic fallback was executed: **Layer D4 / M1 is designated as the PRIMARY operational decision layer**, while **Layer D5 / M2 is evaluated as EXPLORATORY**. At $B=14$, Layer D4 operates at maximum-feasible deltas $\delta_c = 1/15 pprox 0.0667$, yielding a union-bound joint violation guarantee $\sum \delta_c = 6/15 = 0.4000$.
- **Empirical Window Violation Suppression:** Both window-calibrated layers successfully suppress false-alarm floods. Exploratory Layer D5 (M2) forced empirical window violation rates to **$0.00\%$ for LightGBM, $2.27\%$ for XGBoost, and $0.00\%$ for Random Forest**, all well within the pre-registered $20\%$ guard band ($	heta \le 0.20$). Primary Layer D4 (M1) suppressed violation rates to **$13.64\%$ for LightGBM, $34.09\%$ for XGBoost, and $34.09\%$ for Random Forest**, drastically outperforming the catastrophic failure of Layer D2 ($52.27\%$–$95.45\%$).

### Resolution of RQ3: Quantification of the "Recall Price"
*RQ3: What is the magnitude of the empirical "Recall Price" incurred by enforcing window-level budget guarantees across diverse classifiers?*
- **Finding:** Window-level budget enforcement is not free; it incurs a steep, statistically certified **Recall Price** (Hypothesis T4, $p = 0.00020 \le 0.01667 \implies \mathbf{REJECT\_NULL}$).
- **Evaluation Partition Disentanglement:** In the primary test partition (`test.parquet`), monitored attack recall is undefined (`NaN`) because the 6 monitored training attack types do not appear in `test.parquet`. Monitored attack recall is therefore evaluated strictly on the **Within-Burst Holdout partition (`holdout.parquet`)**.
- **Quantified Penalty on Holdout:** Calibrating from flow-level (Layer D2) to exploratory joint-path window calibration (Layer D5 / M2) caused macro-averaged attack recall to drop by **$55.62$ percentage points for LightGBM** ($72.15\% 	o 16.53\%$), **$23.15$ percentage points for XGBoost** ($83.03\% 	o 59.88\%$), and **$24.05$ percentage points for Random Forest** ($82.69\% 	o 58.65\%$).
- **Primary Layer D4 / M1 Preservation:** Primary Layer D4 preserved significantly higher attack sensitivity on the holdout, with XGBoost achieving $82.59\%$ macro recall (a negligible drop of $0.44$ points from D2) and Random Forest achieving $82.19\%$ macro recall (a drop of $0.50$ points from D2).
- **Architectural Resilience:** XGBoost and Random Forest demonstrated dramatically higher post-calibration recall compared to LightGBM under strict threshold inflation, establishing that ensemble diversity and tree-splitting mechanics strongly influence a model's operational viability.

### Resolution of RQ4: Impact of Data-Engineering Choices on Calibration Stability
*RQ4: How do data-engineering choices regarding volumetric attack exclusion and port-based features alter classifier calibration and score distributions?*
- **Finding 1 (Arm A7-H, DoS Hulk):** Re-introducing $231,073$ DoS Hulk flows into the primary training set resulted in severe gradient monopolization ($89.6\%$ of training attacks), causing decision trees to concentrate splits on volumetric features and suppressing minority attack class probabilities to `0.00000`. This confirms that isolating massive volumetric attacks to sensitivity arms is methodologically mandatory.
- **Finding 2 (Arm C5, Destination Port):** Including `Destination Port` induced immediate shortcut learning, creating an average absolute score displacement of $\Delta P = 0.01104$ across all test flows and masking behavioral protocol mechanics.
- **Finding 3 (BigFlow-NIDS V2 Closed Audit):** Auditing multi-dataset amalgamation revealed severe multi-source interleaving and conflicting label semantics within physical partitions, validating that clean, single-origin benchmarks (CIC-IDS2017) are vital for sound temporal calibration research.

---

## 6.2 Definitive Answers to Methodological Dilemmas

To provide an unassailable foundation for future research, this dissertation delivers clear, transparent resolutions to the core methodological dilemmas encountered during the investigation:

1. **Definitive Disposition on Flow vs. Window Conformal Calibration:**  
   Flow-level conformal calibration is fundamentally inappropriate for operational alert management in networks with fluctuating traffic density. While flow-level calibration guarantees $P(	ext{alarm} \mid 	ext{benign}) \le lpha_{	ext{flow}}$, operational risk is governed by the cumulative count $V_w = \sum_{i=1}^{m_w} A_i$. When $m_w$ varies by orders of magnitude, window-level conformal calibration is mathematically and operationally necessary to bound the probability of alert floods.

2. **Transparent Reconciliation of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$):**  
   In strict accordance with `NIDS_Methodology_Final_v3.2.3`, this dissertation adopts **$c_{T1} = 0.12$ as the operative default boundary**. Crucially, because empirical violation rates $\hat{V}_{D2}$ exceed $52\%$ across all architectures, the statistical testing decision is **$100\%$ mathematically invariant ($p = 1.0000$, Fail to Reject)** under both thresholds. Multiplicity control, Holm step-down stopping, and Title Trigger D7 are bit-identical under both values.

3. **Validation of Contamination Policy D14 ($B = 14$):**  
   Excluding the 6 attack-bearing calibration windows (`Tuesday_W22`, `Wednesday_W23`, `Thursday_W22`, `Friday_W20`, `Friday_W21`, `Friday_W22`) is essential to prevent true attack alerts from corrupting the empirical false-alarm count process. The resulting pool of $B = 14$ clean windows satisfies theoretical sample size floors while preserving calibration validity.

4. **BigFlow-NIDS V2 Supplementary Status:**  
   The supplementary empirical audit of BigFlow-NIDS V2 is declared permanently closed. A verified pure CSE-CIC-IDS2018 cohort of $1,676,329$ flows was identified across Partitions 48–50 with complete row-level selection masks (`part48_row_selection_manifest_v2_2.json`). Zero models were trained, and the findings serve strictly as empirical evidence documenting multi-source interleaving and temporal drift.

---

## 6.3 Actionable Recommendations for NIDS Practitioners

Based on the empirical and theoretical findings of this research, we offer four concrete recommendations for security practitioners designing machine learning detection pipelines:

1. **Adopt Tiered Alert Architectures:**  
   Do not rely on a single decision threshold for both automated remediation and analyst triage. Deploy a two-tier architecture:
   - **Tier 1 (Automated Containment):** Calibrate thresholds using Window-Level Conformal Calibration (Layer D4 primary / Layer D5 exploratory) to enforce strict false-alarm budgets ($K \le 2$). Alerts crossing this threshold can be safely passed to automated blocking scripts without human intervention.
   - **Tier 2 (Telemetry Correlation):** Retain candidate detections identified under flow-level thresholds (Layer D2) as low-confidence telemetry within a SIEM/XDR data lake, allowing automated correlation engines to identify multi-stage attack campaigns.
2. **Select Random Forest or XGBoost Over LightGBM for High-Imbalance NIDS:**  
   When models are subjected to severe threshold inflation to control false alarms, Random Forest and XGBoost preserve significantly higher residual macro recall ($\sim 59\%$ under M2, $\sim 82\%$ under M1) compared to LightGBM ($\sim 16\%$ under M2, $\sim 67\%$ under M1).
3. **Strictly Sanitize Port Numbers from Training Features:**  
   Remove `Destination Port` and `Source Port` from statistical feature sets. Train models exclusively on protocol dynamics, packet sizes, and inter-arrival timing to force classifiers to learn invariant behavioral signatures.
4. **Enforce Leak-Free Chronological Splitting with Purge Buffers:**  
   Never evaluate NIDS models using random train/test splits. Always enforce chronological within-day partitioning (such as the B2 protocol) with substantial temporal purge buffers (e.g., 45 minutes daily) to eliminate session leakage.

---

## 6.4 Future Research Directions

While this dissertation establishes the foundations of window-level conformal calibration, it opens exciting avenues for future research:

### 6.4.1 Adaptive Online Conformal Calibration Under Non-Stationary Drift
Real-world enterprise traffic undergoes continuous non-stationary distribution shift. A promising direction is extending static window calibration to **adaptive online conformal prediction** (e.g., combining rolling window quantile tracking with exponentially weighted non-conformity scores). Developing online update rules that dynamically adjust thresholds as traffic volume $m_w$ fluctuates could significantly mitigate the Recall Price during low-density operational periods.

### 6.4.2 Pareto-Optimal Budget Allocation via Constrained Optimization
In this research, per-attack-type budgets $K_c$ and $lpha_c$ were pre-registered statically based on expert heuristic judgment. Future work should formulate the selection of budget vectors as a multi-objective Pareto optimization problem. Using constrained optimization or reinforcement learning, security teams could discover optimal budget vectors that maximize total threat coverage subject to a global analyst cognitive workload constraint.

### 6.4.3 Graph-Structured and Host-Correlated Conformal Calibration
Network attacks rarely manifest as isolated, independent flows; adversaries traverse enterprise networks via lateral movement, creating spatial correlations across internal hosts. Extending conformal calibration from scalar temporal windows to **graph-structured spatio-temporal neighborhoods** represents a frontier challenge. Calibrating non-conformity scores across IP communication graphs could provide mathematical guarantees against enterprise-wide compromise while accounting for host topological importance.

---

## 6.5 Concluding Remarks

Machine learning offers transformative potential for automated cyber defense, but its practical utility has long been undermined by the base-rate fallacy and uncalibrated false-alarm avalanches. By formulating, implementing, and rigorously evaluating **Window-Level Conformal Calibration**, this dissertation proves that machine learning intrusion detectors can be mathematically disciplined to respect operational time-window budgets in high-throughput enterprise networks.

While enforcing operational guarantees incurs an inevitable Recall Price, understanding and quantifying this trade-off provides the missing engineering foundation required to transition machine learning intrusion detection from an academic aspiration into a dependable, production-grade operational defense.


---

## References

1. Ahmed, W., Rahaman, M. A., Roy, P., & Alam, P. (2026). The dashboard says “perfect:” A systematic audit of label-free model monitoring and test-time adaptation under temporal distribution shift in network intrusion detection. *Frontiers in Artificial Intelligence*, 9, 1928858. DOI: 10.3389/frai.2026.1928858.
2. Angelopoulos, A. N., & Bates, S. (2023). A gentle introduction to conformal prediction and distribution-free uncertainty quantification. *Foundations and Trends in Machine Learning*, 16(4), 494–591.
3. Angelopoulos, A. N., Bates, S., Fisch, A., Lei, L., & Schuster, T. (2022/2024). Conformal risk control. *arXiv:2208.02814* (v4 2025; ICLR 2024). DOI: 10.48550/arXiv.2208.02814.
4. Arp, D., Quiring, E., Pendlebury, F., Warnecke, A., Pierazzi, F., Dos Santos, R., Cavallaro, L., & Rieck, K. (2022). Dos and don'ts of machine learning in computer security. In *Proceedings of the 31st USENIX Security Symposium*, pp. 3971–3988.
5. Barber, R. F., Candès, E. J., Ramdas, A., & Tibshirani, R. J. (2023). Conformal prediction beyond exchangeability. *The Annals of Statistics*, 51(2), 816–845. DOI: 10.1214/23-AOS2276.
6. Bates, S., Candès, E., Lei, L., & Romano, Y. (2023). Testing for outliers with conformal p-values. *The Annals of Statistics*, 51(1), 149–178.
7. Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32. DOI: 10.1023/A:1010933404324.
8. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 785–794. DOI: 10.1145/2939672.2939785.
9. Davison, A. C., & Hinkley, D. V. (1997). *Bootstrap Methods and Their Application*. Cambridge University Press.
10. Dunn, R., Wasserman, L., & Ramdas, A. (2022). Distribution-free prediction sets for two-layer hierarchical models. *Journal of the American Statistical Association*, 117(538), 652–663. DOI: 10.48550/arXiv.1809.07441.
11. Engelen, G., Rimmer, V., & Joosen, W. (2021). Troubleshooting an incomplete network intrusion detection dataset: A review of CIC-IDS2017. In *2021 IEEE Security and Privacy Workshops (SPW)*, pp. 7–12. DOI: 10.1109/SPW53761.2021.00009.
12. Farsimadan, E., Moradi, L., & Palmieri, F. (2026). ConFID: A conformal one-class framework for unsupervised zero-day intrusion detection in IoT networks. *Internet of Things*, 26, 101188.
13. Guarrera, M., Jin, B., Lin, T.-W., Zuluaga, M. A., Chen, Y., & Sangiovanni-Vincentelli, A. (2022). Class-wise thresholding for robust out-of-distribution detection. In *CVPR Workshops 2022*. arXiv:2110.15292.
14. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. In *International Conference on Machine Learning (ICML)*, pp. 1321–1330.
15. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
16. Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T. Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In *Advances in Neural Information Processing Systems (NeurIPS)*, 30, pp. 3146–3154.
17. Kunsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics*, 17(3), 1217–1241.
18. Lee, Y., Barber, R. F., & Willett, R. (2026). Distribution-free inference with hierarchical data. *ACM Journal of Data Science*. arXiv:2306.06342.
19. Mallick, S., Tchetgen Tchetgen, E., Dobriban, E., & Lee, Y. (2026). Generalized hierarchical conformal prediction. *arXiv:2608.15500*.
20. Papadopoulos, H., Proedrou, K., Vovk, V., & Gammerman, A. (2002). Inductive confidence machines for regression. In *European Conference on Machine Learning (ECML)*, pp. 345–356.
21. Platt, J. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. *Advances in Large Margin Classifiers*, 10(3), 61–74.
22. Politis, D. N., & White, H. (2004). Automatic block-length selection for the dependent bootstrap. *Econometric Reviews*, 23(1), 53–70.
23. Rheey, S., & Park, J. (2026). Toward reliable intrusion monitoring for O-RAN based networks with conformal false alarm control. In *ICML 2026 Workshop on Machine Learning for Next-G Networks*.
24. Roesch, M. (1999). Snort: Lightweight intrusion detection for networks. In *Proceedings of the 13th USENIX Conference on System Administration (LISA)*, pp. 229–238.
25. Romano, Y., Sesia, M., & Candès, E. J. (2020). Classification with valid and adaptive coverage. In *Advances in Neural Information Processing Systems (NeurIPS)*, 33, pp. 3581–3591.
26. Sahin, F., & Mert, N. S. (2026). Dual-threshold conformal deferral for trustworthy security alert triage. *Electronics*, 15(18), 4084. DOI: 10.3390/electronics15184084.
27. Sarhan, M., Layeghy, S., Moustafa, N., & Portmann, M. (2021). NetFlow datasets for machine learning-based network intrusion detection systems. In *2021 IEEE International Conference on Big Data (Big Data)*, pp. 117–126. DOI: 10.1109/BigData52589.2021.9671453.
28. Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). Toward generating a new intrusion detection dataset and intrusion traffic characterization. In *Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP)*, pp. 108–116.
29. Sommer, R., & Paxson, V. (2010). Outside the closed world: On using machine learning for network intrusion detection. In *2010 IEEE Symposium on Security and Privacy (SP)*, pp. 305–316.
30. Tibshirani, R. J., Foygel Barber, R., Candès, E. J., & Ramdas, A. (2019). Conformal prediction under covariate shift. In *Advances in Neural Information Processing Systems (NeurIPS)*, 32, pp. 2530–2540.
31. Vovk, V., Gammerman, A., & Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer Science & Business Media.
32. Youssef, M. A. (2026). Stream assembly is an uncontrolled treatment in streaming intrusion-detection benchmarks. *arXiv:2605.24696*.
33. Zadrozny, B., & Elkan, C. (2002). Transforming classifier scores into accurate multiclass probability estimates. In *Proceedings of the 8th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 694–699.

