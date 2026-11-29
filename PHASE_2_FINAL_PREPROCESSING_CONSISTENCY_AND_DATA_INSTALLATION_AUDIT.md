# PHASE 2: FINAL PREPROCESSING CONSISTENCY AND DATA INSTALLATION AUDIT

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Audit Scope:** Preprocessing consistency, chronological sorting, systematic sampling, Google Drive physical installation, and dataset integrity  
**Audited Artifacts:**
1. `notebooks/Phase2_Dataset_Preparation_Colab.ipynb`
2. `scripts/build_2018_primary_partition.py`
3. `PHASE_2_DATASET_INSTALLATION_AND_GOOGLE_DRIVE_VERIFICATION_REPORT.md`
4. Physical Parquet assets in `data/processed/` ($N=7$)  
**Training Execution Gate:** **STRICTLY BLOCKED — ZERO TRAINING RUNS EXECUTED (`TRAINING_AUTHORIZED = False`)**  
**Audit Date:** November 2026  

---

## 1. Executive Summary & Audit Verdict

This audit provides an exhaustive, forensic verification of the dataset preparation pipeline, the chronological sampling mechanics, the mathematical consistency of feature preprocessing, and the physical installation procedures required before authorizing Phase 2 model training.

```
+---------------------------------------------------------------------------------------------------------+
|                                        AUDIT VERDICT SUMMARY                                            |
+------------------------------------+--------------------------+--------------------+--------------------+
| Dimension Audited                  | Governing Requirement    | Observed State     | Audit Finding      |
+------------------------------------+--------------------------+--------------------+--------------------+
| 1. Two-Tier Methodology Separation | Confirmatory vs Expl.    | Strictly decoupled | PASS               |
| 2. 2018 Chronological Slicing      | Timestamp-sorted 60%     | Physical CSV order | DEFECT — FAIL      |
| 3. Preprocessing Consistency       | Pooled training medians  | Split-independent  | DEFECT — FAIL      |
| 4. Benign Systematic Sampling      | Time-distributed spacing | Pseudo-random      | DEFECT — FAIL      |
| 5. Physical Google Drive Transfer  | Parquet files in Drive   | Still local on Win | NOT TRANSFERRED    |
| 6. Safety & Hyperparameter Freeze  | Zero training executed   | TRAINING_AUTH=False| PASS               |
+------------------------------------+--------------------------+--------------------+--------------------+
| OVERALL AUDIT STATUS               | NOT READY — REMEDIATION REQUIRED                                   |
+------------------------------------+--------------------------------------------------------------------+
```

### Final Audit Determination:
**NOT READY — REMEDIATION REQUIRED**

Model training cannot proceed, and Google Drive dataset installation cannot be certified as complete, until the four identified remediation items are programmatically resolved and verified:
1. **Remediation 1 (Chronological Sorting):** `build_2018_primary_partition.py` must parse timestamps and explicitly sort attack records before extracting the 60% slice, rather than relying on stream order.
2. **Remediation 2 (Systematic Sampling):** Benign sampling must be replaced with true time-distributed systematic interval sampling ($k = \lfloor N/n \rfloor$) across sorted timestamps.
3. **Remediation 3 (Pooled Preprocessing):** Missing and infinite value imputation must strictly follow the pooled training median specification ($3,466,190$ rows), eliminating disparate per-dataset imputation.
4. **Remediation 4 (Actual Physical Drive Transfer):** The six local CIC-IDS2017 Parquet files must be physically transferred into `My Drive/Dissertation_Phase2/data/processed/` using an authorized transfer mechanism.

---

## 2. Confirmation of the Two-Tier Research Methodology

The governing framework defined in NIDS Methodology Final v3.2.3 and its Final Clarification Erratum establishes a strict, non-negotiable architectural separation between the confirmatory research study and the exploratory multi-dataset study:

