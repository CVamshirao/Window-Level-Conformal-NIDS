# BIGFLOW-NIDS — FINAL V2.2 PATCH & COHORT RECONCILIATION AUDIT

**Document ID:** `BIGFLOW-NIDS-REVISED-PURE-CSE-RECONCILIATION-V2.2`  
**Execution Timestamp:** 2026-11-04T18:18:00 UTC (Local: 2026-11-04T23:48:00+05:30)  
**Status:** METHODOLOGY FREEZE — STRICTLY ZERO MODEL TRAINING  
**Governing Standard:** `NIDS_Methodology_Final_v3.2.3` and Final Clarification Erratum  
**Preservation Status:** All prior reports (`V1.0`, `V2.0`, `V2.1`) and manifests remain intact. This document formalizes the final Version 2.2 resolution.

---

## 1. Resolution of Row Index 242,351 in Partition 49

### 1.1 Technical Verification and Ground-Truth Disposition
A physical audit of row `242,351` in `merged_part_49.parquet` confirms its ground-truth source identity:
- **Timestamp:** `2018-02-22 15:20:09.122 UTC` (`FLOW_START_MILLISECONDS = 1519312809122`).
- **Victim Host:** `IPV4_DST_ADDR = 172.31.67.50` (AWS victim server).
- **Target Port & Protocol:** Port `23` (Telnet), Protocol `6` (TCP).
- **External Client IP:** `IPV4_SRC_ADDR = 59.166.236.34`.
- **Classification:** `Label = 0` (Benign), `Attack = 'Benign'`.
- **Finding:** Row `242,351` is an authentic incoming benign flow to the AWS testbed during the Feb 22, 2018 capture. It was omitted from earlier preliminary drafts solely due to a broad string filter matching `59.166.` regardless of year.
- **Disposition Decision:** Row `242,351` is **formally INCLUDED** in the final pure CSE-CIC-IDS2018 cohort.

### 1.2 Window and B2 Role Assignment
Under chronological session-aware windowing:
- **Assigned Session:** Session `06` (Feb 22, 2018 capture day).
- **Assigned Window:** `session_06_W012` (Window index 231 of 486).
- **Assigned B2 Role:** **TRAIN** (since window index $231 < 243$).
- **Impact on Window Metrics:** Window `session_06_W012` total flows increments from $5,553$ to $5,554$ ($5,548$ benign, $6$ attack flows). Total window counts, session counts, and role boundaries remain unchanged.

---

## 2. Strict Cohort Accounting & Exact Reconciliation ($1,676,329$ Flows)

### 2.1 Reconciling 1,676,328 vs 1,676,329
- **Without Row 242,351 (Preliminary Heuristic):** $1,676,328$ flows.
- **With Row 242,351 (Strict Ground Truth):** **$1,676,329$ flows**.
- The discrepancy between the two counts is exactly **1 flow** (Partition 49, row `242,351`, Benign).

### 2.2 Selected Row Counts by Partition
Every selected row across Partitions 48, 49, and 50 is physically verified:

| Partition File | Total File Rows | Selected CSE Rows | Internal VPC (`172.31.*`) | External Infra (`0.0.0.0`, link-local) | Excluded Foreign Rows |
| :--- | :---: | :---: | :---: | :---: | :--- |
| [`merged_part_48.parquet`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_48.parquet) | 1,000,000 | **672,263** | 668,688 | 3,575 | 327,737 BoT-IoT (`192.168.100.*`) |
| [`merged_part_49.parquet`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_49.parquet) | 1,000,000 | **997,262** | 991,849 | 5,413 | 2,738 UNSW-NB15 (all year 2015) |
| [`merged_part_50.parquet`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_50.parquet) | 1,000,000 | **6,804** | 6,781 | 23 | 406 UNSW-NB15 in `[0, 7209]`; $992,790$ bulk NB15/ToN-IoT after row 7,209 |
| **Total Cohort** | — | **1,676,329** | **1,667,318** | **9,011** | Zero foreign records included ($100.0\%$ pure). |

$$672,263 + 997,262 + 6,804 = \mathbf{1,676,329 \text{ flows}}$$

