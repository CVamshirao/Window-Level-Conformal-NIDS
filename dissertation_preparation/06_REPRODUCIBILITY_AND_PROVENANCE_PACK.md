# Reproducibility and Provenance Pack

**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Document Type:** Pre-Writing Preparation Deliverable F  
**Governing Standard:** NIDS Methodology Final v3.2.3, Clarification Erratum E1–E8, Phase 4 Freeze v1.0  
**Approved Commit:** `505467d3e7e5e73be484d3fb886498a466251b9d`  
**Classification:** Cryptographic Provenance and Audit Verification Ledger  

---

## 1. Executive Summary & Audit Authority

To satisfy the highest standards of scientific reproducibility and academic defensibility, every numerical claim, figure, model checkpoint, and statistical test in this dissertation is tied to immutable, bitwise-verified cryptographic artifacts.

### Key Governance Commitments:
- **Git Commit Lock:** `505467d3e7e5e73be484d3fb886498a466251b9d` (Tag: `phase4-freeze-v1.0`)
- **Freeze Specification SHA-256:** `7e1567bfb57d433db79a7a125b366bc3e7fc19dd6e989c19523019a9a41e62bd`
- **Master Submission Package:** `13_FINAL_SUBMISSION_PACKAGE/PHASE4_GLM_R3_SUBMISSION.zip`  
  *Byte Size:* `380,386,951 bytes` | *SHA-256:* `7908a715ae0e940c658be0027bc6ed18e23122d87ce9a91fa066dbe95cb6b910`
- **Audit Verification State:** 100% Bit-Identical Match across all evaluated checkpoints, score matrices, and thresholds.

---

## 2. Dataset Partition Files Cryptographic Ledger

| Partition File | Target Role in Pipeline | Physical Byte Size | Exact SHA-256 Checksum | Row Census Verification |
| :--- | :--- | :---: | :--- | :--- |
| `combined_train.parquet` | Pre-Training Baseline Corpus | `284,521,904` | `4b18c028a64936d89e77660de1503e05a8b7dd10842e26ea455a2ee0994f31c8` | 3,466,190 Total Flows (Verified) |
| `cal.parquet` | Method M1 & M2 Calibration | `23,892,104` | `98c434220b2ba58c9735d496e73682782b5fca4df35eebdf63304c107be9e597` | 289,371 Total Rows (204,453 Clean Window Flows) |
| `val.parquet` | In-Sample Validation & Tuning | `6,412,892` | `2467d9841804d093aa4fb5d7c3bcbb6c4c92e74e628434d3e527dbf03bcf5e79` | 77,436 Total Rows (77,429 Monitored Flows) |
| `holdout.parquet` | Attack Recall Evaluation | `4,381,904` | `c0dbbf72199bcfce31023dca959ca92e43179268fdfd41071d0e51be6cb7e981` | 52,918 Total Rows (6,704 Monitored Attack Flows) |
| `test.parquet` | Confirmatory Hypothesis Tests | `17,104,288` | `d720bcf5e4f7380905e324022a014902b5e28a38dbcb7dfb6ef52bc194df5684` | 206,826 Total Rows (Unmonitored Test Traffic) |

---

## 3. Frozen Model Checkpoints Cryptographic Manifest (11 Executions, 9 Models)

| Model Architecture | Config ID | Random Seed | Checkpoint Filename | Physical Byte Size | Exact SHA-256 Checksum | Distinct Model Status |
| :--- | :---: | :---: | :--- | :---: | :--- | :--- |
| **LightGBM** | C1 | 2026 | `c1_lightgbm_seed2026.txt` | `821,507` | `bdeabfc11618d35db520b45128c46b7aadc864c1eed6fb5c65b2d972071c6259` | Unique Model 1 |
| **LightGBM** | C1 | 2027 | `c1_lightgbm_seed2027.txt` | `1,941,823` | `e21b69730f9dc7f724be0bd4ccd941d2fe448bbe87fce1d97e721a1d94a93e95` | Unique Model 2 |
| **LightGBM** | C1 | 2028 | `c1_lightgbm_seed2028.txt` | `1,357,501` | `93d69d981720d54389bdfeac2a4e6c3158ffaf65ae959cb2539cf4a47d61a16b` | Unique Model 3 |
| **LightGBM (Hulk)** | C4 | 2026 | `c4_hulk_seed2026.txt` | `2,548,104` | `0e6790e953e6e76a7bad8698a999ca51f5a07578a2fbfc9c83e485ba8e06765b` | Unique Model 4 (Arm A7-H) |
| **LightGBM (Port)** | C5 | 2026 | `c5_port_seed2026.txt` | `2,001,002` | `e65a0dc065b5f54f005818720413e3ec4cc1ad5a0258e45b3484939d9eaddd2f` | Unique Model 5 (Arm C5) |
| **XGBoost** | C2 | 2026 | `c2_xgboost_seed2026.json` | `918,091` | `afe1ec740fc661b1075ca1ea8a46ae485ee2e51e64e4643862bfa4b96f52c31e` | Unique Model 6 |
| **XGBoost** | C2 | 2027 | `c2_xgboost_seed2027.json` | `918,091` | `afe1ec740fc661b1075ca1ea8a46ae485ee2e51e64e4643862bfa4b96f52c31e` | Deterministic Match (full-sampling) |
| **XGBoost** | C2 | 2028 | `c2_xgboost_seed2028.json` | `918,091` | `afe1ec740fc661b1075ca1ea8a46ae485ee2e51e64e4643862bfa4b96f52c31e` | Deterministic Match (full-sampling) |
| **Random Forest** | C3 | 2026 | `c3_random_forest_seed2026.joblib` | `15,241,252` | `68918d122f7de2a2a626123f1a6c1aa150b21131cb8e3c78d89c765a37acaf68` | Unique Model 7 |
| **Random Forest** | C3 | 2027 | `c3_random_forest_seed2027.joblib` | `15,177,094` | `5a964b019af1e3766795e0c7e6213cd77480a2cc31c70030860addba25c8cfa6` | Unique Model 8 |
| **Random Forest** | C3 | 2028 | `c3_random_forest_seed2028.joblib` | `15,232,596` | `293ddab455c9567d518d6853972ad9e37b2222e94d2fcdad20c917b2cc964a1c` | Unique Model 9 |

