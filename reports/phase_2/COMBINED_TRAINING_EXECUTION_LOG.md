# COMBINED DATASET NINE-MODEL TRAINING EXECUTION LOG

**Governing Standard:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  
**Target Corpus:** Combined CIC-IDS2017 + CSE-CIC-IDS2018 ($3,146,331$ flows $\times$ $73$ features)  
**Validation Corpus:** Combined Midday Validation ($232,726$ flows)  
**Output Directory:** `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/`  
**Execution Mode:** Sequential Model Fitting with Real-Time RAM Guard (< 9.5 GB)  

---

## MODEL TRAINING PROGRESS TABLE (9 / 9 COMPLETE - 100% SUCCESS)

| Model ID | Algorithm | Seed | Fixed Rounds / Trees | Wall-Clock Time | Checkpoint Size | Checkpoint SHA-256 (Prefix) | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `LGBM_Combined_Seed_2026` | LightGBM | 2026 | 90 rounds | **313.9s** (5.2m) | 4,012,310 bytes | `ef86890824d673e1...` | **COMPLETED** [x] |
| `LGBM_Combined_Seed_2027` | LightGBM | 2027 | 90 rounds | **346.1s** (5.7m) | 4,344,454 bytes | `2925f68096e4ee9d...` | **COMPLETED** [x] |
| `LGBM_Combined_Seed_2028` | LightGBM | 2028 | 90 rounds | **307.3s** (5.1m) | 3,577,274 bytes | `8ed66ef50db6c1c2...` | **COMPLETED** [x] |
| `XGB_Combined_Seed_2026` | XGBoost | 2026 | 93 rounds | **42.2s** (GPU) | 3,650,625 bytes | `76f7b847559ad269...` | **COMPLETED** [x] |
| `XGB_Combined_Seed_2027` | XGBoost | 2027 | 94 rounds | **41.6s** (GPU) | 3,613,647 bytes | `43325ad59a5fd3e1...` | **COMPLETED** [x] |
| `XGB_Combined_Seed_2028` | XGBoost | 2028 | 89 rounds | **40.0s** (GPU) | 3,533,634 bytes | `3bc54f14f9061840...` | **COMPLETED** [x] |
| `RF_Combined_Seed_2026` | Random Forest | 2026 | 200 trees | **1383.8s** (23.1m) | 7,936,290 bytes | `f378bc4f3eae580a...` | **COMPLETED** [x] |
| `RF_Combined_Seed_2027` | Random Forest | 2027 | 200 trees | **1816.3s** (30.3m) | 7,974,177 bytes | `fb680662a83b51ae...` | **COMPLETED** [x] |
| `RF_Combined_Seed_2028` | Random Forest | 2028 | 200 trees | **1812.5s** (30.2m) | 7,912,080 bytes | `7e07fff981236833...` | **COMPLETED** [x] |

---

## MODEL 9 VERIFICATION DETAILS
- **Model ID:** `RF_Combined_Seed_2028`
- **Algorithm:** Random Forest Multiclass (7 classes)
- **Seed:** 2028
- **Hyperparameters:** `n_estimators=200`, `max_depth=16`, `max_samples=0.5`, `min_samples_split=10`, `min_samples_leaf=4`, `max_features='sqrt'`, `n_jobs=2`
- **Hardware / Device:** CPU (2 worker threads via ThreadingBackend)
- **Memory Safeguard:** Continuous `MainProcessMemoryGuard` (0.05s polling, peak RAM 4.97 GB / 12.67 GB, strictly maintained below 9.50 GB ceiling)
- **Training Corpus:** $3,146,331$ rows $\times$ $73$ features ($1,062,665$ from 2017 + $2,083,666$ from 2018)
- **Checkpoint Location:** `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/RF_Combined_Seed_2028.joblib`
- **File Size:** $7,912,080$ bytes ($7.91\text{ MB}$)
- **SHA-256 Digest (Prefix):** `7e07fff981236833...`
- **Load Test:** PASS (Loaded cleanly via `joblib.load()` and evaluated test flows across all 200 trees)
- **Provenance Sidecar:** `RF_Combined_Seed_2028.joblib.provenance.json` verified.

---

## MODEL 8 VERIFICATION DETAILS
- **Model ID:** `RF_Combined_Seed_2027`
- **Algorithm:** Random Forest Multiclass (7 classes)
- **Seed:** 2027
- **Hyperparameters:** `n_estimators=200`, `max_depth=16`, `max_samples=0.5`, `min_samples_split=10`, `min_samples_leaf=4`, `max_features='sqrt'`, `n_jobs=2`
- **Hardware / Device:** CPU (2 worker threads via ThreadingBackend)
- **Memory Safeguard:** Continuous `MainProcessMemoryGuard` (0.05s polling, peak RAM 5.12 GB / 12.67 GB, well below 9.50 GB ceiling)
- **Training Corpus:** $3,146,331$ rows $\times$ $73$ features ($1,062,665$ from 2017 + $2,083,666$ from 2018)
- **Checkpoint Location:** `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/RF_Combined_Seed_2027.joblib`
- **File Size:** $7,974,177$ bytes ($7.97\text{ MB}$)
- **SHA-256 Digest (Prefix):** `fb680662a83b51ae...`
- **Load Test:** PASS (Loaded cleanly via `joblib.load()` and evaluated test flows across all 200 trees)
- **Provenance Sidecar:** `RF_Combined_Seed_2027.joblib.provenance.json` verified.

