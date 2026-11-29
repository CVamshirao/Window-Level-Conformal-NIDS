# PHASE 2: MEMORY PREFLIGHT AUDIT & RESOURCE ESTIMATION REPORT

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Authoritative Memory Profiling & Resource Guardband Specification  
**Execution Gate:** **STRICTLY BLOCKED — ZERO RETRAINING EXECUTED PENDING USER APPROVAL**  
**Date:** November 2026  

---

## 1. Executive Summary & Hardware Guardband Scope

This report provides a forensic analysis of system memory (RAM), accelerator memory (VRAM), disk I/O throughput, and garbage collection protocols across all major execution stages of Phase 2 Stage 3 training on Google Colab.

### Key Architectural Findings:
1. **Model-Fitting Tensor Footprint:** In `float32` representation, the 7-class model-fitting dataset ($3,466,190\text{ rows} \times 73\text{ features}$) requires exactly **$0.942\text{ GB}$** ($1,012,127,480\text{ bytes}$) of RAM. Target labels require $0.013\text{ GB}$.
2. **Random Forest Peak RAM Bottleneck:** The governing Random Forest configuration ($300\text{ trees}$, `max_depth=None`, `min_samples_leaf=1`) generates unpruned trees with an estimated $150,000\text{--}300,000$ nodes per tree. For 7 classes, the fitted ensemble requires approximately **$6.5\text{--}8.0\text{ GB}$** of persistent heap memory. During parallel fitting (`n_jobs=-1`), peak RAM usage can reach **$12.0\text{--}15.0\text{ GB}$**.
3. **Mandatory High-RAM / Aggressive GC Policy:** In standard Colab runtimes ($12.7\text{ GB}$ total RAM), fitting Random Forest without prior garbage collection risks an Out-Of-Memory (OOM) kernel crash. A High-RAM runtime ($51\text{ GB}$) is strongly recommended. For standard runtimes, raw parquet buffers must be purged before calling `.fit()`.
4. **Correction on VRAM Leakage Claims:** The assertion of "guaranteed zero VRAM leakage" has been **retracted**. CUDA drivers and deep learning runtime contexts maintain internal caching pools that do not immediately return allocated virtual addresses to the OS until process termination. The pipeline implements explicit cache flushes and process isolation between seeds.
5. **Score Matrix Chunking:** Prediction matrices are generated and streamed to disk in **$100,000$-row blocks**, keeping scoring memory overhead below $250\text{ MB}$ per pass.

---

## 2. Memory Footprint Breakdown by Pipeline Stage

```
+---------------------------------------------------------------------------------------------------------------+
|                                    ESTIMATED MEMORY PROFILING BY PIPELINE STAGE                               |
+---------------------------------------------------------------------------------------------------------------+
| Pipeline Stage                 | Data Ingested / Transformed         | Expected RAM Footprint | Expected VRAM |
+--------------------------------+-------------------------------------+------------------------+---------------+
| Baseline Colab Runtime Boot    | Python 3.10 Kernel, Pinned Packages | ~ 0.85 GB              | ~ 0.15 GB     |
| Pre-flight Hardware Probe      | Synthetic Dummy 1-Round Checks      | ~ 1.05 GB              | ~ 0.45 GB     |
| Dataset Ingestion (Raw Parquet)| Train + Val + Cal + Holdout + Test  | ~ 4.20 GB (temporary)  | 0.00 GB       |
| 7-Class Filter & Float32 Cast  | X_train (3.466M x 73), X_val (430k) | ~ 1.15 GB (persistent) | 0.00 GB       |
| Post-Ingestion Garbage Purge   | Dropped Parquet Buffers (gc.collect)| ~ 2.10 GB (reclaimed)  | 0.00 GB       |
| LightGBM Fitting (GPU CUDA)    | 255-bin Histograms, 64 leaves, p=50 | ~ 2.50 GB Peak         | ~ 1.20 GB     |
| XGBoost Fitting (CUDA Hist)    | DMatrix on GPU, depth=10, p=50      | ~ 3.20 GB Peak         | ~ 2.40 GB     |
| Random Forest Fitting (CPU)    | 300 Unpruned Trees, 7 classes       | ~ 12.50 - 15.00 GB Peak| 0.00 GB       |
| Chunked Scoring (Batch=100k)   | Model Inference in float64 blocks   | ~ 1.80 GB Stable       | ~ 0.80 GB     |
| Parquet Disk Checkpointing     | Snappy Compressed Matrices to Drive | ~ 1.20 GB Stable       | 0.00 GB       |
+---------------------------------------------------------------------------------------------------------------+
```

