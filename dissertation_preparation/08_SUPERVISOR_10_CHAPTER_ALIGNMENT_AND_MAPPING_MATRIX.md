# Supervisor 10-Chapter Alignment and Mapping Matrix

**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Document Type:** Pre-Writing Preparation Deliverable H  
**Governing Standard:** Supervisor-Approved Ten-Chapter Dissertation Architecture  
**Classification:** Complete Chapter-by-Chapter Substantive Content and Evidence Mapping  

---

## 1. Structural Overview and Writing Architecture

The supervisor-approved 10-chapter structure establishes an academically rigorous, clear progression from operational motivation through theoretical formulation, empirical evaluation, and honest risk synthesis:

```
[ Preliminaries: 11 Pages (Cover, Title, Certificates, Abstract, TOC, Figures, Tables, Acronyms) ]
                                          |
                                          v
+----------------------------------------------------------------------------------------------------+
| 1. INTRODUCTION                --> Operational Context, Alert Fatigue, Base-Rate Fallacy           |
| 2. SCOPE OF THE STUDY          --> Boundary Demarcation: Telemetry, Regimes, Protocol Exclusions   |
| 3. OBJECTIVES OF THE STUDY     --> Core Aims, Pre-Registered Hypotheses H1–H5, Research Questions |
| 4. REVIEW OF LITERATURE        --> Survey of ML-NIDS Pitfalls, Conformal Risk Control Foundations   |
| 5. RESEARCH METHODOLOGY        --> Mathematical Formulation: M1 vs M2, 73 Features, Architectures  |
| 6. EXPECTED OUTCOMES           --> Theoretical Hypotheses, Anticipated Exchangeability Behavior    |
| 7. RESULTS AND DISCUSSION      --> Empirical Checkpoints, Confirmatory Tests, Outcome B Synthesis  |
| 8. SUMMARY AND CONCLUSIONS     --> Final Synthesis, Practical SOC Guidelines, Future Research       |
| 9. REFERENCES / BIBLIOGRAPHY   --> 25+ Peer-Reviewed Authoritative Citations with DOIs             |
| 10. APPENDIX                   --> Supplementary Figures S1–S6, Confusion Matrices, 20-Dim Audit   |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Chapter-by-Chapter Detailed Content & Evidence Mapping

### Chapter 1: Introduction
- **Substantive Scope:**
  - §1.1 Operational Reality of Enterprise SOCs: High line-rate telemetry (100k flows/s) and analyst cognitive limits.
  - §1.2 The Base-Rate Fallacy in Flow Monitoring: Mathematical proof that 99% accuracy yields >99% false alarms under $10^{-5}$ attack prevalence.
  - §1.3 The Aggregation Mismatch: Why per-flow statistical guarantees fail over bursty operational time windows.
  - §1.4 Research Motivation: Balancing false alarm suppression with stealth attack detection.
  - §1.5 Principal Contributions & Structural Overview.
- **Authoritative Verified Source Evidence:**
  - `deliverables/dissertation/CHAPTER_1_INTRODUCTION_V1_1.md`
  - `COMPLETE_NIDS_DISSERTATION_PROJECT_HANDOFF.md` Section A
  - Sommer & Paxson (2010); Arp et al. (2022)
- **Figures & Tables Required:**
  - Figure 1.1: Dual-Branch Decoupled NIDS Architecture.
  - Figure 1.2: Base-Rate Fallacy Posterior Collapse Curve.
  - Table 1.1: Operational Alert Fatigue vs. Daily Throughput.
- **Readiness Status:** **100% READY.** All theoretical derivations and figures verified.

---

### Chapter 2: Scope of the Study
- **Substantive Scope:**
  - §2.1 System and Network Boundaries: Focus strictly on network-layer and transport-layer bidirectional statistical flow telemetry; exclusion of raw packet payload inspection (deep packet inspection).
  - §2.2 Anti-Leakage Constraints: Permanent exclusion of transport port identifiers (`Source Port`, `Destination Port`) to avoid shortcut memorization.
  - §2.3 Dataset and Environmental Scope: Evaluation on the dual-corpus benchmark ($3,466,190$ flows: $1,062,665$ CIC-IDS2017 + $2,403,525$ CSE-CIC-IDS2018).
  - §2.4 Threat Model & Monitored Attack Scope: 6 distinct attack categories (FTP-Brute, DoS-Slowloris, DoS-SlowHTTPTest, DoS-GoldenEye, Web Attacks, Botnet ARES); quarantine of high-volume DoS-Hulk and PortScan as open-world traffic (Class -1).
  - §2.5 Distribution-Shift Regimes: In-Distribution temporal evolution, Cross-Environment domain transfer, and Zero-Day stress testing.
- **Authoritative Verified Source Evidence:**
  - `configs/dataset_2017.yaml`
  - `PHASE_2_GOVERNING_METHODOLOGY_COMPLIANCE.md`
  - `14_FINAL_AUDIT/PHASE4_DATASET_INTEGRITY_AUDIT.csv`
- **Figures & Tables Required:**
  - Table 2.1: Attack Family Demarcation & Open-World Quarantine Boundary.
- **Readiness Status:** **100% READY.** Boundary conditions fully established and verified.

---

### Chapter 3: Objectives of the Study
- **Substantive Scope:**
  - §3.1 Primary Aim: Development and mathematical formalization of Window-Level Conformal Calibration (Method M2) enforcing per-attack-type risk budgets over bursty 15-minute operational blocks.
  - §3.2 Pre-Registered Research Hypotheses:
    - **H1 (Test T1):** Flow-level false-alarm compliance below $c_{T1} = 0.12$.
    - **H2 (Test T2):** Window-level guard-band compliance below $2\delta = 0.20$.
    - **H3:** Multi-day transfer stability under Leave-One-Day-Out (LODO) evaluation.
    - **H4 (Test T4):** Paired macro-recall difference detection between M1 and M2.
    - **H5:** Quantification of operational "Recall Price" across majority vs. minority classes.
  - §3.3 Research Questions (RQ1–RQ4): Formulating the formal inquiry into aggregation scale, threshold inflation, and architecture resilience.
- **Authoritative Verified Source Evidence:**
  - `14_FINAL_AUDIT/PHASE4_FINAL_H1_H5_STATUS.csv`
  - `NIDS_Methodology_Final_v3.2.3.pdf` Section 1.3
- **Figures & Tables Required:**
  - Table 3.1: Pre-Registered Hypotheses Formal Specification & Decision Triggers.
- **Readiness Status:** **100% READY.** All hypotheses verified and locked.

---

### Chapter 4: Review of Literature
- **Substantive Scope:**
  - §4.1 Evolution of ML-NIDS: From Snort signature matching to statistical flow classification (NetFlow, IPFIX, CICFlowMeter).
  - §4.2 Dominance of Decision Tree Ensembles: GBDTs (LightGBM, XGBoost) and Random Forests in tabular flow modeling; invariance to monotonic scaling and sub-millisecond inference latency.
  - §4.3 Systematic Methodological Pitfalls: The Sommer-Paxson dilemma, temporal data leakage, shortcut learning, and base-rate fallacy.
  - §4.4 Conformal Prediction Foundations: Full vs. Split Conformal Prediction (Vovk et al., 2005; Papadopoulos et al., 2002); finite-sample coverage guarantees.
  - §4.5 Beyond Exchangeability & Conformal Risk Control: Non-exchangeability (Barber et al., 2023), covariate shift (Tibshirani et al., 2019), and Conformal Risk Control (Angelopoulos et al., 2024).
  - §4.6 Critical Literature Survey & Research Gap Identification: Absence of temporal window-level budget allocation in current NIDS literature.
- **Authoritative Verified Source Evidence:**
  - `deliverables/dissertation/CHAPTER_2_LITERATURE_REVIEW_V1_1.md`
  - `dissertation_preparation/05_LITERATURE_AND_REFERENCE_READINESS_REGISTER.md`
- **Figures & Tables Required:**
  - Figure 4.1: Conformal Prediction Mechanics (Flow vs. Window Calibration).
  - Table 4.1: Comparative Critical Survey of 12 Benchmark ML-NIDS Studies.
- **Readiness Status:** **100% READY.** Literature gaps and 25 verified references fully mapped.

---

### Chapter 5: Research Methodology
- **Substantive Scope:**
  - §5.1 System Architecture: Dual-branch decoupled parallel pipeline (Phase 2 Trees and Phase 3 Projector).
  - §5.2 Canonical Feature Engineering: 73 features; permanent purge of port numbers; median imputation; RobustScaler centering.
  - §5.3 Mathematical Formulation of Method M1: Split-conformal marginal flow quantiles $\tau_c^{(M1)}$.
  - §5.4 Mathematical Formulation of Method M2: Window-level empirical loss $L_b(\tau)$ over 14 clean 15-minute windows ($B=14$); conservative rank index $j = \lfloor \delta (B+1) \rfloor$; Uniform vs. Severity budget allocations.
  - §5.5 Phase 3 Metric Projector Formulation: MLP ($73 \to 64 \to 32$, 6,944 parameters); S-BTW-PCO contrastive loss; unit hypersphere normalization; cosine distance non-conformity score $s(x) \in [0, 2]$.
  - §5.6 Chronological Data Splitting & Window Census: B2 within-day split protocol; 45-minute daily purge isolation buffers; partition census across `cal.parquet`, `val.parquet`, `holdout.parquet`, and `test.parquet`.
  - §5.7 Model Training Regimes: LightGBM (C1), XGBoost (C2), Random Forest (C3) across random seeds 2026, 2027, 2028.
  - §5.8 Confirmatory Testing Protocol: 10,000-replicate moving-block bootstrap (1-hour blocks); Holm step-down FWER control ($\alpha = 0.05$).
- **Authoritative Verified Source Evidence:**
  - `dissertation_preparation/03_RESEARCH_METHODOLOGY_DOCUMENTATION_PACK.md`
  - `src/` pipeline scripts; `configs/dataset_2017.yaml`
- **Figures & Tables Required:**
  - Figure 5.1: Anti-Leakage Feature Extraction & Port Purge Flow.
  - Table 5.1: Dual-Corpus Partition Census & Composition.
  - Table 5.2: 73 Canonical Flow Features Functional Categorization.
  - Table 5.3: Model Hyperparameters & Hardware Configuration.
  - Table 5.4: Projector Architecture & Parameter Census.
- **Readiness Status:** **100% READY.** Full mathematical and pipeline specifications locked.

---

### Chapter 6: Expected Outcomes
- **Substantive Scope:**
  - §6.1 Theoretical Performance Under Strict Exchangeability: What classical conformal prediction predicts when traffic is identically distributed and exchangeable.
  - §6.2 Expected Failure Modes Under Non-Exchangeability: Anticipated degradation under diurnal traffic surge, packet burstiness, and temporal autocorrelation.
  - §6.3 Theoretical Derivation of the "Recall Price": Why bounding operational window false alarms forces decision threshold inflation and suppresses minority attack recall.
  - §6.4 Hypothesis Predictions: Formal expectations for T1 (Pass expected), T2 (Vulnerable to non-exchangeability), and T4 (Sensitivity to test support).
- **Authoritative Verified Source Evidence:**
  - Methodology v3.2.3 Section 6; Erratum E5
  - Angelopoulos et al. (2024); Barber et al. (2023)
- **Figures & Tables Required:**
  - Table 6.1: Expected Outcomes vs. Pre-Registered Hypotheses Matrix.
- **Readiness Status:** **100% READY.** Theoretical expectations clearly demarcated from actual results.

---

### Chapter 7: Results and Discussion
- **Substantive Scope:**
  - §7.1 Model Convergence & Training Performance: Training times (LGBM 479s, XGB 445s, RF 5202s), early stopping, and in-sample validation metrics.
  - §7.2 Campaign Holdout Benchmarks (6,704 Flows): Baseline Argmax vs. Calibrated M2 accuracy across 9 models.
  - §7.3 The Primary Scientific Finding (Outcome B): Empirical breach of the $\le 1.0\%$ budget across all 14 clean windows ($100\%$ breach); GBDT clean FAR $2.0\% - 4.1\%$; RF clean FAR $14.2\% - 15.1\%$.
  - §7.4 Confirmatory Hypothesis Testing Outcomes:
    - **Test T1:** Flow compliance pass ($p = 0.000100 \le \alpha_{\text{Holm}} = 0.016667$).
    - **Test T2:** Window guard-band bound NOT ESTABLISHED ($p > 0.025$).
    - **Test T4:** No statistically significant difference detected ($p = 1.000000$).
  - §7.5 Per-Channel Recall Recovery & Trade-Offs: DoS-Slowloris recall recovery ($59.9\% \to 76.8\%$); Slowloris vs. SlowHTTPTest socket confusion.
  - §7.6 Forensic Analysis of Botnet Argmax Collapse: 1,105:1 class imbalance; Bayesian prior preservation ($0.0904\%$ prior); $111.4\times$ posterior probability separation.
  - §7.7 Sensitivity Analyses: Impact of DoS-Hulk inclusion (Arm A7-H) and Destination Port shortcutting (Arm C5).
  - §7.8 Independent Software QA Audit (Outcome A): 31/31 test suites passed ($100.0\%$), closing conditions G1–G4.
- **Authoritative Verified Source Evidence:**
  - `dissertation_preparation/04_STATISTICAL_FINDINGS_AND_INTERPRETATION_REGISTER.md`
  - `14_FINAL_AUDIT/PHASE4_COMPLETE_SCIENTIFIC_AUDIT_REPORT.md`
- **Figures & Tables Required:**
  - Figures 7.1, 7.2, 7.3, 7.4.
  - Tables 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7.
- **Readiness Status:** **100% READY.** All statistics, p-values, and forensic audits bitwise verified.

---

### Chapter 8: Summary and Conclusions
- **Substantive Scope:**
  - §8.1 Synthesis of Research Questions: Directly answering RQ1 through RQ4 based on empirical evidence.
  - §8.2 Theoretical Contributions: The fundamental non-exchangeability dilemma of network flow windows; why marginal guarantees fail under burstiness.
  - §8.3 Practical SOC Security Architecture: Recommending a two-tiered operational defense architecture (automated inline containment vs. human investigation queues).
  - §8.4 Methodological Lessons for Security Researchers: Avoiding the port shortcut trap, rejecting deceptive Weighted-F1 metrics, and reporting negative risk-budget findings honestly.
  - §8.5 Future Research Directions: Online adaptive window resizing, covariate-shift quantile weighting, and graph-structured conformal monitoring.
- **Authoritative Verified Source Evidence:**
  - `deliverables/dissertation/CHAPTER_6_CONCLUSION_V1_1.md`
  - `14_FINAL_AUDIT/PHASE4_SCIENTIFIC_CONCLUSIONS_AUDIT.csv`
- **Figures & Tables Required:**
  - Table 8.1: Synthesis of Hypotheses, Findings, and SOC Operational Directives.
- **Readiness Status:** **100% READY.** High-level synthesis grounded directly in Chapter 7 evidence.

---

### Chapter 9: List of References / Bibliography
- **Substantive Scope:** Complete, verified bibliographic listings for all 25+ primary citations, formatted in IEEE or APA style with complete DOIs.
- **Authoritative Verified Source Evidence:**
  - `dissertation_preparation/05_LITERATURE_AND_REFERENCE_READINESS_REGISTER.md`
- **Readiness Status:** **100% READY.** All citations verified; flawed and excised references removed.

---

### Chapter 10: Appendix
- **Substantive Scope:**
  - **Appendix A:** Supplementary Confusion Matrices & Imbalance Paradox (Figures S1, S2, S3).
  - **Appendix B:** Computational Scaling & Training Durations Profile (Figure S4).
  - **Appendix C:** Feature Importance Convergence Across Ensembles (Figures S5, S6).
  - **Appendix D:** Complete 20-Dimension Authoritative Supervisor Audit Registry (Table 10.1).
  - **Appendix E:** Cryptographic Provenance Ledger & Bytecode Verification Certificates.
- **Authoritative Verified Source Evidence:**
  - `dissertation_preparation/02_FIGURE_AND_TABLE_READINESS_REGISTER.md`
  - `dissertation_preparation/06_REPRODUCIBILITY_AND_PROVENANCE_PACK.md`
- **Readiness Status:** **100% READY.** All supplementary figures and audit tables verified.
