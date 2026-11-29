# PHASE 2: FINAL GOOGLE COLAB COMPATIBILITY & HARDWARE AUDIT SPECIFICATION

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Authoritative Runtime, Acceleration & Precision Compatibility Specification  
**Execution Gate:** **STRICTLY BLOCKED — ZERO RETRAINING EXECUTED PENDING USER APPROVAL**  
**Date:** November 2026  

---

## 1. Executive Compatibility Summary

This specification establishes the hardware verification protocols, software version pinning, score precision standards, and explicit hardware fallback rules for running Stage 3 model training on Google Colab (Standard or High-RAM runtime).

### Key Architectural Mandates:
1. **Pinned Software Stack:**
   - Host OS: Ubuntu 22.04 LTS (x86_64)
   - Python: 3.10.12 / 3.11.x
   - Scikit-Learn: `== 1.4.2` (preserving exact Phase 1 algorithm behavior)
   - LightGBM: `>= 4.3.0`
   - XGBoost: `>= 2.0.3`
   - PyArrow: `>= 14.0.0`
2. **Explicit CUDA Verification & No Silent Hardware Switching:**
   - Automated pre-flight probes verify both LightGBM (`device_type='cuda'`) and XGBoost (`tree_method='hist'`, `device='cuda'`).
   - **No Silent Fallback Rule:** If GPU acceleration fails, the pipeline **must never silently degrade to CPU**. It must log an explicit warning, record `HARDWARE_FALLBACK_DETECTED = True` in the audit manifest, and record the exact runtime exception string.
3. **Score Precision Decoupling (Float32 Features vs Float64 Scores):**
   - **Feature Matrices:** Kept in `float32` during ingestion and model fitting to preserve memory guardbands ($3,466,190 \times 73 \times 4\text{ bytes} \approx 1.01\text{ GB}$).
   - **Posterior Probability Scores:** Generated and stored in **`float64`** (53 bits of mantissa, $\approx 15\text{--}17$ significant decimal digits). This prevents single-precision rounding, preserves score ordering, and ensures that discrete Random Forest vote fractions ($k/300$) and empirical quantiles are preserved without artificial tie creation.
4. **Colab Allocation Agnosticism:** The pipeline dynamically probes and logs the actual GPU model (e.g. T4, V100, A100, L4), available VRAM, total system RAM, and driver version without hardcoding expectations.

---

## 2. Hardware and Software Environment Stack

```
+-------------------------------------------------------------------------------------------------------+
|                                    PINNED RUNTIME SOFTWARE & DRIVER STACK                             |
+-------------------------------------------------------------------------------------------------------+
| Component                | Pinned Target Specification             | Verification Method              |
+--------------------------+-----------------------------------------+----------------------------------+
| Python Runtime           | Python 3.10.12 or 3.11.x                | sys.version                      |
| Host Operating System    | Ubuntu 22.04 LTS (Linux 5.15 / 6.1)     | platform.platform()              |
| CUDA Driver & Toolkit    | CUDA 12.2 or 12.4                       | subprocess: nvidia-smi           |
| Scikit-Learn             | == 1.4.2                                | sklearn.__version__              |
| LightGBM                 | >= 4.3.0                                | lgb.__version__                  |
| XGBoost                  | >= 2.0.3                                | xgb.__version__                  |
| PyArrow                  | >= 14.0.0                               | pyarrow.__version__              |
| Pandas                   | >= 2.0.0                                | pd.__version__                   |
| NumPy                    | >= 1.24.0                               | np.__version__                   |
| Storage Persistence      | Google Drive Mount                      | google.colab.drive.mount()       |
+-------------------------------------------------------------------------------------------------------+
```

---

## 3. GPU Hardware Acceleration & Probing Harness

### 3.1 LightGBM CUDA Probe
In Google Colab, LightGBM CUDA acceleration requires CUDA runtime libraries. The pipeline executes an active probe before model fitting:
```python
def probe_lightgbm_cuda():
    try:
        import lightgbm as lgb
        dummy_data = lgb.Dataset(np.zeros((20, 2), dtype=np.float32), label=np.zeros(20))
        params = {'objective': 'binary', 'device_type': 'cuda', 'verbose': -1}
        bst = lgb.train(params, dummy_data, num_boost_round=1)
        print("[LightGBM Probe] SUCCESS: CUDA device successfully initialized.")
        return True, "CUDA_ENABLED"
    except Exception as e:
        print(f"[LightGBM Probe] NOTICE: CUDA initialization failed ({e}).")
        return False, str(e)
```

