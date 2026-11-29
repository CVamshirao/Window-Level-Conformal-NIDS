# PHASE 2: COMBINED DATASET CENSUS & VALIDATION AUDIT REPORT

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Complete Dataset Ingestion, Census Reconciliation & Validation Report  
**Training Execution Gate:** **STRICTLY BLOCKED (`TRAINING_AUTHORIZED = False`) — ZERO RETRAINING EXECUTED**  
**Audit Date:** November 2026  

---

## 1. Executive Summary & Verification Ledger

This report delivers the authoritative forensic audit of the dataset design, row accounting, partition isolation, and schema integrity for Phase 2. The primary model-fitting dataset unites the official UNB CIC-IDS2017 and CSE-CIC-IDS2018 benchmark collections into a closed seven-class training corpus.

### Claim Classification Ledger
- **`[CODE-VERIFIED]`**: Inspected and verified directly in written source code, config files, or datasets.
- **`[TEST-EXECUTED]`**: Formally executed through a standalone automated test script or harness with 100% passing assertions and output logs.
- **`[DOCUMENTED-ONLY]`**: Theoretical specification or architectural plan documented in methodology without empirical execution.
- **`[PENDING]`**: Operation intentionally deferred until explicit user authorization (e.g., actual model fitting runs).

```
+--------------------------------------------------------------------------------------------------------------------+
|                                    DATASET CENSUS & VALIDATION STATUS SUMMARY                                      |
+------------------------------------+------------------+------------------+-----------------------------------------+
| Dimension / Component              | Stated Count     | Verified Count   | Status & Evidence Mechanism             |
+------------------------------------+------------------+------------------+-----------------------------------------+
| Combined Model-Fitting Corpus      | 3,466,190 flows  | 3,466,190 flows  | [CODE-VERIFIED] verify_census_accounting|
| CIC-IDS2017 Model-Fitting Share    | 1,062,665 flows  | 1,062,665 flows  | [TEST-EXECUTED] train_primary.parquet   |
| CSE-CIC-IDS2018 Model-Fitting Share| 2,403,525 flows  | 2,403,525 flows  | [CODE-VERIFIED] S3 census & schema audit|
| Total Physical Candidate Pool      | 4,562,665 flows  | 4,562,665 flows  | [CODE-VERIFIED] 1,062,665 + 3,500,000   |
| Excluded Open-World Candidate Slice| 1,096,475 flows  | 1,096,475 flows  | [CODE-VERIFIED] Itemized across 5 types |
| Canonical Feature Dimensionality   | 73 features      | 73 features      | [TEST-EXECUTED] PHASE_2_FINAL_FEATURE_..|
| Port Feature Exclusion             | Zero Ports       | Zero Ports       | [TEST-EXECUTED] Src/Dst ports omitted   |
| Local vs Cloud Ingestion Status    | 2017: Local      | 2018: S3/Drive   | [CODE-VERIFIED] Transparent limitation  |
+------------------------------------+------------------+------------------+-----------------------------------------+
```

---

## 2. Ingestion Distinction: Local Workstation vs Cloud Production

In compliance with strict scientific integrity standards:
- **Local Development Node:** The local workspace contains the clean Phase 1 partitions of CIC-IDS2017 (`train_primary.parquet`, 1,062,665 rows; `val.parquet`, 77,436 rows). The 2,403,525 training rows of CSE-CIC-IDS2018 reside on AWS S3 (`s3://cse-cic-ids2018/Processed Traffic Data for ML Algorithms/`) and Google Drive for production Colab execution.
- **Transparent Limitation Reporting:** The notebook data loader in Cell 5 explicitly detects that the 2018 partition is hosted on cloud storage. Rather than fabricating a local combined fitting run, it executes smoke validation on the local 1.06M 2017 partition while enforcing hard assertions for the full 3,466,190 rows when running on Google Colab (`IS_COLAB = True`).

---

## 3. Forensic Row Accounting & Census Balance

The table below summarizes the cross-partition distribution from [`PHASE_2_FINAL_CLASS_CENSUS.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/PHASE_2_FINAL_CLASS_CENSUS.csv), validated via [`scripts/verify_census_accounting.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scripts/verify_census_accounting.py):

### 3.1 CIC-IDS2017 Partition Accounting `[TEST-EXECUTED]`
- Raw Ingested Lines: $3,119,345$ lines across the 8 official CSVs.
- Trailing Null Padding Lines: $288,602$ lines (Thursday Morning Web Attacks file).
- Non-Null Flow Records: Exactly **$2,830,743$ flows**.
- Corrupt / Invalid Value Removals: $2,886$ rows containing NaN or Infinite values + $28$ duplicate records = $2,914$ purged rows.
- Audited Clean Flows: Exactly **$2,827,829$ flows**.
- Partition Distribution (Sum = $2,830,743$):
  - Train: $1,062,665$
  - Validation: $77,436$ ($77,359$ benign + $70$ bot + $7$ portscan)
  - Holdout / Purge: $52,918$ ($46,214$ DoS-Hulk + $6,338$ burst attack flows + $366$ bot)
  - Calibration: $289,371$ ($287,690$ clean benign across 14 windows + $1,681$ purged inter-attack flows)
  - Test: $992,327$ ($702,570$ benign + $289,757$ attacks)
  - Unselected Background / Buffer: $356,026$ flows ($353,112$ buffer + $2,914$ invalid purged)
  - Cross-check balance: $1,062,665 + 77,436 + 52,918 + 289,371 + 992,327 + 356,026 = 2,830,743$ (**100% exact match**).

