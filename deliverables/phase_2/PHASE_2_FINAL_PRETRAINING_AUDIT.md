# PHASE 2: FINAL PRE-TRAINING AUDIT AND METHODOLOGY RECONCILIATION REPORT

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Methodology:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** COMPLETE PRE-TRAINING RECONCILIATION & AUDIT SIGN-OFF  
**Training Gate:** **STRICTLY FROZEN — ZERO RETRAINING AUTHORIZED WITHOUT USER APPROVAL**  
**Date of Audit:** November 2026  

---

## 1. Executive Summary & Audit Mandate

Prior to authorizing new model training across the combined **UNB CIC-IDS2017** and **AWS CSE-CIC-IDS2018** datasets, a comprehensive forensic reconciliation was executed to resolve five critical pre-training discrepancies identified in earlier project audits:
1. **Class Taxonomy Alignment:** Restoring the authoritative $K=6$ monitored attack channel structure from Methodology v3.2.3 and segregating open-world categories.
2. **CIC-IDS2017 Physical Row Reconciliation:** Formally accounting for the $3,119,345$ raw lines, $288,602$ corrupt trailing rows, $2,830,743$ valid non-null flows, and the historical $2,827,829$ cleaned flow benchmark.
3. **Botnet Label Accounting & Census:** Tracing the $1,966$ raw 2017 Botnet flows across partitions, debunking an early scratchpad typo ($700 + 150 + 366$), and auditing the $286,191$ Botnet flows in CSE-CIC-IDS2018.
4. **Chronological Split Architecture:** Establishing campaign-isolated, chronological splits across 2017 and the 10 days of 2018, enforcing 15-minute purge buffers and uncapped evaluation.
5. **73-Feature Common Schema:** Validating the feature mapping, justifying the exclusion of `Source Port` and `Destination Port`, and locking training-only imputation and clipping.
6. **Conformal Budget & Epistemic Boundaries:** Reaffirming primary $\delta_{\text{joint}} = 0.10$ ($\delta_c = 0.016667$), the M2 feasibility gate fallback rule, and establishing that cross-dataset evaluation is an uncertified empirical stress test.

All findings have been verified by direct inspection of raw CSVs, parquet partitions, AWS S3 storage, and formal code implementations.

---

## 2. Issue 1: Class Taxonomy and Monitored Attack Channels ($K=6$)

### 2.1 Monitored Channels vs. Background Traffic
Under NIDS Methodology Final v3.2.3, the primary intrusion detection system is formulated as a multi-class detector with $K=6$ monitored attack classes plus the benign background class ($C=7$ classes total):

| Channel ID | Monitored Channel Name | Primary Dataset Representation | Target Metric / Evaluation Protocol |
| :---: | :--- | :--- | :--- |
| **0** | `BENIGN` | Background Benign Traffic | Primary background class for conformal false-alarm calibration. |
| **1** | `FTP-BRUTE` | FTP-Patator (2017) / FTP-BruteForce (2018) | Monitored Channel 1 ($k^* = 0$ false alarms per 15-min window). |
| **2** | `DOS-SLOWLORIS` | DoS Slowloris (2017 / 2018) | Monitored Channel 2 ($k^* = 0$ false alarms per 15-min window). |
| **3** | `DOS-SLOWHTTPTEST` | DoS Slowhttptest (2017 / 2018) | Monitored Channel 3 ($k^* = 0$ false alarms per 15-min window). |
| **4** | `DOS-GOLDENEYE` | DoS GoldenEye (2017 / 2018) | Monitored Channel 4 ($k^* = 0$ false alarms per 15-min window). |
| **5** | `WEB` | Web Attacks: Brute Force, XSS, SQLi | Monitored Channel 5 ($k^* = 0$ false alarms per 15-min window). |
| **6** | `BOT` | Ares Botnet (2017 / 2018) | Monitored Channel 6 ($k^* = 0$ false alarms per 15-min window). |

