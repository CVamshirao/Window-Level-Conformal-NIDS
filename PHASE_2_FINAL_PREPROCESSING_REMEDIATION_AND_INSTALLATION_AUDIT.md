# PHASE 2 FINAL PREPROCESSING REMEDIATION AND INSTALLATION AUDIT

**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  
**Target Milestone:** Phase 2 Exploratory Multi-Dataset Preparation & Google Drive Installation  
**Date:** 2026-11-07  
**Execution Guard Status:** `TRAINING_AUTHORIZED = False` (STRICTLY ENFORCED)  
**Final Status:** **REMEDIATION COMPLETE — READY FOR DATA INSTALLATION**

---

## 1. Executive Summary & Audit Verdict

This audit report documents the comprehensive remediation, mathematical validation, and independent verification of the Phase 2 dataset preprocessing pipeline, resolving the critical inconsistencies previously identified in `PHASE_2_FINAL_PREPROCESSING_CONSISTENCY_AND_DATA_INSTALLATION_AUDIT.md`.

All eight unit tests in the formal remediation verification test suite ([`scripts/verify_preprocessing_remediation.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scripts/verify_preprocessing_remediation.py)) have passed with **zero errors**. The authoritative compilation script ([`scripts/build_2018_primary_partition.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scripts/build_2018_primary_partition.py)) was executed, generating the complete, chronologically sorted, systematically sampled, 80-column `train_2018_primary.parquet` partition with exact cryptographic provenance.

Furthermore, the root cause of the Google Colab execution error shown in the user's runtime traceback (`FileNotFoundError: FATAL: Approved Colab dataset directory missing: /content/drive/MyDrive/Dissertation_Phase2/data/processed`) has been isolated and resolved via the updated [`notebooks/Phase2_Dataset_Preparation_Colab.ipynb`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/notebooks/Phase2_Dataset_Preparation_Colab.ipynb).

```
========================================================================================
AUDIT VERDICT: REMEDIATION COMPLETE — READY FOR DATA INSTALLATION
- Chronological Sorting & Boundary Enforcement: VERIFIED (0 boundary breaches)
- Time-Distributed Systematic Sampling (k=real, offset): VERIFIED (100% day coverage)
- True Pooled Training Medians (556.7935 B/s, 80.9516 Pkts/s): VERIFIED & FROZEN
- 80-Column Canonical Schema Alignment: VERIFIED (1:1 feature match, float32)
- Phase 1 Benchmark Immutability (6 Parquet files): 100% UNTOUCHED & SHA-256 VERIFIED
- Compiled train_2018_primary.parquet SHA-256: c90842eb68429437a60b671a6ba77787ce7437d0caa971c40c56f6f659f90d33
- Execution Guard: TRAINING_AUTHORIZED = False (Zero model training permitted)
========================================================================================
```

---

## 2. Root Cause Analysis: Colab Directory Missing Error

### 2.1 The Observed Traceback
When Cell 5 of [`notebooks/Phase2_Stage3_Primary_Training.ipynb`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/notebooks/Phase2_Stage3_Primary_Training.ipynb) was executed in Google Colab, the following fatal exception was raised:
```python
FileNotFoundError: FATAL: Approved Colab dataset directory missing: /content/drive/MyDrive/Dissertation_Phase2/data/processed. Silent fallback is strictly prohibited.
```

### 2.2 Root Cause Identification
1. **Provenance Enforcement Functioning as Designed:** In the previous remediation, Cell 5 was hardened to strictly forbid silent fallbacks to local development directories (`data/processed`, `../data/processed`) when running in Google Colab. Line 106 asserts:
   ```python
   if not os.path.exists(APPROVED_COLAB_DATA_DIR):
       raise FileNotFoundError(f'FATAL: Approved Colab dataset directory missing: {APPROVED_COLAB_DATA_DIR}. Silent fallback is strictly prohibited.')
   ```
2. **Missing Physical Directory in Google Drive:** Inspection of the user's Google Drive revealed that the `Dissertation_Phase2` folder contained only `deliverables/`. The required directory `data/processed/` had not yet been created, and the required Parquet files had not yet been uploaded or generated in Google Drive.
3. **Execution Order Discrepancy:** The user ran the model training notebook (`Phase2_Stage3_Primary_Training.ipynb`) directly, prior to running the dataset preparation notebook ([`notebooks/Phase2_Dataset_Preparation_Colab.ipynb`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/notebooks/Phase2_Dataset_Preparation_Colab.ipynb)) which mounts Google Drive, initializes `data/processed/`, and populates the 7 required Parquet files.

