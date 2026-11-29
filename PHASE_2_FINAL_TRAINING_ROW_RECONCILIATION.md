# PHASE 2: FINAL TRAINING ROW RECONCILIATION AND CENSUS SPECIFICATION

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Frozen Audit Specification  
**Training Execution Gate:** **STRICTLY BLOCKED — ZERO TRAINING RUNS EXECUTED**  
**Date:** November 2026  

---

## 1. Executive Summary & Core Reconciliations

This document establishes the authoritative census, mathematical reconciliation, and architectural separation between the **Physical Candidate Training Dataset** and the **Final Seven-Class Model-Fitting Dataset** for Phase 2 Stage 3 model training.

Under the governing standard of NIDS Methodology Final v3.2.3, the primary model is trained on a strictly closed 7-class taxonomy (BENIGN plus six monitored attack channels: FTP-Brute, DoS-Slowloris, DoS-Slowhttptest, DoS-GoldenEye, Web, and Bot). All open-world attack classes (DoS-Hulk, DDoS-LOIC-HTTP, DDoS-HOIC, DDoS-LOIC-UDP, SSH-Brute, Infiltration, PortScan, and Heartbleed) are strictly isolated into holdout and test partitions to benchmark out-of-distribution behavior and empirical false-alarm resistance under conformal thresholds.

### Key Numerical Reconciliations:
1. **CIC-IDS2017 Training Split:** Exactly **$1,062,665$ rows** ($1,035,835$ clean benign flows + $26,830$ monitored attack flows).
2. **CSE-CIC-IDS2018 Selected Candidate Pool:** Exactly **$3,500,000$ rows** ($2,000,000$ clean benign flows + $403,525$ monitored attack flows + $1,096,475$ excluded open-world candidate flows).
3. **Combined Selected Physical Candidate Rows:** Exactly **$4,562,665$ rows** ($1,062,665 + 3,500,000$).
4. **Combined Seven-Class Model-Fitting Corpus:** Exactly **$3,466,190$ rows** ($1,062,665 + 2,403,525$).
   - Benign flows: **$3,035,835$** ($1,035,835 + 2,000,000$).
   - Monitored attack flows: **$430,355$** ($26,830 + 403,525$).
5. **Excluded Open-World Flows in Candidate Pool:** Exactly **$1,096,475$ flows** ($3,500,000 - 2,403,525$). These flows belong to open-world categories and are **strictly excluded from model fitting**.
6. **Purge of Stale Figure $4,537,302$:** The previous pooled figure of $4,537,302$ was stale because it added an outdated 2017 count of $1,037,302$ (which omitted $25,363$ valid flows prior to the Phase 2 harmonization audit) to $3,500,000$. It is now permanently purged and replaced across all ledgers, manifests, and notebooks by **$4,562,665$** (physical candidate pool) and **$3,466,190$** (model-fitting corpus).

---

## 2. Explicit Two-Dataset Architecture

To guarantee complete reproducibility and eliminate any potential for data contamination or conceptual confusion, Phase 2 implements two explicit, decoupled dataset specifications:

```
+----------------------------------------------------------------------------------------------------+
|                                    DATASET ARCHITECTURAL SEPARATION                                |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|   1. PHYSICAL CANDIDATE POOL (N = 4,562,665)                                                       |
|   +---------------------------------------+----------------------------------------------------+   |
|   | CIC-IDS2017 Training Split            | CSE-CIC-IDS2018 Candidate Ingestion Pool           |   |
|   | N = 1,062,665                         | N = 3,500,000                                      |   |
|   | (1,035,835 Benign + 26,830 Monitored) | (2,000,000 Benign + 403,525 Monitored + 1,096,475 OW)|
|   +---------------------------------------+----------------------------------------------------+   |
|                                                              |                                     |
|                                            [ 7-Class Filter & Isolation Gate ]                     |
|                                                              |                                     |
|                                                              v                                     |
|                                           +------------------------------------+                   |
|                                           | EXCLUDED OPEN-WORLD ATTACK FLOWS   |                   |
|                                           | N = 1,096,475                      |                   |
|                                           | - DDoS-LOIC-HTTP: 578,241          |                   |
|                                           | - DDoS-HOIC:      280,000          |                   |
|                                           | - DDoS-LOIC-UDP:  150,000          |                   |
|                                           | - Infiltration:    68,871          |                   |
|                                           | - SSH-Brute:       19,363          |                   |
|                                           | [ Routed strictly to Holdout/Test] |                   |
|                                           +------------------------------------+                   |
|                                                                                                    |
|   2. FINAL SEVEN-CLASS MODEL-FITTING CORPUS (N = 3,466,190)                                        |
|   +--------------------------------------------------------------------------------------------+   |
|   | Class 0: BENIGN            --> 3,035,835 flows (1,035,835 from 2017 + 2,000,000 from 2018)  |   |
|   | Class 1: FTP-Brute         -->   122,364 flows (    6,351 from 2017 +   116,013 from 2018)  |   |
|   | Class 2: DoS-Slowloris     -->    11,224 flows (    4,633 from 2017 +     6,591 from 2018)  |   |
|   | Class 3: DoS-Slowhttptest  -->    88,340 flows (    4,400 from 2017 +    83,940 from 2018)  |   |
|   | Class 4: DoS-GoldenEye     -->    33,140 flows (    8,235 from 2017 +    24,905 from 2018)  |   |
|   | Class 5: Web               -->     2,106 flows (    1,744 from 2017 +       362 from 2018)  |   |
|   | Class 6: Bot               -->   173,181 flows (    1,467 from 2017 +   171,714 from 2018)  |   |
|   | TOTAL MODEL-FITTING FLOWS  --> 3,466,190 flows                                             |   |
|   +--------------------------------------------------------------------------------------------+   |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. Forensic Trace of the Stale $4,537,302$ Count

The origin and resolution of the stale count are documented below:
1. **Pre-Audit Outdated 2017 Count:** In early Phase 1 iterations, an intermediate export of the CIC-IDS2017 training set yielded $1,037,302$ rows due to the inadvertent omission of $25,363$ valid benign records during an early timestamp partitioning script.
2. **Erroneous Addition:** When combining this interim file with the $3,500,000$ CSE-CIC-IDS2018 candidate extraction pool, the ledger recorded $1,037,302 + 3,500,000 = 4,537,302$ rows.
3. **Harmonization Restoration:** Phase 2 dataset reconciliation verified that the clean, authoritative CIC-IDS2017 training partition contains exactly **$1,062,665$ rows** (as verified in `data/processed/train_primary.parquet`).
4. **Correction:** The physical candidate sum is $1,062,665 + 3,500,000 = \mathbf{4,562,665\text{ rows}}$.
5. **Model-Fitting Separation:** Because the $3,500,000$ candidate pool contains $1,096,475$ open-world flows, the actual rows used to fit the 7-class estimators are $1,062,665 + (3,500,000 - 1,096,475) = 1,062,665 + 2,403,525 = \mathbf{3,466,190\text{ rows}}$.

The stale figure $4,537,302$ has been completely purged from all configuration files, markdown documentation, manifests, and Jupyter notebook cells.

---

## 4. Complete Census of the Final Seven-Class Model-Fitting Dataset

The 3,466,190 flows in the final model-fitting dataset are partitioned across classes as follows:

| Class ID | Canonical Label | CIC-IDS2017 Flows | CSE-CIC-IDS2018 Flows | Combined Model-Fitting Flows | Relative Class Share |
|---|---|---|---|---|---|
| **0** | **BENIGN** | $1,035,835$ | $2,000,000$ | **$3,035,835$** | $87.5842\%$ |
| **1** | **FTP-Brute** | $6,351$ | $116,013$ | **$122,364$** | $3.5302\%$ |
| **2** | **DoS-Slowloris** | $4,633$ | $6,591$ | **$11,224$** | $0.3238\%$ |
| **3** | **DoS-Slowhttptest** | $4,400$ | $83,940$ | **$88,340$** | $2.5486\%$ |
| **4** | **DoS-GoldenEye** | $8,235$ | $24,905$ | **$33,140$** | $0.9561\%$ |
| **5** | **Web** | $1,744$ | $362$ | **$2,106$** | $0.0608\%$ |
| **6** | **Bot** | $1,467$ | $171,714$ | **$173,181$** | $4.9963\%$ |
| **Total** | **All 7 Classes** | **$1,062,665$** | **$2,403,525$** | **$3,466,190$** | **$100.0000\%$** |

### Breakdown of Monitored Attack Channels ($K=6$):
- **Total Monitored Attack Flows:** $26,830$ (2017) $+ 403,525$ (2018) $= \mathbf{430,355\text{ flows}}$ ($12.4158\%$ of model-fitting dataset).
- **Botnet Sample Expansion:** The Bot channel increases from $1,467$ flows in Phase 1 to **$173,181$ flows** in Phase 2, resolving the Phase 1 sample-sparsity bottleneck identified in Phase 1B forensics.
- **Web Attack Sample Expansion:** The Web channel comprises $1,744$ flows from 2017 and $362$ flows from 2018 Day A, giving a total of **$2,106$ flows**.

---

## 5. Explicit Accounting of Excluded Open-World Candidate Rows

The 3,500,000 CSE-CIC-IDS2018 candidate extraction pool contains $1,096,475$ open-world flows that are strictly excluded from the model-fitting dataset:

| Attack Category | Candidate Pool Flows | Model-Fitting Status | Evaluation Split | Exclusion Rationale under v3.2.3 |
|---|---|---|---|---|
| **DDoS-LOIC-HTTP** | $578,241$ | **EXCLUDED (0 in Train)** | Test Partition | Open-world attack category; evaluated out-of-distribution. |
| **DDoS-HOIC** | $280,000$ | **EXCLUDED (0 in Train)** | Test Partition | Open-world attack category; evaluated out-of-distribution. |
| **DDoS-LOIC-UDP** | $150,000$ | **EXCLUDED (0 in Train)** | Test Partition | High-rate UDP flood; evaluated out-of-distribution. |
| **Infiltration Candidate** | $68,871$ | **EXCLUDED (0 in Train)** | Test Partition | Multi-stage infiltration; evaluated out-of-distribution. |
| **SSH-Brute Candidate** | $19,363$ | **EXCLUDED (0 in Train)** | Test Partition | Separate brute-force protocol; evaluated in test partition. |
| **Total Excluded** | **$1,096,475$** | **EXCLUDED (0 in Train)** | **Holdout & Test** | **Preserves K=6 Monitored Attack Taxonomy** |

### Leakage Gate Verification:
A programmatic assertion in the Colab training pipeline enforces:
```python
assert len(train_df[train_df['norm_label'].isin(['DOS-HULK', 'DDOS', 'PORTSCAN', 'SSH-BRUTE', 'INFILTRATION', 'HEARTBLEED'])]) == 0
assert len(train_df) == 3466190
```
This guarantees zero open-world label leakage into model parameter estimation.

---

## 6. Preprocessing & Feature Hygiene Assertions

1. **Feature Dimensionality:** Exactly **73 common numeric features** are retained across both datasets.
2. **Port Exclusion:** `Source Port` and `Destination Port` are strictly omitted from all model inputs, preventing port-number overfitting and preserving packet-level protocol invariance.
3. **Split Isolation:**
   - Imputation medians are computed **strictly on the $3,466,190$ training rows** and frozen.
   - 99.9th percentile clipping limits are computed **strictly on the $3,466,190$ training rows** and frozen.
   - MinMax / Standard scalers are fitted **strictly on the $3,466,190$ training rows** and frozen.
   - Validation, calibration, holdout, and test sets are transformed strictly using these frozen parameters.

---

## 7. Audit Sign-Off

The two-dataset reconciliation is mathematically complete, verifiable, and locked into `PHASE_2_FINAL_TRAINING_ROW_CENSUS.csv`. No training operations will be performed until explicit authorization is granted.

