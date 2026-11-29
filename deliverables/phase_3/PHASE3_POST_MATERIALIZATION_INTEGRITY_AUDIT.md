# Phase 3: Post-Materialization Independent Integrity Audit Report
## Forensic Verification of Materialized Partitions, Feature Fingerprint Disjointness, Robust Scaler Parameters, and GPU Training Infrastructure under Solution B

**Document ID:** `NIDS-AUDIT-PHASE3-POST-MATERIALIZATION-V1.0`  
**Execution Timestamp:** `2026-11-12T00:15:00+05:30`  
**Governing Standard:** IEEE Transactions on Information Forensics and Security / ACM TOPS  
**Audit Gate Decision:** **PARTITION INTEGRITY: PASSED | TRAINING EXECUTION GATE: STRICTLY BLOCKED**

---

## 1. Executive Summary & Forensic Verdict

In strict accordance with User Authorization Directives, the materialization pipeline for Phase 3 S-BTW-PCO partitions has been executed (`scripts/materialize_phase3_partitions.py --execute`). Both output Parquet files, their JSON manifests, the frozen robust scaler parameters, and the benign-tail weighting parameters have been written to disk and read back independently for rigorous forensic auditing.

```
========================================================================================
       PHASE 3 POST-MATERIALIZATION INDEPENDENT INTEGRITY AUDIT VERDICT
========================================================================================
  [V] Step 1: Capture-Group Census Reconciliation                     --> 104 Candidate / 102 Sampled (RECONCILED)
  [V] Step 2: Partition Materialization Execution                    --> COMPLETED (Seed 2026, Zero Overwrite)
  [V] Step 3: Post-Materialization Disk-Read Verification:
      - File Existence & Checksums                                   --> train_p3 (57.58 MB), val_p3 (12.27 MB)
      - Exact Row Counts                                             --> 494,500 Train / 97,400 Val (EXACT)
      - 7-Class Distribution & Quotas                                --> 100% MATCH ACROSS ALL 7 CLASSES
      - Stable Record Identity Overlap (source_file__row)            --> EXACTLY 0 ROWS (0.0000%)
      - Capture-Group Overlap (group_id)                             --> EXACTLY 0 GROUPS (0.0000%)
      - 73-Feature Fingerprint Collision (SHA-256)                   --> EXACTLY 0 / 97,400 (0.0000%)
      - Missing & Infinite Value Checks                              --> EXACTLY 0 NaNs, 0 Infs
      - Canonical Feature Schema & Ordering                          --> EXACT 73-FEATURE ALIGNMENT
      - Manifest Consistency                                         --> 100% CONSISTENT WITH DISK FILES
  [V] Step 4: Robust Feature Scaler Preparation                      --> FITTED ON TRAIN ONLY (Frozen JSON)
      - Transformation Validation on Val Set                         --> 0 NaNs, 0 Infs, Range [-5.0, 5.0]
  [V] Step 5: GPU Training Infrastructure Preparation                 --> NOTEBOOK READY (11 Cells, 6,944 Params)
  [V] Strict Training Execution Restriction Enforced                 --> ZERO OPTIMIZER STEPS / 18 BASELINES FROZEN
========================================================================================
  AUDIT VERDICT: PASSED (ALL 8 MANDATORY INTEGRITY INVARIANTS SATISFIED)
  TRAINING GATE: STRICTLY BLOCKED — AWAITING EXPLICIT USER GPU TRAINING COMMAND
========================================================================================
```

---

## 2. Step 1: Reconciliation of the Capture-Group Census

An empirical investigation of the training population accounting resolved the difference between candidate allocation and realized sampled groups:

### 2.1 The Accounting Structure
* **Total Combined Source Corpus:** Exactly **$3,146,331$ flows** across **114 capture groups** ($71$ 15-minute windows in CIC-IDS2017 and $43$ hourly blocks in CSE-CIC-IDS2018).
* **Candidate Segregation:**
  * **10 Validation Groups:** $219,676$ raw flows ($176,265$ Benign, $43,411$ Attacks).
  * **104 Training Groups:** $2,926,655$ raw flows ($2,539,711$ Benign, $386,944$ Attacks).
  * Candidate sum: $104 + 10 = 114$ groups ($100.0\%$).