### 2.3 Closed-Form B2 Disposition Ledger
Every single one of the 1,676,329 cohort flows has exactly one documented disposition across the 486 constructed 15-minute windows:

$$\text{Cohort Total} = \text{Train} + \text{Purge 1} + \text{Val} + \text{Purge 2} + \text{Cal}_{\text{Retained}} + \text{Cal}_{\text{Dropped}} + \text{Purge 3} + \text{Test} + \text{Excluded}$$

$$\mathbf{1,676,329} = 955,686 + 4,718 + 185,717 + 4,271 + 25,054 + 90,451 + 4,044 + 406,388 + 0$$

| B2 Experimental Role | 15m Windows | Clean Windows | Attack Windows | Total Flows | Benign Flows | Attack Flows | Disposition Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **TRAIN** (50.0%) | 243 | 176 | 67 | **955,686** | 772,203 | 183,483 | Incorporates row 242,351 in window `session_06_W012`. |
| **PURGE 1** | 1 | 0 | 1 | **4,718** | 4,712 | 6 | Quarantined 15m buffer. |
| **VALIDATION** (9.88%) | 48 | 36 | 12 | **185,717** | 185,647 | 70 | Hyperparameter tuning partition. |
| **PURGE 2** | 1 | 1 | 0 | **4,271** | 4,271 | 0 | Quarantined 15m buffer. |
| **CALIBRATION (Gross)** | 72 | 53 | 19 | **115,505** | 111,194 | 4,311 | Conformal calibration partition before D14 purge. |
| — *Cal Dropped (D14)* | 19 | 0 | 19 | *90,451* | *86,140* | *4,311* | Dropped per Decision D14 due to attack contamination. |
| — *Cal Retained ($B$)* | 53 | 53 | 0 | *25,054* | *25,054* | *0* | **Active calibration pool for non-conformity thresholding.** |
| **PURGE 3** | 1 | 0 | 1 | **4,044** | 3,980 | 64 | Quarantined 15m buffer. |
| **TEST** (24.69%) | 120 | 41 | 79 | **406,388** | 377,383 | 29,005 | Held-out evaluation pool. |
| **EXCLUDED / ORPHAN** | 0 | 0 | 0 | **0** | 0 | 0 | Zero orphan records. |
| **SUM TOTAL CHECK** | **486** | **307** | **179** | **1,676,329** | **1,459,390** | **216,939** | **Exact 100.0% arithmetic reconciliation.** |

---

## 3. Exact Class Breakdown Across All Roles

