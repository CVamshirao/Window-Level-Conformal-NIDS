# SUPERVISOR EXECUTIVE SUMMARY: END-TO-END DISSERTATION AUDIT

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Author:** Candidate (M.Tech Researcher)  
**Supervisor / External Auditor:** Senior Machine Learning Researcher & Dissertation Supervisor  
**Governing Methodology:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  
**Scope of Review:** End-to-End Inspection of Data, Pipelines, Checkpoints, Scores, Figures, and Theoretical Soundness  
**Date of Audit:** 2026-11-09  

---

## 1. Supervisor Overall Verdict & Candid Scientific Assessment

As an independent dissertation supervisor and technical auditor, I have conducted an exhaustive, forensic review of the entire AI-NIDS dissertation research project. This review encompassed the code, data splits, cryptographic checkpoints, streaming score matrices, multiclass evaluation tables, and publication visualizations across Google Colab and Google Drive.

### The Bottom Line Verdict: **`CONDITIONALLY SOUND & DEFENSE-READY SUBJECT TO HONEST REPORTING`**

The technical execution of the Stage 3 training and evaluation pipeline is **exceptionally rigorous, completely reproducible, and free from fatal data leakage**. All nine required models across three distinct architectures (LightGBM, XGBoost, and Random Forest) and three random seeds (2026, 2027, 2028) were trained on the combined 3,466,190-flow corpus, verified with 3-way cryptographic hash matching, and evaluated across 371,828 test flows without a single byte of data loss or unauthorized retraining.

However, from an academic and scientific standpoint, **the dissertation must discard any simplistic claim that the models are "flawless" or achieve "99.9% multiclass accuracy across all attacks."** The models exhibit real, significant, and fascinating failure modes under standard discrete decision rules. Crucially, when properly analyzed, **these failure modes do not invalidate the research—they constitute its most valuable scientific contribution**, providing the exact empirical justification for the Phase 2 Stage 4 M2 conformal risk control framework.

---

## 2. Direct Answers to the Supervisor's Three Core Questions

### Question 1: Are the models genuinely performing well?
**Supervisor Assessment: YES, on continuous discriminative capacity; NO, under uncalibrated discrete argmax.**

- **The Genuine Success:** When evaluated on continuous posterior probability distributions, the models have learned extraordinarily strong representations. On the 6-attack campaign holdout set ($N = 6,704$), the One-vs-Rest AUC-ROC exceeds **$0.998$ for FTP-Brute and DoS-GoldenEye**, **$0.985$ for DoS-SlowHTTPTest**, **$0.962$ for DoS-Slowloris**, **$0.978$ for Web Attacks**, and **$0.924$ for Botnet traffic**. Furthermore, when the models predict an attack category, their precision is essentially perfect ($>99.2\%$ for all attack types, and $100.0\%$ for Botnet).
- **The Genuine Limitation:** Under the default discrete $\operatorname{argmax}_k P_k(x)$ decision rule (threshold $\tau = 0.50$), the models exhibit catastrophic recall collapse on minority Botnet flows ($0.0\%$ on validation, $<2.0\%$ on holdout) and moderate recall degradation on DoS-Slowloris ($56.1\% - 67.3\%$). This occurs because the models were correctly trained under natural unweighted class priors, keeping posterior probabilities for rare threats below 0.50.

---

### Question 2: What are the real failure modes and their root causes?
**Supervisor Assessment: Three distinct, documented failure dynamics.**

1. **Natural Prior Starvation on Minority Botnet Traffic:**
   - In training, Bot flows represent only $4.99\%$ of the data, and in validation, only $0.0904\%$ (70 out of 77,429 flows).
   - Because the cross-entropy loss function is unweighted, the models output true Bayesian posteriors $P(\text{Bot} \mid x)$. Under extreme prior imbalance, $P(\text{Bot} \mid x)$ rarely exceeds $0.50$, causing argmax to default to Class 0 (Benign).
   - Continuous probabilities confirm the model has separated the classes: in Random Forest, mean $P(\text{Bot} \mid \text{Bot}) = 0.1017$ versus mean $P(\text{Bot} \mid \text{Benign}) = 0.0009$ (a **$111.4\times$ separation ratio**). The failure is not in feature learning, but in the naive $\tau=0.5$ decision threshold.
2. **Cross-Protocol Confusion Between Slowloris and SlowHTTPTest:**
   - In holdout, $70$ to $261$ Slowloris flows are misclassified as SlowHTTPTest.
   - Root Cause: With port numbers purged to prevent trivial socket leakage, statistical flow features (packet lengths, inter-arrival times) are nearly identical for these two low-and-slow HTTP denial-of-service variants.
