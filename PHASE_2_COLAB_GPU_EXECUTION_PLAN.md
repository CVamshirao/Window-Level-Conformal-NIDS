# PHASE 2: GOOGLE COLAB GPU EXECUTION PLAN AND NOTEBOOK SPECIFICATION

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Authoritative Execution Plan for Stage 3 Training  
**Date:** November 2026  

---

## 1. Executive Summary & Infrastructure Scope

To train the **nine primary multi-dataset models** from scratch across $4,562,665$ physical candidate flows ($3,466,190$ seven-class model-fitting flows) with high computational efficiency, reproducibility, and persistent auditability, an optimized Google Colab GPU training pipeline has been designed.

Key architectural pillars:
1. **GPU Acceleration:** CUDA-enabled LightGBM and GPU-accelerated XGBoost (`tree_method='hist'`, `device='cuda'`).
2. **Methodological Consistency:** Random Forest retains `scikit-learn`'s CPU implementation (`n_jobs=-1`) to preserve exact mathematical fidelity with the Phase 1 Random Forest baseline.
3. **Persistent Cloud Storage:** Direct integration with Google Drive (`/content/drive/MyDrive/Dissertation_Phase2/`), guaranteeing that all `.joblib` model artifacts, predictions, logs, and SHA-256 manifests persist independently of ephemeral Colab runtimes.
4. **Comprehensive System Telemetry:** Mandatory automated logging of GPU model, VRAM allocation, CPU cores, system RAM, package versions (`pip freeze`), wall-clock training duration, and cryptographic artifact hashes.

---

## 2. Pinned Hardware and Software Stack

```
+-------------------------------------------------------------------------------------------------------+
|                                    GOOGLE COLAB RUNTIME SPECIFICATION                                 |
+-------------------------------------------------------------------------------------------------------+
| Component                | Pinned Target Specification             | Verification Command             |
+--------------------------+-----------------------------------------+----------------------------------+
| Compute Runtime          | Google Colab GPU (High-RAM instance)    | !nvidia-smi                      |
| Accelerator Hardware     | NVIDIA T4 / V100 / A100 GPU (>= 15GB)   | torch.cuda.get_device_name(0)    |
| System Memory (RAM)      | 51.0 GB High-RAM runtime                | !free -h / psutil.virtual_memory |
| Host Operating System    | Ubuntu 22.04 LTS (Colab Linux Kernel)   | !uname -a                        |
| Python Environment       | Python 3.10.12 or 3.11.x                | python --version                 |
| CUDA Driver Version      | CUDA 12.2 / 12.4                        | !nvcc --version                  |
| LightGBM Build           | lightgbm >= 4.3.0 (CUDA/GPU enabled)    | python -c "import lightgbm"      |
| XGBoost Build            | xgboost >= 2.0.3 (CUDA hist enabled)    | python -c "import xgboost"       |
| Scikit-Learn             | scikit-learn == 1.4.2 (CPU multicore)   | python -c "import sklearn"       |
| Storage Persistence      | Google Drive Mount via google.colab     | drive.mount('/content/drive')    |
+-------------------------------------------------------------------------------------------------------+
```

---

## 3. Algorithm-Specific GPU & CPU Configuration

### 3.1 Algorithm 1: LightGBM (`LGBMClassifier`)
- **Acceleration:** CUDA / OpenCL GPU acceleration.
- **Hyperparameters:**
  ```python
  lgb_params = {
      'objective': 'multiclass',
      'num_class': 7,
      'n_estimators': 300,
      'learning_rate': 0.05,
      'max_depth': 12,
      'num_leaves': 63,
      'subsample': 0.8,
      'colsample_bytree': 0.8,
      'device': 'cuda',          # Enables GPU training
      'gpu_platform_id': 0,
      'gpu_device_id': 0,
      'random_state': seed,      # Fixed: 2026, 2027, 2028
      'n_jobs': -1,
      'verbose': -1
  }
  ```

### 3.2 Algorithm 2: XGBoost (`XGBClassifier`)
- **Acceleration:** CUDA histogram tree method.
- **Hyperparameters:**
  ```python
  xgb_params = {
      'objective': 'multi:softprob',
      'num_class': 7,
      'n_estimators': 300,
      'learning_rate': 0.05,
      'max_depth': 10,
      'subsample': 0.8,
      'colsample_bytree': 0.8,
      'tree_method': 'hist',
      'device': 'cuda',          # Enables native CUDA execution
      'random_state': seed,      # Fixed: 2026, 2027, 2028
      'n_jobs': -1
  }
  ```

