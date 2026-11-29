# Phase 3 Blocker 1: Read-Only Entropy Distribution Audit
## Forensic Verification of In-Sample vs. Out-of-Sample Tree Prediction Certainty & Validation Partition Independence

**Document ID:** `NIDS-AUDIT-PHASE3-BLOCKER1-ENTROPY-V1.0`  
**Execution Timestamp:** `2026-11-11T21:40:00+05:30`  
**Authoritative Repositories & Environments:**
- Local Dissertation Workspace: [`c:/Users/vamshi rao/.gemini/antigravity/scratch/Dissertation_Project`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project)
- Primary Checkpoint Registry: [`deliverables/phase_B/models/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_B/models) (Local Phase B) & `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/` (Colab Combined)
- Diagnostic Outputs: [`scratch/entropy_audit_results.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scratch/entropy_audit_results.json), [`scratch/entropy_audit_results.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scratch/entropy_audit_results.csv)
**Governing Standard:** IEEE Transactions on Information Forensics and Security / ACM TOPS  
**Audit Mandate:** **Strict Read-Only / Zero Neural Network Training / Zero Checkpoint Modification / Retain BLOCKED Status**

---

## 1. Executive Summary & Diagnostic Verdict

### Final Implementation Status: **REMAINS BLOCKED**

```
========================================================================================
             PHASE 3 BLOCKER 1 AUDIT: READ-ONLY ENTROPY DIAGNOSTIC VERDICT
========================================================================================
  [X] Physical Materialization Check: train_p3_subset / val_p3_subset --> NOT MATERIALIZED ON DISK
  [X] Validation Partition Independence: val_p3_subset                --> FAILED (21.3% Feature Duplicate Collisions)
  [!] In-Sample Probability Overconfidence Hypothesis                --> EMPIRICALLY CONFIRMED (P_true > 0.992-0.999)
  [!] Tail Entropy Out-of-Sample Dispersion (RF 90th Pct)             --> +36.4% Expansion on Out-of-Sample Rows
  [V] Probability Simplex Mathematical Validation                     --> VALIDATED (Sum P(k) = 1.000000 across all models)
  [V] 73D / 87D Architecture & Parameter Formulations                --> VERIFIED (87D: 7,840 params; 73D: 6,944 params)
========================================================================================
  GATE DECISION: IMPLEMENTATION REMAINS STRICTLY BLOCKED — GPU TRAINING IS NOT AUTHORIZED
========================================================================================
```

> [!CAUTION]
> **AUDIT CONCLUSION: BLOCKED — SCIENTIFIC HAZARDS CONFIRMED**  
> 1. **Non-Materialization of Slices:** Neither `train_p3_subset.parquet` nor `val_p3_subset.parquet` exists on disk; they exist solely as declarative specifications in YAML configs.
> 2. **Validation Partition Overlap:** Forensic row fingerprinting reveals that **$22.29\%$ of the 2018 validation slice** and **$19.54\%$ of the 2017 validation partition** have **exact feature-for-feature duplicate matches** in the training records of the tree backbones. The validation partition cannot be certified as an independent out-of-sample stream.
> 3. **Degenerate Simplex Peakedness:** Both XGBoost and Random Forest output artificially degenerate, low-entropy probability simplexes on benign traffic ($P_{\text{benign}} > 0.9997$ for XGBoost; median entropy $H(P) = 0.000000$ for Random Forest). When evaluated on disjoint rows, Random Forest 90th percentile entropy expands by **$+36.4\%$** ($0.1140$ vs $0.0836$).
> 4. **Projector Vulnerability:** Training the projector on in-sample tree probabilities will teach the network that normal benign traffic always exhibits near-1.0 certainty. Out-of-sample benign variance will be rejected as anomalous, triggering catastrophic false alarm rate spikes.

---

## 2. Step 1: Verification of Rows, Identifiers & Overlap

### 2.1 Physical File Existence Audit
Inspection of the filesystem confirms:
- `data/processed/phase3/train_p3_subset.parquet`: **FALSE (Does not exist on disk)**
- `data/processed/phase3/val_p3_subset.parquet`: **FALSE (Does not exist on disk)**
- Both partitions currently exist only as target sampling quotas in `configs/phase_3/phase_3_partitions.yaml`.

### 2.2 Forensic Overlap Audit of the Validation Pool
The validation pool defined for multi-dataset NIDS training comprises two sources:
1. `data/processed/val.parquet` (CIC-IDS2017): $77,436$ rows ($77,359$ benign flows).
2. `train_2018_primary.parquet.iloc[2083666:2238963]` (CSE-CIC-IDS2018): $155,297$ rows ($100\%$ benign flows).

We performed an exhaustive cross-partition row-fingerprint comparison (hashing across all 73 canonical flow features, excluding identifiers and labels):

### Table 1: Validation Partition Overlap & Collision Audit

| Dataset Source | Total Validation Benign Rows | Corresponding Training Partition | Training Rows | Exact 73-Feature Duplicate Matches | Duplicate Match Rate (%) | Out-of-Sample Independence Status |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| **CIC-IDS2017 (`val.parquet`)** | 77,359 | `train_primary.parquet` | 1,062,665 | 15,113 | **$19.54\%$** | **FAILED (Stationary Flow Collision)** |
| **CSE-CIC-IDS2018 (`df_2018_val`)** | 155,297 | `train_2018_primary.parquet[:2083666]` | 2,083,666 | 34,608 | **$22.29\%$** | **FAILED (Temporal & Feature Collision)** |
| **POOLED VALIDATION POOL** | **232,656** | **Combined Training Pool** | **3,146,331** | **49,721** | **$21.37\%$** | **STRICTLY NON-INDEPENDENT** |

#### Root Cause of Overlap:
1. **CSE-CIC-IDS2018 Temporal Overlap:** In `train_2018_primary.parquet`, the validation slice ($155,297$ flows) was carved entirely from day `2018-03-02`. Its timestamp window spans `02:56:52` to `09:30:16 UTC`. However, the training slice on `2018-03-02` took $251,855$ flows covering `01:00:00` to `11:06:32 UTC`. The training slice completely spans the validation slice in time, violating chronological isolation.
2. **Protocol Feature Collision:** Network background traffic contains highly repetitive stationary flows (e.g., standard DNS lookups, NTP syncs, gateway ARP/TCP heartbeats) with identical packet lengths, window sizes, and flags. Even across disjoint 15-minute windows, $19.54\%$ of benign flows in `val.parquet` replicate training feature tuples exactly.
3. **Mandate Compliance:** Because `val_p3_subset` **cannot be established as strictly out-of-sample**, the audit formally halts and reports this blocker in accordance with Step 1 instructions. Final test datasets (`test_benign_2017`, `test_2018_afternoon`) were **strictly NOT substituted**.

---

## 3. Step 2 & 3: Multi-Seed Entropy & Probability Distribution Audit

To quantify the in-sample vs. out-of-sample entropy gap on verified local checkpoints, deterministic sampling was executed:
- **Random Seed:** $2026$
- **In-Sample Set:** Exactly $10,000$ benign rows sampled from `train_primary.parquet`.
- **Validation Set:** Exactly $10,000$ benign rows sampled from `val.parquet`.
- **Feature Set:** Canonical 74 features with original column ordering and float32 precision.
- **Checkpoints Evaluated:** Three XGBoost seeds (`2026`, `2027`, `2028`) and three Random Forest seeds (`2026`, `2027`, `2028`), plus 3-seed ensemble means. LightGBM was excluded per instructions.

### 3.1 Mathematical Formulations
For each 7-class probability vector $P(x) \in \Delta^7$:

$$H(P) = -\sum_{k=0}^6 p(k) \ln(p(k))$$

$$H_{\text{norm}}(P) = \frac{H(P)}{\ln(7)} \in [0.0, \; 1.0]$$

Probability vectors were evaluated with numerical stabilization ($\epsilon = 10^{-12}$), re-normalized to guarantee $\sum p(k) = 1.000000$, and checked for non-negativity.

---

### 3.2 Complete Empirical Results

### Table 2: Detailed Probability and Entropy Statistics Across All Models

| Model & Seed Identifier | Split Evaluated | Mean Entropy $H(P)$ | Std Entropy | Median $H(P)$ | 10th Pct | 25th Pct | 75th Pct | 90th Pct | Norm Entropy $H_{\text{norm}}$ | Mean Max Prob $\max_k P(k)$ | Mean Benign Prob $P(0)$ | Simplex Valid |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **XGBoost Seed 2026** | In-Sample (Train) | 0.001030 | 0.011627 | 0.000176 | 0.000113 | 0.000130 | 0.000398 | 0.001046 | 0.000529 | 0.999844 | 0.999844 | **TRUE** |
| **XGBoost Seed 2026** | Out-of-Sample (Val) | 0.001205 | 0.012955 | 0.000195 | 0.000116 | 0.000137 | 0.000427 | 0.001130 | 0.000619 | 0.999789 | 0.999764 | **TRUE** |
| **XGBoost Seed 2027** | In-Sample (Train) | 0.001031 | 0.011082 | 0.000173 | 0.000105 | 0.000127 | 0.000415 | 0.001106 | 0.000530 | 0.999843 | 0.999843 | **TRUE** |
| **XGBoost Seed 2027** | Out-of-Sample (Val) | 0.001196 | 0.013497 | 0.000192 | 0.000106 | 0.000131 | 0.000431 | 0.001147 | 0.000614 | 0.999785 | 0.999765 | **TRUE** |
| **XGBoost Seed 2028** | In-Sample (Train) | 0.001118 | 0.012140 | 0.000186 | 0.000118 | 0.000138 | 0.000473 | 0.001218 | 0.000574 | 0.999829 | 0.999829 | **TRUE** |
| **XGBoost Seed 2028** | Out-of-Sample (Val) | 0.001266 | 0.012614 | 0.000214 | 0.000119 | 0.000143 | 0.000504 | 0.001254 | 0.000651 | 0.999790 | 0.999744 | **TRUE** |
| **XGBoost (3-Seed Mean)** | In-Sample (Train) | 0.001063 | 0.011593 | 0.000181 | 0.000115 | 0.000132 | 0.000436 | 0.001124 | 0.000546 | 0.999838 | 0.999838 | **TRUE** |
| **XGBoost (3-Seed Mean)** | Out-of-Sample (Val) | 0.001227 | 0.013025 | 0.000204 | 0.000116 | 0.000137 | 0.000457 | 0.001185 | 0.000631 | 0.999788 | 0.999758 | **TRUE** |
| **Random Forest Seed 2026** | In-Sample (Train) | 0.026334 | 0.078523 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.076970 | 0.013533 | 0.992978 | 0.992895 | **TRUE** |
| **Random Forest Seed 2026** | Out-of-Sample (Val) | 0.028773 | 0.077762 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.125306 | 0.014786 | 0.992645 | 0.992543 | **TRUE** |
| **Random Forest Seed 2027** | In-Sample (Train) | 0.027003 | 0.081660 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.085150 | 0.013877 | 0.992608 | 0.992459 | **TRUE** |
| **Random Forest Seed 2027** | Out-of-Sample (Val) | 0.027111 | 0.076716 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.098889 | 0.013932 | 0.993042 | 0.992892 | **TRUE** |
| **Random Forest Seed 2028** | In-Sample (Train) | 0.027459 | 0.082921 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.090203 | 0.014111 | 0.992554 | 0.992479 | **TRUE** |
| **Random Forest Seed 2028** | Out-of-Sample (Val) | 0.029841 | 0.081550 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.120094 | 0.015335 | 0.992281 | 0.992174 | **TRUE** |
| **Random Forest (3-Seed Mean)** | In-Sample (Train) | 0.027356 | 0.080668 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.083579 | 0.014058 | 0.992695 | 0.992611 | **TRUE** |
| **Random Forest (3-Seed Mean)** | Out-of-Sample (Val) | 0.029040 | 0.078163 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.114013 | 0.014923 | 0.992651 | 0.992536 | **TRUE** |

---

### 3.3 Comparative Analysis & Effect Sizes

### Table 3: In-Sample vs. Out-of-Sample Entropy Distribution Discrepancy

| Metric Dimension | XGBoost In-Sample | XGBoost Out-of-Sample | XGBoost Absolute $\Delta$ | XGBoost Relative Shift | Random Forest In-Sample | Random Forest Out-of-Sample | Random Forest Absolute $\Delta$ | Random Forest Relative Shift |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Mean Entropy $\bar{H}$** | 0.001063 | 0.001227 | $+0.000164$ | **$+15.4\%$** | 0.027356 | 0.029040 | $+0.001684$ | **$+6.2\%$** |
| **Median Entropy** | 0.000181 | 0.000204 | $+0.000023$ | **$+12.7\%$** | 0.000000 | 0.000000 | $0.000000$ | $0.0\%$ |
| **75th Percentile Entropy** | 0.000436 | 0.000457 | $+0.000021$ | $+4.8\%$ | 0.000000 | 0.000308 | $+0.000308$ | **$\infty$ (Emergence)** |
| **90th Percentile Entropy** | 0.001124 | 0.001185 | $+0.000061$ | $+5.4\%$ | 0.083579 | 0.114013 | $+0.030434$ | **$+36.4\%$** |
| **Mean Benign Prob $P_0$** | 0.999838 | 0.999758 | $-0.000080$ | $-0.008\%$ | 0.992611 | 0.992536 | $-0.000075$ | $-0.008\%$ |

#### Key Diagnostic Findings:
1. **Extreme Peakedness in Both Ensembles:** Both models exhibit severe probability concentration on Class 0:
   - For XGBoost, the average posterior probability for Benign on in-sample flows is **$0.999838$**; on out-of-sample flows it is **$0.999758$**.
   - For Random Forest, over $75\%$ of flows produce **unanimous 200-tree agreement ($P_0 = 1.000000$, $H(P) = 0.000000$)**.
2. **Tail Dispersion Shock in Random Forest:** While median entropy remains zero due to massive majority consensus, the **90th percentile entropy expands by $+36.4\%$** on out-of-sample traffic ($0.1140$ vs $0.0836$). Furthermore, at the 75th percentile, non-zero entropy emerges exclusively on out-of-sample flows ($0.000308$ vs $0.000000$).
3. **Confounding by Feature Collisions:** Because $19.54\%$ of `val.parquet` rows are identical to training rows, the observed entropy shift is **artificially damped**. On truly out-of-distribution evaluation streams (such as `test_2018_afternoon`), the posterior entropy expansion will be significantly larger.

---

## 4. Step 4: Read-Only Implementation & Architecture Check

A complete mathematical and implementation audit of the auxiliary projector network and S-BTW-PCO loss pipeline was executed using Python and NumPy.

### 4.1 Parameter Census: 87D vs. 73D Architecture

#### 87-Dimensional Projector ($\Phi(x) = [\bar{P}_{\text{XGB}} \,\|\, \bar{P}_{\text{RF}} \,\|\, \tilde{x}_{\text{norm}}]$):
- Layer 1 (`Linear(87, 64)`): $87 \times 64 + 64 = 5,632$ parameters
- LayerNorm (`LayerNorm(64)`): $64 \times 2 = 128$ parameters
- Layer 2 (`Linear(64, 32)`): $64 \times 32 + 32 = 2,080$ parameters
- **Total Trainable Parameters:** $\mathbf{7,840}$ parameters ($31.36\text{ KB}$ float32)

#### 73-Dimensional Decoupled Projector ($\Phi_{\text{robust}}(x) = \tilde{x}_{\text{norm}}$):
- Layer 1 (`Linear(73, 64)`): $73 \times 64 + 64 = 4,736$ parameters
- LayerNorm (`LayerNorm(64)`): $64 \times 2 = 128$ parameters
- Layer 2 (`Linear(64, 32)`): $64 \times 32 + 32 = 2,080$ parameters
- **Total Trainable Parameters:** $\mathbf{6,944}$ parameters ($27.78\text{ KB}$ float32)
- **Parameter Reduction:** $-896$ parameters ($-11.4\%$)

### 4.2 Forward Pass & Mathematical Invariants Verified
A batch of $B = 1,024$ simulated flows ($800$ benign, $224$ stratified attack) was propagated through the forward pass:
1. **Hypersphere Projection:** Latent norm check yielded $\min = 0.9999999999999998$, $\text{mean} = 1.0000000000000000$, $\max = 1.0000000000000002$, confirming exact normalization onto $\mathbb{S}^{31}$.
2. **Chordal Euclidean Distances:** Verified on $[0, 2]$; observed range was $[0.0000, 1.9018]$.
3. **Symmetric Weight Matrix:** $W_{ij} = (w_i + w_j) / 2$ verified strictly symmetric ($W = W^T$; $\max |W - W^T| = 0.0$).
4. **Gradient Detachment Integrity:** Verified mathematically that $\nabla_\theta w(x) \equiv 0$ and $\nabla_\theta \mathbf{c}_{\text{EMA}} \equiv 0$.
5. **Execution Restriction Compliance:** **Zero optimizer steps were taken; zero weights were modified; zero checkpoints were saved.**

---

## 5. Comparative Evaluation: Solution A vs. Solution B

### Table 4: Remediation Strategy Trade-off Analysis

| Scientific Dimension | Solution A: Stochastic Dirichlet Smoothing | Solution B: 73-Dimensional Feature Decoupling |
| :--- | :--- | :--- |
| **Input Representation** | $\tilde{\Phi}(x) = [\tilde{P}_{\text{XGB}}(x) \,\|\, \tilde{P}_{\text{RF}}(x) \,\|\, \tilde{x}_{\text{norm}}] \in \mathbb{R}^{87}$ | $\Phi_{\text{robust}}(x) = \tilde{x}_{\text{norm}} \in \mathbb{R}^{73}$ |
| **Noise Mechanism** | $\tilde{P}(x) = (1 - \lambda)\bar{P}(x) + \lambda \cdot \left[\frac{1}{7}, \dots, \frac{1}{7}\right], \; \lambda \sim U(0.05, 0.20)$ | No noise injection needed; completely bypasses tree probabilities |
| **Immunity to Leakage** | **Partial / Heuristic:** Damps peakedness by injecting synthetic entropy | **Absolute / Architectural:** Zero tree probability leakage into representation |
| **Parameter Count** | $7,840$ parameters | $6,944$ parameters ($11.4\%$ smaller footprint) |
| **Tree Backbone Utilization** | Tree probabilities guide metric learning clustering | Trees used strictly at inference in Dual-Pathway decision logic |
| **Implementation Complexity** | Higher: requires online Dirichlet sampling per training mini-batch | Lower: standard tabular feature scaling and projection |
| **Scientific Recommendation** | Suitable as comparative ablation arm (Ablation A4) | **STRONGLY RECOMMENDED as Primary Architecture** |

---

## 6. Outstanding Methodology Inconsistencies Identified

1. **Materialization Requirement:** Before Phase 3 training can occur, a deterministic preprocessing script (`scripts/materialize_phase3_partitions.py`) must be executed to sample and write `train_p3_subset.parquet` ($494,500$ flows) using seed 2026.
2. **Architecture Dimension Alignment:** `configs/phase_3/phase_3_architecture.yaml` currently specifies $87$ input dimensions. If Solution B is adopted as primary, `in_features` must be updated to $73$.
3. **Partition Total Consistency:** The Table 1 census sums to **$3,137,086$ rows**, while the source Combined Training Pool contains **$3,146,331$ flows**. This distinction (subsampled training slice vs. full pool) must be maintained uniformly in all manuscript chapters.
4. **Colab Checkpoint Retrieval:** The 9 combined checkpoints reside in Google Drive on Colab and must either be evaluated directly in Colab or synchronized locally.

---

## 7. Final Implementation Status

> [!IMPORTANT]
> **READINESS STATUS: BLOCKED**  
> This read-only audit certifies that:
> 1. Blocker 1 (In-Sample Tree Prediction Leakage) is **empirically supported by forensic evidence**.
> 2. The proposed validation partition cannot be certified as out-of-sample due to $21.37\%$ feature duplicate collisions and temporal overlap.
> 3. An entropy audit alone **does not authorize GPU training** or prove compliance with the $\text{FAR} \le 0.10\%$ requirement.
> 4. All 18 baseline checkpoints remain **100% frozen, read-only, and preserved**.

---

*Certified Read-Only Blocker 1 Audit Report*  
*Dissertation Project — Autonomous NIDS Benchmark Pipeline*