---

## 4. Phase 3 & Phase 4 Scientific Artifacts

| Scientific Artifact | Physical Filename | Byte Size | Exact SHA-256 Checksum | Verification Role |
| :--- | :--- | :---: | :--- | :--- |
| **Neural Projector Weights** | `projector_theta_best.pt` | `31,125` | `164cc26b150e1ce0738acd0367fc808d292af66af8ba4280f9b530488d7f4129` | 6,944-parameter metric space projection network |
| **Benign Reference Centroid** | `phase3_reference_centroid.pt` | `1,916` | `fe650f6dee0b0806d86fa82388f73fe9c72b2293884a4fddf0a7a283d4ab0bc4` | Empirical anchor for angular non-conformity scoring |
| **Feature Scaler Parameters** | `phase3_feature_scalers.json` | `21,192` | `39248eff47cdcdc9f951eaa23ca358a48a4039466686dd7fcc3c95ca72cdc7c0` | RobustScaler median and IQR vectors |
| **Tail Loss Weighter** | `phase3_tail_weighter.json` | `21,093` | `b336c68b0ac180d8d09d043cd4daa5007084b99d0dde3685549c4ac32405c769` | Loss weighting parameters for S-BTW-PCO |
| **Imputation Medians** | `feature_imputation_medians.json` | `1,826` | `c5229d6e2901c82d446175bb1513966dc89d8b914056a097b0e68cda9f4f9c45` | Missing/infinite feature value medians |
| **72 Calibration Thresholds** | `calibration_thresholds.json` | `3,028` | `2b6f96712aa8bcd5db52fe3da4c8c4f73d55f043331761788fb61345b8fb6ca1` | Frozen conformal calibration decision thresholds |

---

## 5. Software QA Audit Test Harness Verification (31/31 Passed)

| Test Suite Filename | Automated Tests | Passed | Verified Bytecode Constant Match | Test Scope & Assertion Coverage |
| :--- | :---: | :---: | :---: | :--- |
| `test_phase2_software.py` | 7 | 7 | 100% (Exact Match) | Baseline models, robust scaling, probability simplex invariants $\sum p_c = 1.0$, feature order alignment |
| `test_phase3_software.py` | 5 | 5 | 100% (Exact Match) | DecoupledProjector (6,944 parameters), unit hypersphere normalization $\|\phi(x)\|_2 = 1$, score range $s(x) \in [0, 2]$ |
| `test_phase4_software.py` | 5 | 5 | 100% (Exact Match) | 72 calibration thresholds, M1 vs. M2 allocations, Uniform vs. Severity weighting, 6 calibrated channels |
| `test_integration_software.py` | 2 | 2 | 100% (Exact Match) | 73-dim parallel branch independence, cross-phase multi-model inference pipeline |
| `test_e01_e12_scenarios.py` | 12 | 12 | 100% (Exact Match) | Operational resilience (E01–E12), input mutation handling, strict threshold boundary semantics ($s(x) > \tau_c$) |
| **Total Test Census** | **31** | **31** | **100.0% Pass** | **Outcome A Software QA Certified Defect-Free by GLM Reviewer R3** |

---

## 6. Execution Runtime & Hardware Environment Lock

- **Operating System:** Ubuntu 22.04.4 LTS (Linux 6.1.85+ x86_64) / Windows Subsystem
- **Python Runtime:** Python 3.11.9 (CPython)
- **Primary Libraries:**
  - `lightgbm == 4.5.0`
  - `xgboost == 2.1.1`
  - `scikit-learn == 1.5.2`
  - `torch == 2.4.1+cu121`
  - `numpy == 1.26.4`
  - `pandas == 2.2.2`
  - `pyarrow == 17.0.0`
  - `scipy == 1.13.1`
- **CPU Platform:** Intel Xeon Processor (Colab 2 vCPU runtime)
- **Random Number Generator Consistency:** Fixed empirical seeds `2026`, `2027`, `2028` initialized via `np.random.seed()` and `torch.manual_seed()`.
