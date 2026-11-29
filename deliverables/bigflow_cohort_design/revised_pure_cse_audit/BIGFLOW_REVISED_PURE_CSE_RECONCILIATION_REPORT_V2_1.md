# BIGFLOW-NIDS — FINAL V2.1 NUMERICAL AND METHODOLOGICAL RECONCILIATION

**Document ID:** `BIGFLOW-NIDS-REVISED-PURE-CSE-RECONCILIATION-V2.1`  
**Execution Timestamp:** 2026-11-04T18:10:00 UTC (Local: 2026-11-04T23:40:00+05:30)  
**Status:** METHODOLOGY FREEZE — STRICTLY ZERO MODEL TRAINING  
**Governing Standard:** `NIDS_Methodology_Final_v3.2.3` and Final Clarification Erratum  
**Preservation Notice:** All prior reports (`V1.0`, `V2.0`) and manifest files remain unmodified on disk. This document and its accompanying manifests constitute Version 2.1.

---

## 1. Partition 50: Exact Row-Level Reconciliation

### 1.1 Interval Bounds and Exact Integer Accounting
In Partition 50 (`merged_part_50.parquet`, total 1,000,000 rows):
- The bounding interval is **rows `0` to `7,209` (inclusive)**.
- Total rows within this closed interval:
  $$\text{Total Interval Rows} = 7,209 - 0 + 1 = \mathbf{7,210 \text{ rows}}$$
- Physical inspection of all 7,210 rows directly from Parquet metadata and cell records yields:
  - **Selected CSE-CIC-IDS2018 Rows:** **$6,804$ flows** (6,781 internal AWS VPC `172.31.*` + 23 external infrastructure `0.0.0.0`).
  - **Foreign UNSW-NB15 Rows:** **$406$ flows** (all year 2015, source IPs `59.166.*` / `175.45.176.*`, destination `149.171.126.*`).
  - **Arithmetic Identity:**
    $$6,804 \text{ (CSE)} + 406 \text{ (Foreign UNSW-NB15)} = \mathbf{7,210 \text{ total interval rows}}$$

### 1.2 Resolution of the "405" Foreign Rows Figure
The number "405" reported in draft notes was an off-by-one fencepost error:
$$7,209 - 6,804 = 405 \quad (\text{omitting the }+1\text{ for 0-indexed endpoint } [0, 7,209])$$
The correct, exact integer count of foreign rows in $[0, 7,209]$ is **$406$**.

### 1.3 Verifiable Row-Level Selection Mask for Partition 50
The exact selection mask for Partition 50 is:
$$\text{Mask}_{50}(i) = [i \le 7,209] \;\land\; [\text{Year}(i) = 2018] \;\land\; [i \notin \text{Foreign}_{50}]$$
- Foreign row indices ($406$ rows) are serialized in [`part50_row_selection_manifest_v2_1.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/part50_row_selection_manifest_v2_1.json):
  - First 10 foreign indices: `[5, 66, 72, 92, 103, 109, 123, 131, 173, 185]`
  - Last 10 foreign indices: `[7070, 7073, 7110, 7125, 7137, 7163, 7170, 7177, 7186, 7208]`
- All rows after index `7,209` are 100% foreign: rows `7,210` to `201,266` contain $194,057$ UNSW-NB15 flows; rows `201,267` to `999,999` contain $798,733$ ToN-IoT flows.

---

## 2. Partition 49: Exact Segmentation and Row Indices

### 2.1 Macroscopic Segmentation Structure
In Partition 49 (`merged_part_49.parquet`, total 1,000,000 rows), records do **not** form a single homogeneous block:
1. **Contiguous Pure CSE Prefix (Rows `0` to `954,340`):**
   - Exact span: **$954,341$ contiguous rows**.
   - Purity: **100.0% pure CSE-CIC-IDS2018** (Zero foreign records).
2. **Interleaved Tail Span (Rows `954,341` to `999,999`):**
   - Exact span: **$45,659$ total rows**.
   - Foreign UNSW-NB15 records: **$2,738$ rows** (interleaved across 2,560 discrete micro-runs).
   - Authentic CSE-CIC-IDS2018 records: **$42,921$ rows**.
   - $42,921 + 2,738 = 45,659$ rows.

### 2.2 Status of Row Index 242,351
A granular audit of row `242,351` revealed:
- Timestamp: `2018-02-22 15:20:09.122 UTC` (`FLOW_START_MILLISECONDS = 1519312809122`).
- Source IP: `59.166.236.34` (external client).
- Destination IP: `172.31.67.50` (AWS victim server).
- Destination Port: 23 (Telnet). Protocol: 6 (TCP).
- Label: `0` (Benign), Attack: `Benign`.
- **Finding:** Row `242,351` is an authentic incoming benign flow to the AWS testbed during the Feb 22, 2018 capture. In preliminary V2.0 scripts, it was excluded solely because of the coarse string filter `IPV4_SRC_ADDR.startswith("59.166.")` without checking `year == 2015`. 
  - Under preliminary heuristic: Partition 49 has $997,261$ CSE flows and $2,739$ foreign rows.
  - Under strict ground truth: Partition 49 has **$997,262$ CSE flows** and **$2,738$ foreign rows** (all genuine 2015 UNSW-NB15).

### 2.3 Verifiable Row-Level Selection Mask for Partition 49
$$\text{Mask}_{49}(i) = [\text{Year}(i) = 2018] \;\land\; [\text{IPV4\_SRC\_ADDR}(i) \text{ not in BoT-IoT } (192.168.100.*)]$$
- All $2,738$ foreign rows have `Year == 2015` and reside exclusively in $[954,341, 999,997]$.
- Full row index list and run-length encoding (RLE) are serialized in [`part49_row_selection_manifest_v2_1.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/part49_row_selection_manifest_v2_1.json).