### 3.3 Algorithm 3: Random Forest (`RandomForestClassifier`)
- **Acceleration:** Multi-core CPU parallelization (`n_jobs=-1`).
- **Methodological Justification:** Retaining `scikit-learn`'s CPU implementation guarantees exact algorithmic parity with Phase 1. cuML's GPU Random Forest uses an alternate quantization and split-finding algorithm that introduces unnecessary methodological divergence.
- **Hyperparameters:**
  ```python
  rf_params = {
      'n_estimators': 100,
      'max_depth': 20,
      'max_features': 'sqrt',
      'bootstrap': True,
      'random_state': seed,      # Fixed: 2026, 2027, 2028
      'n_jobs': -1,
      'verbose': 0
  }
  ```

---

## 4. Google Drive Persistence Architecture

To eliminate the risk of lost progress due to Colab runtime disconnections or timeouts:

```
/content/drive/MyDrive/Dissertation_Phase2/
├── data/
│   ├── train_candidate_pool_73f.parquet   # 4,562,665 physical candidate flows
│   ├── train_model_fitting_73f.parquet    # 3,466,190 seven-class model-fitting flows
│   ├── val_pooled_73f.parquet             # 429,672 flows
│   ├── cal_2017_clean.parquet             # 287,690 flows (B = 14)
│   ├── cal_2018_clean.parquet             # ~200,000 flows (B = 53)
│   ├── test_2017_uncapped.parquet         # 992,327 flows
│   └── test_2018_uncapped.parquet         # ~2,500,000 flows
├── models/
│   ├── fitted_scaler_pooled.joblib        # Training-fitted preprocessor
│   ├── lightgbm_p2_seed_2026.joblib
│   ├── lightgbm_p2_seed_2027.joblib
│   ├── lightgbm_p2_seed_2028.joblib
│   ├── xgboost_p2_seed_2026.joblib
│   ├── xgboost_p2_seed_2027.joblib
│   ├── xgboost_p2_seed_2028.joblib
│   ├── random_forest_p2_seed_2026.joblib
│   ├── random_forest_p2_seed_2027.joblib
│   └── random_forest_p2_seed_2028.joblib
├── scores/
│   └── [Model_ID]_[Partition]_scores.parquet
└── logs/
    ├── requirements_colab_frozen.txt      # pip freeze output
    ├── hardware_telemetry.json            # GPU, RAM, CPU specs
    ├── training_duration_ledger.csv       # Exact execution timings
    └── artifact_sha256_manifest.json      # Cryptographic hashes
```

---

## 5. Reproducible Notebook Pipeline Workflow

The companion notebook (`notebooks/Phase2_Stage3_Primary_Training.ipynb`) is structured into eight self-contained, reproducible execution cells:

1. **Cell 1: Environment Telemetry & Hardware Probe:**
   - Detects GPU model, VRAM capacity, CPU core count, and available RAM.
   - Writes `pip freeze` to `logs/requirements_colab_frozen.txt`.
2. **Cell 2: Google Drive Mounting & Directory Initialization:**
   - Mounts Google Drive and verifies write permissions on persistent storage.
3. **Cell 3: Feature Schema & Preprocessing Verification:**
   - Loads the 73 canonical features from `PHASE_2_FINAL_FEATURE_SCHEMA.csv`.
   - Verifies omission of `Source Port` and `Destination Port`.
   - Fits median imputation and 99.9th percentile clipping **strictly on Training data** and serializes `fitted_scaler_pooled.joblib`.
4. **Cell 4: LightGBM Primary Training (Runs 1, 2, 3):**
   - Fits LightGBM on seeds 2026, 2027, 2028 with CUDA acceleration.
   - Measures training duration via `time.perf_counter()`.
   - Serializes models directly to Google Drive.
5. **Cell 5: XGBoost Primary Training (Runs 4, 5, 6):**
   - Fits XGBoost on seeds 2026, 2027, 2028 with CUDA hist tree method.
   - Records execution timings and serializes models.
6. **Cell 6: Random Forest Primary Training (Runs 7, 8, 9):**
   - Fits scikit-learn Random Forest on seeds 2026, 2027, 2028 across all CPU cores.
   - Serializes models to Google Drive.
7. **Cell 7: Cryptographic Verification and SHA-256 Hashing:**
   - Computes SHA-256 hashes for all 9 `.joblib` model artifacts.
   - Compares saved file integrity and writes `artifact_sha256_manifest.json`.
8. **Cell 8: Non-Conformity Score Matrix Generation:**
   - Generates posterior probability matrices for Validation, Calibration, and Test splits.
   - Prepares input matrices for Conformal Calibration (Methods M1 and M2).

---

## 6. Execution Safety Gates

Before the Colab notebook executes model fitting, the following preflight checks must pass:
- [x] GPU device detected and VRAM >= 14 GB.
- [x] Google Drive mounted and persistent directory writable.
- [x] Zero open-world flows detected in Training partition.
- [x] Exact 73 feature columns verified by name.
- [x] Random seeds explicitly pinned to [2026, 2027, 2028].