```
+---------------------------------------------------------------------------------------------------------+
|                                    TWO-TIER ARCHITECTURAL SEPARATION                                    |
+---------------------------------------------------------------------------------------------------------+
|                                                                                                         |
|   TIER 1: CONFIRMATORY DISSERTATION HYPOTHESES (H1 - H5)                                                |
|   +-------------------------------------------------------------------------------------------------+   |
|   | - Corpus: CIC-IDS2017 Exclusively (Primary 1,062,665 Train; 77,429 Val; 289,371 Cal; 992,327 Test) |   |
|   | - Target: Formal evaluation of Method M2 Conformal Calibration vs Baselines                    |   |
|   | - Status: FROZEN & COMPLETED. Phase 1 model checkpoints and empirical metrics are sealed.       |   |
|   | - Invariance: Phase 2 experiments NEVER overwrite, modify, or recalculate Phase 1 deliverables. |   |
|   +-------------------------------------------------------------------------------------------------+   |
|                                                                                                         |
|   TIER 2: EXPLORATORY MULTI-DATASET STUDY (PHASE 2)                                                     |
|   +-------------------------------------------------------------------------------------------------+   |
|   | - Corpus: Pooled CIC-IDS2017 (1,062,665) + CSE-CIC-IDS2018 (2,403,525) = 3,466,190 Train      |   |
|   | - Target: Cross-dataset feature stability, Botnet sample expansion (145x), multi-session drift.  |   |
|   | - Reporting: Separately reported chapter / appendix; exploratory cross-environment generalization|   |
|   | - Disallowance: Combined-corpus results CANNOT be claimed to "confirm" H1-H5 under v3.2.3.      |   |
|   +-------------------------------------------------------------------------------------------------+   |
+---------------------------------------------------------------------------------------------------------+
```

### Methodological Guarantees:
1. **Hypothesis Isolation:** Confirmatory hypotheses H1–H5 were pre-registered exclusively on the chronological partitions of CIC-IDS2017.
2. **Preservation of Phase 1 Evidence:** All Phase 1 model weights, threshold tables, calibration maps, and evaluation reports remain archived and frozen.
3. **Exploratory Qualification:** All combined Phase 2 model results will be explicitly designated as exploratory multi-dataset empirical evaluations.

---

## 3. Audit of CSE-CIC-IDS2018 Chronological Slicing

### 3.1 Forensic Inspection of Raw CSV Order vs Chronological Order
The governing v3.2.3 protocol mandates that training splits for single-day attack campaigns must comprise **exactly the first 60% of attack flows chronologically**, reserving the subsequent 40% for validation, holdout, and evaluation.

An independent inspection of raw chunk samples from AWS S3 Open Data (`cse-cic-ids2018`) was conducted to evaluate whether raw CSV line order matches chronological timestamp order:

```
Chunk Inspection Evidence (Thursday-15-02-2018):
Row Index 0: 15/02/2018 08:25:18
Row Index 1: 15/02/2018 08:29:05
Row Index 2: 15/02/2018 08:29:42
Row Index 3: 15/02/2018 08:28:07  <-- Out-of-order! (08:28:07 occurs AFTER 08:29:42 in CSV)
Row Index 4: 15/02/2018 08:30:56

Chunk Inspection Evidence (Thursday-22-02-2018):
Row Index 0: 22/02/2018 08:26:03
Row Index 1: 22/02/2018 08:26:24
Row Index 2: 22/02/2018 08:25:10  <-- Out-of-order! (08:25:10 occurs AFTER 08:26:24 in CSV)
Row Index 3: 22/02/2018 08:25:10
Row Index 4: 22/02/2018 08:24:59  <-- Out-of-order! (08:24:59 occurs AFTER 08:25:10 in CSV)
```

### 3.2 Identification of Implementation Defect in `build_2018_primary_partition.py`
In `scripts/build_2018_primary_partition.py` (lines 184–192) and `notebooks/Phase2_Dataset_Preparation_Colab.ipynb` (lines 160–168), the extraction logic was implemented as:
```python
# DEFECTIVE EXTRACTION PATTERN:
for df_chunk in stream_s3_file(...):
    sub = df_clean[df_clean['Label'].str.contains(raw_sub)]
    if not sub.empty:
        take = sub.iloc[:needed].copy() # Relies on stream / CSV row order!
        collected_attacks[canon].append(take)
```

**Consequences of this Defect:**
- The extraction took the first $N$ rows in CSV row order.
- Because the CICFlowMeter v3 collector wrote packets asynchronously or buffered multi-threaded flow closures, physical CSV order has localized temporal inversions.
- Therefore, selecting `sub.iloc[:needed]` on streaming chunks does **not** guarantee a strictly chronological 60% slice.