### 2.2 Segregation of Open-World and Additional Attacks
In accordance with Methodology v3.2.3 Section 4, other attack categories present in the raw PCAP captures are **strictly withheld from the primary $K=6$ training loss** to preserve calibration channel stability and prevent loss domination:
- **DoS Hulk:** Massive volumetric flood ($231,073$ flows in 2017; $461,912$ flows in 2018). Evaluated strictly out-of-distribution as an open-world category. The isolated A7-H experimental arm is retained exclusively for sensitivity analysis.
- **DDoS (LOIC / HOIC):** Volumetric denial of service ($128,027$ flows in 2017; $1,264,253$ flows in 2018). Evaluated out-of-session in test partitions.
- **PortScan:** Reconnaissance traffic ($158,930$ flows in 2017). Evaluated as an open-world category in Friday test evaluation ($158,558$ flows).
- **SSH-Brute:** Evaluated as an open-world category in test partitions ($5,897$ flows in 2017; $187,589$ flows in 2018).
- **Infiltration & Heartbleed:** Extremely small sample support in 2017 ($N=36$ and $N=11$). Designated as Excluded-Tiny in 2017; Infiltration evaluated across multi-day campaigns in 2018.

---

## 3. Issue 2: CIC-IDS2017 Physical Row-Level Reconciliation

A persistent source of documentation confusion was the coexistence of three different row figures in project notes: $3,119,345$, $2,830,743$, and $2,827,829$. A forensic audit of the raw filesystem and preprocessing pipelines has established the exact physical derivation:

```
+-----------------------------------------------------------------------------------------------------+
|                                 CIC-IDS2017 ROW DERIVATION PIPELINE                                 |
+-----------------------------------------------------------------------------------------------------+
| 1. Physical Raw CSV Lines on Disk                      : 3,119,345                                  |
|    - Appended trailing corrupt block in Thursday-Web   : - 288,602                                  |
| 2. Valid Non-Null Raw Flows                            : 2,830,743 (Exact match to nan_inf_audit)   |
|    - Flow Bytes/s and Flow Packets/s non-finite values :     2,867 (Retained & Median Imputed)      |
|    - Exact Duplicate Flow Records                      :        47 (Documented historical drop)     |
| 3. Historical Literature Cleaned Benchmark             : 2,827,829 (= 2,830,743 - 2,867 - 47)       |
+-----------------------------------------------------------------------------------------------------+
```

### 3.1 Exact Per-File Census for CIC-IDS2017
Direct file auditing across all 8 raw CSVs in `data/raw/` yields the following exact census:

| Raw CSV Filename | Total Raw Lines | Valid Non-Null Rows | Corrupted Trailing Rows | Non-Finite (NaN/Inf) | Exact Duplicates | Retained under v3.2.3 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `Monday-WorkingHours.pcap_ISCX.csv` | 529,918 | 529,918 | 0 | 124 | 0 | 529,918 |
| `Tuesday-WorkingHours.pcap_ISCX.csv` | 445,909 | 445,909 | 0 | 258 | 0 | 445,909 |
| `Wednesday-workingHours.pcap_ISCX.csv` | 692,703 | 692,703 | 0 | 1,326 | 0 | 692,703 |
| `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv` | 458,968 | 170,366 | **288,602** | 27 | 47 | 170,366 |
| `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv` | 288,602 | 288,602 | 0 | 41 | 0 | 288,602 |
| `Friday-WorkingHours-Morning.pcap_ISCX.csv` | 191,033 | 191,033 | 0 | 185 | 0 | 191,033 |
| `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv` | 286,467 | 286,467 | 0 | 143 | 0 | 286,467 |
| `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv` | 225,745 | 225,745 | 0 | 763 | 0 | 225,745 |
| **TOTAL** | **3,119,345** | **2,830,743** | **288,602** | **2,867** | **47** | **2,830,743** |