All 15 classes (1 Benign + 14 Attack categories) reconcile exactly from [`pure_cse_role_ledger_v2_2.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_role_ledger_v2_2.json):

| Class Name | TRAIN | PURGE 1 | VALIDATION | PURGE 2 | CAL (Gross) | PURGE 3 | TEST | TOTAL COHORT |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Benign** | 772,203 | 4,712 | 185,647 | 4,271 | 111,194 | 3,980 | 377,383 | **1,459,390** |
| **DDOS_attack-HOIC** | 85,797 | 0 | 0 | 0 | 0 | 0 | 0 | **85,797** |
| **FTP-BruteForce** | 32,136 | 0 | 0 | 0 | 0 | 0 | 0 | **32,136** |
| **DDoS_attacks-LOIC-HTTP** | 24,232 | 0 | 0 | 0 | 0 | 0 | 0 | **24,232** |
| **SSH-Bruteforce** | 15,544 | 0 | 0 | 0 | 0 | 0 | 0 | **15,544** |
| **DoS_attacks-SlowHTTPTest**| 8,772 | 0 | 0 | 0 | 0 | 0 | 0 | **8,772** |
| **DoS_attacks-Hulk** | 8,389 | 0 | 0 | 0 | 0 | 0 | 0 | **8,389** |
| **DoS_attacks-GoldenEye** | 5,211 | 0 | 0 | 0 | 0 | 0 | 0 | **5,211** |
| **DoS_attacks-Slowloris** | 2,976 | 0 | 0 | 0 | 0 | 0 | 0 | **2,976** |
| **DDOS_attack-LOIC-UDP** | 299 | 0 | 0 | 0 | 0 | 0 | 0 | **299** |
| **Brute_Force_-Web** | 72 | 2 | 46 | 0 | 0 | 0 | 0 | **120** |
| **Brute_Force_-XSS** | 35 | 3 | 18 | 0 | 0 | 0 | 0 | **56** |
| **SQL_Injection** | 20 | 1 | 6 | 0 | 0 | 0 | 0 | **27** |
| **Infilteration** | 0 | 0 | 0 | 0 | 4,311 | 64 | 11,551 | **15,926** |
| **Bot** | 0 | 0 | 0 | 0 | 0 | 0 | 17,454 | **17,454** |
| **TOTAL ATTACKS** | **183,483** | **6** | **70** | **0** | **4,311** | **64** | **29,005** | **216,939** |
| **TOTAL FLOWS** | **955,686** | **4,718** | **185,717** | **4,271** | **115,505** | **4,044** | **406,388** | **1,676,329** |

---

## 4. Precise Statistical Wording on Exchangeability and Conformal Validity

### 4.1 Covariate Traffic-Volume Shift vs Non-Conformity Score Exchangeability
To maintain strict statistical rigor, two distinct concepts must be separated:
1. **Empirically Observed Traffic-Volume Shift:**
   We have directly observed and quantified substantial longitudinal distribution shift in raw traffic volumes (e.g. median clean calibration volume of $5.0$ flows/window vs clean test median of $23.0$ flows/window, surging to $4,277.5$ benign flows during active workdays).
2. **Score-Level Exchangeability:**
   Conformal exchangeability pertains to the joint distributional invariance of non-conformity scores $\{S_1, \dots, S_B, S_{\text{test}}\}$. Because **no models have been trained** on this supplementary cohort, non-conformity scores have not been computed, and score exchangeability has **neither been directly evaluated nor conclusively disproved**.

### 4.2 Authoritative Scientific Position
- **Exchangeability Status:** Because of the marked longitudinal non-stationarity in baseline traffic volumes, diurnal patterns, and calendar-day attack staging, **exchangeability cannot be established or assumed a priori**.
- **Conformal Validity Status:** In the absence of established exchangeability, **finite-sample conformal validity ($\mathbb{P}(Y \in C(X)) \ge 1 - \alpha$) cannot currently be certified**. Any conformal prediction applied to this cohort functions strictly as an empirical heuristic threshold.
- **Characterization of Test Attacks:** `Bot` ($17,454$ flows) and `Infilteration` ($11,551$ flows) in the test partition must be described methodologically as **held-out attack categories** resulting from the calendar-day split, not automatically as real-world zero-day attacks.

---

## 5. Methodological Preservation: Primacy of CIC-IDS2017

1. **Confirmation of Primary Experiment:**  
   **`CIC-IDS2017` remains the authoritative PRIMARY experiment of the dissertation** under governing methodology `NIDS_Methodology_Final_v3.2.3`. All Phase A and Phase B CIC-IDS2017 results, models, and manifests are fully frozen, valid, and preserved without modification.
2. **Role of BigFlow-NIDS:**  
   BigFlow-NIDS / CSE-CIC-IDS2018 is designated strictly as an **empirical supplementary drift study**. It does not replace, invalidate, or alter the primary CIC-IDS2017 research conclusions.
3. **Training Hold Maintained:**  
   In accordance with research instructions, **strictly zero model training** has been executed.

---

## 6. Version 2.2 Manifest Inventory

All Version 2.2 manifests are verified and saved in [`deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/):
- [`pure_cse_summary_v2_2.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_summary_v2_2.json)
- [`pure_cse_role_ledger_v2_2.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_role_ledger_v2_2.json)
- [`pure_cse_windows_manifest_v2_2.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_windows_manifest_v2_2.json)
- [`pure_cse_clean_calibration_windows_v2_2.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_clean_calibration_windows_v2_2.json)
- Historical manifests preserved: `pure_cse_summary_v2_1.json`, `pure_cse_role_ledger_v2_1.json`, `part49_row_selection_manifest_v2_1.json`, `part50_row_selection_manifest_v2_1.json`, `pure_cse_drift_comparison_v2_1.json`, and all V2.0 / V1.0 files.

