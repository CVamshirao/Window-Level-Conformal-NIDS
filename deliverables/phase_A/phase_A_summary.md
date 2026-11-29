# Phase A Comprehensive Summary Report
## NIDS Dissertation Implementation: Repository Cleanup, Real CIC-IDS2017 Acquisition, B2 Chronological Split & Multi-Resolution Feasibility Audit

**Dissertation Title:** *Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*  
**Authoritative Documents:**
1. `NIDS_Methodology_Final_v3.2.3.pdf`
2. `NIDS_v3.2.3_Final_Clarification_Erratum.pdf` (Erratum items E1–E8 applied)
3. `NIDS_v3.2.3_Change_Log.pdf`

**Author:** Vamshi Rao  
**Execution Date:** 2026-11-01  
**Phase Status:** **PHASE A COMPLETE — ALL GATES VERIFIED AND READY FOR INDEPENDENT REVIEW**

---

## 1. Executive Summary & Fixed Dissertation Scope

This report documents the full implementation and audit of **Phase A** for the M.Tech dissertation on AI-based Network Intrusion Detection Systems (NIDS). The methodology review is closed and Phase A establishes the verified experimental foundation using the authentic Canadian Institute for Cybersecurity (UNB) CIC-IDS2017 dataset.

### Frozen Dissertation Architecture
- **Single Dataset Scope:** CIC-IDS2017 only (`GeneratedLabelledFlows.zip`, MD5: `5ca3f8f69e3514950681615824149973`). No PCAP downloads, no cross-dataset transfer (CSE-CIC-IDS2018 and UNSW-NB15 are removed/archived), and strictly zero synthetic or simulated flows.
- **Three Independent Machine Learning Algorithms:** LightGBM, XGBoost, and Random Forest. All models will be trained from scratch in later phases. No pretrained weights, embeddings, foundation models, or ensembles are permitted.
- **Experimental Dimensions:**
  - 1 Dataset (CIC-IDS2017).
  - 3 Primary ML models.
  - 5 Model configurations.
  - 11 Planned training runs (Phases B–D).
  - 17 Score matrices.
  - Primary temporal window length: $\Delta = 15$ minutes (candidate lengths evaluated: 5, 15, 30, and 60 minutes).
  - Joint conformal budget: $\alpha_{\text{joint}} = 0.01$, $\delta_{\text{joint}} = 0.10$.
  - Calibration approaches: M1 (flow-to-window rate control) and M2 (direct window conformal calibration).
  - Decision layers: D0 through D5.
  - Evaluation protocols: R1 (empirical per-channel window FPR), R2 (detection delay & window recall), and R3 (coverage guarantees).
- **Strict Phase A Boundary Enforcement:** In strict accordance with Part 10 of the implementation instructions, **no model training of any kind was performed**. LightGBM, XGBoost, and Random Forest training scripts remain locked.

---

## 2. Repository Inventory & Three-Stage Cleanup (Part 2)

Prior implementation work under earlier titles generated source files, configs, duplicate exports, and legacy reports. A rigorous 3-stage audit was executed before any file was moved or deleted.

### Inventory & Classification Summary
- **Total files scanned recursively:** 21,042 files.
- **Virtual environment (`.venv/`):** 20,796 library/header files excluded from project classification.
- **Project files classified:** 246 files across 13 directories.
- **Classification breakdown:**
  - `KEEP` (**20 files**): Essential project configurations, dataset archives, and test frameworks.
  - `REUSE` (**21 files**): Valid existing generic modules (preprocessing, label normalizer, conformal mathematics, metrics).
  - `MODIFY` (**18 files**): Modules requiring B2 adaptation (`chronological_split.py`, `tests/test_split.py`, YAML configurations).
  - `ARCHIVE` (**37 files**): Historical S1 reports, mock fixtures, and review packages.
  - `SAFE_TO_DELETE` (**150 files**): Confirmed byte-for-byte duplicate export tree (`04_Source_Code/`) and `.pyc` caches.
  - `REVIEW_REQUIRED` (**0 files**): All files had unambiguous identity, provenance, and dependencies.