* **Realized Sampled Partitions:**
  * `val_p3_subset`: Draws flows from all **10 validation groups** ($100.0\%$).
  * `train_p3_subset`: Draws flows from **102 training groups**.

### 2.2 Root Cause of the Two Unsampled Groups
Within the 104 training candidate groups, exactly two groups contain only $N = 1$ flow each:
1. `2018_2018-02-14_H07`: exactly 1 flow (`BENIGN`: 1)
2. `2018_2018-02-22_H06`: exactly 1 flow (`BENIGN`: 1)

When drawing $400,000$ BENIGN flows uniformly at random without replacement from the $2,539,711$ available training candidate benign flows (a sampling fraction of $p = 400,000 / 2,539,711 \approx 15.7506\%$), the hypergeometric probability that an isolated single-flow group is *not* drawn is:
$$P(\text{Not Drawn}) = 1 - \frac{400,000}{2,539,711} \approx 84.25\%$$

Under seed 2026, stochastic sampling naturally did not select either of these two 1-flow groups.

### 2.3 Safety & Independence Certification
* Neither group was filtered or excluded by policy; both remain $100\%$ within the training candidate pool.
* Neither group exists in the validation candidate pool, calibration partition (`cal_clean_m2`), or test sets.
* Shared groups between `train_p3_subset` and `val_p3_subset`: **EXACTLY 0 GROUPS ($0.0000\%$)**.

---

## 3. Step 2 & 3: Post-Materialization Disk-Read Audit