---

## RESUMPTION & FAULT-TOLERANCE AUDIT NOTE
- **Backend Reconnection:** Cleanly established with GPU accelerator attached.
- **Resumption Verification:** Cell 7 executed checkpoint presence and deserialization tests across all 7 previously saved models (LGBM Seeds 2026–2028, XGB Seeds 2026–2028, RF Seed 2026). All passed 100%; retraining was skipped to ensure zero wasted compute.
- **Current Resource Headroom:** Host RAM is at **5.01 GB / 12.67 GB** with a **4.49 GB margin** below the 9.50 GB emergency threshold. Model 8 (`RF_Combined_Seed_2027`) is training concurrently on 2 worker threads.

---

## MODEL 7 VERIFICATION DETAILS
- **Model ID:** `RF_Combined_Seed_2026`
- **Algorithm:** Random Forest Multiclass (7 classes)
- **Seed:** 2026
- **Hyperparameters:** `n_estimators=200`, `max_depth=16`, `max_samples=0.5`, `min_samples_split=10`, `min_samples_leaf=4`, `max_features='sqrt'`, `n_jobs=2`
- **Hardware / Device:** CPU (2 worker threads via ThreadingBackend)
- **Memory Safeguard:** Continuous `MainProcessMemoryGuard` (0.05s polling, peak RAM ~7.02 GB / 12.67 GB, well below 9.50 GB ceiling)
- **Training Corpus:** $3,146,331$ rows $\times$ $73$ features ($1,062,665$ from 2017 + $2,083,666$ from 2018)
- **Checkpoint Location:** `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/RF_Combined_Seed_2026.joblib`
- **File Size:** $7,936,290$ bytes ($7.94\text{ MB}$)
- **SHA-256 Digest (Prefix):** `f378bc4f3eae580a...`
- **Load Test:** PASS (Loaded cleanly via `joblib.load()` and evaluated test flows across all 200 trees)
- **Provenance Sidecar:** `RF_Combined_Seed_2026.joblib.provenance.json` verified.

---

## MODEL 1 VERIFICATION DETAILS
- **Model ID:** `LGBM_Combined_Seed_2026`
- **Algorithm:** LightGBM Multiclass (7 classes)
- **Seed:** 2026
- **Hyperparameters:** `num_boost_round=90`, `num_leaves=64`, `learning_rate=0.1`, `subsample=0.8`, `subsample_freq=1`, `colsample_bytree=0.8`, `n_jobs=2`, `device='cpu'`
- **Training Corpus:** $3,146,331$ rows $\times$ $73$ features ($1,062,665$ from 2017 + $2,083,666$ from 2018)
- **Validation Corpus:** $232,726$ rows ($77,429$ from 2017 + $155,297$ from 2018)
- **Checkpoint Location:** `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/LGBM_Combined_Seed_2026.txt`
- **File Size:** $4,012,310$ bytes ($4.01\text{ MB}$)
- **SHA-256 Digest:** `ef86890824d673e11106b58fa08928f6141dd88c3846381f6543504a3eb5cb94`
- **Provenance Sidecar:** `LGBM_Combined_Seed_2026.txt.provenance.json` verified.
- **Baseline Isolation:** Original 9 Phase B baseline models in `deliverables/phase_2/` remain 100% untouched.

---

## MODEL 2 VERIFICATION DETAILS
- **Model ID:** `LGBM_Combined_Seed_2027`
- **Algorithm:** LightGBM Multiclass (7 classes)
- **Seed:** 2027
- **Hyperparameters:** `num_boost_round=90`, `num_leaves=64`, `learning_rate=0.1`, `subsample=0.8`, `subsample_freq=1`, `colsample_bytree=0.8`, `n_jobs=2`, `device='cpu'`
- **Training Corpus:** $3,146,331$ rows $\times$ $73$ features ($1,062,665$ from 2017 + $2,083,666$ from 2018)
- **Validation Corpus:** $232,726$ rows ($77,429$ from 2017 + $155,297$ from 2018)
- **Checkpoint Location:** `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/LGBM_Combined_Seed_2027.txt`
- **File Size:** $4,344,454$ bytes ($4.34\text{ MB}$)
- **SHA-256 Digest:** `2925f68096e4ee9d0f60eb37c34cfaf5916d82b8c0bffb483cef9e3b99ed1f0f`
- **Provenance Sidecar:** `LGBM_Combined_Seed_2027.txt.provenance.json` verified.
- **Baseline Isolation:** Original 9 Phase B baseline models in `deliverables/phase_2/` remain 100% untouched.