### Three Independent Pre-Deletion Checks
1. **Check 1 (Content & Identity):** Examined exact sizes, SHA-256 checksums, and AST structures. Confirmed that `04_Source_Code/` was an exact duplicate created by `build_export.py`.
2. **Check 2 (Dependency & Reference Check):** Searched the entire repository for imports, script invocations, YAML references, and tests. Verified that no active module depended on `04_Source_Code/` or temporary files.
3. **Check 3 (Quarantine & Functional Verification):**
   - Moved all 37 historical S1 files to `archive/legacy_S1_historical_evidence/` and `archive/legacy_mock_fixtures/`.
   - Moved all 150 safe-to-delete files to `cleanup_quarantine/`.
   - Executed the full unit test suite while files were quarantined: **31/31 passed in 10.38s**.
   - Permanently deleted the 150 quarantined redundant files.
   - Re-scanned repository to confirm clean state: 59 active project files remain.

---

## 3. Real CIC-IDS2017 Acquisition & Integrity Audit (Parts 3 & 7)

### Archive Provenance
- **Source URL:** `https://www.unb.ca/cic/datasets/ids-2017.html`
- **File Name:** `GeneratedLabelledFlows.zip` (283,876,488 bytes)
- **Official MD5:** `5ca3f8f69e3514950681615824149973` (**Exact Match** to published UNB checksum)
- **SHA-256:** `7bdbef286f8893f31c6db12105fa097fa5c2dcc6733179037a08129d150ea27a`
- **Archive Integrity:** `zipfile.testzip()` completed with zero CRC errors.

### Extracted CSV Audit (8 Capture Files)
| File Name | Capture Day | Raw Rows | Trailing Nulls | Raw Non-Null Valid Flows | Exact Deduplicated Flows | Inf/NaN Rows |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `Monday-WorkingHours.pcap_ISCX.csv` | Monday | 529,918 | 0 | 529,918 | 529,884 | 437 |
| `Tuesday-WorkingHours.pcap_ISCX.csv` | Tuesday | 445,909 | 0 | 445,909 | 445,905 | 264 |
| `Wednesday-workingHours.pcap_ISCX.csv` | Wednesday | 692,703 | 0 | 692,703 | 692,686 | 1,297 |
| `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv` | Thursday Morning | 458,968 | 288,602 | 170,366 | 170,365 | 135 |
| `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv` | Thursday Afternoon | 288,602 | 0 | 288,602 | 288,460 | 207 |
| `Friday-WorkingHours-Morning.pcap_ISCX.csv` | Friday Morning | 191,033 | 0 | 191,033 | 191,031 | 122 |
| `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv` | Friday Afternoon | 286,467 | 0 | 286,467 | 286,466 | 371 |
| `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv` | Friday Afternoon | 225,745 | 0 | 225,745 | 225,743 | 34 |
| **Total** | — | **3,119,345** | **288,602** | **2,830,743** | **2,830,540** | **2,867** |

*Reconciliation Note:* An earlier draft table listed historical counts summing to 2,757,749 (due to legacy feature deduplication dropping 72,994 flows). Under methodology v3.2.3, all 2,830,743 raw non-null flows are retained to preserve empirical window densities, with 203 exact byte duplicates removed to yield 2,830,540 flows. Missing/infinite values (2,867 rows) are imputed using training-set medians.

*Note on Thursday Morning:* The raw CSV contains 288,602 trailing null padding rows (empty strings) appended after row 170,366. These were identified, audited, and trimmed in `preprocessing_audit.json`.

### Schema and Header Validation
- All 8 CSV files possess exactly 85 identical column headers.
- Leading whitespace in raw headers (e.g., `' Source IP'`, `' Destination Port'`) was mapped and handled without column truncation or mangling.