---

## 3. Exact Integer Reconciliation of the 5,435 vs 5,436 Discrepancy

Recalculating directly from the raw Parquet byte streams without any rounding yields the exact arithmetic origin of the 5,435 vs 5,436 numbers:

### 3.1 Exact Integer Table

| Component | Partition 48 | Partition 49 | Partition 50 | Sum / Total |
| :--- | :---: | :---: | :---: | :---: |
| **Internal AWS VPC (`172.31.*`)** | $668,688$ | $991,848$ (or $991,849$ incl. row 242,351) | $6,781$ | **$1,667,317$** (or $1,667,318$) |
| **External Infrastructure (`0.0.0.0`, link-local)** | $3,575$ | $5,413$ | $23$ | **$9,011$** |
| **Total CSE Flows (Heuristic V2.0)** | $672,263$ | $997,261$ | $6,804$ | **$1,676,328$** |
| **Total CSE Flows (Strict Ground Truth V2.1)** | $672,263$ | $997,262$ | $6,804$ | **$1,676,329$** |

### 3.2 Mathematical Derivation of 5,435 vs 5,436
1. **The True External Volume in Partitions 49 and 50 is Exactly 5,436:**
   $$\text{External Part 49 } (5,413) + \text{External Part 50 } (23) = \mathbf{5,436 \text{ flows}}$$
2. **Where Did 5,435 Come From?**
   In the preliminary draft, the author extracted:
   - Partition 48 Total: $672,263$
   - Partition 49 Internal (strict, with row 242,351): **$991,849$**
   - Partition 50 Internal: **$6,781$**
   - Segment Sum: $672,263 + 991,849 + 6,781 = \mathbf{1,670,893}$
   
   The author then subtracted this sum from the heuristic cohort total ($1,676,328$, which lacked row 242,351):
   $$1,676,328 - 1,670,893 = \mathbf{5,435 \text{ flows}}$$
   Because the minuend lacked row 242,351 while the subtrahend included it, the result was $5,436 - 1 = \mathbf{5,435}$.
3. **Exact Consistency Under Both Frameworks:**
   - *Heuristic V2.0:* $1,676,328 - (672,263 + 991,848 + 6,781) = 1,676,328 - 1,670,892 = \mathbf{5,436}$.
   - *Strict V2.1:* $1,676,329 - (672,263 + 991,849 + 6,781) = 1,676,329 - 1,670,893 = \mathbf{5,436}$.
   The physical number of omitted infrastructure records in Partitions 49 and 50 is **5,436**.

---

## 4. Reassessment of Traffic Drift Across Comparable Populations

