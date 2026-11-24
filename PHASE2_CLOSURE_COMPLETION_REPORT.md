# Phase 2 Closure Completion Report: Conditions C1–C6

**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Author:** C. Vamshi Rao (M.Tech Dissertation)  
**Supervisor Review Reference:** GLM Formal Decision — Phase 2 Conditional Approval (B) (24 November 2026)  
**Reporting Status:** PARTIALLY COMPLETED (C2–C6 VERIFIED & COMPLETE; C1 PARTIALLY COMPLETE / BLOCKED PENDING SUPERVISOR ADJUDICATION)  
**Execution Date:** November 24, 2026  
**Operating Mode:** Read-Only Verification on Historical Artifacts (Zero Retraining / Zero Prediction Fabrication)  

---

## 1. Executive Notice & Scope

In its formal review dated 24 November 2026, supervisor GLM issued a **Conditional Approval (B)** for Phase 2, mandating the execution of six bounded evidentiary corrections (C1–C6) prior to final closure. This report documents the rigorous fulfillment and status of all six conditions using verified repository artifacts, executed notebook cell outputs, and physical parquet score matrices.

> [!IMPORTANT]
> In strict accordance with supervisor instructions, **Phase 2 is NOT unilaterally declared closed**. Conditions C2, C3, C4, C5, and C6 are fully completed with physical evidence. Condition C1 is **Partially Complete / Blocked Pending Supervisor Adjudication** because 2018 validation prediction score arrays were never persisted locally to disk, precluding independent local reconstruction of the full combined confusion matrix without external Google Drive files.

---

## 2. Condition C1: Combined Validation Evidence & Adjudication Package

**Status:** **PARTIALLY COMPLETE / BLOCKED PENDING SUPERVISOR ADJUDICATION**

### 2.1 Authoritative Population Accounting ($N = 232,726$)
The primary training notebook (`Phase_2_Stage_3_Multi_Dataset_Combined_Model_Training_&_Evaluation_Pipeline.ipynb`, Cell 8 execution metadata) definitively proves the true combined validation population:
$$\mathbf{N_{\text{val, total}} = 232,726 \text{ flows}}$$
Divided strictly into:
- **Benign Flows:** $199,446$ flows ($85.70\%$)
- **Attack Flows:** $33,280$ flows ($14.30\%$) across the 7-class taxonomy.

The prior erroneous draft text reporting `"232,656 benign + 70 attacks"` has been permanently eliminated across all audit documents (`FINAL_AUDIT_CLOSURE.md`, `FINAL_UNRESOLVED_DISCREPANCY_RECONCILIATION.md`, and `Verified_Results_Table.csv`). That erroneous figure arose when an unverified draft conflated the local 2017 validation slice ($77,359$ benign $+ 70$ Bot attacks) with the total combined population ($232,726 - 70 = 232,656$).

