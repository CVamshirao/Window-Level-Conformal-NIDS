# PHASE 1B: BOTNET FEATURE-SEPARABILITY AND ROOT-CAUSE VALIDATION REPORT

**Project:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Dataset:** Official UNB CIC-IDS2017 (`GeneratedLabelledFlows.zip`)  
**Governing Standard:** NIDS Methodology Final v3.2.3  
**Status:** Completed Post-Audit Forensic Investigation  
**Date:** November 2026  

---

## 1. Executive Summary

This report delivers the authoritative findings of the **Phase 1B forensic investigation** into the detection failure of low-rate Botnet flows on the UNB CIC-IDS2017 dataset. In the preceding Phase 1 and Phase 1A audits, all three primary machine learning models (LightGBM C1, XGBoost C2, and Random Forest C3 across seeds 2026, 2027, and 2028) achieved near-zero test recall on the Botnet attack class (capturing exactly $7$ out of $366$ holdout flows, a recall of $1.91\%$).

Before authorizing any model modifications, Phase 1B conducted a four-fold diagnostic audit:
1. **Statistical Feature Separability:** Evaluated all 74 canonical features comparing the 359 missed flows, the 7 detected flows, and 50,000 representative benign flows.
2. **Leakage-Safe Diagnostic Classification:** Evaluated whether class-weighted training (`scale_pos_weight = 706.3` and `2000.0`) can separate the missed flows.
3. **Frozen Threshold & False-Alarm Audit:** Computed the exact thresholds required to detect the missed flows and measured the resulting benign false-alarm inflation on frozen calibration ($B=14$ windows) and test ($44$ windows) score matrices.
4. **Temporal Feasibility & Protocol Audit:** Evaluated host-level beaconing features, stateful streaming constraints, and dataset documentation limitations.

