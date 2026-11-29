# Phase 4 — Final Read-Only Submission Consistency & Reconciliation Report

**Dissertation Title:**  
*Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*

**Document Identifier:** `PHASE4_FINAL_SUBMISSION_CONSISTENCY_CHECK.md`  
**Execution Timestamp:** 2026-11-27T21:30:00+05:30  
**Audit Scope:** Read-Only Verification of Archive Scope, Statistical Lineage, Dataset Accounting, and Manifest Provenance  
**Authoritative Status:** FINAL & BINDING (Supersedes all preliminary drafts; incorporates GLM Closure Corrections C10–C18)  

---

## 1. Archive Scope and Inventory Reconciliation

A rigorous read-only inspection of all submission packages was conducted to establish physical file counts, compression metrics, inventory completeness, and cryptographic SHA-256 hashes:

| Attribute | `PHASE4_GLM_R3_SUBMISSION.zip` | `PHASE4_SCORE_MATRICES.zip` | `PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip` |
| :--- | :--- | :--- | :--- |
| **Role & Purpose** | **Historical Original Evidence** | **Modular Score Matrix Archive (Option B)** | **Authoritative Corrected Audit Supplement** |
| **Location** | `C:/Users/vamshi rao/Downloads/` | `13_FINAL_SUBMISSION_PACKAGE/` | `13_FINAL_SUBMISSION_PACKAGE/` |
| **Compressed Size** | **380,386,951 bytes** | **205,372,364 bytes** | 67,125 bytes |
| **Uncompressed Size** | **433,813,776 bytes** | **363,205,343 bytes** | 194,935 bytes |
| **Exact File Count** | **41 files** | **39 files** (38 Parquet + 1 CSV manifest) | **25 files** |
| **SHA-256 Checksum** | `7908a715ae0e940c658be0027bc6ed18e23122d87ce9a91fa066dbe95cb6b910` | `c7f8b5740828cbbb79cc72ab56d36254ec1fec99d099ffc84d777e02d44d39ca` | `8b1c4fc0cc12c770ace09f4cfc777771c5867073988e2d714a64b9c706426768` |
| **Scope of Contents** | Historical baseline archive containing 41 core experimental files across 10 directories. Does NOT contain score matrices or source snapshots. Kept strictly unmodified. | Contains all 38 physical score matrices (29 core partition + 9 supplemental holdout) and `score_manifest.csv`. | Complete corrected audit deliverables, reconciliation reports, and verification manifests resolving C1–C18. |

### Definitive Reconciliation of Archive Claims:
1. **The 41-File Historical Archive Reality:** Preliminary audit references citing an "84-file experimental archive" reflected early theoretical planning or unbundled workspace manifests. The actual physical historical archive `PHASE4_GLM_R3_SUBMISSION.zip` contains exactly **41 files**. Directories 02, 03, 05, and 13 described in historical provenance are physically absent from this archive.
2. **GLM Option B Fulfillment:** In accordance with GLM Adjudication Option B, the missing score matrices are supplied as a standalone modular archive `PHASE4_SCORE_MATRICES.zip` (38 Parquet files + 1 manifest = 39 files), while the historical original archive is preserved completely untouched.
3. **Corrected Audit Supplement Identity:** The corrected audit supplement `PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip` contains exactly **25 files**, superseding all early partial builds (e.g., 36,644 B / 21 files and 63,249 B / 63,285 B drafts).

---

## 2. Score Matrix Reconciliation: 20 Primary Evaluations vs 29 Physical Core vs 38 Physical Parquet Files

1. **20 Distinct Primary Score Evaluations:**
   - 11 Test Evaluations: 9 primary models (3 LightGBM, 3 XGBoost, 3 Random Forest) + 2 sensitivity models (`lightgbm_a7h_seed_2026` and `lightgbm_c5_seed_2026`) evaluated on `test.parquet`.
   - 9 Calibration Evaluations: 9 primary models evaluated on `cal.parquet`.
   - The two sensitivity calibration matrices (`c4_hulk` and `c5_port`) were **never generated** because sensitivity testing evaluated test-set transfer directly without separate calibration scoring.