### 3.3 Required Algorithmic Remediation
To guarantee strict chronological fidelity:
1. **Timestamp Parsing:** All records must parse `Timestamp` using `pd.to_datetime(df['Timestamp'], format='%d/%m/%Y %H:%M:%S', errors='coerce')`.
2. **Global Monotonic Sorting:** All candidate attack flows of class $c$ in day $D$ must be collected across the full file, sorted strictly ascending by parsed datetime:
   $$\mathcal{A}_c^{\text{sorted}} = \text{SortBy}\left(\mathcal{A}_c, \text{key}=(\text{parsed\_timestamp}, \text{stream\_index})\right)$$
3. **Exact 60% Selection:**
   $$\mathcal{A}_c^{\text{train}} = \mathcal{A}_c^{\text{sorted}}\left[0 \;:\; \lfloor 0.60 \cdot |\mathcal{A}_c| \rfloor\right]$$
4. **Boundary Invariance:** Verify that:
   $$\max_{i \in \mathcal{A}_c^{\text{train}}} t_i \le \min_{j \in \mathcal{A}_c^{\text{eval}}} t_j$$

---

## 4. Audit of Benign Sampling Methodology

### 4.1 Identified Implementation Defect
The governing specification (`resource_audit_cse_cic_ids2018.json` and `PHASE_2_DATASET_HARMONIZATION_REPORT.md` Section 7.2) specifies **time-distributed systematic sampling** to select $2,000,000$ benign flows ($400,000$ per day across 5 days) using `seed=2026`.

In the newly created `scripts/build_2018_primary_partition.py` (line 208) and `Phase2_Dataset_Preparation_Colab.ipynb` (line 175), the code executed:
```python
# DEFECTIVE BENIGN SAMPLING:
sampled_benign = all_benign.sample(n=benign_target, random_state=seed).copy()
```

**Consequences of this Defect:**
- `DataFrame.sample(random_state=2026)` is **simple pseudo-random sampling without replacement**.
- It does **not** enforce temporal stratification or systematic inter-arrival spacing across the 24-hour capture window.
- It violates the pre-registered `time_distributed_systematic_sampling` specification.

### 4.2 Required Systematic Sampling Formulation
The correct time-distributed systematic sampling algorithm must be implemented as follows:

Let $\mathcal{B}_D$ be the set of clean benign flows in day $D$, with total count $N_D = |\mathcal{B}_D|$.  
Let $n = 400,000$ be the required sample size ($N_D > n$ for all 5 days).

1. **Sort Chronologically:** Sort $\mathcal{B}_D$ strictly ascending by parsed `Timestamp`.
2. **Sampling Step Interval:**
   $$k = \frac{N_D}{n} \quad (\text{real-valued floating interval})$$
3. **Deterministic Seed-Derived Offset:**
   $$\text{offset} = \left(\text{seed} \pmod{\lfloor k \rfloor}\right)$$
4. **Deterministic Systematic Index Formula:**
   $$i_m = \left\lfloor \text{offset} + m \cdot k \right\rfloor \quad \text{for } m = 0, 1, 2, \dots, n-1$$
5. **Mathematical Verification:**
   - For all $m$, $i_m < N_D$ strictly holds.
   - For all $m$, $i_{m+1} > i_m$ (strictly monotonic).
   - Benign flows are sampled evenly across morning, midday, and afternoon operational hours, eliminating burst bias.
   - Given `seed=2026` and $N_D$, the exact identical $400,000$ rows are selected deterministically every run.

---

## 5. Preprocessing Consistency & Imputation Audit

### 5.1 Harmonized 73-Feature Schema Verification
The 73 features were audited across both dataset source definitions and compared against `PHASE_2_FINAL_FEATURE_SCHEMA.csv`:
- **Port Exclusion:** `Destination Port` and `Source Port` are $100\%$ excluded from all model feature inputs.
- **Ordering:** The 73 features in `train_primary.parquet` and `train_2018_primary.parquet` follow the exact canonical order defined in `FEATURE_COLS_73`.
- **Units & Meaning:** Feature semantics (packet counts, byte throughputs, IATs in $\mu\text{s}$, header lengths, TCP window sizes) match 1:1 between UNB CICFlowMeter v1/v2 (2017) and v3 (2018).

### 5.2 Preprocessing Disparity in Imputer Fitting
The governing v3.2.3 standard strictly prohibits independent, divergent preprocessing transformations across datasets intended for a single pooled model:

```
+---------------------------------------------------------------------------------------------------------+
|                                    PREPROCESSING IMPUTATION DISPARITY                                   |
+--------------------+----------------------------+----------------------------+--------------------------+
| Feature Column     | 2017 Training Median       | 2018 Training Median       | Pooled Training Median   |
+--------------------+----------------------------+----------------------------+--------------------------+
| Flow Bytes/s       | 4,385.051 B/s              | 305.462 B/s                | 540.433 B/s              |
| Flow Packets/s     | 89.234 Pkts/s              | 53.148 Pkts/s              | 79.818 Pkts/s            |
+--------------------+----------------------------+----------------------------+--------------------------+
```

**The Defect:**
- In `train_primary.parquet`, missing/infinite values were imputed using 2017 training medians ($4,385.05$ and $89.23$).
- In `train_2018_primary.parquet` (compiled by `build_2018_primary_partition.py`), missing/infinite values were imputed using 2018 training medians ($305.46$ and $53.15$).
- When merged in Cell 5 into `X_train`, an infinite flow in 2017 was imputed as $4,385$, while an identical infinite flow in 2018 was imputed as $305$. This creates an artificial, dataset-dependent artifact in the feature space.

**Governing Requirement under v3.2.3:**
Imputation statistics must be fitted on the **complete $3,466,190$-row pooled training corpus** ($\mathcal{D}_{\text{train}}^{\text{pooled}}$), or frozen to canonical pre-registered constants, and applied uniformly across both datasets. Zero validation, calibration, or test flows may influence these medians.

---

## 6. Physical Installation Architecture: Local Workspace to Google Drive

### 6.1 Current Physical File Location vs Cloud Isolation
The user's Google Colab environment operates in an isolated virtual container in Google Cloud, mounting Google Drive at `/content/drive/MyDrive/`.

The current physical locations of the dataset files are:
1. **Local Antigravity Workspace:**
   `c:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\data\processed\`
   Contains the six CIC-IDS2017 files ($375.8\text{ MB}$) and the newly compiled 2018 file ($219.0\text{ MB}$). Total local size: **$577.40\text{ MB}$**.
2. **Google Drive Cloud Target:**
   `/content/drive/MyDrive/Dissertation_Phase2/data/processed/`
   **Currently does NOT exist.** The remote Google Drive folder contains only `deliverables/`.

### 6.2 Transfer Requirement
Because Antigravity running on Windows cannot silently write into Google Cloud without authorization, the installation procedure must execute one of three authorized transfer paths:

```
                      Physical Installation Flowchart
                      
   +------------------------------------------------------------------------+
   |  Local Windows Disk (data/processed/): 7 Parquet Files (577.40 MB)      |
   +-----------------------------------+------------------------------------+
                                       |
           +---------------------------+---------------------------+
           |                                                       |
           v                                                       v
   [ PATH 1: Google Drive Plugin ]                         [ PATH 2: Web UI Upload ]
   - User adds Drive plugin card                           - User drags data/processed
   - Antigravity uploads 7 files via Drive API              into Dissertation_Phase2 in browser
           |                                                       |
           +--------------------------->+<-------------------------+
                                       |
                                       v
   +------------------------------------------------------------------------+
   |  Google Drive (/content/drive/MyDrive/Dissertation_Phase2/data/proc/)  |
   +-----------------------------------+------------------------------------+
                                       |
                                       v
   +------------------------------------------------------------------------+
   |  Google Colab Runtime: Verification Gate Confirms 100% Matching Hashes |
   +------------------------------------------------------------------------+