Both partition files were serialized to disk and read back directly into an isolated Python memory session via [`scripts/audit_materialized_partitions.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scripts/audit_materialized_partitions.py).

### Table 1: Physical File Inventory and Provenance Checksums

| Partition File | Disk Path | Physical Size | Total Rows | File SHA-256 Checksum |
| :--- | :--- | :---: | :---: | :--- |
| **`train_p3_subset`** | `data/processed/phase3/train_p3_subset.parquet` | 57.58 MB | 494,500 | `9ae79f32d2872b29ce2e5313c35a46c58f69b509dcc62eabb972159bb805748e` |
| **`val_p3_subset`** | `data/processed/phase3/val_p3_subset.parquet` | 12.27 MB | 97,400 | `2cf2f4b8584beb99b33ee9e4fb3a0772b36a8e27a080f19f71143c92b652816f` |
| **`phase3_manifest`** | `data/processed/phase3/phase3_partition_manifest.json` | 1.62 KB | N/A | `de0d2a89dcb4c43fe17f2efb72fbd3380759c69862a6a504b5cf29b74217c7bb` |

---

### Table 2: Seven-Class Distribution and Quota Reconciliation

| Class Label | `train_p3_subset` Actual | Requested Train Quota | Status | `val_p3_subset` Actual | Requested Val Quota | Status | Combined Flow Representation | Class Stratum % (Train / Val) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`BENIGN`** | 400,000 | 400,000 | **PASS** | 80,000 | 80,000 | **PASS** | 480,000 | 80.89% / 82.14% |
| **`FTP-BRUTE`** | 25,000 | 25,000 | **PASS** | 3,000 | 3,000 | **PASS** | 28,000 | 5.06% / 3.08% |
| **`BOT`** | 25,000 | 25,000 | **PASS** | 5,000 | 5,000 | **PASS** | 30,000 | 5.06% / 5.13% |
| **`DOS-SLOWHTTPTEST`**| 20,000 | 20,000 | **PASS** | 4,000 | 4,000 | **PASS** | 24,000 | 4.04% / 4.11% |
| **`DOS-GOLDENEYE`** | 15,000 | 15,000 | **PASS** | 3,000 | 3,000 | **PASS** | 18,000 | 3.03% / 3.08% |
| **`DOS-SLOWLORIS`** | 8,000 | 8,000 | **PASS** | 2,000 | 2,000 | **PASS** | 10,000 | 1.62% / 2.05% |
| **`WEB`** | 1,500 | 1,500 | **PASS** | 400 | 400 | **PASS** | 1,900 | 0.30% / 0.41% |
| **TOTALS** | **494,500** | **494,500** | **PASS** | **97,400** | **97,400** | **PASS** | **591,900** | **100.0% / 100.0%** |

---

### Table 3: Forensic Verification of the 8 Mandatory Post-Materialization Invariants

| Invariant # | Verification Dimension | Target Requirement | Forensic Disk-Read Result | Audit Status |
| :---: | :--- | :--- | :--- | :---: |
| **1** | **Total Row Counts** | $494,500$ Train / $97,400$ Val | Exactly $494,500$ and $97,400$ | **PASS** |
| **2** | **Class Distribution** | Exact match with approved quotas | $100.0\%$ exact equality across all 7 classes | **PASS** |
| **3** | **Stable Record Identity Overlap** | $\mathcal{K}_{\text{tr}} \cap \mathcal{K}_{\text{val}} = \emptyset$ | Composite key: `source_file__row`<br/>Intersection: **0 rows ($0.0000\%$)** | **PASS** |
| **4** | **Capture-Group Disjointness** | $\mathcal{G}_{\text{tr}} \cap \mathcal{G}_{\text{val}} = \emptyset$ | 102 Train groups vs 10 Val groups<br/>Intersection: **0 groups ($0.0000\%$)** | **PASS** |
| **5** | **Exact 73-Feature Fingerprint Overlap** | Strictly $0.0000\%$ collisions | SHA-256 canonical float32 hashing<br/>Collisions: **0 / 97,400 ($0.0000\%$)** | **PASS** |
| **6** | **Numeric Data Cleanliness** | Zero NaNs, Zero Infs | Train: 0 NaNs, 0 Infs<br/>Val: 0 NaNs, 0 Infs | **PASS** |
| **7** | **Feature Schema & Column Order** | Exact match with authoritative 73 schema | Order, names, and float types match `PHASE_2_FINAL_FEATURE_SCHEMA.csv` | **PASS** |
| **8** | **Manifest Consistency** | Disk files match JSON manifest | Exact match for rows, distributions, provenance | **PASS** |

---

## 4. Step 4: Robust Scaler & Benign-Tail Weighter Preparation

The robust normalization scaler and benign-tail weighting parameters were fitted **strictly on `train_p3_subset.parquet`** using [`scripts/prepare_phase3_robust_scaler.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scripts/prepare_phase3_robust_scaler.py) and [`scripts/prepare_phase3_tail_weights.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scripts/prepare_phase3_tail_weights.py).

### 4.1 Robust Scaler Artifacts
* **Scaler Configuration File:** `configs/phase_3/phase3_feature_scalers.json` (20.7 KB)  
  *SHA-256 Checksum:* `39248eff47cdcdc9f951eaa23ca358a48a4039466686dd7fcc3c95ca72cdc7c0`
* **Scaler Manifest:** `configs/phase_3/phase3_scaler_manifest.json`  
  *SHA-256 Checksum:* `1143da1df3b0f37b226bc22cce11252955bb2a4fa16bf5fb4309540d0148201c`
* **Transformation Formula:**
  
  $$\tilde{x}_d = \text{clip}\left( \frac{x_d - \text{median}(X_d^{\text{train}})}{\text{scale}(X_d^{\text{train}})}, \; -5.0, \; 5.0 \right), \quad \text{scale}(X_d^{\text{train}}) = \max\left(\text{IQR}(X_d^{\text{train}}), \; 10^{-6}\right)$$

* **Transformation Audit on Validation Set (Without Refitting):**
  * Validation input: $97,400 \times 73$ float32 flows.
  * Validation output: $97,400 \times 73$ float32 flows.
  * Numerical check: 0 NaNs, 0 Infs.
  * Empirical range: $[-5.0000, 5.0000]$, Mean: $0.6635$, Std: $1.5280$.

### 4.2 Benign-Tail Weighter Artifacts
* **Weighter Configuration File:** `configs/phase_3/phase3_tail_weighter.json` (20.6 KB)  
  *SHA-256 Checksum:* `b336c68b0ac180d8d09d043cd4daa5007084b99d0dde3685549c4ac32405c769`
* **Core Clustering:** MiniBatchKMeans ($k = 10$, seed $2026$) on $400,000$ robust-scaled benign training flows.
* **Empirical Core Distance Statistics:**
  * $\mu_d = 5.4145$, $\sigma_d = 2.6636$, $Q_{0.90} = 8.9073$.
  * Stiffness: $\gamma = 1.25$, Weight Bounds: $[1.00, 5.00]$.
* **Validation Check:**
  * Benign tail flows ($w > 1.0$): $13,600 / 80,000$ ($17.00\%$).
  * Attack flows ($w \equiv 1.0$): $17,400 / 17,400$ ($100.0\%$).
  * Detached gradient status: $\nabla_\theta w(x) \equiv 0$.

---

## 5. Step 5: GPU Training Infrastructure Preparation

The complete Google Colab training notebook has been constructed and verified at [`notebooks/Phase3_Projector_Training_COLAB.ipynb`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/notebooks/Phase3_Projector_Training_COLAB.ipynb).

### Notebook Architecture & Cell Layout

```
notebooks/Phase3_Projector_Training_COLAB.ipynb (11 Cells)
├── [Markdown] Cell 1: Architecture Overview & Solution B Parameter Census
├── [Code]     Cell 2: Deterministic Seeding (Seed 2026) & PyTorch/CUDA Device Check
├── [Code]     Cell 3: Google Drive Mount & Path Verification
├── [Code]     Cell 4: Phase3FlowDataset Pipeline (Frozen Scaler + Online Tail Weights)
├── [Code]     Cell 5: DecoupledProjector Architecture (Assert exactly 6,944 Trainable Params)
├── [Code]     Cell 6: SBTWPCOLoss Formulation (L_pair + beta * L_tail, Running EMA Centroid)
├── [Code]     Cell 7: MANDATORY PRE-TRAINING GRADIENT & LOSS SANITY CHECK (No optimizer.step!)
├── [Code]     Cell 8: Training Loop (AdamW, CosineAnnealing, Early Stopping on Val Loss)
├── [Code]     Cell 9: Post-Training Global Benign Reference Centroid c_train in S^31
├── [Code]     Cell 10: Frozen Conformal Calibration Firewall on cal_clean_m2 (k* = 204,250)
└── [Markdown] Cell 11: Independent Evaluation Firewall Protection Notice
```

### Architectural Census Verification:
- **Input:** $\Phi_{\text{robust}}(x) \in \mathbb{R}^{73}$ (73 canonical flow features, zero tree probabilities).
- **Linear 1:** $73 \times 64 + 64 = 4,736$ parameters.
- **LayerNorm 1:** $64 \times 2 = 128$ parameters.
- **Linear 2:** $64 \times 32 + 32 = 2,080$ parameters.
- **Total Trainable Parameters:** **Exactly 6,944 parameters** ($\approx 27.78\text{ KB}$ float32).
- **Cell 7 Sanity Check Implementation:** Performs forward pass, computes $\mathcal{L}_{\text{total}}$, executes `loss_total.backward()`, verifies non-zero gradients on all 6,944 parameters, and calls `optimizer.zero_grad()`. **It does NOT call `optimizer.step()`**, ensuring zero parameter updates occur prior to formal training authorization.

---

## 6. Implementation Gate Status & Final Verdict

> [!IMPORTANT]
> **GATE VERDICT: PARTITION INTEGRITY AUDIT PASSED**  
> All 8 post-materialization invariants, the capture-group census reconciliation, the frozen robust scaler, the benign tail weighter, and the Colab GPU training notebook are verified and certified.

> [!CAUTION]
> **TRAINING EXECUTION GATE: STRICTLY BLOCKED — AWAITING EXPLICIT USER GPU TRAINING COMMAND**  
> In compliance with strict execution restrictions:
> 1. **No neural network training has commenced.**
> 2. **`optimizer.step()` has not been executed.**
> 3. **The 18 frozen baseline tree checkpoints remain 100% read-only and unmodified.**
> 4. **Conformal calibration (`cal_clean_m2`) and test partitions (`test_2018_afternoon`, `test_benign_2017`, stress benchmarks) remain sealed behind the evaluation firewall.**

---

*Certified Post-Materialization Independent Integrity Audit Report*  
*Dissertation Project — Autonomous NIDS Benchmark Pipeline*