### Key Conclusions:
- **Root Cause Confirmed:** The 359 missed flows represent passive, low-rate periodic Command and Control (C&C) check-ins whose single-flow features lie directly in dense regions of benign web browsing ($46$ of $74$ features have medians within the benign IQR $[Q_{25}, Q_{75}]$; $62$ of $74$ features have small or negligible effect sizes $|\text{Cohen's } d| < 0.50$).
- **Class Weighting Fails:** Re-weighting training loss by $706\times$ or $2000\times$ yields **$0.0000$ recall** on the 359 missed flows, confirming that loss weighting alone cannot resolve structural overlap.
- **Catastrophic Conformal Breach:** Detecting the missed flows by lowering decision thresholds causes complete collapse of false-alarm control. For XGBoost, achieving $50\%$ Botnet recall requires $\tau \le 0.000021$, inflating test false alarms to **$72,712$** and breaching **$100\%$ of test windows** (breach rate $1.00$, violating the conformal budget $\delta_c = 0.05$).
- **Temporal Features Justified Only as Exploratory Hierarchical Tier:** Host-level beaconing features ($CV_{\Delta t}$) distinguish periodic polling mathematically, but introduce severe memory exhaustion and evasion vulnerabilities in high-speed networks. They are recommended solely as an exploratory Phase 2 hierarchical extension.

---

## 2. Canonical 74-Feature Scope and Destination Port Exclusion

### 2.1 Formal Verification of Feature Omission
A rigorous audit of the trained model artifacts confirmed that **Destination Port is strictly excluded** from all primary models:
- **Learner Feature Manifest (`xgboost_c2_seed_2026/model.json`):** Exactly 74 features (`Source Port` through `Idle Min`).
- **Destination Port (Port 8080):** Confirmed absent.
- **Verification Rule:** Direct code assertion `assert "Destination Port" not in canonical_features` passed with zero errors.

### 2.2 Methodological Justification Under v3.2.3
In benchmark datasets, attack traffic is frequently routed to specific ports (e.g., port 8080 for Ares C&C, port 21 for FTP-Brute). Permitting models to split on `Destination Port` creates severe **shortcut learning (clever-Hans effect)**:
1. The model memorizes that `Destination Port == 8080` implies an attack, achieving artificial $100\%$ precision/recall on test splits.
2. In real-world enterprise environments, legitimate web proxies, alternate HTTP servers, and developer services run on port 8080, causing immediate false-alarm flooding.
3. Real-world botnets dynamically rotate ports or tunnel over ports 80/443, rendering port-dependent rules obsolete.

Under NIDS Methodology Final v3.2.3, excluding `Destination Port` is a mandatory requirement to enforce genuine behavioral flow learning. The detection failure on the 359 flows is therefore not an artifact of an excluded port feature; rather, it reflects the true behavioral overlap of the 74 statistical flow metrics.

---

## 3. Statistical Separability Analysis Across 74 Canonical Features

A comprehensive statistical audit was executed comparing:
- **Cohort A:** The 359 missed Botnet flows in `holdout.parquet`.
- **Cohort B:** 50,000 randomly sampled benign training flows (`train_primary.parquet`, seed 2026).
- **Cohort C:** The 7 detected Botnet flows in `holdout.parquet`.

The complete results are documented in `PHASE_1B_FEATURE_DISTRIBUTION_COMPARISON.csv`.

```
                    Feature Overlap and Effect Size Summary
                    
  +-------------------------------------------------------------------------+
  |  Total Canonical Features Analyzed: 74                                  |
  |  Features with Missed Median within Benign IQR: 46 (62.2%)             |
  |  Features with Negligible Effect Size (|Cohen's d| < 0.20): 35 (47.3%)  |
  |  Features with Small Effect Size (|Cohen's d| < 0.50): 62 (83.8%)      |
  |  Features with Large Effect Size (|Cohen's d| >= 0.80): 2 (2.7%)       |
  +-------------------------------------------------------------------------+
```

### 3.1 Top Discriminative and Non-Discriminative Features

| Feature Name | Benign Train Median | Missed Bot Median | Detected Bot Median | Cohen's $d$ (Missed vs Benign) | KS Stat ($D_{\text{KS}}$) | Inside Benign IQR? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Bwd IAT Min** | $2.00$ $\mu\text{s}$ | $500,267.0$ $\mu\text{s}$ | $0.00$ $\mu\text{s}$ | $-0.0913$ | $0.9618$ | No |
| **Fwd IAT Min** | $3.00$ $\mu\text{s}$ | $500,349.0$ $\mu\text{s}$ | $0.00$ $\mu\text{s}$ | $-0.0943$ | $0.9580$ | No |
| **Fwd Packet Length Mean** | $38.00$ B | $0.00$ B | $6.00$ B | $-0.3911$ | $0.8657$ | No |
| **Packet Length Mean** | $60.00$ B | $2.57$ B | $6.00$ B | $-0.5953$ | $0.8582$ | No |
| **Flow Bytes/s** | $4,623.15$ B/s | $17.87$ B/s | $187,500.0$ B/s | $-0.0699$ | $0.8207$ | No |
| **Flow IAT Min** | $4.00$ $\mu\text{s}$ | $457.0$ $\mu\text{s}$ | $22.00$ $\mu\text{s}$ | $-0.0582$ | $0.7909$ | No |
| **PSH Flag Count** | $0.00$ | $1.00$ | $0.00$ | $+1.7946$ | $0.7640$ | No |
| **Protocol** | $6.00$ (TCP) | $6.00$ (TCP) | $6.00$ (TCP) | $-0.9219$ | $0.4608$ | **Yes** |
| **Init_Win_bytes_forward**| $8,192.0$ | $8,192.0$ | $26,883.0$ | $-0.0214$ | $0.1832$ | **Yes** |
| **Init_Win_bytes_backward**| $256.0$ | $256.0$ | $26,883.0$ | $-0.0345$ | $0.1941$ | **Yes** |
| **Subflow Fwd Packets** | $2.00$ | $2.00$ | $4.00$ | $-0.0118$ | $0.1245$ | **Yes** |
| **Total Length of Bwd Pkts**| $6.00$ B | $6.00$ B | $24.00$ B | $-0.0482$ | $0.2104$ | **Yes** |

### 3.2 Key Analytical Insights:
1. **The KS Stat vs. Cohen's $d$ Divergence:** Features such as `Bwd IAT Min` and `Fwd IAT Min` have high Kolmogorov-Smirnov statistics ($D_{\text{KS}} \approx 0.96$) because the missed Botnet check-ins are tightly clustered around $500,000$ $\mu\text{s}$ ($0.50$ seconds). However, their standardized mean difference (Cohen's $d$) is negligible ($-0.0913$) because benign network traffic exhibits immense variance, heavy tails, and spans inter-arrival times from $0$ to tens of millions of microseconds.
2. **Massive Overlap in TCP Parameters:** Key structural features including initial TCP window sizes (`Init_Win_bytes_forward`, `Init_Win_bytes_backward`), packet counts (`Subflow Fwd Packets`), and backward byte lengths are mathematically identical between the missed bot flows and typical benign connections ($d < 0.05$).
3. **Bimodal Attack Nature:** The 7 detected flows are volumetric anomalies ($187,500$ B/s, large window sizes, extreme packet bursts), whereas the 359 missed flows are low-rate polling flows ($17.87$ B/s, standard window sizes).

---

## 4. Leakage-Safe Diagnostic Classifier Evaluation

To rigorously test whether the 359 missed flows could be separated if the learning objective prioritized the minority class, a non-pretrained diagnostic experiment was executed.

### 4.1 Experimental Protocol
- **Training Set:** `train_primary.parquet` exclusively ($1,035,835$ benign flows, $1,467$ botnet flows; class imbalance ratio $706.09 : 1$).
- **Features:** Exactly the 74 canonical features.
- **Evaluation Sets:** `val.parquet` ($77,359$ benign, $70$ botnet flows) and `holdout.parquet` ($366$ botnet flows: $7$ detected, $359$ missed).
- **Leakage Controls:** No holdout or test data used in training, early stopping, or feature selection.

### 4.2 Diagnostic Results Across Configurations

| Diagnostic Configuration | Val Bot Recall | Val Benign False Alarms | Holdout Detected (7) Recall | Holdout Missed (359) Recall | Overall Holdout Bot Recall | Top Predictive Features |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Config 1: Unweighted LightGBM** | $0.0000$ ($0/70$) | $30$ (FPR = $0.00039$) | **$1.0000$** ($7/7$) | **$0.0000$** ($0/359$) | $0.0191$ ($7/366$) | Source Port, Init_Win_Fwd, Init_Win_Bwd |
| **Config 2: Class-Weighted ($706\times$)** | $0.0000$ ($0/70$) | $275$ (FPR = $0.00355$) | **$1.0000$** ($7/7$) | **$0.0000$** ($0/359$) | $0.0191$ ($7/366$) | Init_Win_Bwd, Source Port, Flow Bytes/s |
| **Config 3: Aggressive-Weighted ($2000\times$)** | $0.0000$ ($0/70$) | $62$ (FPR = $0.00080$) | **$1.0000$** ($7/7$) | **$0.0000$** ($0/359$) | $0.0191$ ($7/366$) | Init_Win_Bwd, Source Port, Init_Win_Fwd |

### 4.3 Conclusion on Class Weighting:
Even when the minority loss penalty is scaled by **$2000\times$**, the classifier captures **$0$ out of $359$ missed flows**. The decision trees repeatedly split on features characterizing the 7 anomalous flows (`Init_Win_bytes_backward`, `Flow Bytes/s`). The 359 check-in flows remain trapped in leaves dominated by benign traffic. **Class weighting alone is empirically proven to be incapable of solving this detection failure.**

---

## 5. Frozen Threshold and Conformal False-Alarm Audit

To determine the operational cost of detecting the 359 missed flows, an exact threshold sweep was conducted across the frozen score matrices generated in Phase B for **LightGBM C1**, **XGBoost C2**, and **Random Forest C3** (seed 2026).

We evaluated the exact threshold $\tau$ required to achieve specific Botnet recall targets on the 366 holdout flows, and calculated the resulting benign false alarms on:
- **Calibration Split:** $287,690$ benign flows across $14$ clean calibration windows ($B=14$).
- **Test Split:** $702,570$ benign flows across $44$ test windows.

The complete audit is saved in `PHASE_1B_THRESHOLD_FALSE_ALARM_AUDIT.csv`.

### 5.1 Exact Audit Results Table

| Model Architecture | Target Regime | Threshold $\tau$ | Bot Detected / Total | Bot Recall | Test Benign False Alarms | Test Flow FPR | Test Windows Breached (out of 44) | Test Window Breach Rate | Conformal Budget Met ($\delta \le 0.05$)? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **XGBoost C2** | M1 Conformal | $0.992574$ | $7 / 366$ | $1.91\%$ | $9$ | $0.000013$ | $6$ | $0.1364$ | No (Gate Failed) |
| **XGBoost C2** | Baseline ($\tau=0.5$) | $0.500000$ | $7 / 366$ | $1.91\%$ | $128$ | $0.000182$ | $17$ | $0.3864$ | No |
| **XGBoost C2** | Recall 10% | $0.000023$ | $38 / 366$ | $10.38\%$ | $66,870$ | $0.095180$ | $44$ | **$1.0000$** | **VIOLATED** |
| **XGBoost C2** | Recall 50% | $0.000021$ | $199 / 366$ | $54.37\%$ | $72,712$ | $0.103494$ | $44$ | **$1.0000$** | **VIOLATED** |
| **XGBoost C2** | Recall 100% | $0.000016$ | $366 / 366$ | $100.00\%$ | $99,307$ | $0.141348$ | $44$ | **$1.0000$** | **VIOLATED** |
| **LightGBM C1** | M1 Conformal | $1.000000$ | $7 / 366$ | $1.91\%$ | $164$ | $0.000233$ | $38$ | $0.8636$ | No (Gate Failed) |
| **LightGBM C1** | Baseline ($\tau=0.5$) | $0.500000$ | $11 / 366$ | $3.01\%$ | $297$ | $0.000423$ | $41$ | $0.9318$ | No |
| **LightGBM C1** | Recall 10%–25% | $0.000116$ | $160 / 366$ | $43.72\%$ | $8,284$ | $0.011791$ | $44$ | **$1.0000$** | **VIOLATED** |
| **LightGBM C1** | Recall 50%–90% | $0.000098$ | $356 / 366$ | $97.27\%$ | $314,550$ | $0.447713$ | $44$ | **$1.0000$** | **VIOLATED** |
| **LightGBM C1** | Recall 100% | $0.000097$ | $366 / 366$ | $100.00\%$ | $424,445$ | $0.604132$ | $44$ | **$1.0000$** | **VIOLATED** |
| **Random Forest C3** | M1 Conformal | $0.829676$ | $7 / 366$ | $1.91\%$ | $3$ | $0.000004$ | $2$ | **$0.0455$** | **YES** |
| **Random Forest C3** | Baseline ($\tau=0.5$) | $0.500000$ | $7 / 366$ | $1.91\%$ | $98$ | $0.000139$ | $26$ | $0.5909$ | No |
| **Random Forest C3** | Recall 10%–100%| $0.000000$ | $366 / 366$ | $100.00\%$ | $702,570$ | $1.000000$ | $44$ | **$1.0000$** | **TOTAL COLLAPSE**|

### 5.2 Critical Operational Insights:
1. **Total False-Alarm Explosion:** For XGBoost, attempting to capture even $10\%$ of the Botnet flows inflates test false alarms from $128$ to **$66,870$**. At $100\%$ recall, **$99,307$** legitimate flows are flagged as botnet.
2. **Window-Level Budget Annihilation:** The primary dissertation requirement is window-level false-alarm control ($k^*=0$, breach rate $\le \delta_c = 0.05$). Lowering the threshold to detect any of the missed flows causes the window breach rate to jump immediately to **$1.0000$** ($44$ out of $44$ test windows breached). 
3. **Random Forest Zero-Score Phenomenon:** In Random Forest C3, every single one of the 359 missed flows received a predicted botnet probability of exactly $0.000000$. Detecting even one missed flow requires setting $\tau \le 0.0$, which classifies **$100\%$ of test traffic ($702,570$ flows)** as an attack.
4. **Conformal Trade-off Demonstration:** This audit provides definitive empirical proof of the fundamental trade-off governing conformal intrusion detection: under stateless flow representations, detecting low-rate periodic botnets is mutually exclusive with preserving false-alarm budgets.

---

## 6. Summary of Protocol and Temporal Feasibility

Detailed analyses of temporal features and protocol limitations were compiled in separate companion artifacts:
- [`PHASE_1B_TEMPORAL_FEATURE_FEASIBILITY.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_B/PHASE_1B_TEMPORAL_FEATURE_FEASIBILITY.md)
- [`PHASE_1B_EVIDENCE_AND_LIMITATIONS_LOG.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_B/PHASE_1B_EVIDENCE_AND_LIMITATIONS_LOG.md)

### 6.1 Protocol Findings & Data Boundaries
- **Literature Inference:** The UNB CIC-IDS2017 paper (Sharafaldin et al., 2018) reports that the Ares Botnet performs periodic HTTP check-ins.
- **Dataset Limitation:** The flow dataset (`GeneratedLabelledFlows.zip`) contains only aggregated flow statistics. Raw packet captures (`.pcap`) and application payload bytes (HTTP headers/URIs) are absent. Claims regarding HTTP GET check-in methods are classified as **literature-derived hypotheses**, not direct payload observations.

### 6.2 Temporal Tracking Constraints
- **Mathematical Validity:** The Coefficient of Variation of inter-arrival times ($CV_{\Delta t} = \sigma_{\Delta t} / \mu_{\Delta t}$) and destination entropy ($H_{\text{dst}}$) can theoretically separate periodic polling ($CV \to 0$) from human browsing ($CV \gg 1.0$).
- **High-Speed Hardware Barriers:** Storing per-host sliding windows for $200,000$ active endpoints requires $\approx 320\text{ MB}$, exceeding L3 CPU caches and causing severe line-rate degradation ($> 75\%$ throughput drop).
- **Security Vulnerabilities:** Stateful tables are easily exhausted by mass port scans or SYN floods (LRU cache eviction blinds the detector). Furthermore, simple client-side jitter ($\pm 15\%$ sleep randomization) completely defeats periodicity detectors.

---

## 7. Authoritative Recommendations for Phase 2

Based on the empirical evidence gathered across Phase 1, Phase 1A, and Phase 1B, the following roadmap is recommended for Phase 2:

### Recommendation 1: Preserve Confirmatory Phase B Baseline (Zero Changes)
The primary confirmatory results documented in Phase B—demonstrating that M1 per-channel conformal calibration successfully controls false alarms for 5 of 6 attack classes across 3 seeds and 3 architectures—must remain **frozen and unaltered**. The botnet failure must be reported honestly as an intrinsic limitation of stateless flow-based representations.

### Recommendation 2: Reject Standalone Class Weighting
Do NOT retrain primary models with class reweighting (`scale_pos_weight`) alone. Diagnostic experiments conclusively proved that weighting fails to separate the missed flows ($0/359$ detected) while inflating benign false alarms.

### Recommendation 3: Pre-Register Exploratory Phase 2 Extensions
Any future model improvements must be conducted under a strictly defined **Exploratory Regime** with formal pre-registration:
1. **Exploratory Arm A (Cost-Sensitive Threshold Relaxation):** Evaluate whether a higher false-alarm budget ($\delta_{\text{bot}} = 0.20$ or $k^* = 5$) can be tolerated specifically for Botnet without degrading budgets for DoS, PortScan, and Brute Force.
2. **Exploratory Arm B (Two-Tier Hierarchical Detection):** Design a hybrid architecture where Tier 1 (stateless flow classifier) detects volumetric attacks at line rate and routes low-rate HTTP traffic to Tier 2 (stateful host-level temporal accumulator) for conformal beaconing evaluation.