---

## MODEL 3 VERIFICATION DETAILS
- **Model ID:** `LGBM_Combined_Seed_2028`
- **Algorithm:** LightGBM Multiclass (7 classes)
- **Seed:** 2028
- **Hyperparameters:** `num_boost_round=90`, `num_leaves=64`, `learning_rate=0.1`, `subsample=0.8`, `subsample_freq=1`, `colsample_bytree=0.8`, `n_jobs=2`, `device='cpu'`
- **Training Corpus:** $3,146,331$ rows $\times$ $73$ features ($1,062,665$ from 2017 + $2,083,666$ from 2018)
- **Validation Corpus:** $232,726$ rows ($77,429$ from 2017 + $155,297$ from 2018)
- **Checkpoint Location:** `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/LGBM_Combined_Seed_2028.txt`
- **File Size:** $3,577,274$ bytes ($3.58\text{ MB}$)
- **SHA-256 Digest:** `8ed66ef50db6c1c27b72fce8c27cfb8e3be16532c0dacd2453920ede49f9fa34`
- **Provenance Sidecar:** `LGBM_Combined_Seed_2028.txt.provenance.json` verified.
- **Baseline Isolation:** Original 9 Phase B baseline models in `deliverables/phase_2/` remain 100% untouched.

---

## MODEL 4 VERIFICATION DETAILS
- **Model ID:** `XGB_Combined_Seed_2026`
- **Algorithm:** XGBoost Multiclass (`multi:softprob`, 7 classes)
- **Seed:** 2026
- **Hyperparameters:** `n_estimators=93`, `max_depth=8`, `subsample=0.8`, `colsample_bytree=0.8`, `learning_rate=0.1`, `tree_method='hist'`, `device='cuda'`
- **Hardware:** NVIDIA Tesla T4 GPU (CUDA accelerated)
- **Training Corpus:** $3,146,331$ rows $\times$ $73$ features
- **Checkpoint Location:** `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/XGB_Combined_Seed_2026.json`
- **File Size:** $3,650,625$ bytes ($3.65\text{ MB}$)
- **SHA-256 Digest:** `76f7b847559ad26966141a4aa637a760c4fbafef72410a56cb6d2df0dfbb14fd`
- **Load Test:** PASS (Cleanly reloaded and verified probability outputs)
- **Provenance Sidecar:** `XGB_Combined_Seed_2026.json.provenance.json` verified.

---

## MODEL 5 VERIFICATION DETAILS
- **Model ID:** `XGB_Combined_Seed_2027`
- **Algorithm:** XGBoost Multiclass (`multi:softprob`, 7 classes)
- **Seed:** 2027
- **Hyperparameters:** `n_estimators=94`, `max_depth=8`, `subsample=0.8`, `colsample_bytree=0.8`, `learning_rate=0.1`, `tree_method='hist'`, `device='cuda'`
- **Hardware:** NVIDIA Tesla T4 GPU (CUDA accelerated)
- **Training Corpus:** $3,146,331$ rows $\times$ $73$ features
- **Checkpoint Location:** `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/XGB_Combined_Seed_2027.json`
- **File Size:** $3,613,647$ bytes ($3.61\text{ MB}$)
- **SHA-256 Digest:** `43325ad59a5fd3e1a613be4bfdf4f7151e3c8375e1136aa0891d4e3cb2e6eb5f`
- **Load Test:** PASS (Cleanly reloaded and verified probability outputs)
- **Provenance Sidecar:** `XGB_Combined_Seed_2027.json.provenance.json` verified.

---

## MODEL 6 VERIFICATION DETAILS
- **Model ID:** `XGB_Combined_Seed_2028`
- **Algorithm:** XGBoost Multiclass (`multi:softprob`, 7 classes)
- **Seed:** 2028
- **Hyperparameters:** `n_estimators=89`, `max_depth=8`, `subsample=0.8`, `colsample_bytree=0.8`, `learning_rate=0.1`, `tree_method='hist'`, `device='cuda'`
- **Hardware:** NVIDIA Tesla T4 GPU (CUDA accelerated)
- **Training Corpus:** $3,146,331$ rows $\times$ $73$ features
- **Checkpoint Location:** `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/XGB_Combined_Seed_2028.json`
- **File Size:** $3,533,634$ bytes ($3.53\text{ MB}$)
- **SHA-256 Digest:** `3bc54f14f9061840003058864757c9a44c9b1399426f86da7715f5ebfcce2d4a`
- **Load Test:** PASS (Cleanly reloaded and verified probability outputs)
- **Provenance Sidecar:** `XGB_Combined_Seed_2028.json.provenance.json` verified.

*Log updated live as models complete.*