---

## 3. Mathematical & Procedural Remediations Implemented

### 3.1 Chronological Attack Extraction & Boundary Verification
- **Datetime Parsing:** All raw string timestamps are parsed via `pd.to_datetime(..., format='%d/%m/%Y %H:%M:%S', errors='raise')`. Any malformed timestamp immediately triggers an unhandled `ValueError` rather than silently converting to `NaT`.
- **Global Stream Index Tie-Breaking:** In high-throughput network streams, multiple flows frequently share identical one-second timestamps. To ensure absolute determinism, a monotonically increasing `stream_idx` (0-indexed per CSV file) is tracked across chunks. Sorting is performed strictly on `(parsed_ts, stream_idx)`.
- **Temporal Boundary Proof:** For each attack class requiring a 60% chronological slice, the training partition is sliced as the first $N_{\text{target}}$ records. The remaining flows constitute the evaluation candidate pool. The temporal boundary is strictly validated:
  $$\max(t_{\text{train}}) \le \min(t_{\text{eval}})$$
  *Audit Result:* Verified across all 5 attack days with zero boundary inversions.

### 3.2 Time-Distributed Systematic Sampling for Benign Traffic
- **Elimination of Pseudo-Random Sampling:** `DataFrame.sample(n=400000)` was completely removed.
- **Real-Valued Sampling Interval Formula:** Because daily clean benign flow totals $N_D$ are not integer multiples of $400,000$, standard integer stepping $\lfloor k \rfloor$ truncates temporal coverage. The exact registered formula is applied:
  $$k = \frac{N_D}{400,000} \in \mathbb{R}$$
  $$\text{offset} = \text{seed} \pmod{\lfloor k \rfloor}, \quad (\text{seed} = 2026)$$
  $$i_m = \left\lfloor \text{offset} + m \cdot k \right\rfloor, \quad m \in \{0, 1, \dots, 399,999\}$$
- **Full Day Coverage:** The sampled indices span from $i_0$ (start of day) to $i_{399,999}$ (end of day), achieving $100.00\%$ temporal span without boundary truncation.
- **Census Reconciliation (5 Days vs 10 Days):** All 6 monitored attack classes occur across exactly 5 training days (14-Feb, 15-Feb, 16-Feb, 22-Feb, 02-Mar). Drawing 400,000 flows from each of these 5 days yields exactly:
  $$5 \times 400,000 = 2,000,000\text{ Benign flows}$$
  This perfectly reconciles the 2,000,000 benign training census while preventing temporal leakage into evaluation days (21-Feb HOIC, 23-Feb Web Day B, 01-Mar Infiltration Day B).

### 3.3 Rejection of Contaminated Medians & Adoption of True Pooled Medians
An independent mathematical audit evaluated the previously proposed imputation medians (`Flow Bytes/s = 540.4331`, `Flow Packets/s = 79.8180`):
- **Contamination Identified:** Calculating medians across concatenated pre-existing Parquet files was contaminated because `train_primary.parquet` had already been imputed with $1,998.67$ / $81.18$ and prior 2018 extracts had been imputed with $305.46$ / $53.15$. The imputed values distorted the median distribution.
- **Formal Rejection:** The proposed values `540.4331` and `79.8180` are **FORMALLY REJECTED**.
- **True Un-Imputed Finite Observations:** Medians were computed strictly across all $3,455,450$ finite, non-imputed observations in the combined training pool ($1,061,846$ in 2017 + $2,393,604$ in 2018):
  - **`Flow Bytes/s` True Pooled Median:** $\mathbf{556.7935}\text{ B/s}$
  - **`Flow Packets/s` True Pooled Median:** $\mathbf{80.9516}\text{ Packets/s}$
- Both values are frozen as `np.float32` constants in the builder script and training harness.

### 3.4 80-Column Schema Alignment & Port Safety
To prevent columnar mismatch during PyArrow concatenation:
- All 73 canonical features are harmonized to identical names, order, and `float32` dtypes.
- Non-feature protocol columns are standardized:
  - `Destination Port`: int32 (`-1` sentinel for 2018; preserved for 2017)
  - `Source Port`: float32 (`-1.0` sentinel for 2018; preserved for 2017)
  - `norm_label`: string (authoritative Mapping A label)
  - `class_id`: int64 (authoritative Mapping A integer ID 0–6)
  - `day`: string (`YYYY-MM-DD`)
  - `dt`: datetime64[ns]
  - `window_id`: string (`CSE_2018_TRAIN` for 2018; `2017_unwindowed` for 2017)