### 3.2 Corrupted Trailing Block Identification
In `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`, the first $170,366$ lines contain legitimate flow data. At line $170,367$, an unformatted trailing block of exactly $288,602$ lines begins. Crucially, $288,602$ is the exact line count of `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv`, revealing that this was a concatenation artifact produced during the original dataset generation at UNB. Removing this corrupt block leaves exactly $2,830,743$ valid non-null flows.

### 3.3 Non-Finite Value Handling under Methodology v3.2.3
In earlier exploratory scripts and conventional literature, researchers dropped all non-finite rows ($2,867$) and exact duplicates ($47$), yielding $2,830,743 - 2,867 - 47 = 2,827,829$.
However, under **Methodology v3.2.3 (Decision D10)** and `deliverables/phase_A/nan_inf_row_audit.json`:
- Dropping non-finite flows introduces selection bias and violates flow-rate integrity.
- Therefore, **100% of the 2,867 non-finite rows are retained**.
- Missing and infinite values in `Flow Bytes/s` and `Flow Packets/s` are imputed using medians fitted **strictly on the Training partition**.
- The authoritative retained flow count for CIC-IDS2017 is exactly **2,830,743 flows**.

---

## 4. Issue 3: Botnet Label Accounting & Flow Census

### 4.1 Resolution of the CIC-IDS2017 Botnet Typo
An earlier project scratchpad reported a preliminary breakdown of $700 \text{ (Train)} + 150 \text{ (Val)} + 366 \text{ (Holdout)} = 1,216 \text{ Bot flows}$, creating a discrepancy with the known raw total of $1,966$ Bot flows.

Forensic verification of the saved partition parquets in `data/processed/` resolves this completely:

| Partition File | Actual Bot Flows Verified in Parquet | Scratchpad Typo Claim | Status & Cause |
| :--- | :---: | :---: | :--- |
| `train_primary.parquet` | **1,467** | 700 | Scratchpad typo (misstated 1,467 as 700). |
| `val.parquet` | **70** | 150 | Scratchpad typo (misstated 70 as 150). |
| `holdout.parquet` / Test | **366** | 366 | Exactly matched. |
| **Subtotal (Active)** | **1,903** | 1,216 | Typo accounted for exactly ($1,467 - 700 = +767$; $70 - 150 = -80$). |
| Quarantined in 15m Purge Buffers | **63** | 0 | Flows falling into 15-minute inter-campaign buffer zones. |
| **TOTAL RAW BOT FLOWS** | **1,966** | — | **$1,467 + 70 + 366 + 63 = 1,966$ exact physical match.** |

All $1,966$ raw Bot flows originate exclusively from `Friday-WorkingHours-Morning.pcap_ISCX.csv`.

### 4.2 CSE-CIC-IDS2018 Botnet Sample Support and Diversity
To address the severe sample limitation of 2017 ($N=1,966$), the official CSE-CIC-IDS2018 dataset was audited on AWS S3 (`s3://cse-cic-ids2018/`):
- **Audited File:** `Friday-02-03-2018_TrafficForML_CICFlowMeter.csv`
- **Total Physical Rows:** $1,048,576$ ($1$ header row, $762,384$ Benign flows, **$286,191$ Bot flows**)
- **Sample Expansion:** Represents a **$145\times$ increase** in Botnet flow volume over CIC-IDS2017.
- **Topology & Diversity:** While 2017 executed Ares Botnet on a single infected host (`192.168.10.15`), CSE-CIC-IDS2018 executed the Ares Botnet across **10 dedicated victim hosts** communicating with a remote C&C server over varied network paths, generating diverse DNS queries, HTTP POST check-ins, and multi-stage payload transfers.

---

## 5. Issue 4: Chronological Split Design and Campaign Isolation

### 5.1 10-Day Structure of CSE-CIC-IDS2018
The official CSE-CIC-IDS2018 dataset comprises 10 distinct recording days, audited directly from AWS S3:

| Day & Date | Raw CSV Filename | Size (GB) | Attack Campaigns Present | Attack Flows |
| :--- | :--- | :---: | :--- | :---: |
| Wed 14-02-2018 | `Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv` | 0.40 | FTP-BruteForce, SSH-Bruteforce | 380,949 |
| Thu 15-02-2018 | `Thursday-15-02-2018_TrafficForML_CICFlowMeter.csv` | 0.38 | DoS-GoldenEye, DoS-Slowloris | 52,498 |
| Fri 16-02-2018 | `Friday-16-02-2018_TrafficForML_CICFlowMeter.csv` | 0.37 | DoS-SlowHTTPTest, DoS-Hulk | 601,802 |
| Tue 20-02-2018 | `Thuesday-20-02-2018_TrafficForML_CICFlowMeter.csv` | 0.77 | DDoS attacks-LOIC-HTTP | 578,241 |
| Wed 21-02-2018 | `Wednesday-21-02-2018_TrafficForML_CICFlowMeter.csv` | 0.42 | DDOS attack-HOIC, DDOS LOIC-UDP | 686,012 |
| Thu 22-02-2018 | `Thursday-22-02-2018_TrafficForML_CICFlowMeter.csv` | 0.38 | Web Attacks (Brute Force, XSS, SQLi) - Day A | 362 |
| Fri 23-02-2018 | `Friday-23-02-2018_TrafficForML_CICFlowMeter.csv` | 0.38 | Web Attacks (Brute Force, XSS) - Day B | 566 |
| Wed 28-02-2018 | `Wednesday-28-02-2018_TrafficForML_CICFlowMeter.csv` | 0.58 | Infiltration - Day A | 68,871 |
| Thu 01-03-2018 | `Thursday-01-03-2018_TrafficForML_CICFlowMeter.csv` | 0.60 | Infiltration - Day B | 93,063 |
| Fri 02-03-2018 | `Friday-02-03-2018_TrafficForML_CICFlowMeter.csv` | 0.46 | Botnet (Ares Botnet) | 286,191 |
| **TOTAL** | **10 Daily Files** | **6.41 GB** | **Complete Multi-Day Suite** | **2,748,555** |

### 5.2 Campaign Isolation Rules
To evaluate real-world generalization without leaking attack session signatures, multi-day attacks are split by calendar day:
1. **Web Attacks:** Train on Day A (22-02-2018; $362$ flows); evaluate on Day B (23-02-2018; $566$ flows).
2. **DDoS Attacks:** Train on LOIC-HTTP (20-02-2018; $578,241$ flows); evaluate on HOIC (21-02-2018; $686,012$ flows).
3. **Infiltration:** Train on Day A (28-02-2018; $68,871$ flows); evaluate on Day B (01-03-2018; $93,063$ flows).

### 5.3 Intra-Day Purge Buffers (15-Minute Windows)
For single-day attacks (FTP-Brute, DoS GoldenEye, DoS Slowloris, DoS SlowHTTPTest, Botnet), a strict chronological split is implemented:
- **First 60% of attack duration:** Training partition.
- **15-Minute Purge Buffer:** All flows occurring during the 15-minute transition are discarded to eliminate TCP session overlap.
- **Next 10% of attack duration:** Validation partition (used for score-quantile path derivation).
- **15-Minute Purge Buffer:** Second transition discarded.
- **Next 10% of attack duration:** Calibration partition (used for conformal threshold setting).
- **Remaining 20% of attack duration:** Held-out Test partition (strictly uncapped).

### 5.4 Partition Capping Protocols
- **Training Benign Traffic:** Capped at $2,000,000$ flows using time-distributed systematic sampling (seed 2026) to manage memory footprint while preserving diurnal traffic density.
- **Calibration Partition:** **STRICTLY UNCAPPED** ($100\%$ of flows in clean calibration windows retained). $B=14$ clean windows in 2017; $B=53$ clean windows in 2018.
- **Test Partition:** **STRICTLY UNCAPPED** ($100\%$ of flows evaluated) to provide unbiased empirical false-alarm rates.

