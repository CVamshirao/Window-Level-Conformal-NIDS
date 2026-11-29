# COMBINED DATASET FINAL NINE-MODEL TRAINING CONFIGURATION

**Author:** Independent Senior AI/ML Research Supervisor & Experimental Auditor  
**Date:** 2026-11-10  
**Status:** READ-ONLY CONFIGURATION CONFIRMED — MODEL TRAINING NOT AUTHORIZED (`TRAINING_AUTHORIZED = False`)  
**Scope:** Final Reconciled Training Specifications for Nine Models (LightGBM, XGBoost, Random Forest across Seeds 2026, 2027, 2028), Explicit Bagging Activation, Parameter Manifest Verification, Evaluation Separation, and Methodology Safeguards  

---

## 1. RECONCILED NINE-MODEL ARCHITECTURE MATRIX

The discrepancies between earlier draft specifications and the authorized baseline-matched configuration have been fully reconciled. For all three LightGBM models, row subsampling is explicitly activated on every iteration by pairing `subsample=0.8` with `subsample_freq=1` alongside `colsample_bytree=0.8` and `num_leaves=64`. Dynamic early stopping has been eliminated across all boosting models, and Random Forest hyperparameters are strictly bounded for memory stability.

### Table 1.1: Authoritative Nine-Model Parameter Specification

| Model ID | Algorithm | Seed | Corpus (Flows) | Fixed Iterations / Trees | Structural Parameters | Subsample & Split Bounds | Stopping Rule | Validation Role |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `lgb_c1_s2026` | LightGBM | 2026 | $3,146,331$ | **90 rounds** (fixed) | `num_leaves=64` | `subsample=0.8, subsample_freq=1, colsample=0.8` | None (Fixed) | Diagnostic Only |
| `lgb_c1_s2027` | LightGBM | 2027 | $3,146,331$ | **90 rounds** (fixed) | `num_leaves=64` | `subsample=0.8, subsample_freq=1, colsample=0.8` | None (Fixed) | Diagnostic Only |
| `lgb_c1_s2028` | LightGBM | 2028 | $3,146,331$ | **90 rounds** (fixed) | `num_leaves=64` | `subsample=0.8, subsample_freq=1, colsample=0.8` | None (Fixed) | Diagnostic Only |
| `xgb_c2_s2026` | XGBoost | 2026 | $3,146,331$ | **93 rounds** (fixed) | `max_depth=8` | `subsample=0.8, colsample=0.8` | None (Fixed) | Diagnostic Only |
| `xgb_c2_s2027` | XGBoost | 2027 | $3,146,331$ | **94 rounds** (fixed) | `max_depth=8` | `subsample=0.8, colsample=0.8` | None (Fixed) | Diagnostic Only |
| `xgb_c2_s2028` | XGBoost | 2028 | $3,146,331$ | **89 rounds** (fixed) | `max_depth=8` | `subsample=0.8, colsample=0.8` | None (Fixed) | Diagnostic Only |
| `rf_c3_s2026` | Random Forest | 2026 | $3,146,331$ | **200 trees** | `max_depth=16` | `max_samples=0.5, split=10, leaf=4` | Complete | Diagnostic / OOB |
| `rf_c3_s2027` | Random Forest | 2027 | $3,146,331$ | **200 trees** | `max_depth=16` | `max_samples=0.5, split=10, leaf=4` | Complete | Diagnostic / OOB |
| `rf_c3_s2028` | Random Forest | 2028 | $3,146,331$ | **200 trees** | `max_depth=16` | `max_samples=0.5, split=10, leaf=4` | Complete | Diagnostic / OOB |

---

## 2. PARAMETER MANIFEST ARTIFACTS SAVED

