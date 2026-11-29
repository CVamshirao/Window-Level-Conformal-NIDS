# Final Targeted Evidence Reconciliation Report
**Dissertation:** *Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*  
**Date:** 24 November 2026  
**Auditor:** Independent Senior AI/ML Research Auditor & Implementation Agent  
**Operational Status:** **HOLD PENDING SUPERVISOR APPROVAL**  
**Core Directives:** Read-only verification, zero detector retraining, zero methodology alterations, zero fabricated score data.

---

## Executive Summary

This report delivers the final consistency corrections across Phase 2 model evidence and Phase 4 feasibility specifications, addressing the four specific technical and arithmetic points raised by the research supervisor:

1. **Feature Count Reconciliation (73 vs 74 vs 75):** We conducted a side-by-side audit of the primary notebook, run manifests, model binaries, and training records. A genuine distinction is established:
   - **Canonical Stage 3 Combined Architecture ($d = 73$):** Defined and asserted in GLM's verified primary notebook [Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb) (Cell 5, `FEATURE_COLS_73`), where BOTH `Destination Port` and `Source Port` are strictly excluded (`assert len(FEATURE_COLS_73) == 73`).
   - **Local Phase B Model Binary Artifacts ($d = 74$):** Present in the local binaries under [deliverables/phase_B/models/](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_B/models/) and [model_training_manifest.csv](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_B/model_training_manifest.csv), which were trained on the single-dataset Phase B partition ($1,062,665$ flows) retaining `Source Port` while excluding `Destination Port`.
   - **Ablation Model C5 ($d = 75$):** The port-sensitivity ablation `lightgbm_c5_seed_2026` includes both `Source Port` and `Destination Port` ($75$ features).
