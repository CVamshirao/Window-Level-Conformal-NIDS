# PHASE 2: GOOGLE COLAB COMPATIBILITY AND RESOURCE PREFLIGHT SPECIFICATION

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Frozen Infrastructure & Hardware Preflight Specification  
**Training Execution Gate:** **STRICTLY BLOCKED — ZERO RETRAINING EXECUTED PENDING USER APPROVAL**  
**Date:** November 2026  

---

## 1. Executive Preflight Summary

This document specifies the hardware, software, memory guardbands, execution safety controls, and persistence protocols for running the Phase 2 Stage 3 primary model training inside **Google Colab** (Standard or High-RAM GPU runtime).

### Key Architectural Mandates:
1. **Governing Model Hyperparameter Preservation:** Pinned strictly to NIDS Methodology Final v3.2.3:
   - **LightGBM:** `num_leaves=64`, `learning_rate=0.1`, `num_class=7`, `objective='multiclass'`, early stopping patience 50.
   - **XGBoost:** `tree_method='hist'`, `device='cuda'`, `max_depth=10`, `eta=0.1`, `objective='multi:softprob'`, `num_class=7`, early stopping patience 50.
   - **Random Forest:** `n_estimators=300`, `criterion='gini'`, `max_depth=None`, `min_samples_leaf=1`, `n_jobs=-1` (multicore CPU).
   - **PRNG Seeds:** Fixed seeds `[2026, 2027, 2028]` across all three algorithms (9 primary models).
2. **Reconciled Training Dataset Footprint:**
   - Physical Candidate Pool: **$4,562,665$ rows** across 73 features.
   - Seven-Class Model-Fitting Dataset: **$3,466,190$ rows** ($3,035,835$ benign + $430,355$ monitored attack flows).
   - Excluded Open-World Attacks: Exactly **$1,096,475$ flows** completely isolated from model fitting.
   - Stale figure $4,537,302$ is permanently purged.
3. **Memory Guardbands & OOM Prevention:**
   - Pre-flight memory probe: Requires at least 12.0 GB available system RAM before loading dataframes.
   - Feature matrix precision: `float32` representation for numeric features, reducing memory from ~2.1 GB to ~1.0 GB.
   - Chunked score matrix generation and disk writes in 100,000-row blocks to prevent OOM spikes.
4. **Persistent Cloud Storage:**
   - Automated mounting of Google Drive (`/content/drive/MyDrive/Dissertation_Phase2/`).
   - Checkpointed saving of `.joblib` model artifacts, prediction matrices, score parquets, and logs.
   - Immediate generation of SHA-256 manifests for cryptographic auditability.

---

## 2. Hardware and Software Environment Stack

```
+-------------------------------------------------------------------------------------------------------+
|                                    COLAB RUNTIME HARDWARE & SOFTWARE SPEC                             |
+-------------------------------------------------------------------------------------------------------+
| Component                | Pinned Target Specification             | Verification Method              |
+--------------------------+-----------------------------------------+----------------------------------+
| GPU Accelerator          | NVIDIA T4, V100, A100, or L4 (>= 15 GB) | torch.cuda.get_device_name(0)    |
| GPU Driver & CUDA        | CUDA Version >= 12.2                    | !nvidia-smi                      |
| System Memory (RAM)      | >= 12.7 GB (Standard) or 51 GB (High)   | psutil.virtual_memory().available|
| Host Operating System    | Ubuntu 22.04 LTS (x86_64)               | platform.platform()              |
| Python Environment       | Python 3.10.x or 3.11.x                 | sys.version                      |
| Scikit-Learn             | == 1.4.2                                | sklearn.__version__              |
| LightGBM                 | >= 4.3.0 (with CUDA/GPU build)          | lgb.__version__                  |
| XGBoost                  | >= 2.0.3 (with CUDA hist support)       | xgb.__version__                  |
| Storage Persistence      | Google Drive Mount                      | google.colab.drive.mount()       |
+-------------------------------------------------------------------------------------------------------+
```

---

## 3. Algorithm Training Configurations & Memory Guardbands

### 3.1 LightGBM Configuration (CUDA GPU with CPU Fallback)
```python
lgbm_params = {
    'objective': 'multiclass',
    'num_class': 7,
    'num_leaves': 64,
    'learning_rate': 0.1,
    'max_depth': -1,
    'min_child_samples': 20,
    'subsample': 1.0,
    'colsample_bytree': 1.0,
    'device_type': 'cuda',
    'boost_from_average': False,
    'verbose': -1,
    'n_estimators': 1500  # controlled by early stopping
}
callbacks = [
    lgb.early_stopping(stopping_rounds=50, verbose=True),
    lgb.log_evaluation(period=50)
]
```

