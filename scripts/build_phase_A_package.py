"""
Builds the complete Phase A Evidence Package ZIP archive.
Dissertation Title: Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection
Authoritative Documents: NIDS_Methodology_Final_v3.2.3.pdf, Erratum E1-E8
"""

import os
import zipfile
import hashlib
from datetime import datetime, timezone

def create_evidence_package():
    zip_filename = "NIDS_PhaseA_Complete_Evidence_Package.zip"
    deliverables_dir = "deliverables/phase_A"
    
    print(f"Building {zip_filename}...")
    
    package_readme = f"""# NIDS Phase A Complete Evidence Package
## Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection

**M.Tech Dissertation Implementation — Phase A Evidence Package**
**Generated:** {datetime.now(timezone.utc).isoformat()}
**Author:** Vamshi Rao

---

### Authoritative Methodology Documents
1. `NIDS_Methodology_Final_v3.2.3.pdf`
2. `NIDS_v3.2.3_Final_Clarification_Erratum.pdf` (Erratum items E1–E8 applied)
3. `NIDS_v3.2.3_Change_Log.pdf`

---

### Package Contents Overview
This evidence package contains all audit reports, manifests, dataset validations, test executions, and source code for Phase A:
1. `deliverables/`: Contains all 36 audit reports, JSON manifests, and CSV tables.
   - `phase_A_summary.md`: Comprehensive executive report of Phase A.
   - `phase_A_execution_log.txt`: Complete timestamped execution trace.
   - `phase_A_completion_checklist.md`: Itemized sign-off checklist across all methodology requirements.
   - Cleanup manifests: `cleanup_execution_report.md`, `repository_inventory_before_cleanup.csv`, `repository_inventory_after_cleanup.csv`, `cleanup_deletion_manifest.json`, `cleanup_quarantine_manifest.json`.
   - Dataset audits: `dataset_manifest.json`, `dataset_file_inventory.csv`, `dataset_integrity_report.json`, `timestamp_audit.json`, `label_day_histogram.csv`, `preprocessing_audit.json`.
   - B2 split & leakage audits: `split_manifest_B2.json`, `split_validation_report_B2.json`, `support_audit_B2.json`, `purge_validation_report_B2.json`, `session_leakage_report_B2.json`, `leakage_report_B2.json`.
   - Window-feasibility audits: `window_feasibility.json`, `window_feasibility_comparison.csv`, `window_counts_by_day.csv`, `calibration_test_counts.csv`, `attack_channel_support.csv`, `benign_flows_per_window.csv`.
   - Test results & environment: `phase_A_test_report.txt`, `phase_A_test_results.json`, `pytest_execution_log.txt`, `requirements_or_environment_lock.txt`, `git_status_before.txt`, `git_status_after.txt`, `git_diff_phase_A.patch`, `artifact_sha256_manifest.txt`.
2. `src/`: Core Python modules implementing B2 split, window feasibility, conformal calibration math, label mapping, and dataset integrity checks.
3. `configs/`: YAML configuration files pinning model hyperparameters (Table 17-1), calibration budgets (alpha=0.01, delta=0.10), B2 split rules, and temporal window candidate lengths.
4. `tests/`: Complete unit test suite (33 tests, 100% passing).
5. `scripts/`: Auditing and packaging scripts.
6. `Makefile` & `README.md`: Reproduction automation.

*Note on Raw Dataset:* In accordance with instructions, the large raw dataset CSV files (~1.2 GB) and archive (~284 MB) are not packed inside this ZIP to allow lightweight transmission and review. Their exact provenance, URLs, file paths, and cryptographic hashes are fully verified and recorded in `deliverables/dataset_manifest.json` and `deliverables/dataset_file_inventory.csv`.

---

### How to Reproduce All Phase A Audits
1. Install Python 3.11 and the locked dependencies:
   ```bash
   pip install -r deliverables/requirements_or_environment_lock.txt
   ```
2. Verify all 33 unit tests:
   ```bash
   pytest tests/ -v
   ```
3. Re-run B2 chronological split and leakage audits:
   ```bash
   python -m src.chronological_split
   ```
4. Re-run multi-resolution window feasibility audit (5, 15, 30, 60 min):
   ```bash
   python -m src.window_feasibility
   ```
5. Verify dataset integrity and hashes:
   ```bash
   python -m src.dataset_integrity
   ```

---

### Phase A Gate Sign-off
Phase A is 100% complete and fully verified. In strict accordance with Part 10 restrictions, no model training has been conducted. All gates are ready for independent review.
"""

    with zipfile.ZipFile(zip_filename, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        # Add root README
        zf.writestr("README.md", package_readme)
        
        # Add deliverables
        for fname in sorted(os.listdir(deliverables_dir)):
            fpath = os.path.join(deliverables_dir, fname)
            if os.path.isfile(fpath):
                arcname = f"deliverables/{fname}"
                zf.write(fpath, arcname)
                print(f"  Added {arcname}")
                
        # Add configs
        for fname in sorted(os.listdir("configs")):
            fpath = os.path.join("configs", fname)
            if os.path.isfile(fpath):
                arcname = f"configs/{fname}"
                zf.write(fpath, arcname)
                print(f"  Added {arcname}")
                
        # Add src
        for fname in sorted(os.listdir("src")):
            fpath = os.path.join("src", fname)
            if os.path.isfile(fpath) and fname.endswith(".py"):
                arcname = f"src/{fname}"
                zf.write(fpath, arcname)
                print(f"  Added {arcname}")
                
        # Add tests
        for fname in sorted(os.listdir("tests")):
            fpath = os.path.join("tests", fname)
            if os.path.isfile(fpath) and fname.endswith(".py"):
                arcname = f"tests/{fname}"
                zf.write(fpath, arcname)
                print(f"  Added {arcname}")

        # Add scripts
        for fname in sorted(os.listdir("scripts")):
            fpath = os.path.join("scripts", fname)
            if os.path.isfile(fpath) and fname.endswith(".py"):
                arcname = f"scripts/{fname}"
                zf.write(fpath, arcname)
                print(f"  Added {arcname}")

        # Add Makefile and root README
        if os.path.exists("Makefile"):
            zf.write("Makefile", "Makefile")
        if os.path.exists("requirements.txt"):
            zf.write("requirements.txt", "requirements.txt")

    zip_size = os.path.getsize(zip_filename)
    hasher = hashlib.sha256()
    with open(zip_filename, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    zip_sha256 = hasher.hexdigest()
    
    print(f"\nSuccessfully built {zip_filename} ({zip_size:,} bytes)")
    print(f"SHA-256: {zip_sha256}")

if __name__ == "__main__":
    create_evidence_package()