2. **29 Physical Core Partition Matrices:**
   - Flow prediction scores generated across core partitions: 9 Calibration + 11 Test + 9 Validation (`*_val_scores.parquet`, 77,436 rows) = **29 physical core partition matrices**.
3. **38 Current Physical Parquet Files in `PHASE4_SCORE_MATRICES.zip`:**
   - The 29 physical core partition matrices PLUS 9 supplemental holdout matrices (`*_holdout_scores.parquet`, 52,918 rows) evaluating within-burst recall for the 6 monitored channels = **38 Parquet files** (plus 1 CSV manifest = 39 files total).

---

## 3. Dataset Census & Partition Accounting

The primary experimental regime B2-4 is partitioned chronologically across five primary Parquet files totaling **2,474,717 rows**:
- `train_primary.parquet`: $1,062,665	ext{ rows}$
- `val.parquet`: $77,436	ext{ raw rows}$ ($77,429	ext{ valid monitored rows}$; 7 unmonitored PortScan flows excluded from valid monitored count)
- `cal.parquet`: $289,371	ext{ rows}$ (Clean benign calibration pool across 14 clean windows = $287,690	ext{ rows}$)
- `test.parquet`: $992,327	ext{ rows}$ (44 test windows; 0 flows of monitored attack classes)
- `holdout.parquet`: $52,918	ext{ rows}$ (6,704 monitored attack flows across the 6 calibrated channels + 46,214 DoS-Hulk flows)

Total Primary Flows: $1,062,665 + 77,436 + 289,371 + 992,327 + 52,918 = 2,474,717	ext{ flows}$.  
Sensitivity Arm Partition: `train_a7h.parquet` contains $1,247,524	ext{ rows}$.

---

## 4. T4 Bootstrap Replicate Formulation & Statistical Decision

- **Replicate Notation:** Evaluated across $B = 10,000$ moving-block bootstrap replicates, indexed $b = 1, \dots, 10,000$.
- **Difference Direction:** $\Delta_0 = \text{MacroRecall}_{M2} - \text{MacroRecall}_{M1} = 0.0 - 0.0 = 0.000000$.
- **Replicate Difference:** $\Delta^*(b) = 0.000000$ for all $b \in \{1, \dots, 10,000\}$ (due to zero monitored attack flow support on `test.parquet`).
- **Tail Counts:** $K_{\text{left}} = 10,000$, $K_{\text{right}} = 10,000$.
- **Raw Unclamped P-Value:** $p_{\text{raw, unclamped}} = 2 \times \frac{10,000 + 1}{10,000 + 1} = 2.000000$.
- **Clamped P-Value:** $p = \min(1.0, 2.000000) = 1.000000 > \alpha_{\text{Holm}} = 0.050000 \implies \textbf{FAIL TO REJECT } H_0$.
- **Scientific Limitation:** Failing to reject $H_0$ on `test.parquet` reflects zero test support for monitored classes, not empirical equivalence. Empirical within-burst recall metrics are documented on `holdout.parquet` in `PHASE4_PER_CHANNEL_RECALL_AUDIT.csv`.

---

## 5. XGBoost Checkpoint and Score-Matrix Lineage (Condition C17)

"The three XGBoost checkpoint files are byte-identical. However, the seed-2027 and seed-2028 score matrices differ from the seed-2026 matrices across the evaluated partitions. Therefore, checkpoint-level identity is established, but score-level reproducibility across these seed-labelled matrices is not established. The available archived evidence does not determine the cause of the discrepancy. The confirmatory tests used the seed-2026 fit, and no seed-level prediction reproducibility claim is made."

Furthermore, physical score files in `PHASE4_SCORE_MATRICES.zip` are 11-column content-defined re-serializations of historical 7-column score outputs, not direct byte matches.