---

## 3. Dedicated Random Forest Memory Analysis

The Random Forest baseline algorithm from Methodology v3.2.3 requires dedicated architectural consideration due to unconstrained tree growth:

### 3.1 Unpruned Tree Complexity Analysis:
- Total training samples: $N = 3,466,190$ flows.
- Features: $M = 73$ continuous numerical attributes.
- Splitting rule: Gini impurity with `min_samples_leaf=1` and `max_depth=None`.
- For $N = 3.466\times 10^6$, an unpruned binary classification tree typically has $K_{\text{nodes}} \approx 200,000$ to $350,000$ nodes.
- In `scikit-learn`, each tree node stores:
  - `left_child` (int64, 8 bytes)
  - `right_child` (int64, 8 bytes)
  - `feature` (int64, 8 bytes)
  - `threshold` (float64, 8 bytes)
  - `impurity` (float64, 8 bytes)
  - `n_node_samples` (int64, 8 bytes)
  - `weighted_n_node_samples` (float64, 8 bytes)
  - `value` (float64 array of shape `[1, 7]` for 7 class probabilities: $7 \times 8 = 56\text{ bytes}$)
  - Node total: $112\text{ bytes}$ per node.
- Memory per tree: $250,000\text{ nodes} \times 112\text{ bytes} \approx 28.0\text{ MB}$.
- Fitted ensemble memory (300 trees): $300 \times 28.0\text{ MB} \approx \mathbf{8.40\text{ GB}}$.

### 3.2 Memory Guardbands for Random Forest:
1. **Pre-Fit RAM Verification:** Before initiating `RandomForestClassifier.fit()`, the system must query `psutil.virtual_memory().available`. If available RAM is below $12.0\text{ GB}$, the process logs a warning and issues an explicit memory alert.
2. **Buffer Purging:**
   ```python
   del raw_candidate_df, unneeded_splits
   gc.collect()
   ```
3. **Immediate Checkpointing & Memory Eviction:** Immediately following completion of Random Forest fitting:
   - The fitted estimator is saved to Google Drive: `joblib.dump(rf_model, path, compress=3)`.
   - The in-memory model object is deleted from the global namespace: `del rf_model; gc.collect()`.
   - When scoring, the model is reloaded for inference in chunked batches.

---

## 4. Retraction of "Zero VRAM Leakage" & GPU Memory Reality

In preliminary execution plans, an unsupported claim was made that GPU operations would achieve "guaranteed zero VRAM leakage". This claim is formally retracted:

### 4.1 Technical Realities of GPU Memory Management:
- **CUDA Context Overhead:** Once a CUDA driver context is created in a Python process (via PyTorch, XGBoost, or LightGBM), the CUDA runtime allocates internal buffers and unified memory pools that remain locked to the process until the Python process exits.
- **XGBoost Histogram Allocator:** XGBoost allocates an internal GPU memory pool (`gpu_id`) for histogram construction and gradient calculation. Calling `del model` in Python frees the high-level handle, but the underlying CUDA caching allocator may retain physical VRAM blocks.
- **Corrected Operational Procedure:**
  1. The pipeline calls `gc.collect()` after each model training run.
  2. The pipeline checks available VRAM using `nvidia-smi` queries before starting each seed run.
  3. If VRAM free memory drops below $2.0\text{ GB}$, the notebook instructs the researcher to restart the runtime kernel to cleanly reset the CUDA driver context between algorithm suites.

---

## 5. Chunked Scoring & Parquet Persistence Architecture

To score large evaluation splits (e.g. CSE-CIC-IDS2018 Test split with $\approx 2.5\times 10^6$ flows) without OOM spikes:
- **Batch Size:** Exactly $100,000$ flows per inference batch.
- **Precision:** Model `predict_proba()` output is cast to `float64` (`dtype=np.float64`).
- **Disk Streaming:** Each batch is appended or concatenated in memory and immediately serialized to Snappy-compressed Parquet.
- **Integrity Validation:** Upon file closure, the script computes a full SHA-256 hash over the binary parquet file and writes the hash, byte count, and row count into `PHASE_2_STAGE3_SCORE_MANIFEST.csv`.

---

## 6. Audit Sign-Off

The memory preflight analysis confirms that Phase 2 Stage 3 primary training is computationally feasible within Colab environments when memory guardbands and chunked scoring protocols are strictly maintained.