The executed parameter configuration has been compiled and saved to authoritative machine-readable manifests:
- **JSON Manifest:** [`deliverables/phase_2/manifests/PHASE_2_COMBINED_MODEL_PARAMETER_MANIFEST.json`](file:///C:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_2/manifests/PHASE_2_COMBINED_MODEL_PARAMETER_MANIFEST.json)
- **CSV Manifest:** [`deliverables/phase_2/manifests/PHASE_2_COMBINED_MODEL_PARAMETER_MANIFEST.csv`](file:///C:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_2/manifests/PHASE_2_COMBINED_MODEL_PARAMETER_MANIFEST.csv)
- **Config Mirror:** [`configs/phase_2_combined_model_parameters.json`](file:///C:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/configs/phase_2_combined_model_parameters.json)

---

## 3. METHODOLOGICAL SAFEGUARDS & AUDIT COMMITMENTS

### 3.1 Fixed Boosting Rounds & Explicit Subsampling Activation
- **LightGBM:** Trained for exactly **$90$ fixed boosting rounds** across all three seeds. Row subsampling is explicitly activated by specifying **`subsample=0.8` (or `bagging_fraction=0.8`) with `subsample_freq=1` (or `bagging_freq=1`)**, ensuring rows are randomly sub-sampled on every tree iteration. Feature subsampling is locked to `colsample_bytree=0.8`, with tree complexity constrained to `num_leaves=64`. Dynamic early stopping (`early_stopping_rounds`) is disabled.
- **XGBoost:** Trained for exact baseline-matched iterations per seed:
  * Seed 2026: **$93$ rounds**
  * Seed 2027: **$94$ rounds**
  * Seed 2028: **$89$ rounds**
  `subsample=0.8`, `colsample_bytree=0.8`, `max_depth=8`. Dynamic early stopping is disabled.
- **Validation Partition Role:** The combined validation set ($232,726$ flows) serves strictly as a **diagnostic monitoring set** to observe learning dynamics and record cross-entropy loss trajectories. It is never used to select, prune, or truncate model iterations.

### 3.2 Random Forest Memory & Scalability Guardrails
- **Hyperparameter Controls:** `n_estimators=200`, `max_depth=16`, `max_samples=0.5`, `min_samples_split=10`, `min_samples_leaf=4`, `max_features='sqrt'`.
- **Sequential Execution & Memory Monitoring:** To prevent Out-Of-Memory (OOM) faults across $3,146,331$ rows $\times$ $73$ features, trees are fitted with explicit sequential memory tracking (monitoring process RSS before and after fitting, with garbage collection enforced between seeds).

### 3.3 Strict Partition Separation (Validation vs Final Holdout/Test)
- Validation metrics will be presented in a dedicated diagnostic section.
- **Validation results will never be combined, averaged, or pooled with final holdout or independent test performance.**
- Final performance is evaluated exclusively on the held-out partitions ([`holdout.parquet`](file:///C:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/data/processed/holdout.parquet), [`test.parquet`](file:///C:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/data/processed/test.parquet), and the 2018 afternoon evaluation set).

### 3.4 Open-World LOIC / HOIC: Routing Behavior Framing
- High-volume DDoS-LOIC ($576,191$ flows) and DDoS-HOIC ($686,012$ flows) stress tests are evaluated strictly outside the closed-world seven-class benchmark.
- **Scientific Framing:** Results will be characterized as **"Closed-set classifier routing behavior under out-of-distribution stress"**, explicitly documenting how volumetric traffic maps across monitored classes (e.g., DoS-GoldenEye and SlowHTTPTest), and **not as proof of a dedicated open-set detector**.
- Open-world attack catch rates will never be mixed into seven-class Macro-F1.

### 3.5 Empirical Benign FAR Reporting
- The dissertation will report **actual, empirical Benign False Alarm Rate measurements** on calibration and independent test partitions.
- **No Theoretical Guarantees from Time Buffers:** The audit explicitly acknowledges that temporal separation eliminates data leakage but does not automatically guarantee $\text{FAR} \le 1.0\%$. Empirical FAR compliance is governed strictly by conformal threshold calibration and model score distributions.

### 3.6 Full Baseline Artifact Preservation
- All **nine original CIC-IDS2017 Phase B baseline checkpoints** remain completely frozen.
- All **27 existing score matrices** (`lightgbm_c1_*`, `xgboost_c2_*`, `random_forest_c3_*`) are preserved intact.
- The original processed dataset Parquet files remain unmodified.
- All new Stage 5 / Combined model outputs will be saved to separate, dedicated directories.

---

## 4. FINAL EXECUTION READINESS GATE

```
+-----------------------------------------------------------------------------------------+
|                                TRAINING AUTHORIZATION GATE                              |
|                                                                                         |
|                       TRAINING_AUTHORIZED = False (STRICTLY ENFORCED)                   |
|                                                                                         |
|  Configuration reconciliation is complete. LightGBM subsample_freq=1 is activated.    |
|  Parameter manifests are saved and verified. All baselines remain frozen.               |
|                                                                                         |
|  Awaiting explicit user approval to initialize training of the nine combined models.   |
+-----------------------------------------------------------------------------------------+
```

---

*Authoritative configuration report locked. No training will commence without explicit authorization.*