---

## 6. Issue 5: 73-Feature Common Schema and Leakage-Safe Preprocessing

### 6.1 Derivation of the 73 Common Features
The baseline CIC-IDS2017 feature set contained 74 model features (derived from 78 raw CSV columns minus identifiers and port numbers). In CSE-CIC-IDS2018, UNB altered the CICFlowMeter exporter:
1. **Source Port Omission:** In 2018 CSVs, `Source Port` is completely absent. Ephemeral source ports ($> 49152$) are dynamically assigned by client operating systems and provide zero robust security semantics. Dropping `Source Port` from 2017 aligns both datasets to exactly **73 common features**.
2. **Destination Port Exclusion:** `Destination Port` is present in both datasets but is **strictly excluded from all model inputs** in accordance with Methodology v3.2.3 Decision D8. Port numbers allow models to memorize trivial shortcuts (e.g. port 21 for FTP, port 80 for HTTP) rather than learning intrinsic flow behaviors.
3. **Identifier Omission:** `Flow ID`, `Src IP`, `Dst IP`, and `Timestamp` are excluded from model feature vectors (timestamps retained as metadata for temporal windowing).

The complete mapping is formally codified in `deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv`.

### 6.2 Preprocessing Rigor and Leakage Prevention
To prevent train-to-test data leakage:
- **Imputation Medians:** Medians for `Flow Bytes/s` and `Flow Packets/s` are fitted **strictly on the Training split**.
- **Outlier Clipping:** The 99.9th percentile thresholds are fitted **strictly on the Training split**.
- **Frozen Application:** The exact fitted parameters from Training are applied frozen to Validation, Calibration, Holdout, and Test partitions without re-estimation.

---

## 7. Issue 6: Methodology, Calibration Mechanics, and Conformal Boundaries

### 7.1 Authoritative Calibration Budgets
- **Primary Conformal Budget:** $\delta_{\text{joint}} = 0.10$ ($10\%$ probability of at least one window breach across all channels).
- **Sensitivity Conformal Budget:** $\delta_{\text{joint}} = 0.05$ (strictly designated as a sensitivity evaluation).
- **Target False-Alarm Limit:** $k^* = 0$ false alarms per 15-minute window.

### 7.2 M1 Calibration (Boole-Fréchet Union Bound)
For $K=6$ monitored channels with equal channel weighting:
$$\delta_c = \frac{\delta_{\text{joint}}}{K} = \frac{0.10}{6} \approx 0.016667 \quad (\text{Sensitivity: } \delta_c = \frac{0.05}{6} \approx 0.008333)$$

Order statistic selection formula: $j = \lfloor \delta_c (B + 1) \rfloor$
- **For CIC-IDS2017 ($B=14$ clean windows):**
  $$j = \lfloor 0.016667 \times 15 \rfloor = \lfloor 0.25 \rfloor = 0 \implies \tau_c = \max_{b=1, \dots, 14} M_{b,c}$$
  Because $j=0$, zero window breaches are permitted on calibration windows. The threshold is the empirical maximum.
- **For CSE-CIC-IDS2018 ($B=53$ clean windows):**
  $$j = \lfloor 0.016667 \times 54 \rfloor = \lfloor 0.90 \rfloor = 0 \implies \tau_c = \max_{b=1, \dots, 53} M_{b,c}$$

### 7.3 M2 Calibration (Joint-Path) and Feasibility Gate
M2 calibrates a joint quantile path $\boldsymbol{\tau}(\lambda)$ derived from the Validation split.
- For $\delta_{\text{joint}} = 0.10$:
  - $B=14$ (2017): $j = \lfloor 0.10 \times 15 \rfloor = 1$ (exactly 1 joint window breach permitted).
  - $B=53$ (2018): $j = \lfloor 0.10 \times 54 \rfloor = 5$ (up to 5 joint window breaches permitted).
