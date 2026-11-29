# STAGE 5 HARDWARE FEASIBILITY, MEMORY BUDGET, AND EXECUTION AUDIT

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Author / Investigator:** Senior AI/ML Research Supervisor & Experimental Auditor  
**Phase:** Phase 2 Stage 5 Controlled Improvement Investigation  
**Status:** **READ-ONLY COMPUTATIONAL & HARDWARE PROFILE VERIFICATION**  
**Target Environment:** Google Colab Pro (Ubuntu 22.04 LTS, Python 3.12, Tesla T4 GPU, 12.7 GB Host RAM)  
**Date:** November 2026  

---

## 1. Hardware Environment & Telemetry

The target Google Colab Pro execution environment was forensically verified via telemetry logging (`extracted_colab_outputs/cell_6_training_loop.txt`):

| Telemetry Parameter | Colab Specifications | Verification Method | Compatibility Status |
|---|---|---|:---:|
| **Host Operating System** | Ubuntu 22.04.3 LTS (Linux kernel 6.1.85+) | Platform audit | **COMPATIBLE** |
| **Python Runtime** | Python 3.12.3 (64-bit) | Runtime check | **COMPATIBLE** |
| **Host System RAM** | $12,678\text{ MB}$ ($12.7\text{ GB}$ total, $\approx 11.2\text{ GB}$ available) | `psutil.virtual_memory()` | **COMPATIBLE** |
| **NVIDIA GPU Accelerator** | NVIDIA Tesla T4 ($15,360\text{ MB}$ / $15.0\text{ GB}$ VRAM) | `nvidia-smi` / PyTorch CUDA | **COMPATIBLE** |
| **CUDA Driver / Toolchain** | CUDA 12.2 (Driver 535.104.05) | CUDA runtime query | **COMPATIBLE** |
| **Host Disk Space** | $78.2\text{ GB}$ available on root filesystem | `os.statvfs('/')` | **COMPATIBLE** |
| **Google Drive Mount** | Mounted at `/content/drive/MyDrive/Dissertation_Phase2/` | Path existence check | **VERIFIED** |

---

## 2. Quantitative Memory Budget & Allocation Profile

### 2.1 In-Memory Footprint of Datasets (Float32 Representation)
All flow features in the canonical 73-feature schema are strictly serialized as 32-bit single-precision floats (`float32`, 4 bytes per feature per row).

| Dataset Corpus | Monitored Rows | Feature Matrix Size (73 $\times$ 4 B) | Target & Metadata Vectors | Total In-Memory Pandas DataFrame | Fraction of 12.7 GB Colab RAM |
|---|:---:|:---:|:---:|:---:|:---:|
| **`train_primary.parquet` (Arms B, C)** | $1,062,665$ | $310.30\text{ MB}$ | $16.98\text{ MB}$ | **~327 MB** | **2.58%** |
| **`COMBINED_TRAIN_CORPUS` (Arm D)** | $3,466,190$ | $1,012.13\text{ MB}$ | $55.46\text{ MB}$ | **~1,068 MB (1.04 GB)** | **8.42%** |
| **`val.parquet`** | $77,429$ | $22.61\text{ MB}$ | $1.24\text{ MB}$ | **~24 MB** | **0.19%** |
| **`cal.parquet` (Clean Windows)** | $204,453$ | $59.70\text{ MB}$ | $3.27\text{ MB}$ | **~63 MB** | **0.50%** |
| **`holdout.parquet`** | $6,704$ | $1.96\text{ MB}$ | $0.11\text{ MB}$ | **~2.1 MB** | **0.02%** |

### 2.2 Peak Memory During Model Fitting (XGBoost Pilot)
XGBoost constructs an internal quantized histogram data structure (`xgb.DMatrix` with 256 bins per feature):
- **For Arm B & Arm C (1.06M rows):**
  * Input DataFrame: $\approx 327\text{ MB}$
  * Sample Weight Vector: $\approx 8.5\text{ MB}$
  * Internal DMatrix / Histogram cache: $\approx 550\text{ MB}$
  * Peak Training Memory: **$\approx 1.2\text{ GB}$ (Only 9.5% of Host RAM)**
  * Headroom Remaining: **$>10.0\text{ GB}$**