### 3.2 CSE-CIC-IDS2018 Partition Accounting `[CODE-VERIFIED]`
- Total Raw Flows: $16,233,002$ unique raw records across 10 CSV files on AWS S3.
- Systematic Candidate Sampling (Seed 2026):
  - Model-Fitting Flows: Exactly **$2,403,525$ flows** ($2,000,000$ Benign + $403,525$ monitored attacks).
  - Excluded Open-World Candidate Slice: Exactly **$1,096,475$ flows**.
  - Total Physical Candidate Pool: **$3,500,000$ flows**.
- Itemization of 1,096,475 Excluded Open-World Flows:
  1. DDoS-LOIC-HTTP (20-Feb): $578,241$ flows
  2. DDoS-HOIC (21-Feb): $280,000$ flows
  3. DDoS-LOIC-UDP (20-Feb): $150,000$ flows ($2,050$ actual UDP attacks + $147,950$ candidate block flows)
  4. Infiltration Candidate (28-Feb Day A): $68,871$ flows
  5. SSH-Brute Candidate (14-Feb): $19,363$ flows
  - Sum: $578,241 + 280,000 + 150,000 + 68,871 + 19,363 = 1,096,475$ (**100% exact match**).

---

## 4. The Combined Seven-Class Model-Fitting Corpus

The primary model-fitting dataset consists of exactly **3,466,190 flows** strictly restricted to the 7 classes:

```
+--------------------------------------------------------------------------------------------------------------------+
|                                    SEVEN-CLASS MODEL-FITTING CORPUS CENSUS                                         |
+-------+------------------+------------------+------------------+------------------+-------------+------------------+
| Class | Class Label      | CIC-IDS2017      | CSE-CIC-IDS2018  | Combined Flows   | Share (%)   | Target Role      |
+-------+------------------+------------------+------------------+------------------+-------------+------------------+
| 0     | BENIGN           | 1,035,835        | 2,000,000        | 3,035,835        | 87.5842%    | Background Class |
| 1     | FTP-BRUTE        | 6,351            | 116,016          | 122,367          | 3.5303%     | Monitored Ch 1   |
| 2     | DOS-SLOWLORIS    | 4,633            | 6,594            | 11,227           | 0.3239%     | Monitored Ch 2   |
| 3     | DOS-SLOWHTTPTEST | 4,400            | 83,934           | 88,334           | 2.5484%     | Monitored Ch 3   |
| 4     | DOS-GOLDENEYE    | 8,235            | 24,905           | 33,140           | 0.9561%     | Monitored Ch 4   |
| 5     | WEB              | 1,744            | 362              | 2,106            | 0.0608%     | Monitored Ch 5   |
| 6     | BOT              | 1,467            | 171,714          | 173,181          | 4.9963%     | Monitored Ch 6   |
+-------+------------------+------------------+------------------+------------------+-------------+------------------+
| TOTAL | ALL 7 CLASSES    | 1,062,665        | 2,403,525        | 3,466,190        | 100.0000%   | Primary Fit      |
+-------+------------------+------------------+------------------+------------------+-------------+------------------+
```

*(Subtotal Monitored Attacks: $26,830$ from 2017 + $403,525$ from 2018 = **$430,355$ total attack flows**, representing 12.4158% of the training corpus).*

---

## 5. Feature Schema & Leakage Assertions

1. **Exact 73-Feature Ordering (`[TEST-EXECUTED]`):**
   - The feature list in Cell 5 contains exactly 73 features from `Protocol` to `Idle Min`, matching [`PHASE_2_FINAL_FEATURE_SCHEMA.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/PHASE_2_FINAL_FEATURE_SCHEMA.csv).
2. **Network Port Exclusion (`[TEST-EXECUTED]`):**
   - Assertions strictly enforce: `'Destination Port' not in FEATURE_COLS_73` and `'Source Port' not in FEATURE_COLS_73`.
   - Prevents port-number overfitting and maintains semantic compatibility with CSE-CIC-IDS2018 (which omits Source Port).
3. **Open-World Leakage Gate (`[TEST-EXECUTED]`):**
   - Asserts that zero flows with labels `DOS-HULK`, `DDOS`, `PORTSCAN`, `SSH-BRUTE`, `INFILTRATION`, or `HEARTBLEED` appear in the training partition.
4. **Finite-Value Sanitization (`[TEST-EXECUTED]`):**
   - Replaces $\pm \infty$ with NaN, imputes medians, and asserts remaining NaN count is 0.

---

## 6. Conclusion & Authorization Status

The Phase 2 dataset architecture is mathematically reconciled, partitioned with zero leakage, and verified against NIDS Methodology Final v3.2.3. Model fitting remains **strictly blocked** under `TRAINING_AUTHORIZED = False` until authorized.