2. **$\Delta=5$ Weekly Allocation Arithmetic Correction:** The weekly role allocation row was corrected to match the exact sum of the five daily partitions:
   $$\text{Train } (236) + \text{Val } (45) + \text{Cal } (69) + \text{Test } (123) = 473\text{ effective post-purge windows } (W')$$
   The erroneous typo `233 / 45 / 69 / 126` has been completely eliminated.
3. **$\Delta=5$ Empirical Calibration Pool Census (Disproving the 57 Clean Claim):** Using the raw CIC-IDS2017 flow data ($>1.2\text{ GB}$ across 8 capture CSVs), we constructed a machine-readable window-level census for all 69 nominal calibration windows ([b2_delta5_cal_window_census.csv](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/phase4_confirmatory/deliverables/b2_delta5_cal_window_census.csv) and [b2_delta5_cal_window_census.json](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/phase4_confirmatory/deliverables/b2_delta5_cal_window_census.json)). 
   - The actual window-level flow data reveals that **precisely 19 windows are contaminated** (Tuesday SSH-Patator: 9 windows; Wednesday DoS slowloris: 1 window; Thursday Infiltration: 5 windows; Friday PortScan: 4 windows) and **50 windows are pure clean calibration windows**.
   - As instructed, because actual data contradicts the theoretical claim of 12 contaminated / 57 clean windows, the 57 clean pool result is formally marked as **UNVERIFIED / REJECTED BY EMPIRICAL CENSUS**.
   - Crucially, with $B_{\text{clean}} = 50$, the B2-4 resolution floor ($B+1 \ge 10$) remains **100% satisfied** ($50 + 1 = 51 \ge 10$), with finite-sample rank $j = 5$ and $k = 4$.
4. **Phase 2 Model Identity & Provenance Reconciliation:** We clearly distinguish between:
   - The 9 local model files in `deliverables/phase_B/models/` (fresh sizes: LightGBM $490\text{--}734\text{ KB}$, XGBoost $\approx 2.68\text{ MB}$, Random Forest $\approx 5.89\text{--}5.94\text{ MB}$ compressed joblib) which generated the 36 canonical score parquets in `deliverables/phase_B/scores/` covering the 2017 splits.
   - The historical Google Drive Stage 3 combined training artifacts (including the uncompressed $\approx 197.6\text{ MB}$ Random Forest models) which produced the combined validation scores ($N=232,726$).
   - Fresh file-size and SHA-256 output confirm they are distinct physical artifacts.
5. **Safeguard Coverage Verification:** We identified and fixed a path-checking bug in `tests/test_reproducibility.py` where substring checking unintentionally excluded `phase4_confirmatory/scripts/` (and skipped scans due to `"scratch"` in the Windows workspace path). The corrected test rigorously scans `phase4_confirmatory/scripts/` and passes cleanly (**48/48 passed in 9.70s**).

---

## 1. Phase 2 Feature Count Reconciliation: 73 vs 74 vs 75 Features

### 1.1 Forensic Examination of the Feature Schema
An exhaustive inspection was conducted across the primary notebook, model binaries, run manifests, and CSV logs to resolve the reported feature count:

1. **The Verified Primary Stage 3 Colab Notebook ($d = 73$):**
   - In [Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb), Cell 5 defines the authoritative combined feature schema:
     ```python
     # Authoritative 73-Feature Schema (Destination Port & Source Port strictly excluded)
     FEATURE_COLS_73 = [
         'Protocol', 'Flow Duration', 'Total Fwd Packets', 'Total Backward Packets',
         'Total Length of Fwd Packets', 'Total Length of Bwd Packets', ...
     ]
     assert len(FEATURE_COLS_73) == 73, f'Expected 73 features, got {len(FEATURE_COLS_73)}'
     assert 'Destination Port' not in FEATURE_COLS_73, 'Destination Port must be strictly excluded!'
     assert 'Source Port' not in FEATURE_COLS_73, 'Source Port must be strictly excluded!'
     ```
   - Cells 5, 8, 10, and 14 all explicitly reference `FEATURE_COLS_73` to train and evaluate the combined Phase 2 dataset ($3,146,331$ train flows, $232,726$ val flows).
2. **The Local Model Binaries under `deliverables/phase_B/models/` ($d = 74$):**
   - Inspection of `deliverables/phase_B/models/*/run_manifest.json` and `model.txt` reveals:
     - `num_features`: 74
     - `feature_list_hash`: `cedf7122fb6e2748ea2ae3c13500d08101416de3b473d4c99f218ee3dd3cfeb9`
     - LightGBM `model.txt` header: `max_feature_idx=73` (0-indexed, meaning 74 features).
     - LightGBM `model.txt` feature names: `Source_Port Protocol Flow_Duration Total_Fwd_Packets ...`
     - `Source Port` is included as feature index 0; only `Destination Port` is excluded.
   - These local models were trained on the Phase B partition ($1,062,665$ training flows, $77,429$ validation flows).
3. **The Port-Sensitivity Ablation Arm C5 ($d = 75$):**
   - `deliverables/phase_B/models/lightgbm_c5_seed_2026/model.txt` has `max_feature_idx=74` ($75$ features).
   - Both `Source Port` and `Destination Port` are included to measure model sensitivity to socket port leakage.

### 1.2 Resolution of the Conflict
The conflict between 73 and 74 features is a **genuine historical artifact boundary**:
- **Specification Authority (GLM Verified):** The primary dissertation methodology and Stage 3 combined training pipeline are strictly based on **73 features** (both ports excluded to prevent temporal and network topological leakage).
- **Local Artifact Reality:** The local binaries in `deliverables/phase_B/models/` reflect the earlier Phase B single-dataset training run on 2017 data, which utilized **74 features** (retaining `Source Port`).
- **Reporting Rule:** In the master inventory table, we report the canonical specification ($d=73$) alongside the physical local binary dimension ($d=74$) and ablation C5 ($d=75$).

---

## 2. Phase 4 $\Delta=5$ Window Allocation Arithmetic Correction

### 2.1 Reconciled Daily & Weekly Role Allocations
Under the B2-4 within-day four-role protocol, the complete window count $W = \lfloor D / \Delta \rfloor$ is carved with exactly three 1-window purge buffers ($W' = W - 3$), followed by:
$$n_{\text{train}} = \lfloor 0.50 W' \rfloor, \quad n_{\text{val}} = \lfloor 0.10 W' \rfloor, \quad n_{\text{cal}} = \lfloor 0.15 W' \rfloor, \quad n_{\text{test}} = W' - (n_{\text{train}} + n_{\text{val}} + n_{\text{cal}})$$

At $\Delta = 5\text{ minutes}$, the exact daily partitions are:
- **Monday ($D=485.6\text{ min}$):** $W=97, W'=94 \implies \text{Train: } 47, \text{ Val: } 9, \text{ Cal: } 14, \text{ Test: } 24$
- **Tuesday ($D=487.0\text{ min}$):** $W=97, W'=94 \implies \text{Train: } 47, \text{ Val: } 9, \text{ Cal: } 14, \text{ Test: } 24$
- **Wednesday ($D=508.0\text{ min}$):** $W=101, W'=98 \implies \text{Train: } 49, \text{ Val: } 9, \text{ Cal: } 14, \text{ Test: } 26$
- **Thursday ($D=485.0\text{ min}$):** $W=97, W'=94 \implies \text{Train: } 47, \text{ Val: } 9, \text{ Cal: } 14, \text{ Test: } 24$
- **Friday ($D=483.0\text{ min}$):** $W=96, W'=93 \implies \text{Train: } 46, \text{ Val: } 9, \text{ Cal: } 13, \text{ Test: } 25$

#### Exact Weekly Sum:
$$\text{Training: } 47 + 47 + 49 + 47 + 46 = \mathbf{236}$$
$$\text{Validation: } 9 + 9 + 9 + 9 + 9 = \mathbf{45}$$
$$\text{Calibration (Nominal): } 14 + 14 + 14 + 14 + 13 = \mathbf{69}$$
$$\text{Testing: } 24 + 24 + 26 + 24 + 25 = \mathbf{123}$$
$$\text{Effective Post-Purge Total } (W'): 94 + 94 + 98 + 94 + 93 = \mathbf{473}$$
$$\text{Total Complete Windows } (W): 97 + 97 + 101 + 97 + 96 = \mathbf{488}$$
$$\text{Total Purge Windows: } 5 \times 3 = \mathbf{15}$$

The typo `233 / 45 / 69 / 126` has been corrected to **`236 / 45 / 69 / 123`**.

---

## 3. $\Delta=5$ Clean Calibration Evidence: Empirical Window-Level Census

### 3.1 Verification from Raw Flow Datasets
To evaluate the calibration pool without relying on inferred retention fractions, a comprehensive window-level audit script [audit_workspace/generate_delta5_window_census.py](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/audit_workspace/generate_delta5_window_census.py) was executed directly against all raw CIC-IDS2017 capture CSVs ($>1.2\text{ GB}$).

For each of the 69 nominal calibration windows, the exact start and end timestamps were matched against flow timestamps and ground-truth attack labels. The machine-readable results are persisted in:
- [b2_delta5_cal_window_census.csv](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/phase4_confirmatory/deliverables/b2_delta5_cal_window_census.csv)
- [b2_delta5_cal_window_census.json](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/phase4_confirmatory/deliverables/b2_delta5_cal_window_census.json)

### 3.2 Empirical Window Census Findings
The actual flow census disproves the theoretical estimate of 12 contaminated / 57 clean windows:

| Capture Day | Duration (min) | Nominal Cal ($B_{\text{nom}}$) | Time Range | Empirically Contaminated Windows | Empirically Clean Windows ($B_{\text{clean}}$) | Contaminating Attack Details |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Monday** | 485.6 | 14 | 13:45:58 – 14:55:58 | **0** | **14** | None (pure benign traffic) |
| **Tuesday** | 487.0 | 14 | 13:43:00 – 14:53:00 | **9** | **5** | W63–W71 (14:08–14:53): SSH-Patator ($368\text{--}496$ attack flows per window) |
| **Wednesday** | 508.0 | 14 | 13:42:00 – 14:52:00 | **1** | **13** | W68 (14:22–14:27): DoS slowloris ($5$ attack flows) |
| **Thursday** | 485.0 | 14 | 13:49:00 – 14:59:00 | **5** | **9** | W64–W68 (14:19–14:44): Infiltration ($1\text{--}6$ attack flows per window) |
| **Friday** | 483.0 | 13 | 13:44:00 – 14:49:00 | **4** | **9** | W58, W59, W60, W63 (13:49–14:19): PortScan ($1\text{--}138$ attack flows per window) |
| **Weekly Total** | **2,448.6** | **69** | — | **19** | **50** | **Total Excluded Contaminated Windows: 19** |

### 3.3 Formal Disposition
- **Disproven Claim:** The prior reported figure of 57 clean windows (based on applying $0.826$ uniformly) is **UNVERIFIED / DISPROVEN BY RAW FLOW CENSUS**.
- **Empirical Ground Truth:** The true empirical clean calibration pool contains **50 clean windows** ($B_{\text{clean}} = 50$).
- **Feasibility Verification:** Under the true empirical clean count ($B_{\text{clean}} = 50$), the B2-4 resolution floor condition:
  $$B_{\text{clean}} + 1 = 51 \ge \left\lceil \frac{1}{\delta_{\text{joint}}} \right\rceil = 10 \quad (\text{at } \delta_{\text{joint}} = 0.10)$$
  remains **100% satisfied with a substantial margin (+41 windows)**. The finite-sample rank is $j = \lfloor 0.10 \times 51 \rfloor = 5$, and tolerated violations $k = j - 1 = 4$.

---

## 4. Phase 2 Model Identity & Provenance Reconciliation

### 4.1 Fresh Hash and Size Audit across Exact Paths
To eliminate any ambiguity between distinct serialization formats and training stages, fresh file-size and SHA-256 computations were executed across all exact repository paths:

#### Local Physical Binaries in `deliverables/phase_B/models/`:

| Directory | Filename | Exact File Size (bytes) | Locally Computed SHA-256 Hash | Training Manifest Linkage | Feature Dim |
| :--- | :--- | :---: | :--- | :---: | :---: |
| `lightgbm_c1_seed_2026` | `model.txt` | 734,431 | `1113d21a154af60ba69bc5be6a58429c0816fbad5c320ad4b70bc811814ca748` | `model_training_manifest.csv` row 1 | 74 |
| `lightgbm_c1_seed_2027` | `model.txt` | 490,649 | `269a257892459809701075819abac2e1f9531c7fde8f2a25bfca0c6326be7716` | `model_training_manifest.csv` row 2 | 74 |
| `lightgbm_c1_seed_2028` | `model.txt` | 491,839 | `a451d673bc1decc95bf7c3ab52d16fe0e00f23899d243eaee7fed5533ff2b2c9` | `model_training_manifest.csv` row 3 | 74 |
| `xgboost_c2_seed_2026` | `model.json` | 2,691,237 | `2ad3e2d64863ea3c54bf8872a0ba8fb60d6b619f51a3e8d2a9b62a155ff1ac91` | `model_training_manifest.csv` row 4 | 74 |
| `xgboost_c2_seed_2027` | `model.json` | 2,687,581 | `6547876af507db5ac987516890298d55a7f053487fa4fce55265ce6e46badfc5` | `model_training_manifest.csv` row 5 | 74 |
| `xgboost_c2_seed_2028` | `model.json` | 2,679,459 | `50c3a306f7854d987a6798b1da151e4c591e663d8672b7cfd7c0fb96c2cf4e2f` | `model_training_manifest.csv` row 6 | 74 |
| `random_forest_c3_seed_2026` | `model.joblib` | 5,890,135 | `f4fcf311351e3a9a3169a7f4a7a6aca3d701d56c3792c5093a1a403d4aac7ad8` | `model_training_manifest.csv` row 7 | 74 |
| `random_forest_c3_seed_2027` | `model.joblib` | 5,922,023 | `4912816a201763b468760f6aa2fd7875febfc97e1d57ec6a82c0b486c0ce6965` | `model_training_manifest.csv` row 8 | 74 |
| `random_forest_c3_seed_2028` | `model.joblib` | 5,943,312 | `83bd180c7b40ac1f235850dcdaff00a45824abfb421554e37adbe03e43b11063` | `model_training_manifest.csv` row 9 | 74 |
| `lightgbm_a7h_seed_2026` | `model.txt` | 1,011,581 | `7db4167eb8b0870837b00ee4a991bf7fdc25240a5492d92ca30e6587a585ed79` | `model_training_manifest.csv` row 10 | 74 |
| `lightgbm_c5_seed_2026` | `model.txt` | 884,034 | `3254de959b50658bab43ea9ea0618274dd71d31fb9ee277ab8481707e0df297d` | `model_training_manifest.csv` row 11 | 75 |

### 4.2 Linkage to Reported Scores
- **Direct Score Matrix Provenance (Tier 1):** The 9 local model binaries above are the exact artifacts that generated the **36 canonical score parquets** in `deliverables/phase_B/scores/` (`*_val_scores.parquet`, `*_cal_scores.parquet`, `*_test_scores.parquet`, `*_holdout_scores.parquet`). Verified by [MODEL_ARTIFACT_VERIFICATION_REPORT.md](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/MODEL_ARTIFACT_VERIFICATION_REPORT.md).
- **External Google Drive Stage 3 Combined Artifacts (Tier 3):** The Stage 3 combined training runs on Google Drive produced distinct model artifacts (such as the uncompressed $197.6\text{ MB}$ Random Forest files) that generated the combined validation matrix `val_combined_scores.parquet` ($N=232,726$).
- **Integrity Rule:** The local 5.9 MB Random Forest binaries and the 197.6 MB remote artifacts are distinct physical files from separate pipeline runs. They are **not byte-identical**, and local matrices must not be conflated with the combined Drive artifacts.

---

## 5. Negative-Artifact Safeguard Bug Resolution

### 5.1 Discovery and Root-Cause Analysis
In [tests/test_reproducibility.py](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/tests/test_reproducibility.py), `test_t15_negative_artefact_check` originally skipped directories using:
```python
if any(x in root for x in [".venv", ".git", "__pycache__", "scripts", "scratch"]):
    continue
```
This contained two severe structural defects:
1. **Workspace Root Collision:** The Windows project path is `c:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project`. Because `"scratch"` is a substring of the root path, `x in root` evaluated to `True` for **every single directory**, causing the test to scan 0 files.
2. **Subdirectory Exclusion:** Checking `"scripts" in root` unintentionally excluded [phase4_confirmatory/scripts/](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/phase4_confirmatory/scripts/), preventing automated verification of the Phase 4 feasibility scripts.

### 5.2 Corrected Implementation
The directory walk was updated to parse path components relative to the repository root:
```python
rel = os.path.relpath(root, repo_root)
parts = rel.split(os.sep)
if any(p in [".venv", ".git", "__pycache__"] for p in parts):
    continue
if parts[0] in ["scripts", "scratch", "audit_workspace", "archive"]:
    continue
```
Under this corrected logic:
- `phase4_confirmatory/scripts/` has `parts[0] == "phase4_confirmatory"`, ensuring it is **strictly scanned**.
- `src/`, `phase4_confirmatory/`, and `tests/` are 100% verified.
- The test suite passes cleanly: **48 passed, 1 warning in 9.70s**, recorded in [audit_workspace/pytest_current_test_log.txt](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/audit_workspace/pytest_current_test_log.txt).

---

## 6. Verification Commands & Reproducibility

```powershell
# 1. Run full test suite with corrected safeguard (48/48 passed)
.venv\Scripts\pytest.exe tests/ -v

# 2. Inspect machine-readable Delta=5 calibration window census
.venv\Scripts\python.exe -c "import pandas as pd; df = pd.read_csv('phase4_confirmatory/deliverables/b2_delta5_cal_window_census.csv'); print(df['contamination_status'].value_counts())"

# 3. Verify fresh 9-model local binary hashes against manifest
.venv\Scripts\python.exe audit_workspace/reconcile_model_identity.py
```

---

## 7. Remaining Supervisor Decisions

To formally conclude Phase 2 closure and advance Phase 4, the supervisor is presented with four discrete decision items:

1. **Condition C1 (Combined Validation Scores Closure):**
   - **Decision:** Formally select **Option A** (accept Tier 2 executed Colab notebook Cell 8 and Cell 10 outputs, $N=232,726$, as sufficient evidence alongside the 9 local Tier 1 2017 validation Parquets) OR **Option B** (provide authenticated external Google Drive score ingestion).
2. **Phase 2 Feature Dimension Standardization:**
   - **Decision:** Confirm that the final dissertation text designates the **73-feature schema** (`FEATURE_COLS_73`, both ports excluded) as the canonical combined architecture, documenting the 74-feature local Phase B binaries as intermediate single-dataset artifacts.
3. **$\Delta=5$ Empirical Calibration Pool Census:**
   - **Decision:** Formally approve the machine-readable window census ([b2_delta5_cal_window_census.csv](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/phase4_confirmatory/deliverables/b2_delta5_cal_window_census.csv)) documenting **$B_{\text{clean}} = 50$** (19 contaminated windows excluded), replacing the theoretical/unverified estimate of $57$.
4. **Phase 4 Pre-Execution Authorization:**
   - **Decision:** Formally decide whether to lift the **HOLD PENDING SUPERVISOR APPROVAL** freeze status to begin Phase 4 detector training and confirmatory testing.

---
*Report completed and submitted for formal supervisor sign-off.*