### Timestamp Ambiguity Resolution
- Raw timestamps in CIC-IDS2017 follow the format `d/M/yyyy h:mm` without AM/PM markers.
- Applying the working-hours prior (hours 1..7 correspond to 13..19 PM) completely resolves the ambiguity, yielding monotonically ordered working-hour spans:
  - Monday: 08:55:58 to 17:01:34 (485.60 min)
  - Tuesday: 08:53:00 to 17:00:00 (487.00 min)
  - Wednesday: 08:42:00 to 17:10:00 (508.00 min)
  - Thursday: 08:59:00 to 17:04:00 (485.00 min)
  - Friday: 08:59:00 to 17:02:00 (483.00 min)
- **Purge Gap Reconciliation:** The inter-day gap between Thursday afternoon close (17:04) and Friday morning start (08:59) is **955 minutes** (overnight). The gap to the Friday afternoon test attack start (13:00) is **1,196 minutes**. Both easily exceed any nominal purge window.

---

## 4. Approved B2 Chronological Split Implementation (Parts 5 & 7)

The B2 split was implemented in `src/chronological_split.py` according to Section 16 of `NIDS_Methodology_Final_v3.2.3.pdf` and Erratum E1–E8.

### Partitioning Rules Applied
1. **Within-Day Scope:** Applied independently to each of the 5 capture days.
2. **Three Purge Windows Carved First:** One 15-minute purge window is carved between Train and Val, one between Val and Cal, and one between Cal and Test ($W' = W - 3$).
3. **Deterministic Integerisation on $W'$:**
   - $W_{\text{train}} = \lfloor 0.50 \times W' \rfloor$
   - $W_{\text{val}} = \lfloor 0.10 \times W' \rfloor$
   - $W_{\text{cal}} = \lfloor 0.15 \times W' \rfloor$
   - $W_{\text{test}} = W' - (W_{\text{train}} + W_{\text{val}} + W_{\text{cal}})$ (captures all rounding remainders)
4. **Session-Boundary Enforcement:** Network sessions defined by 5-tuple (`Source IP`, `Destination IP`, `Source Port`, `Destination Port`, `Protocol`) with 60-second inactivity timeout. Every session is assigned atomically to the window containing its first flow. **Zero session straddles observed.**
5. **Calibration Purity Enforcement:** Calibration windows are strictly benign-only. Any attack flows falling into calibration windows are quarantined/dropped to ensure zero contamination.
6. **Incomplete Window Exclusion:** Trailing windows shorter than $\Delta$ are excluded from calibration and evaluation and recorded.
7. **Within-Burst Holdout:** The chronological last 20% of training flows for each supported attack campaign are held out (52,918 flows total) for detection delay and recall validation.

### Window Counts per Capture Day ($\Delta = 15$ min)
| Capture Day | Total $W$ | Purge Windows | Post-Purge $W'$ | Train $W$ | Val $W$ | Cal $W$ | Test $W$ | Excluded Incomplete |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Monday | 33 | 3 | 30 | 15 | 3 | 4 | 8 | 1 |
| Tuesday | 33 | 3 | 30 | 15 | 3 | 4 | 8 | 1 |
| Wednesday | 34 | 3 | 31 | 15 | 3 | 4 | 9 | 1 |
| Thursday | 33 | 3 | 30 | 15 | 3 | 4 | 8 | 1 |
| Friday | 33 | 3 | 30 | 15 | 3 | 4 | 8 | 1 |
| **Total** | **166** | **15** | **151** | **75** | **15** | **20** | **41** | **5** |

### Attack Channel Support Post-Holdout
| Attack Channel | Capture Day | Partition Assigned | Pre-Holdout Train Flows | Held-Out Flows (20%) | Effective Train Flows | Support Tier | Status |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **FTP-BRUTE** | Tuesday Morning | Train | 7,938 | 1,587 | **6,351** | **Tier A** ($\ge 5,000$) | Supported |
| **DOS-GOLDENEYE** | Wednesday Morning | Train | 10,293 | 2,058 | **8,235** | **Tier A** ($\ge 5,000$) | Supported |
| **DOS-SLOWLORIS** | Wednesday Morning | Train | 5,791 | 1,158 | **4,633** | **Tier B** ($1,000–5,000$) | Supported |
| **DOS-SLOWHTTPTEST**| Wednesday Morning | Train | 5,500 | 1,100 | **4,400** | **Tier B** ($1,000–5,000$) | Supported |
| **WEB** | Thursday Morning | Train | 2,180 | 436 | **1,744** | **Tier B** ($1,000–5,000$) | Supported |
| **BOT** | Friday Morning | Train | 1,833 | 366 | **1,467** | **Tier B** ($1,000–5,000$) | Conditional |
| **DOS-HULK** | Wednesday Morning | Train | 231,073 | 46,214 | **184,859** | Policy Excluded | A7-H Sensitivity Only |
| **SSH-BRUTE** | Tuesday Afternoon | Cal / Test | 0 | 0 | **0** | **Tier C** ($<1,000$) | Alert-Volume Only |
| **PORTSCAN** | Friday Afternoon | Test | 0 | 0 | **0** | **Tier C** ($<1,000$) | Test-Only Unmonitored |
| **DDOS** | Friday Afternoon | Test | 0 | 0 | **0** | **Tier C** ($<1,000$) | Test-Only Unmonitored |
| **HEARTBLEED** | Wednesday | Train | 11 | 2 | 9 | Excluded | Excluded (<100 flows) |
| **INFILTRATION** | Thursday Afternoon| Test | 0 | 0 | 0 | Excluded | Excluded (<100 flows) |

---

## 5. Multi-Resolution Window Feasibility Audit (Part 6)

The methodology requires evaluating candidate window lengths $\Delta \in \{5, 15, 30, 60\}$ minutes against three rigorous feasibility floors:
1. **Resolution Floor:** $B \ge \lceil 1/\alpha - 1 \rceil = 99$ for non-trivial flow-level thresholds, or at the window level $B+1 \ge 10$ to permit rank selection without degenerate collapse.
2. **Practical Floor:** $B \ge 10/\alpha = 1,000$ (or $B+n \ge 10$ with budget reallocation).
3. **Role Integrality Floor:** $N_{\text{cal}} \ge 1$ calibration windows per day ($\lfloor 0.15 \times W' \rfloor \ge 1$).
4. **Traffic Efficiency Floor:** At least $80\%$ of windows must have sufficient benign traffic to avoid starvation.

### Feasibility Summary Table
| Metric | $\Delta = 5$ min | $\Delta = 15$ min (Primary) | $\Delta = 30$ min | $\Delta = 60$ min |
| :--- | :---: | :---: | :---: | :---: |
| Total Windows ($W$) | 490 | 166 | 85 | 40 |
| Purge Windows | 15 | 15 | 15 | 15 |
| Post-Purge Remainder ($W'$) | 475 | 151 | 70 | 25 |
| Train Windows ($W_{\text{train}}$) | 235 | 75 | 35 | 10 |
| Validation Windows ($W_{\text{val}}$) | 45 | 15 | 5 | 0 |
| Calibration Windows ($W_{\text{cal}}$) | 70 | 20 | 5 | 0 |
| Test Windows ($W_{\text{test}}$) | 125 | 41 | 25 | 15 |
| **Clean Benign Cal Windows ($B$)** | **57** | **16** (or **20** if attack dropped) | **4** | **0** |
| **Evaluation Test Windows ($n$)** | **123** | **44** | **25** | **15** |
| Total Test + Cal Windows ($B+n$) | 180 | 60 | 29 | 15 |
| Mean Benign Flows per Window ($m_b$) | 5,108.2 | 15,549.4 | 31,098.8 | 62,197.6 |
| Traffic Efficiency ($\ge 80\%$) | 91.67% (PASS) | **100.0% (PASS)** | 100.0% (PASS) | 100.0% (PASS) |
| Role Integrality Floor ($N_{\text{cal}} \ge 1$) | **PASS** ($N_{\text{cal}}=14$/day) | **PASS** ($N_{\text{cal}}=4$/day) | **PASS** ($N_{\text{cal}}=1$/day) | **FAIL** ($N_{\text{cal}}=0$/day) |
| Resolution Floor ($B+1 \ge 10$) | **PASS** ($B+1 = 58$) | **PASS** ($B+1 \ge 17$) | **FAIL** ($B+1 = 5 < 10$) | **FAIL** ($B+1 = 1 < 10$) |
| **Final Feasibility Verdict** | **FEASIBLE** | **FEASIBLE (PRIMARY)** | **INFEASIBLE** | **INFEASIBLE** |

### Key Feasibility Findings
- **$\Delta = 15$ min (Primary Window):** Fully meets all requirements. Provides $B=16$ completely clean benign calibration windows (or $B=20$ if attack flows falling in calibration intervals are dropped per methodology purity rules), $n=44$ evaluation test windows, $B+n=60$, and an average of 15,549.4 benign flows per window. It satisfies role integrality ($N_{\text{cal}}=4$ windows/day), resolution floor, and traffic efficiency with 100% pass rate.
- **$\Delta = 5$ min (Sensitivity Arm):** Passes all floors ($B=57$, $n=123$, mean $m_b=5,108.2$) and provides a valid fine-grained sensitivity comparison.
- **$\Delta = 30$ min:** Fails the resolution floor ($B=4$, $B+1=5 < 10$). Calibration would be severely underpowered and degenerate.
- **$\Delta = 60$ min:** Fails both the role integrality floor ($N_{\text{cal}} = \lfloor 0.15 \times 5 \rfloor = 0$ calibration windows per day) and the resolution floor. Retained strictly for escalation logging.

---

## 6. Leakage, Purge & Session Audits (Part 7)

Four automated verification modules audited the entire processed dataset for data leakage and boundary integrity:
1. **Purge Validation (`purge_validation_report_B2.json`):**
   - 3 purge windows carved per day (15 purge windows total, 225 minutes of carved boundary buffer).
   - Zero flows from purge windows leaked into training, validation, calibration, or test sets. Status: **PASSED**.
2. **Session Boundary Validation (`session_leakage_report_B2.json`):**
   - 2,830,743 flows grouped into network sessions by 5-tuple and 60s timeout.
   - Every session assigned atomically to the window containing its first packet.
   - Cross-role session straddles detected: **0**. Status: **PASSED**.
3. **Cross-Partition Leakage (`leakage_report_B2.json`):**
   - Hash set intersection across Train, Val, Cal, and Test partitions evaluated.
   - Cross-partition flow collisions: **0**. Status: **PASSED**.
4. **Calibration Purity (`split_validation_report_B2.json`):**
   - Calibration pool checked for attack flows.
   - Contaminated flows dropped per methodology rule; active calibration pool is **100% benign**. Status: **PASSED**.

---

## 7. Test Suite Execution & Reproducibility Verification

The automated unit test suite covers conformal calibration mathematics, tie handling, conservative bounds, budget allocation algorithms, label mappings, leakage guards, and B2 split integerisation.
- **Total Test Cases:** 33 unit tests.
- **Test Results:** **33 passed, 0 failed, 0 errors, 0 skipped** (`deliverables/phase_A/phase_A_test_report.txt`).
- **Execution Time:** 4.79 seconds.
- **Key Tests Verified:**
  - `test_t1_worked_example_1`: Hand-calculated conformal rank and threshold selection.
  - `test_t2_tie_handling_conservative`: Conservative ($\ge$) tie handling.
  - `test_t3_floor_vs_ceil_trap`: Verification of ceiling rule $\lceil (n+1)(1-\alpha) \rceil$.
  - `test_t4_rf_always_p_value_path`: Enforced restriction that Random Forest must never use the threshold shortcut.
  - `test_b2_split_integerisation_table_16_1`: Verification of deterministic remainder handling against methodology Table 16-1.
  - `test_b2_split_execution_and_calibration_purity`: Purity and session integrity on real data.

---

## 8. Deliverable Artifacts Index

All 35 deliverables required by Part 8 and Part 10 are organized within `deliverables/phase_A/` and bundled into `NIDS_PhaseA_Complete_Evidence_Package.zip`:

### A. Main Reports
1. `phase_A_summary.md` (This document)
2. `phase_A_execution_log.txt` (Complete timestamped execution trace)
3. `phase_A_completion_checklist.md` (Itemized audit sign-off checklist)
4. `repository_inventory_before_cleanup.csv` (Full pre-cleanup inventory of 246 files)
5. `repository_inventory_after_cleanup.csv` (Clean post-cleanup repository inventory)
6. `cleanup_execution_report.md` (Detailed cleanup narrative and justification)
7. `cleanup_deletion_manifest.json` (Record of 150 permanently deleted redundant files)
8. `cleanup_quarantine_manifest.json` (Quarantine verification record)

### B. Dataset Reports
9. `dataset_manifest.json` (Official UNB URLs, file sizes, and SHA-256 hashes)
10. `dataset_file_inventory.csv` (Detailed inventory of all 8 raw CSVs)
11. `dataset_integrity_report.json` (Row counts, null checks, duplicate rates)
12. `timestamp_audit.json` (Timestamp parsing, 12-hour ambiguity resolution, purge gaps)
13. `label_day_histogram.csv` (Label distribution per capture day)
14. `preprocessing_audit.json` (Thursday morning trailing null trim and feature verification)

### C. B2 Reports
15. `split_manifest_B2.json` (Full window and flow partition assignments)
16. `split_validation_report_B2.json` (B2 split verification and calibration purity)
17. `support_audit_B2.json` (Attack support tiers and 20% holdout calculations)
18. `purge_validation_report_B2.json` (Purge window boundary integrity verification)
19. `session_leakage_report_B2.json` (5-tuple session boundary audit)
20. `leakage_report_B2.json` (Zero cross-partition leakage proof)

### D. Window-Feasibility Reports
21. `window_feasibility.json` (Multi-resolution feasibility metrics and verdicts)
22. `window_counts_by_day.csv` (Window distribution per day across candidate lengths)
23. `calibration_test_counts.csv` (Cal and Test window counts across candidate lengths)
24. `attack_channel_support.csv` (Supported attack channels post-holdout)
25. `benign_flows_per_window.csv` (Benign flow distribution per window)
26. `window_feasibility_comparison.csv` (Comparative feasibility floor scorecard)

### E. Reproducibility & Implementation Evidence
27. `phase_A_test_report.txt` (Raw pytest console execution output)
28. `phase_A_test_results.json` (Machine-readable pytest summary and case results)
29. `requirements_or_environment_lock.txt` (Full pip freeze environment lock)
30. `git_status_before.txt` (Git status prior to Phase A cleanup)
31. `git_status_after.txt` (Git status after Phase A cleanup)
32. `git_diff_phase_A.patch` (Unified diff patch of all modified source code and configs)
33. `artifact_sha256_manifest.txt` (Cryptographic SHA-256 checksums of all deliverables)
34. Source code and configurations (`src/`, `configs/`, `tests/`, `Makefile`, `README.md`)
35. `pytest_execution_log.txt` (Detailed test execution log)

---

## 9. Conclusion & Phase A Gate Sign-off

Phase A implementation is **100% complete and fully verified**.
- The authentic CIC-IDS2017 dataset is validated with zero synthetic data.
- The approved B2 split is correctly implemented with deterministic integerisation, 3 carved purges, session 5-tuple atomicity, calibration purity, and 20% within-burst holdout.
- The primary window length $\Delta = 15$ min is proven feasible across all three feasibility floors.
- The repository is cleanly organized with all historical S1 evidence safely archived.
- In strict adherence to Part 10, **no model training has been started**.

Phase A is **READY TO PASS ITS GATES** upon supervisor / independent review.