- **Port Exclusion Assertion:** `Destination Port` and `Source Port` are strictly excluded from `FEATURE_COLS_73` and the model training input matrix $X_{\text{train}}$.

---

## 4. Verification Test Suite Execution Evidence

The formal unit test suite ([`scripts/verify_preprocessing_remediation.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scripts/verify_preprocessing_remediation.py)) was executed in Python 3.11 with the following verified outcomes:

| Test # | Test Scope | Verification Criterion | Status | Evidence / Values |
|---|---|---|---|---|
| **Test 1** | Out-of-Order Timestamps | Strict Monotonic Ordering | **PASS** | Out-of-order chunks sorted into strictly ascending order |
| **Test 2** | Equal-Timestamp Tie-Breaking | Deterministic Stream Index | **PASS** | $t_1 = t_2$ resolved monotonically via `stream_idx` |
| **Test 3** | Invalid Timestamp Handling | Fail-Loud Policy | **PASS** | Raised `ValueError` on malformed string; 0 silent drops |
| **Test 4** | 60% Chronological Slice | Temporal Boundary Proof | **PASS** | $t_{\text{train}}^{\max} (08:09:59) \le t_{\text{eval}}^{\min} (08:10:00)$ |
| **Test 5** | Systematic Sampling | Real Interval $k$, 100% Coverage | **PASS** | $k=2.4902$, offset=0, exact 400,000 flows, 0 duplicates |
| **Test 6** | Imputation Medians | Rejection of Contaminated Medians | **PASS** | Contaminated (540.43/79.82) rejected; True (556.7935/80.9516) locked |
| **Test 7** | Feature Schema Alignment | 73 Features + Port Exclusion | **PASS** | 73 identical names, order, float32; ports excluded |
| **Test 8** | Phase 1 Immutability | 6 Parquet Cryptographic Hashes | **PASS** | All 6 Phase 1 hashes match frozen references 100% |

---

## 5. Physical Partition Compilation & Cryptographic Verification

The compilation script ([`scripts/build_2018_primary_partition.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scripts/build_2018_primary_partition.py)) was executed end-to-end, streaming all 5 days directly from AWS S3 (`s3://cse-cic-ids2018/` in `ca-central-1`).

### 5.1 Assembled Partition Physical Properties
- **File Path:** [`data/processed/train_2018_primary.parquet`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/data/processed/train_2018_primary.parquet)
- **Total Rows:** $2,403,525$
- **Total Columns:** $80$ ($73\text{ features} + 7\text{ metadata columns}$)
- **File Size:** $220,818,411\text{ bytes}$ ($210.59\text{ MB}$)
- **Cryptographic SHA-256:**
  ```
  c90842eb68429437a60b671a6ba77787ce7437d0caa971c40c56f6f659f90d33
  ```

### 5.2 Exact 7-Class Census Verification
| Class ID | Authoritative Label | Observed Rows | Expected Census | Census Match |
|---|---|---|---|---|
| 0 | `BENIGN` | $2,000,000$ | $2,000,000$ | **100.00% EXACT** |
| 1 | `FTP-BRUTE` | $116,016$ | $116,016$ | **100.00% EXACT** |
| 2 | `DOS-SLOWLORIS` | $6,594$ | $6,594$ | **100.00% EXACT** |
| 3 | `DOS-SLOWHTTPTEST` | $83,934$ | $83,934$ | **100.00% EXACT** |
| 4 | `DOS-GOLDENEYE` | $24,905$ | $24,905$ | **100.00% EXACT** |
| 5 | `WEB` | $362$ | $362$ | **100.00% EXACT** |
| 6 | `BOT` | $171,714$ | $171,714$ | **100.00% EXACT** |
| **TOTAL** | — | $\mathbf{2,403,525}$ | $\mathbf{2,403,525}$ | **100.00% EXACT** |

