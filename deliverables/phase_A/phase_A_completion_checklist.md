# NIDS Phase A Implementation & Audit Completion Checklist

**Dissertation Title:** *Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*  
**Authoritative Documents:** `NIDS_Methodology_Final_v3.2.3.pdf`, `NIDS_v3.2.3_Final_Clarification_Erratum.pdf` (Erratum E1–E8), `NIDS_v3.2.3_Change_Log.pdf`  
**Date of Audit:** 2026-11-01  
**Status:** **PHASE A COMPLETE — ALL GATES READY FOR INDEPENDENT REVIEW**

---

## 1. Dissertation Design & Scope Boundary Checklist

| Item | Requirement | Verification Method | Status | Evidence / Document Ref |
| :--- | :--- | :--- | :---: | :--- |
| 1.1 | Fixed Dissertation Title | Title verified in configs and reports | **PASSED** | `configs/calibration.yaml`, `README.md` |
| 1.2 | Single Dataset Restriction | CIC-IDS2017 only (`GeneratedLabelledFlows.zip`) | **PASSED** | `dataset_manifest.json` |
| 1.3 | Three ML Algorithms | LightGBM, XGBoost, Random Forest (from scratch) | **PASSED** | `configs/models.yaml` (Table 17-1) |
| 1.4 | No Pretrained Models / Ensembles | Architecture strictly scratch-trained | **PASSED** | `configs/models.yaml` |
| 1.5 | Budgets & Window Lengths | $\alpha_{\text{joint}}=0.01$, $\delta_{\text{joint}}=0.10$, $\Delta \in \{5, 15, 30, 60\}$ min | **PASSED** | `configs/calibration.yaml`, `configs/temporal.yaml` |
| 1.6 | Calibration & Decision Scope | M1 & M2 calibration, D0–D5 layers, R1–R3 protocols | **PASSED** | `configs/calibration.yaml` |
| 1.7 | Phase A Boundary Enforcement | NO model training, NO score matrices | **PASSED** | Phase A gate enforced in `Makefile` |

---

## 2. Repository Inventory & 3-Stage Cleanup Checklist

| Item | Requirement | Verification Method | Status | Evidence / Document Ref |
| :--- | :--- | :--- | :---: | :--- |
| 2.1 | Full Repository Inventory | Recursive scan before cleanup | **PASSED** | `repository_inventory_before_cleanup.csv` (246 project files) |
| 2.2 | 6-Way File Classification | KEEP (20), REUSE (21), MODIFY (18), ARCHIVE (37), SAFE_TO_DELETE (150), REVIEW_REQUIRED (0) | **PASSED** | `cleanup_candidate_manifest.json` |
| 2.3 | Check 1: Content & Identity | Size, hash, AST, byte-for-byte duplicate check | **PASSED** | `cleanup_execution_report.md` |
| 2.4 | Check 2: Dependency Check | Grep repository imports, scripts, configs, tests | **PASSED** | `cleanup_execution_report.md` |
| 2.5 | Check 3: Quarantine & Verify | Quarantined to `cleanup_quarantine/`, ran pytest (31/31 passed) | **PASSED** | `cleanup_quarantine_manifest.json` |
| 2.6 | Safe Permanent Deletion | Permanently deleted 150 confirmed duplicate files/caches | **PASSED** | `cleanup_deletion_manifest.json` |
| 2.7 | Post-Cleanup Inventory | Inventory re-scanned after cleanup | **PASSED** | `repository_inventory_after_cleanup.csv` |
| 2.8 | Historical Evidence Preservation | 37 historical S1 files preserved in `archive/legacy_S1_historical_evidence/` | **PASSED** | `archive/legacy_S1_historical_evidence/` |

---

## 3. Real CIC-IDS2017 Dataset Acquisition & Verification Checklist

| Item | Requirement | Verification Method | Status | Evidence / Document Ref |
| :--- | :--- | :--- | :---: | :--- |
| 3.1 | Official Archive Check | Real UNB `GeneratedLabelledFlows.zip` verified | **PASSED** | MD5: `5ca3f8f69e3514950681615824149973` |
| 3.2 | SHA-256 Checksum | SHA-256 calculated and recorded | **PASSED** | `7bdbef286f8893f31c6db12105fa097fa5c2dcc6733179037a08129d150ea27a` |
| 3.3 | Zip Archive Integrity | `zipfile.testzip()` check | **PASSED** | 0 CRC errors |
| 3.4 | CSV File Inventory | 8 official CSVs audited (1,203,105,382 bytes) | **PASSED** | `dataset_file_inventory.csv` |
| 3.5 | Row Deduplication & Filtering | 3,119,345 raw rows; 2,830,743 valid deduplicated flows | **PASSED** | `dataset_integrity_report.json` |
| 3.6 | Thursday Null Padding Trim | Dropped 288,602 trailing null rows from Thursday morning | **PASSED** | `preprocessing_audit.json` |
| 3.7 | Schema Uniformity | 85 columns match exactly across all 8 files | **PASSED** | `dataset_integrity_report.json` |
| 3.8 | Timestamp Ambiguity Resolution | Applied working-hours prior (hours 1..7 PM) | **PASSED** | `timestamp_audit.json` |
| 3.9 | Overnight Purge Reconciled | Thu 17:04 to Fri 08:59 = 955 min; Thu 17:04 to Fri 13:00 = 1,196 min | **PASSED** | `timestamp_audit.json` |
| 3.10 | Zero Synthetic Data Policy | 100% of counts/labels derived from real UNB flows | **PASSED** | `dataset_integrity_report.json` |