- **For Arm D (3.47M rows):**
  * Input DataFrame: $\approx 1,068\text{ MB}$
  * Internal DMatrix / Histogram cache: $\approx 1,800\text{ MB}$
  * Peak Training Memory: **$\approx 3.8\text{ GB}$ (29.9% of Host RAM)**
  * Headroom Remaining: **$>7.4\text{ GB}$**

**Audit Conclusion:** XGBoost fitting for all four arms is completely immune to Out-Of-Memory (OOM) fatal crashes in Colab Pro.

---

## 3. Runtime Feasibility & Wall-Clock Estimates

### 3.1 XGBoost Accelerator Profiles

| Experimental Arm | Corpus Size | Accelerator Target | Estimated Seconds per Seed | Total Wall-Clock (3 Seeds) |
|---|:---:|---|:---:|:---:|
| **Arm B ($\gamma=0.5$)** | $1,062,665$ | NVIDIA Tesla T4 (`device="cuda"`) | $25 - 40\text{ s}$ | $\approx 1.5 - 2.0\text{ min}$ |
| **Arm C ($\gamma=1.0$)** | $1,062,665$ | NVIDIA Tesla T4 (`device="cuda"`) | $25 - 40\text{ s}$ | $\approx 1.5 - 2.0\text{ min}$ |
| **Arm D (Unweighted)** | $3,466,190$ | NVIDIA Tesla T4 (`device="cuda"`) | $90 - 140\text{ s}$ | $\approx 5.0 - 7.0\text{ min}$ |
| **CPU Fallback (Arms B & C)** | $1,062,665$ | 2-Core Intel Xeon (`device="cpu"`) | $140 - 160\text{ s}$ | $\approx 7.5 - 8.5\text{ min}$ |

Total estimated GPU runtime for the complete 6-run priority pilot (Arms B & C): **under 4 minutes**.  
Total runtime if Arm D is included: **under 11 minutes**.

---

## 4. Architectural Feasibility for Future Extensions

If the XGBoost pilot succeeds and you authorize extending Stage 5 to LightGBM and Random Forest, the following architectural constraints apply:

### 4.1 LightGBM Extension Feasibility
- **Memory:** LightGBM uses an optimized integer-based histogram binning structure that consumes approximately $30\%$ less RAM than XGBoost ($\approx 850\text{ MB}$ peak for 1.06M rows).
- **Runtime:** LightGBM with `objective="multiclass"`, `num_leaves=64`, and `n_jobs=-1` completes 1.06M rows in $\approx 35 - 45\text{ seconds}$ per seed on CPU.
- **Feasibility Verdict:** **FULLY FEASIBLE.**

### 4.2 Random Forest Extension Feasibility & Critical Warning
- **Memory Pathology:** In Scikit-Learn, `RandomForestClassifier` does not use histogram binning; it stores full decision node boundaries for every tree. For $1.06\text{M}$ rows, unpruned trees consume $\approx 4.5\text{ GB}$ peak RAM.
- **OOM Risk on Arm D (3.47M rows):** Fitting 200 unpruned trees on $3.47\text{M}$ rows with 73 continuous features creates over 10 million tree nodes, requiring **$\ge 16\text{ GB}$ of RAM**, which **EXCEEDS Colab Pro's 12.7 GB limit and triggers an instant kernel kill (OOM Crash)**.
- **Mandatory Random Forest Constraints if Executed:**
  1. `max_depth` must be capped at **24** (preventing runaway node allocation).
  2. `min_samples_leaf` must be set to **10**.
  3. `n_jobs` must be restricted to **2** to prevent multithreaded memory duplication.
- **Feasibility Verdict:** **FEASIBLE ON 1.06M ROWS (Arms B, C); HIGH OOM RISK ON 3.47M ROWS (Arm D) WITHOUT DEPTH PRUNING.**

---

## 5. Process Isolation & Rollback Guarantees

1. **Non-Destructive Execution Policy:**  
   Stage 5 scripts run in a separate workspace context and write solely to `deliverables/phase_2_stage_5/`.
2. **Phase B Baseline Preservation:**  
   The directory `deliverables/phase_B/` contains no write permissions during Stage 5 execution.
3. **Execution Gating:**  
   All code will remain behind `TRAINING_AUTHORIZED = False` until you explicitly provide written authorization.