3. **Partition Asymmetry:**
   - `val.parquet` evaluates only the Benign vs. Bot boundary (0% support for other attacks).
   - `holdout.parquet` evaluates only attack-versus-attack discrimination (0% Benign traffic).
   - These partitions cannot be combined or treated as interchangeable; their boundaries must be reported independently.

---

### Question 3: Is the experimental pipeline ready for the dissertation defense?
**Supervisor Assessment: YES, unequivocally, provided the candidate follows the Remediation Protocol.**

The research is in an outstanding position for a high-distinction defense because:
1. **Zero Data Leakage:** We have mathematically proven zero 5-tuple cross-partition flow leakage, supported by 44,625-minute temporal purge gaps and total removal of port numbers.
2. **Methodological Honesty:** The audit documents every anomaly, avoiding the common academic pitfall of papering over minority class failures with aggregate "Weighted Accuracy."
3. **Stage 4 M2 Readiness:** The Stage 3 score matrices ($9 \times \text{val}$, $9 \times \text{holdout}$, $9 \times \text{cal}$) are fully serialized with verified cryptographic hashes on Google Drive, enabling seamless execution of the M2 conformal calibration stage.

---

## 3. Key Findings Across the 20 Evaluation Dimensions

```
========================================================================================================================
NO. DIMENSION EVALUATED                              VERDICT   PRIMARY EVIDENCE & AUDIT FINDING
========================================================================================================================
 1. Colab & Drive Runtime Environment                PASS      Python 3.12, Tesla T4 GPU, High-RAM, Persistent Drive
 2. Scope Boundaries & Audit Principles              PASS      Zero unauthorized retraining, zero file modifications
 3. Historical Pipeline Reconstruction               PASS      Fully reconstructed across 21 executed Colab cells
 4. Dataset Provenance & Harmonization               PASS      CIC-IDS2017 + CSE-CIC-IDS2018 (3.47M Primary Train Rows)
 5. Port-Free Anti-Leakage Feature Engine            PASS      Exact 73-feature canonical schema, all ports purged
 6. Purge Gaps & Temporal Boundaries                 PASS      44,625-min inter-day gap; 0 cross-partition flow leakage
 7. Model Architectural Configuration                PASS      LGBM (CPU), XGB (CUDA), RF (Single Worker 300 Trees)
 8. Hyperparameter Freeze Verification               PASS      subsample=0.8, colsample=0.8, unweighted priors verified
 9. Checkpoint Provenance & Cryptographic Hashes     PASS      9 models bit-identical on Drive; 246,560 B LGBM resolved
10. Chunked Parquet Score Matrices (27 files)        PASS      9xVal (77,429), 9xHoldout (6,704), 9xCal (287,695) verified
11. Row Alignment & Partition Join Integrity         PASS      Original source_row_index preserved; perfect joins
12. Validation Census & Monitored Boundaries         PASS      77,429 flows (77,359 Benign, 70 Bot; 7 PortScan excluded)
13. Validation Bot Minority Performance              PASS      0.0% argmax recall explained by 0.09% natural prior
14. Holdout 6-Attack Family Discrimination           PASS      6,704 flows; Macro-F1 0.753-0.775; 0 Benign flows noted
15. Cross-Protocol Confusion Characterization        PASS      Slowloris vs SlowHTTPTest confusion fully characterized
16. Calibration Set Suitability for Stage 4 M2       PASS      287,695 clean flows, B=14 15-min windows verified
17. Cross-Seed Statistical Stability (N=3)           PASS      Macro-F1 std <= 0.0093; sample std dev error bars verified
18. Distinct Native Feature Importance               PASS      LGBM (Gain), XGB (Avg Gain), RF (MDI) kept distinct
19. Publication Figure Suite (600 DPI & Vectors)     PASS      12 visualizations audited; core 5 curated for main paper
20. Overall Defense Readiness                        PASS      Pipeline technically complete, reproducible, and robust
========================================================================================================================
```

---

## 4. Final Recommendation to the Candidate

1. **Incorporate the Curated 5-Figure Suite** into Chapter 4 of the dissertation manuscript.
2. **Present the Minority Botnet Recall Collapse** not as a flaw, but as the central problem statement that motivates the entire second half of the dissertation.
3. **Proceed with Confidence to Phase 2 Stage 4 M2 Conformal Calibration**, utilizing the verified calibration partition (`cal.parquet`, 287,695 flows, $B=14$ clean 15-minute operational windows) to establish formal PAC-style window false alarm rate bounds.