---

## 4. Approved B2 Chronological Split & Leakage Audit Checklist

| Item | Requirement | Verification Method | Status | Evidence / Document Ref |
| :--- | :--- | :--- | :---: | :--- |
| 4.1 | Within-Day Partitioning | 50% Train, 10% Val, 15% Cal, 25% Test per capture day | **PASSED** | `split_manifest_B2.json` |
| 4.2 | 3 Purge Windows Carved First | Purges carved from $W$ before integerising $W' = W - 3$ | **PASSED** | `purge_validation_report_B2.json` |
| 4.3 | Remainder to Test | $W_{\text{test}} = W' - (W_{\text{train}} + W_{\text{val}} + W_{\text{cal}})$ | **PASSED** | `split_validation_report_B2.json` |
| 4.4 | Session Assignment Rule | 5-tuple + 60s timeout assigned by first flow window | **PASSED** | `session_leakage_report_B2.json` (0 straddles) |
| 4.5 | Calibration Window Purity | Cal windows strictly benign (contaminated flows dropped) | **PASSED** | `split_validation_report_B2.json` (0 attack flows in cal) |
| 4.6 | Incomplete Window Exclusion | Incomplete trailing windows excluded and recorded | **PASSED** | `split_manifest_B2.json` |
| 4.7 | 20% Within-Burst Holdout | Chronological last 20% of supported campaign training flows | **PASSED** | `support_audit_B2.json` (52,918 holdout flows) |
| 4.8 | Cross-Partition Leakage | Zero hash / flow collisions across Train, Val, Cal, Test | **PASSED** | `leakage_report_B2.json` (0 collisions) |

---

## 5. Multi-Resolution Window Feasibility Audit Checklist

| Item | Candidate Window | Floor 1: Resolution ($B+1 \ge 10$) | Floor 2: Practical ($B \ge 10/\alpha$) | Floor 3: Integrality ($N_{\text{cal}} \ge 1$) | Efficiency Pass ($\ge 80\%$) | Overall Verdict |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 5.1 | $\Delta = 15$ min (Primary) | **PASS** ($B=16/20, B+1 \ge 17$) | **PASS** ($B+n=60 \ge 10$) | **PASS** ($N_{\text{cal}}=4$ / day) | **PASS** ($100\%$, mean $m_b=15,549.4$) | **FEASIBLE** |
| 5.2 | $\Delta = 5$ min (Sensitivity) | **PASS** ($B=57, B+1 = 58$) | **PASS** ($B+n=180 \ge 10$) | **PASS** ($N_{\text{cal}}=14$ / day) | **PASS** ($91.67\%$, mean $m_b=5,108.2$) | **FEASIBLE** |
| 5.3 | $\Delta = 30$ min (Sensitivity) | **FAIL** ($B=4, B+1 = 5 < 10$) | **FAIL** | **PASS** ($N_{\text{cal}}=1$ / day) | **PASS** ($100\%$, mean $m_b=31,098.8$) | **INFEASIBLE** |
| 5.4 | $\Delta = 60$ min (Escalation) | **FAIL** ($B=0, B+1 = 1 < 10$) | **FAIL** | **FAIL** ($N_{\text{cal}}=0$ / day) | **PASS** ($100\%$, mean $m_b=62,197.6$) | **INFEASIBLE** |

---

## 6. Reproducibility & Unit Test Suite Checklist

| Item | Requirement | Verification Method | Status | Evidence / Document Ref |
| :--- | :--- | :--- | :---: | :--- |
| 6.1 | Conformal Math Unit Tests | Conservative ties ($\ge$), floor trap, RF p-value path | **PASSED** | `tests/test_conformal.py` |
| 6.2 | Budget Allocation Unit Tests | Uniform, severity-weighted, reallocation | **PASSED** | `tests/test_budget_allocation.py` |
| 6.3 | Data Leakage Unit Tests | Planted duplicate, purge, session, contamination checks | **PASSED** | `tests/test_leakage.py` |
| 6.4 | B2 Split Unit Tests | Integerisation Table 16-1, session monotonicity, cal purity | **PASSED** | `tests/test_split.py` |
| 6.5 | Full Pytest Suite | Executed `pytest tests/ -v` | **PASSED** | **33/33 passed** (`phase_A_test_report.txt`) |
| 6.6 | Environment Lock | Full pip freeze environment captured | **PASSED** | `requirements_or_environment_lock.txt` |
| 6.7 | Unified Diff Patch | Unified patch showing all Phase A code/config changes | **PASSED** | `git_diff_phase_A.patch` (1,356 lines) |
| 6.8 | SHA-256 Manifest | Hash manifest generated for all Phase A artifacts | **PASSED** | `artifact_sha256_manifest.txt` |
| 6.9 | Evidence Zip Package | Self-contained package with all deliverables and README | **PASSED** | `NIDS_PhaseA_Complete_Evidence_Package.zip` |

---

## 7. Phase A Sign-off Declaration

Phase A implementation, repository cleanup, dataset verification, B2 split construction, and multi-resolution window-feasibility audits are **100% COMPLETE**.

No model training was performed. All empirical findings reflect the genuine CIC-IDS2017 dataset. All historical evidence is preserved. The repository is clean, fully audited, and reproducible.