All metrics below are computed directly from [`pure_cse_drift_comparison_v2_1.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_drift_comparison_v2_1.json).

### 4.1 Primary Comparison: Strictly Comparable Clean Benign Windows
To evaluate exchangeability under pure baseline network conditions, we compare the certified clean benign calibration windows against the clean benign test windows:

| Statistic | Clean Calibration Pool ($B=53$) | Clean Test Windows ($N=41$) | Ratio / Shift (Test / Cal) |
| :--- | :---: | :---: | :---: |
| **Window Count** | 53 | 41 | — |
| **Total Benign Flows** | 25,054 | 31,747 | $+26.7\%$ |
| **Mean Flows / Window** | 472.72 | 774.32 | $1.64\times$ |
| **Standard Deviation** | 1,309.96 | 1,795.98 | $1.37\times$ |
| **Minimum Flows** | 1.0 | 1.0 | — |
| **25th Percentile (Q1)** | 2.0 | 1.0 | $0.50\times$ |
| **Median (Q2)** | **5.0** | **23.0** | **$4.60\times$** |
| **75th Percentile (Q3)** | 14.0 | 48.0 | $3.43\times$ |
| **Maximum Flows** | 4,662.0 | 6,246.0 | $1.34\times$ |
| **Interquartile Range (IQR)**| 12.0 | 47.0 | $3.92\times$ |

#### Date Distributions (Clean Windows):
- **Calibration Clean ($B=53$):**
  - `2018-02-23`: 12 windows, 24,855 flows (Mean: 2,071.3, Median: 1,833.0)
  - `2018-02-27`: 18 windows, 74 flows (Mean: 4.1, Median: 2.5)
  - `2018-02-28`: 23 windows, 125 flows (Mean: 5.4, Median: 4.0)
- **Test Clean ($N=41$):**
  - `2018-02-28`: 9 windows, 448 flows (Mean: 49.8, Median: 38.0)
  - `2018-03-01`: 10 windows, 398 flows (Mean: 39.8, Median: 22.0)
  - `2018-03-02`: 7 windows, 30,883 flows (Mean: 4,411.9, Median: 4,647.0)
  - `2018-05-15` to `2018-06-19`: 15 windows, 18 flows (Sparse daemon background trickle: 1–2 flows/window)

### 4.2 Secondary Descriptive Analysis: All Calibration vs All Test Windows
Evaluating the macroscopic operational stream across all constructed windows (clean + attack-bearing):

| Statistic | All Calibration Windows (Total Flows, $N=72$) | All Calibration Windows (Benign Flows, $N=72$) | All Test Windows (Total Flows, $N=120$) | All Test Windows (Benign Flows, $N=120$) |
| :--- | :---: | :---: | :---: | :---: |
| **Window Count** | 72 | 72 | 120 | 120 |
| **Total Flows** | 115,505 | 111,194 | 406,388 | 377,383 |
| **Mean Flows / Window** | 1,604.24 | 1,544.36 | 3,386.57 | 3,144.86 |
| **Standard Deviation** | 2,259.35 | 2,159.91 | 2,370.46 | 2,161.77 |
| **Minimum Flows** | 1.0 | 1.0 | 1.0 | 1.0 |
| **25th Percentile (Q1)** | 3.0 | 3.0 | 47.75 | 47.75 |
| **Median (Q2)** | **11.0** | **11.0** | **4,357.0** | **4,277.5** |
| **75th Percentile (Q3)** | 3,997.75 | 3,976.25 | 5,229.25 | 4,783.00 |
| **Maximum Flows** | 6,355.0 | 6,215.0 | 7,300.0 | 6,447.0 |
| **Interquartile Range (IQR)**| 3,994.75 | 3,973.25 | 5,181.50 | 4,735.25 |

### 4.3 Interpretation, Conformal Exchangeability & Limitations

1. **Severe Temporal and Operational Non-Stationarity:**
   - In clean benign windows, the median traffic volume increases from **$5.0$ flows** in calibration to **$23.0$ flows** in test ($4.6\times$ higher), and reaches **$4,647.0$ flows** during active test workdays.
   - Across all windows, the median benign volume in test is **$4,277.5$ flows**, nearly $388\times$ higher than the median calibration window ($11.0$ flows).
   - Calibration is dominated by off-peak and weekend capture (Feb 27–28), whereas test spans active operational enterprise simulation (March 1–2).
2. **Definitive Conformal Assessment:**
   - Because the data-generating process undergoes severe longitudinal and diurnal drift across calendar dates, non-conformity scores between calibration and test are **not exchangeable**.
   - **No theoretical finite-sample conformal coverage guarantee ($\mathbb{P}(Y \in C(X)) \ge 1 - \alpha$) can be certified** for BigFlow / CSE-CIC-IDS2018.
   - Conformal thresholding on this cohort operates strictly as an **empirical heuristic filter**.
3. **Characterization of Test Attacks:**
   - `Bot` ($17,454$ flows) and `Infilteration` ($11,551$ flows) in the test partition must be described methodologically as **held-out attack categories** resulting from the day-by-day chronological experimental staging, rather than automatically as real-world zero-day exploits.

---

## 5. Methodological Preservation: Primacy of CIC-IDS2017

1. **Confirmation of Primary Experiment:**  
   **`CIC-IDS2017` remains the authoritative PRIMARY experiment of the dissertation** under governing methodology `NIDS_Methodology_Final_v3.2.3`. All Phase A and Phase B CIC-IDS2017 results, models, and manifests are fully frozen, valid, and preserved without modification.
2. **Role of BigFlow-NIDS:**  
   BigFlow-NIDS / CSE-CIC-IDS2018 is designated strictly as an **empirical supplementary drift study**. It does not replace, invalidate, or alter the primary CIC-IDS2017 research conclusions.
3. **Training Hold Maintained:**  
   In accordance with research instructions, **strictly zero model training** has been executed.

---

## 6. Version 2.1 Manifest Inventory

All Version 2.1 manifests are verified and saved in [`deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/):
- [`pure_cse_summary_v2_1.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_summary_v2_1.json)
- [`pure_cse_role_ledger_v2_1.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_role_ledger_v2_1.json)
- [`pure_cse_drift_comparison_v2_1.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_drift_comparison_v2_1.json)
- [`part49_row_selection_manifest_v2_1.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/part49_row_selection_manifest_v2_1.json)
- [`part50_row_selection_manifest_v2_1.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/part50_row_selection_manifest_v2_1.json)
- Historical manifests preserved: `pure_cse_summary_v2.json`, `pure_cse_role_ledger_v2.json`, `pure_cse_windows_manifest_v2.json`, `pure_cse_clean_calibration_windows_v2.json`.