### 3.2 XGBoost Configuration (CUDA Histogram Method)
```python
xgb_params = {
    'objective': 'multi:softprob',
    'num_class': 7,
    'tree_method': 'hist',
    'device': 'cuda',
    'max_depth': 10,
    'eta': 0.1,
    'subsample': 1.0,
    'colsample_bytree': 1.0,
    'eval_metric': 'mlogloss',
    'n_estimators': 1500,  # controlled by early stopping
    'early_stopping_rounds': 50
}
```

### 3.3 Random Forest Configuration (CPU Multicore Fidelity)
```python
rf_params = {
    'n_estimators': 300,
    'criterion': 'gini',
    'max_depth': None,
    'min_samples_split': 2,
    'min_samples_leaf': 1,
    'max_features': 'sqrt',
    'bootstrap': True,
    'n_jobs': -1,
    'verbose': 1
}
```

---

## 4. Memory Guardbands and Disk Persistence Architecture

```
+-------------------------------------------------------------------------------------------------------+
|                                    COLAB MEMORY GUARDBAND PIPELINE                                    |
+-------------------------------------------------------------------------------------------------------+
| Step | Phase                      | Action                                    | Memory Safety Impact  |
+------+----------------------------+-------------------------------------------+-----------------------+
| 1    | Pre-Loading Probe          | Verify available RAM >= 12.0 GB           | Abort if insufficient |
| 2    | Feature Ingestion          | Cast all 73 numeric columns to float32    | 50% memory reduction  |
| 3    | Train / Val Extraction     | Free raw parquet buffers (`gc.collect()`) | Reclaims ~3.5 GB RAM  |
| 4    | Training Execution         | Single model fitted per process loop      | Zero VRAM leakage     |
| 5    | Artifact Checkpointing     | Save `.joblib` model directly to Drive    | Survives runtime loss |
| 6    | Score Matrix Extraction    | Chunked batch prediction (N=100,000)      | Prevents predict OOM  |
| 7    | Manifest Logging           | Compute SHA-256 for model & score files   | Full reproducibility  |
+-------------------------------------------------------------------------------------------------------+
```

---

## 5. Score Matrix Output Schema & Storage Hierarchy

All outputs are saved to persistent Google Drive under `/content/drive/MyDrive/Dissertation_Phase2/`:
- **Models Directory (`deliverables/phase_2/models/`):**
  - `lightgbm_seed_2026.joblib`, `lightgbm_seed_2027.joblib`, `lightgbm_seed_2028.joblib`
  - `xgboost_seed_2026.joblib`, `xgboost_seed_2027.joblib`, `xgboost_seed_2028.joblib`
  - `random_forest_seed_2026.joblib`, `random_forest_seed_2027.joblib`, `random_forest_seed_2028.joblib`
- **Scores Directory (`deliverables/phase_2/scores/`):**
  - 36 score matrix files across 9 models and 4 evaluation splits (`val`, `cal`, `holdout`, `test`).
  - Schema: `flow_id` (int64), `source_dataset` (str), `norm_label` (str), `true_class` (int32), `score_0` through `score_6` (float32).
- **Audit Manifests (`deliverables/phase_2/manifests/`):**
  - `PHASE_2_STAGE3_MODEL_MANIFEST.csv`: Model parameters, seeds, training durations, artifact paths, and SHA-256 hashes.
  - `PHASE_2_STAGE3_SCORE_MANIFEST.csv`: Row counts, column counts, file sizes, and SHA-256 hashes for all score matrices.
  - `requirements_colab_frozen.txt`: Output of `pip freeze` from the execution session.

---

## 6. Execution Preflight Verification Checklist

- [x] Hyperparameters match NIDS Methodology Final v3.2.3 exactly (`num_leaves=64`, `max_depth=10`, `n_estimators=300`).
- [x] Physical training candidate rows verified at $4,562,665$; 7-class model-fitting rows verified at $3,466,190$.
- [x] Excluded open-world attack rows ($1,096,475$) confirmed isolated from model fitting.
- [x] Stale count $4,537,302$ completely removed.
- [x] Memory guardbands and chunked prediction implemented.
- [x] Notebook safety lock enabled: Code cells require explicit user trigger to execute training.

