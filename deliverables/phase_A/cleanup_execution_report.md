# Repository Cleanup Execution Report — NIDS Phase A

**Date:** 2026-11-01 13:28:54 UTC  
**Project:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Authoritative Methodology:** NIDS_Methodology_Final_v3.2.3.pdf with Erratum E1–E8  

---

## 1. Executive Summary

A careful, three-stage cleanup was executed across the existing repository in strict compliance with Part 2 guidelines:
- **No unrestrained deletion:** Every candidate file was individually verified against 3 independent criteria (Content/Identity, Dependency/Reference, Backup/Functional Verification).
- **Zero data loss:** All authentic CIC-IDS2017 raw flow data (`data/raw/*.csv` - 1.2 GB) and the official compressed archive (`data/GeneratedLabelledFlows.zip` - 283.8 MB) were preserved intact with zero modifications.
- **Historical S1 evidence preserved:** All 37 legacy S1 reports, split outputs, configs, and notebooks were safely moved to `archive/legacy_S1_historical_evidence/` and `archive/legacy_mock_fixtures/`.
- **Quarantine validation:** 150 redundant export duplicates (from previous GLM package export) and temporary caches were quarantined first to `cleanup_quarantine/`.
- **Functional test verification:** Running `pytest tests/ -v` on the active test suite completed with **31/31 passed (100% pass rate)** while candidates were in quarantine, confirming zero dependency on quarantined files.
- **Permanent deletion:** Only after test suite confirmation were the 150 confirmed redundant duplicates permanently deleted.

---

## 2. File Inventory Counts Before vs After Cleanup

| Category | Before Cleanup Count | After Cleanup Count | Action Taken |
|:---|:---:|:---:|:---|
| **KEEP** | 20 | 25 | Preserved intact (core datasets, manifests, inventory audit files) |
| **REUSE** | 21 | 21 | Preserved for active Phase A pipeline (preprocessing, audit, metrics) |
| **MODIFY** | 18 | 18 | Selected for B2 / v3.2.3 adaptation (B2 split, conformal onsets, M2 path) |
| **ARCHIVE** | 37 | 37 | Relocated to `archive/legacy_S1_historical_evidence/` and `archive/legacy_mock_fixtures/` |
| **SAFE_TO_DELETE** | 150 | 0 | Quarantined, verified via test suite, and permanently deleted |
| **REVIEW_REQUIRED** | 0 | 0 | Resolved; zero uncertain files |
| **TOTAL (non-venv)** | **246** | **101** | Repository reduced from 246 files to 101 clean, authoritative files |

---

## 3. Independent Verification Checks (Step 3)

For all 150 deleted candidate files:
1. **Check 1 — Content & Identity:** Verified that each file was a byte-for-byte duplicate of an existing primary file in `src/`, `tests/`, `configs/`, `logs/`, or a Python bytecode cache (`.pyc`).
2. **Check 2 — Dependency & Reference Check:** Automated codebase reference scan confirmed zero active imports or configuration references pointing to the candidate paths.
3. **Check 3 — Backup & Functional Verification:** Confirmed that primary versions exist in the repository or within `archive/legacy_S1_historical_evidence/NIDS_GLM_FINAL_REVIEW_PACKAGE.zip`. Files were staged in `cleanup_quarantine/` and the complete test suite passed with exit code 0 before deletion was finalized.

---

## 4. Key Preserved Assets

1. **Authentic UNB CIC-IDS2017 Dataset:**
   - Archive: `data/GeneratedLabelledFlows.zip` (283,876,488 bytes, MD5: `5ca3f8f69e3514950681615824149973`)
   - 8 Raw CSVs: `Monday-WorkingHours.pcap_ISCX.csv` through `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv` (1,203,105,382 bytes total, 3,119,345 raw rows)
2. **Historical S1 Evidence:**
   - Preserved in `archive/legacy_S1_historical_evidence/` (reports, validation logs, S1 scripts, S1 audit JSONs)
   - Mock CSVs isolated in `archive/legacy_mock_fixtures/` to prevent synthetic flow contamination
3. **Core Reusable Modules:**
   - Preprocessing, feature validation, label mapping, dataset download, dataset audit, and statistical test utilities in `src/` and `tests/`