### 3.2 XGBoost CUDA Histogram Probe
XGBoost $\ge 2.0$ utilizes CUDA histogram building (`tree_method='hist'`, `device='cuda'`):
```python
def probe_xgboost_cuda():
    try:
        import xgboost as xgb
        dmat = xgb.DMatrix(np.zeros((20, 2), dtype=np.float32), label=np.zeros(20))
        params = {'tree_method': 'hist', 'device': 'cuda'}
        bst = xgb.train(params, dmat, num_boost_round=1)
        print("[XGBoost Probe] SUCCESS: CUDA histogram engine verified.")
        return True, "CUDA_ENABLED"
    except Exception as e:
        print(f"[XGBoost Probe] NOTICE: CUDA initialization failed ({e}).")
        return False, str(e)
```

### 3.3 Explicit Hardware Fallback Policy (No Silent Degradation)
- **Mandate:** If CUDA probes fail or GPU memory is exhausted, the script must **never silently switch to CPU without logging**.
- **Audit Manifest Recording:** The output manifest `PHASE_2_STAGE3_MODEL_MANIFEST.csv` contains explicit columns:
  - `configured_engine`: Target hardware specified by config (e.g. `cuda`).
  - `actual_engine`: Actual hardware utilized during execution (`cuda` or `cpu_fallback`).
  - `hardware_switch_detected`: Boolean flag (`True` / `False`).
  - `fallback_reason`: Exact exception traceback if a fallback occurred.
- If a fallback occurs, a prominent alert is displayed in the notebook output, informing the researcher that execution occurred on CPU.

---

## 4. Score Precision Architecture: Float32 Features vs Float64 Scores

To guarantee high mathematical fidelity under Method M1 and Method M2 conformal risk control, data types are decoupled across pipeline stages:

```
+-------------------------------------------------------------------------------------------------------+
|                                    NUMERICAL PRECISION DECOUPLING PIPELINE                            |
+-------------------------------------------------------------------------------------------------------+
| Stage                      | Data Type | Memory Footprint (3.466M rows) | Rationale                   |
+----------------------------+-----------+--------------------------------+-----------------------------+
| Feature Ingestion & Fit    | float32   | ~1.01 GB RAM                   | Preserves Colab RAM limits; |
|                            |           |                                | tree algorithms invariant   |
|                            |           |                                | to float32 monotonicity.    |
+----------------------------+-----------+--------------------------------+-----------------------------+
| Predicted Probabilities    | float64   | ~0.19 GB per 7-class split     | 53-bit mantissa prevents    |
| (Score Matrix Generation)  |           | (100k chunked batches)         | artificial tie collapse;    |
|                            |           |                                | preserves exact quantiles.  |
+----------------------------+-----------+--------------------------------+-----------------------------+
| Score Matrix Parquet Disk  | float64   | Compressed with Snappy         | Cryptographically verifiable|
| Persistence & Archival     |           |                                | exact posterior scores.     |
+----------------------------+-----------+--------------------------------+-----------------------------+
```

### Why Float64 is Required for Conformal Scores:
1. **Resolution of Strict Rank Inequalities:** In Method M2, the breakpoint rule requires computing $p_{b,c}^* = \frac{1}{N} \sum \mathbb{I}(p_c(x) < \Omega_{b,c})$. In single-precision `float32`, numbers near $0.0$ or $1.0$ have limited mantissa precision, causing numbers like $0.99999994$ and $1.00000000$ to round into exact ties.
2. **Random Forest Discrete Vote Fractions:** A Random Forest of 300 trees outputs class vote fractions in discrete steps of $1/300 \approx 0.0033333333333333335$. `float64` preserves these rational steps exactly, preventing spurious floating-point truncation.
3. **Monotonic Order Preservation:** The quantile function $Q_c(p)$ relies on exact sorting of validation scores. Double precision guarantees that the order statistics of $3,466,190$ predictions are perfectly monotonic and reproducible across platforms.

---

## 5. Telemetry & Environment Logging Protocol

Before starting training, Cell 1 of the Stage 3 notebook captures and logs:
- `nvidia-smi` GPU name (e.g. `Tesla T4`, `A100-SXM4-40GB`, `NVIDIA L4`).
- Total GPU VRAM (e.g. $15,360\text{ MB}$, $40,960\text{ MB}$).
- System RAM via `psutil` (Total, Available, Used, Percent).
- Number of active CPU cores via `os.cpu_count()`.
- Python, CUDA, and library versions via `pip freeze > requirements_colab_frozen.txt`.
- Output is echoed to console and archived to persistent Google Drive.

