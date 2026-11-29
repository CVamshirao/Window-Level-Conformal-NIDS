# Google Colab Execution Guide: BigFlow-NIDS Option A Empirical Audit

**Target Cohort:** Option A (5,000,000 flows from `merged_part.47.parquet` to `merged_part.51.parquet`)  
**Official Mendeley URL:** `https://data.mendeley.com/datasets/nv729tbdgz/2`  
**Artifact Directory:** `deliverables/bigflow_cohort_design/colab_empirical_audit/`  
**Notebook File:** [`bigflow_option_a_empirical_audit.ipynb`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/colab_empirical_audit/bigflow_option_a_empirical_audit.ipynb)  
**Standalone Script:** [`audit_bigflow_colab.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/colab_empirical_audit/audit_bigflow_colab.py)  

---

## 1. Google Colab Environment Setup Steps (Zero Subscriptions Required)

1. Open Google Colab in your browser: `https://colab.research.google.com/`
2. Select **Upload** and upload `bigflow_option_a_empirical_audit.ipynb`.
3. In Colab menu, ensure the runtime is **Python 3 (CPU Free)**:
   - Go to: `Runtime -> Change runtime type -> Hardware accelerator: None (CPU)`
   - *Note: Free CPU runtime provides 2 Intel Xeon vCPUs, 12.67 GB RAM, and 107.7 GB ephemeral disk. Zero paid compute units or Colab Pro required.*

---

## 2. Execution Sequence Inside the Notebook

### Step 1: Execute Cell 1 & 2 (Hardware Discovery & Drive Mount)
- Run Cell 1 to detect vCPUs, RAM, and disk space.
- Run Cell 2 to mount your Google Drive at `/content/drive`.
  - Authorize Google access via the standard Colab authorization popup.
  - The script will automatically create the persistent project folder:
    `/content/drive/MyDrive/nids_bigflow_option_a/`
    with subdirectories `data/`, `audit_manifests/`, `logs/`, and `models/`.

### Step 2: Acquire Partitions 47 to 51
- **Option A (Automated):** Run Cell 4, which executes download commands from Mendeley Data directly into `/content/drive/MyDrive/nids_bigflow_option_a/data/`.
- **Option B (Manual Web Download):** If Mendeley Data requires manual browser download:
  1. Open `https://data.mendeley.com/datasets/nv729tbdgz/2`.
  2. Download files `merged_part.47.parquet`, `merged_part.48.parquet`, `merged_part.49.parquet`, `merged_part.50.parquet`, `merged_part.51.parquet`.
  3. Upload them into your Google Drive folder: `nids_bigflow_option_a/data/`.

### Step 3: Run Remaining Cells (Integrity, Provenance, Census, Windows & Gap Sensitivity)
- Run Cell 5 to compute the **genuine SHA-256 hashes** and inspect Parquet metadata (row counts, schema, compression).
- Run Cell 6 to verify source provenance (`[47,000,000, 51,999,999]`).
- Run Cell 7 to compute the exact class census via PyArrow batch streaming.
- Run Cell 8 to extract timestamps and inspect the empirical traffic profile and inter-day capture pauses.
- Run Cell 9 to execute **Capture-Session Gap Threshold Sensitivity Diagnostics**:
  - Evaluates session formation across three candidate inactivity boundaries: **30 minutes (1,800s)**, **60 minutes (3,600s)**, and **120 minutes (7,200s)**.
  - Constructs 15-minute windows for each threshold, counts clean benign and attack-bearing windows, and evaluates the M2 finite-sample floor $B \ge 9$.
  - Saves comparative metrics to `gap_sensitivity_manifest.json`.
- Run Cell 10 to inspect the primary baseline (60m inactivity threshold) window inventory and serialize `session_aware_windows_manifest.json` and `b2_role_allocation_manifest.json`.
- Run Cell 11 to export all structured JSON manifests and the comprehensive summary report `colab_empirical_summary.json` to `/content/drive/MyDrive/nids_bigflow_option_a/audit_manifests/`.

---

## 3. Reporting Results Back to Antigravity

After executing the notebook in Colab:
1. Download the generated `audit_manifests/` folder from your Google Drive (or copy output logs from Cells 5, 7, 8, 9, 10, 11).
2. Share the generated terminal output and manifest values in Antigravity chat:
   - Actual SHA-256 hashes for all 5 partitions.
   - Exact row counts and class distribution.
   - Gap sensitivity diagnostics across 30m, 60m, and 120m thresholds.
   - Verified session boundaries and clean calibration window count ($B$).
3. We will then perform the final frozen manifest update and begin the 9 primary model training runs under Decision D12 ($c_{T1} = 0.12$).
   - *Statistical Reminder:* In accordance with NIDS Methodology v3.2.3 Section 8, hypothesis T1 tests $H_0: \theta_{D2} \ge c_{T1} = 0.12$ vs. $H_1: \theta_{D2} < 0.12$. Rejecting $H_0$ certifies window-level budget compliance; failing to reject $H_0$ strictly denotes *insufficient confirmatory evidence to certify compliance* (it does not prove failure, nor does it prove that window-level calibration is necessary).