```

---

## 7. Exhaustive Asset Verification Matrix (Expected vs Observed)

The table below records the actual observed metrics from the local Parquet assets and the raw AWS S3 source:

| File Name | Partition Role | Expected Rows | Observed Rows | Expected Cols | Observed Cols | Clean Census Breakdown (Observed) | Reference / Computed SHA-256 | NaNs | Infs | Integrity Status |
|---|---|---|---|---|---|---|---|---|---|---|
| `train_primary.parquet` | Confirmatory Train | $1,062,665$ | $1,062,665$ | 80 | 80 | Benign: $1,035,835$, GoldenEye: $8,235$, FTP: $6,351$, Slowloris: $4,633$, SlowHTTP: $4,400$, Web: $1,744$, Bot: $1,467$ | `a4981b62a7fcb1bf078ab375446f5cf9080ca60794e8874cd546988a925731cc` | 0 | 0 | **VERIFIED (LOCAL)** |
| `train_2018_primary.parquet` | Exploratory Train | $2,403,525$ | $2,403,525$ | 74 | 74 | Benign: $2,000,000$, Bot: $171,714$, FTP: $116,016$, SlowHTTP: $83,934$, GoldenEye: $24,905$, Slowloris: $6,594$, Web: $362$ | `259cfacbf49f074a0e0b3f9ea2a386944f32845f0954497c4d6c950237ff63c4` | 0 | 0 | **NEEDS REMEDIATION (Slicing/Sampling)** |
| `val.parquet` | Validation (Early-Stop) | $77,436$ | $77,436$ | 80 | 80 | Benign: $77,359$, Bot: $70$, PortScan (OW): $7$ | `5f501ed63c45393d2290f8c6830c061cb250c013c22e1431b2f74b65fa52da70` | 0 | 0 | **VERIFIED (LOCAL)** |
| `cal.parquet` | Conformal Cal | $289,371$ | $289,371$ | 80 | 80 | Benign: $287,690$, SSH-Brute: $1,308$, PortScan: $365$, Slowloris: $5$, Infiltration: $3$ | `5f920409b5e61d0341fe673c3c20497de23f3ee3d849e4517a4d73d9f35f4d0b` | 0 | 0 | **VERIFIED (LOCAL)** |
| `holdout.parquet` | Attack Holdout | $52,918$ | $52,918$ | 80 | 80 | DoS-Hulk: $46,214$, GoldenEye: $2,058$, FTP: $1,587$, Slowloris: $1,158$, SlowHTTP: $1,099$, Web: $436$, Bot: $366$ | `ec28b12ccfd7534bbae7e8d1c1609b06520a3ec60265855fe1b4e592a2356083` | 0 | 0 | **VERIFIED (LOCAL)** |
| `test.parquet` | Open-World Test | $992,327$ | $992,327$ | 80 | 80 | Benign: $702,570$, PortScan: $158,558$, DDoS: $128,027$, SSH-Brute: $3,143$, Infiltration: $18$, Heartbleed: $11$ | `5aee6ec59ef29a86c80a11bec254c36024a27824a969e5c520a25a65252c1fb4` | 0 | 0 | **VERIFIED (LOCAL)** |
| `train_a7h.parquet` | A7-H Model Train | $1,247,524$ | $1,247,524$ | 80 | 80 | Benign: $1,035,835$, DoS-Hulk: $184,859$, Monitored Attacks: $26,830$ | `c91dfb602b063f9aa3fd9482f515abc85223df333ce84eaf98a7aa705869fc2e` | 0 | 0 | **VERIFIED (LOCAL)** |

---

## 8. Preserving Safety & Hyperparameter Freezing

1. **`TRAINING_AUTHORIZED = False`:** This flag remains locked in notebook Cell 1, Cell 6, configuration files, and manifests.
2. **Model Architectures Unmodified:** No loss function, number of estimators, learning rate, tree depth, seed, or regularization hyperparameter has been modified.
3. **Strict Separation:** The confirmatory Phase 1 evaluation and the exploratory Phase 2 multi-dataset evaluation remain completely decoupled.

---

## 9. Comprehensive Remediation Checklist & Final Determination

Before declaring readiness for Google Drive installation and Colab model training, the following four technical remediations must be executed:

```
[ ] Remediation Item 1: Rewrite extraction in scripts/build_2018_primary_partition.py to:
    - Parse Timestamp into datetime64.
    - Sort attack flows strictly by (timestamp, original_index) before taking the first 60%.
    - Assert timestamp monotonicity and verify chronological partition cutoff.

[ ] Remediation Item 2: Replace DataFrame.sample() with time-distributed systematic sampling:
    - Sort clean benign flows by parsed Timestamp.
    - Compute step interval k = N_D / 400000.
    - Generate indices: floor(offset + m * k) with deterministic seed=2026.

[ ] Remediation Item 3: Standardize imputation across 2017 and 2018:
    - Leave raw NaNs / infinities intact in raw feature extraction, or apply the exact pre-registered
      pooled training medians (Flow Bytes/s = 540.4331, Flow Packets/s = 79.8180).
    - Ensure zero leakage from validation/calibration/test splits.

[ ] Remediation Item 4: Synchronize the 7 Parquet files into Google Drive:
    - Target: /content/drive/MyDrive/Dissertation_Phase2/data/processed/
    - Execute Colab verification cell to verify all 7 files exist and match reference hashes.
```

### Final Conclusion:
**NOT READY — REMEDIATION REQUIRED**

Model training authorization remains strictly withheld until these remediations are applied, verified, and signed off.

---
*Report published to artifacts directory and repository root.*