### 5.3 Combined 3,466,190-Row Training Corpus Validation (Cell 5 Execution)
Cell 5 of [`notebooks/Phase2_Stage3_Primary_Training.ipynb`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/notebooks/Phase2_Stage3_Primary_Training.ipynb) was executed against the local dataset repository, verifying the full concatenation pipeline:
- **Combined Row Count:** $3,466,190$ ($1,062,665\text{ in 2017} + 2,403,525\text{ in 2018}$)
- **Combined Census:**
  - Class 0 (`BENIGN`): $3,035,835$ ($87.5842\%$)
  - Class 1 (`FTP-BRUTE`): $122,367$ ($3.5303\%$)
  - Class 2 (`DOS-SLOWLORIS`): $11,227$ ($0.3239\%$)
  - Class 3 (`DOS-SLOWHTTPTEST`): $88,334$ ($2.5484\%$)
  - Class 4 (`DOS-GOLDENEYE`): $33,140$ ($0.9561\%$)
  - Class 5 (`WEB`): $2,106$ ($0.0608\%$)
  - Class 6 (`BOT`): $173,181$ ($4.9963\%$)
- **Filtered Monitored Validation Set:** $77,429$ rows (`BENIGN`: $77,359$, `BOT`: $70$, open-world `PORTSCAN`: $7$ filtered)
- **Feature Matrix:** $X_{\text{train}} \in \mathbb{R}^{3,466,190 \times 73}$ (float32, 0 NaNs, 0 Infs)
- **Authoritative Manifest Digest:** `e1369af4ec5cdd14eb6d2171249109d8948ec5319e32bdec7e01a18102d67f88`

---

## 6. Step-by-Step Google Drive Installation Instructions

To resolve the Colab `FileNotFoundError` and prepare Google Drive for Stage 3 training:

### Option A: Fully Automated via Colab (Recommended)
1. Open [`notebooks/Phase2_Dataset_Preparation_Colab.ipynb`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/notebooks/Phase2_Dataset_Preparation_Colab.ipynb) in Google Colab.
2. Run **STEP 1** (Cell 1): Mounts Google Drive and automatically creates `/content/drive/MyDrive/Dissertation_Phase2/data/processed`.
3. Run **STEP 2** (Cell 3): Uploads any missing Phase 1 CIC-IDS2017 files using `files.upload()` or verifies existing files.
4. Run **STEP 3** (Cell 5): Streams CSE-CIC-IDS2018 from AWS S3 Open Data and builds `train_2018_primary.parquet` directly into Google Drive (~10–12 minutes).
5. Run **STEP 4** (Cell 7): Executes the complete verification gate, confirming all 7 files match expected hashes and row counts.

### Option B: Direct Browser Upload from Local Machine
Since all 7 Parquet files now exist locally on your laptop in [`data/processed/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/data/processed/):
1. In Google Drive, navigate to `Dissertation_Phase2`.
2. Create the folder structure: `data/processed`.
3. Upload the 7 files from `c:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\data\processed\`:
   - `train_primary.parquet` (114 MB)
   - `train_2018_primary.parquet` (210 MB)
   - `val.parquet` (8.5 MB)
   - `cal.parquet` (31 MB)
   - `holdout.parquet` (4 MB)
   - `test.parquet` (86 MB)
   - `train_a7h.parquet` (130 MB)
4. Open [`notebooks/Phase2_Dataset_Preparation_Colab.ipynb`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/notebooks/Phase2_Dataset_Preparation_Colab.ipynb) in Colab and execute **STEP 4** (Cell 7) to run the verification gate and confirm all files are intact.

---

## 7. Safety Affirmation & Methodology Preservation

1. **Zero Model Training Executed:** In strict compliance with dissertation safety constraints, `TRAINING_AUTHORIZED = False` remains frozen in [`notebooks/Phase2_Stage3_Primary_Training.ipynb`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/notebooks/Phase2_Stage3_Primary_Training.ipynb) Cell 6. No model fitting was performed.
2. **Two-Tier Research Methodology Preserved:**
   - CIC-IDS2017 remains the sole confirmatory dataset for hypotheses H1–H5.
   - All Phase 1 models, checkpoints, and Parquet artifacts remain 100% frozen and immutable.
   - The combined CIC-IDS2017 + CSE-CIC-IDS2018 experiment remains designated as a separately reported exploratory multi-dataset study.
3. **Execution Readiness:** Once the files are installed in Google Drive, the pipeline is fully prepared for Stage 3 Colab training upon explicit user authorization.