- **The Mandatory Feasibility Gate:** If the validation path fails compliance on calibration windows (e.g. calibration scores exceed the path supremum or monotonicity is violated), **the detector fails the feasibility gate and falls back to M1 as the primary certified method**.
- M2 must NEVER be claimed as formally valid where the feasibility gate failed.

### 7.4 Epistemic Boundary of Conformal Validity
Conformal guarantees require that calibration and test samples be **exchangeable** ($P_{\text{cal}} = P_{\text{test}}$).

```
+---------------------------------------------------------------------------------------------------+
|                              CONFORMAL CERTIFICATION BOUNDARY MATRIX                              |
+---------------------------------------------------------------------------------------------------+
| Evaluation Regime                  | Exchangeability Status | Finite-Sample Conformal Validity    |
+------------------------------------+------------------------+-------------------------------------+
| 2017 Calib -> 2017 Test            | Satisfied              | CERTIFIED FORMALLY (M1 / M2 Gate)   |
| 2018 Calib -> 2018 Test            | Satisfied              | CERTIFIED FORMALLY (M1 / M2 Gate)   |
| Combined Calib -> 2017 & 2018 Test | Conditionally Valid   | Certified Intra-Environment Only    |
| 2017 Calib -> 2018 Test (Transfer) | VIOLATED (Domain Shift)| UNCERTIFIED (Stress-Test Only)      |
| 2018 Calib -> 2017 Test (Transfer) | VIOLATED (Domain Shift)| UNCERTIFIED (Stress-Test Only)      |
+---------------------------------------------------------------------------------------------------+
```

Cross-dataset transfer (evaluating 2017 models on 2018 data, or vice versa) crosses distinct network topologies (campus network vs. AWS cloud VPC) and violates exchangeability. Consequently:
- **Cross-dataset results are strictly uncertified empirical stress-tests.**
- The dissertation manuscript will explicitly declare that finite-sample conformal guarantees apply only within exchangeable environments.

---

## 8. Master File Manifest and Verification Index

The complete Phase 2 pre-training specification is codified across the following machine-readable manifests:

| Manifest Filename | Physical Path | Description |
| :--- | :--- | :--- |
| `PHASE_2_FINAL_PRETRAINING_AUDIT.md` | `deliverables/phase_2/PHASE_2_FINAL_PRETRAINING_AUDIT.md` | Master synthesis report and audit sign-off (this document). |
| `PHASE_2_FINAL_CLASS_ACCOUNTING.csv` | `deliverables/phase_2/manifests/PHASE_2_FINAL_CLASS_ACCOUNTING.csv` | Exact census of all 13 attack classes and Benign traffic across 2017 and 2018. |
| `PHASE_2_FINAL_FEATURE_SCHEMA.csv` | `deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv` | 73-feature schema with cross-dataset column mapping and data types. |
| `PHASE_2_FINAL_SPLIT_MANIFEST.json` | `deliverables/phase_2/manifests/PHASE_2_FINAL_SPLIT_MANIFEST.json` | Chronological split boundaries, purge intervals, and conformal parameters. |
| `PHASE_2_FINAL_METHODOLOGY_ALIGNMENT.md` | `deliverables/phase_2/PHASE_2_FINAL_METHODOLOGY_ALIGNMENT.md` | Authoritative mathematical formulation of D0–D5, M1/M2, and feasibility rules. |

---

## 9. Final Pre-Training Sign-Off & Status Declaration

All five pre-training discrepancies have been rigorously investigated, reconciled against physical source files, and formally documented in machine-readable manifests.

**Current Experimental State:**
- Existing 11 models and Phase 1 score matrices: **PRESERVED UNCHANGED**.
- Phase 2 Datasets & Feature Schemas: **HARMONIZED & LOCKED**.
- Preprocessing & Purge Rules: **FORMALIZED & FROZEN**.
- Model Training: **STRICTLY ON HOLD PENDING USER AUTHORIZATION**.

We await explicit user review and authorization before launching model training across LightGBM, XGBoost, and Random Forest.