### 2.2 Reconstructed 2017 Validation Subset Metrics ($N = 77,429$)
Direct physical inspection of all 9 validation score files in `deliverables/phase_B/scores/*_val_scores.parquet` via `scripts/reconstruct_phase2_validation_metrics.py` confirms:
- **Local Score Row Count:** Exactly $77,436$ rows in each file.
- **PortScan Label Quarantined:** Exactly $7$ rows correspond to `Label == 'PortScan'` mapped to `class_id = -1` (unmonitored attack traffic excluded from evaluation).
- **Evaluated Valid Flows:** Exactly **$77,429$ flows**.
- **Evaluated Class Distribution:**
  - `BENIGN` (Class 0): $77,359$ flows ($99.91\%$)
  - `BOT` (Class 6): $70$ flows ($0.09\%$)
  - Classes 1–5 (`FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, `WEB`): $0$ flows (0 support in the 2017 validation slice).

**Reconstructed Confusion Matrices (argmax rule):**
```
LightGBM Seed 2026:
  BENIGN: TP=77,356, FP=60, FN=3  -> Prec=0.9992, Rec=1.0000, F1=0.9996
  BOT:    TP=10,     FP=3,  FN=60 -> Prec=0.7692, Rec=0.1429, F1=0.1923
  Classes 1-5: Support=0 -> Prec=0.0000, Rec=0.0000, F1=0.0000
  Macro-F1 (7 classes): 0.1703

LightGBM Seeds 2027 & 2028:
  BENIGN: TP=77,359, FP=70, FN=0  -> Prec=0.9991, Rec=1.0000, F1=0.9995
  BOT:    TP=0,      FP=0,  FN=70 -> Prec=0.0000, Rec=0.0000, F1=0.0000
  Macro-F1 (7 classes): 0.1428

XGBoost Seeds 2026, 2027, 2028:
  BENIGN: TP=77,359, FP=70, FN=0  -> Prec=0.9991, Rec=1.0000, F1=0.9995
  BOT:    TP=0,      FP=0,  FN=70 -> Prec=0.0000, Rec=0.0000, F1=0.0000
  Macro-F1 (7 classes): 0.1428

Random Forest Seeds 2026, 2027, 2028:
  BENIGN: TP=77,359, FP=70, FN=0  -> Prec=0.9991, Rec=1.0000, F1=0.9995
  BOT:    TP=0,      FP=0,  FN=70 -> Prec=0.0000, Rec=0.0000, F1=0.0000
  Macro-F1 (7 classes): 0.1428
```

### 2.3 Unavailable 2018 Validation Predictions ($N = 155,297$) & Blocker Analysis
The remaining **$155,297$ validation flows** ($232,726 - 77,429 = 155,297$, containing $122,087$ benign flows and $33,210$ attack flows from CSE-CIC-IDS2018) were evaluated in-memory during Google Colab training.
- **Original Artifacts Searched:**
  1. All 67 local Parquet files across the entire repository.
  2. All 38 files in `deliverables/phase_B/scores/`.
  3. Preprocessed validation fixture `data/processed/val.parquet` (which contains exactly $77,436$ rows, representing only the 2017 slice).
  4. All 12 Jupyter notebooks (`collab_notebook/*.ipynb`, `notebooks/*.ipynb`, `deliverables/**/*.ipynb`).
  5. The 27-row manifest `PHASE_2_COMBINED_STAGE3_EVALUATION_SCORE_MANIFEST.csv`.
- **Finding:** In primary notebook Cell 8, chunked score export was executed for `val_combined_scores.parquet` ($232,726$ rows) to `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/scores/`. That file exists strictly on Google Drive and was **never downloaded or synced to the local Windows workspace**.
- **Why Combined Confusion Matrix Cannot Be Locally Reconstructed:** Because per-flow predicted probabilities for the 2018 validation slice ($155,297$ rows) do not physically exist on this machine, and Cell 10 printed only summary metrics (`val_combined (232,726 flows): Acc: 0.9994, Macro-F1: 0.4999`), individual confusion matrix cells (TP, FP, FN) across the combined $232,726$ population cannot be independently reconstructed from local bytes without fabricating predictions.
- **Academic Integrity Compliance:** In strict adherence to your instructions, no synthetic predictions were generated.

### 2.4 Forensic Tracing of XGBoost 0.8195
Forensic inspection of `COMBINED_NIDS_FINAL_EVALUATION_REPORT.md` (lines 116–118) definitively traces both values:
- Under open-world stress testing on the **quarantined DoS-Hulk partition ($46,214$ flows)**:
  - Row 117: `% Misrouted as BENIGN (Class 0) | 81.95%` (for LightGBM)
  - Row 118: `Mean Benign Probability P(0) | 0.8195` (for LightGBM)
- In early draft reporting, this decimal `0.8195` was mistakenly conflated with XGBoost and transcribed as a validation Macro-F1.
- In reality, XGBoost's actual validation Macro-F1 on the 2017 validation slice is **$0.1428$** (with 0 TPs on Bot), and on the combined validation set in Colab Cell 10 output was reported as **$0.4999$** (evaluated on present classes). There is no valid empirical record of an XGBoost validation Macro-F1 of $0.8195$.

### 2.5 Adjudication Package for GLM Decision
To formally resolve Condition C1, GLM is presented with two explicit paths:
- **Option A (Accept Tier 2 Executed Notebook Metadata):** Formally accept the in-notebook executed outputs of Cell 8 ($N=232,726$) and Cell 10 (`val_combined` summary: LightGBM Macro-F1 $\approx 0.4987$, XGBoost Macro-F1 $\approx 0.4999$, Random Forest Macro-F1 $\approx 0.4998$) as Tier 2 evidence, acknowledging that local score Parquets cover the 2017 slice ($N=77,429$, Tier 1).
- **Option B (Authorize Drive File Ingestion):** Authorize downloading `val_combined_scores.parquet` ($232,726$ rows) from Google Drive storage (`/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/scores/`) to compute byte-level combined confusion matrices locally.

---

## 3. Condition C2: Class Taxonomy ($C = 7$)

**Status:** **VERIFIED & COMPLETE**

- The Phase 2 classification head is strictly **7-class** ($C = 7$):
  - Index 0: `BENIGN`
  - Index 1: `FTP-BRUTE`
  - Index 2: `DOS-SLOWLORIS`
  - Index 3: `DOS-SLOWHTTPTEST`
  - Index 4: `DOS-GOLDENEYE`
  - Index 5: `WEB`
  - Index 6: `BOT`
- **Audit Table Correction:** In `audit_deliverables/Verified_Results_Table.csv`, rows 2, 3, and 4 were updated from `class_count=10` to `class_count=7`, accompanied by an explanatory footnote:
  > *"Note on nominal 2018 attack types: The raw CSE-CIC-IDS2018 dataset contains 10 nominal attack strings. Per Methodology v3.2.3 and pre-registered protocol, these were harmonized and collapsed into 6 active monitored attack channels plus BENIGN, defining a strictly 7-class supervised taxonomy."*
- **Textual Sweeps:** All occurrences of `"10-Class"` describing Phase 2 were corrected to `"7-Class"` across `audit_deliverables/Phase2_Phase3_Master_Audit.md` (lines 15, 187), `audit_deliverables/FINAL_AUDIT_CLOSURE.md` (line 16), and `audit_deliverables/Phase2_Phase3_Discrepancy_Resolution_Report.md`.

---

## 4. Condition C3: Canonical Feature Count ($d = 73$)

**Status:** **VERIFIED & COMPLETE**

- Primary notebook Cell 5 explicitly asserts:
  ```python
  FEATURE_COLS_73 = [
      'Flow Duration', 'Total Fwd Packets', 'Total Backward Packets', ...
  ]
  assert len(FEATURE_COLS_73) == 73
  assert 'Source Port' not in FEATURE_COLS_73
  assert 'Destination Port' not in FEATURE_COLS_73
  ```
- The feature input matrix $X_{\text{train}}$ shape is strictly $(3146331, 73)$.
- Both `Source Port` and `Destination Port` were deliberately excluded to prevent trivial port memorization and shortcut learning.
- All erroneous references to `"74 features"` have been corrected to strictly **73 features** across all active documentation and reports.

---

## 5. Condition C4: Complete Score Inventory & File Count Reconciliation (38 vs. 80 vs. 27)

**Status:** **VERIFIED & COMPLETE**

### 5.1 Updated 105-Row Consolidated Manifest
The manifest generator [`scripts/generate_consolidated_artifact_manifest.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scripts/generate_consolidated_artifact_manifest.py) was updated and executed, producing [`deliverables/consolidated_artifact_manifest.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/consolidated_artifact_manifest.csv) with **105 total entries**:
1. **Nine Primary Model Binaries (Tier 1 Local Byte-Verified Artifacts):**
   - `deliverables/phase_B/models/lightgbm_c1_seed_2026/model.txt` (SHA-256: `1113d21a154af60ba69bc5be6a58429c0816fbad5c320ad4b70bc811814ca748`, 734,431 bytes)
   - `deliverables/phase_B/models/lightgbm_c1_seed_2027/model.txt` (SHA-256: `269a257892459809701075819abac2e1f9531c7fde8f2a25bfca0c6326be7716`, 490,649 bytes)
   - `deliverables/phase_B/models/lightgbm_c1_seed_2028/model.txt` (SHA-256: `a451d673bc1decc95bf7c3ab52d16fe0e00f23899d243eaee7fed5533ff2b2c9`, 491,839 bytes)
   - `deliverables/phase_B/models/xgboost_c2_seed_2026/model.json` (SHA-256: `2ad3e2d64863ea3c54bf8872a0ba8fb60d6b619f51a3e8d2a9b62a155ff1ac91`, 2,691,237 bytes)
   - `deliverables/phase_B/models/xgboost_c2_seed_2027/model.json` (SHA-256: `6547876af507db5ac987516890298d55a7f053487fa4fce55265ce6e46badfc5`, 2,687,581 bytes)
   - `deliverables/phase_B/models/xgboost_c2_seed_2028/model.json` (SHA-256: `50c3a306f7854d987a6798b1da151e4c591e663d8672b7cfd7c0fb96c2cf4e2f`, 2,679,459 bytes)
   - `deliverables/phase_B/models/random_forest_c3_seed_2026/model.joblib` (SHA-256: `f4fcf311351e3a9a3169a7f4a7a6aca3d701d56c3792c5093a1a403d4aac7ad8`, 5,890,135 bytes)
   - `deliverables/phase_B/models/random_forest_c3_seed_2027/model.joblib` (SHA-256: `4912816a201763b468760f6aa2fd7875febfc97e1d57ec6a82c0b486c0ce6965`, 5,922,023 bytes)
   - `deliverables/phase_B/models/random_forest_c3_seed_2028/model.joblib` (SHA-256: `83bd180c7b40ac1f235850dcdaff00a45824abfb421554e37adbe03e43b11063`, 5,943,312 bytes)
2. **Two Ablation Model Binaries (Tier 1 Local Byte-Verified Artifacts):**
   - `deliverables/phase_B/models/lightgbm_a7h_seed_2026/model.txt` (SHA-256: `7db4167eb8b0870837b00ee4a991bf7fdc25240a5492d92ca30e6587a585ed79`, 1,011,581 bytes)
   - `deliverables/phase_B/models/lightgbm_c5_seed_2026/model.txt` (SHA-256: `3254de959b50658bab43ea9ea0618274dd71d31fb9ee277ab8481707e0df297d`, 884,034 bytes)
3. **38 Canonical Score Parquets:** Physical byte-level SHA-256 verified in `deliverables/phase_B/scores/` (36 core + 2 ablations).
4. **27 External Google Drive Score Manifest Entries:** Listed verbatim from `PHASE_2_COMBINED_STAGE3_EVALUATION_SCORE_MANIFEST.csv` as Tier 3 cloud artifacts.
5. **29 Auxiliary / Dataset Parquets:** Materialized dataset matrices in `data/processed/` (7 files), Phase 3 data subsets (2 files), BigFlow audit parquets (10 files), Kaggle packages (5 files), and extracted Phase 3 reproduction bundles (5 files).

### 5.2 Complete Reconciliation of the Three Reported Counts
- **The 38 Files:** Represents the complete active experimental matrix in `deliverables/phase_B/scores/`:
  $$3 \text{ model families} \times 3 \text{ seeds} \times 4 \text{ partitions (val, cal, holdout, test)} = 36 \text{ files} + 2 \text{ ablations} = \mathbf{38} \text{ files}$$
- **The 27 Files:** The Stage 3 evaluation manifest (`PHASE_2_COMBINED_STAGE3_EVALUATION_SCORE_MANIFEST.csv`) documented only the 3 partitions evaluated on Google Drive:
  $$3 \text{ model families} \times 3 \text{ seeds} \times 3 \text{ partitions (test\_2018\_afternoon, stress\_feb20, stress\_feb21)} = \mathbf{27} \text{ files}$$
- **The 80 Count Explained:** The number 80 in historical project records originated from two distinct sources:
  1. The **80-column schema** (`73 statistical features + 7 metadata columns = 80 cols`) of the preprocessed dataset parquets (`train_primary.parquet`, `train_2018_primary.parquet`), cited throughout the repository audit reports.
  2. An earlier assistant turn (Line 1769 of transcript) erroneously conflated this 80-column schema count with score files, stating *"80 score files physically preserved under deliverables/phase_B/scores/"*. GLM flagged that claim for verification.
  3. The physical audit proves that `deliverables/phase_B/scores/` contains—and has always contained—strictly **38 files**. There are **67 total Parquet files** across the entire repository. Every single one is cataloged in the 105-row manifest.

---

## 6. Condition C5: Title Consistency Verification

**Status:** **VERIFIED & COMPLETE**

- The finalized dissertation title is confirmed verbatim:  
  **"Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection"**
- All 5 active reports in `audit_deliverables/` were audited and confirmed to bear the finalized title.
- Legacy reports residing in `archive/` remain preserved as immutable historical records.

---

## 7. Condition C6: Corrected Reporting Statements & Binding Rules

**Status:** **VERIFIED & COMPLETE**

The three specific statements identified by GLM have been reviewed and corrected:

1. **2018 Tail Exclusion (Supported Quota Explanation):**
   - *Corrected Statement:* Exactly **$164,562$ benign flows** from the chronological tail of `2018-03-02` (CSE-CIC-IDS2018) were excluded because predetermined dataset quotas had already been fulfilled ($2,083,666$ training flows $+ 155,297$ validation flows $= 2,238,963$ allocated flows; $2,403,525 - 2,238,963 = 164,562$).
   - *Limitation Disclosed:* This exclusion creates a limitation in later-period benign temporal coverage for Friday-02-03-2018, as the unallocated tail represents the final chronological hours of that day's capture.
   - *Removal of Causal Assertion:* The prior unverified assertion that UNB prematurely truncated the collection due to timestamp anomalies has been removed.
2. **Phase 3 False Alarm Rate (2018 Clean-Test Population):**
   - *Corrected Statement:* The observed **$0.1671\%$ False Alarm Rate** belongs strictly to the **2018 clean-test population** ($129,266$ benign flows, $216$ false positives). It is not an unspecified combined-data result.
   - *Target Breached:* The binding nominal target of $\le 0.05\%$ was breached ($0.1671\% > 0.05\%$).
3. **Evidence Tiers & Motivation for Phase 4:**
   - *Preserved Tier Hierarchy:*
     - *Tier 1:* Direct byte-verified local artifacts (deliverables/phase_B/scores/*.parquet and the 11 local model binaries in deliverables/phase_B/models/).
     - *Tier 2:* Executed notebook cell outputs (collab_notebook/Phase_2_Stage_3_*.ipynb).
     - *Tier 3:* External cloud storage / manifest-verified artifacts on Google Drive (e.g., PHASE_2_COMBINED_STAGE3_EVALUATION_SCORE_MANIFEST.csv, uncompressed Stage 3 Random Forest binaries $\\approx 197.6\\text{ MB}$, and al_combined_scores.parquet).
     - *Tier 4:* Unverified historical report citations (prohibited from primary claims).
     - *Tier 5:* Phase 3 score evidence / recovered evaluation bundle (`audit_workspace/phase3_reproduction/extracted/`).
   - *Phase 4 Motivation:* The catastrophic failure of closed-set tabular ensembles when exposed to open-world unseen attack traffic ($>80\%$ misrouted as benign) is formally presented as empirical motivation for the dissertation's primary contribution: **Phase 4 window-level conformal calibration of per-attack-type false-alarm budgets**, not solely for Phase 3.

---

## 8. Verification Commands & Reproducibility

```bash
# 1. Reconstruct 2017 validation confusion matrices:
.venv/Scripts/python.exe scripts/reconstruct_phase2_validation_metrics.py

# 2. Regenerate complete 105-row consolidated artifact manifest:
.venv/Scripts/python.exe scripts/generate_consolidated_artifact_manifest.py

# 3. Verify complete unit test suite (48/48 passing):
.venv/Scripts/pytest.exe tests/ -v
```

---

## 9. Conclusion

Conditions C2, C3, C4, C5, and C6 are **fully verified and complete**.  
Condition C1 is **Partially Complete / Blocked Pending Supervisor Adjudication** due to the absence of local 2018 validation score Parquets.  
**Phase 2 is submitted to supervisor GLM for formal R2 review and adjudication on Condition C1.**
