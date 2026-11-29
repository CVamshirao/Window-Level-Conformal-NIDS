# Phase 4 — Final Documentation Changelog (GLM R3 Adjudication Corrections C1–C9)

**Dissertation Title:**  
`Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection`

**Governing Standard:** NIDS Methodology Final v3.2.3, Clarification Erratum E1–E8, Addendum v2.1  
**Adjudication Date:** 27 November 2026  
**Implementation Date:** 27 November 2026  

---

## Detailed Disposition of Corrections C1–C9

### C1: Correct Submission Archive Scope
- Preserved historical 41-file archive (PHASE4_GLM_R3_SUBMISSION.zip, 380,386,951 B) completely untouched, fulfilling GLM Adjudication Option B.
- Packaged separate modular score matrix archive (`PHASE4_SCORE_MATRICES.zip`, 38 Parquet files + 1 CSV manifest = 39 files, 205,372,364 B) fulfilling GLM Adjudication Option B.
- Updated corrected audit supplement (`PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip`) with all updated audit deliverables.
- Preserved historical original ZIP (`PHASE4_GLM_R3_SUBMISSION.zip`, 380,386,951 B, SHA-256: `7908a715...`) completely unmodified.

### C2: Hypothesis H4 Formulation and Wording
- Updated name: `Paired Macro-Recall Difference Detection (M1 vs M2)`.
- Updated mathematical form: `H0: Delta_macro_recall = 0 versus H1: Delta_macro_recall != 0`.
- Replaced text: Replaced "While detection recall is empirically invariant between calibration regimes" with "M1 and M2 produced identical detections on the evaluated test windows".
- Applied in: `PHASE4_FINAL_H1_H5_STATUS.csv`, `PHASE4_SCIENTIFIC_CONCLUSIONS_AUDIT.md`, `PHASE4_T4_INPUT_PROVENANCE.md`, and `PHASE4_FINAL_CORRECTED_SCIENTIFIC_REPORT.md`.

### C3: Calibration Thresholds Documentation
- Tabulated explicit thresholds across all six monitored channels for LightGBM, XGBoost, and Random Forest under both UNIFORM and SEVERITY_WEIGHTED (D9) schemes.
- Applied in: `PHASE4_CALIBRATION_AUDIT.csv` and `PHASE4_T4_INPUT_PROVENANCE.md`.

### C4: Checksum Corrections in Report Section 8
- Replaced all 5 stale checksum rows in Section 8 of `PHASE4_FINAL_CORRECTED_SCIENTIFIC_REPORT.md`.
- Populated all twelve rows with full 64-character SHA-256 hashes matching `PHASE4_FINAL_AUDIT_SHA256SUMS.txt`.

### C5: Model Audit Fields & Checkpoint Size
- Replaced the hard-coded `0.1428` across all rows of `PHASE4_MODEL_TRAINING_AUDIT.csv` with true per-model validation macro-F1 values from `model_training_manifest.csv`.
- Corrected XGBoost checkpoint size in `xgboost_checkpoint_audit.json` to 918,091 bytes (was 668,767 B).
- Explicitly documented uncorrected raw T4 p-value ($2.000000$) and corrected value ($1.000000$).

### C6: Statistical Labels & Metrics
- Differentiated point estimates ($\hat{\theta}_{\text{flow}}$) from bootstrap means ($ar{\theta}^*_{\text{flow}}$) across all three detectors in confirmatory test tables.
- Provided explicit definition of the macro-recall metric, test partition ($992,327$ flows, 44 windows), and handling of unmonitored attack traffic.

### C7: Descriptive Benchmarks H3 and H5
- Clarified that H3 (cross-day LODO transfer) and H5 (holdout recall price) are descriptive benchmark findings supported by execution logs rather than confirmatory hypothesis tests.

### C8: Frozen Methodology Documents & Hashes
- Created `PHASE4_FROZEN_METHODOLOGY_MANIFEST.md` documenting verified SHA-256 hashes of NIDS Methodology Final v3.2.3, Erratum E1–E8, Phase 4 Freeze Approval Report, and Freeze Template YAML.

### C9: Precision in Technical Wording
- Clarified calibration partition counts in `PHASE4_T4_INPUT_PROVENANCE.md` §3A: total pooled calibration flows = 289,371; clean benign calibration pool = 287,690 flows.
- Established terminology: 11 training executions yielding 9 distinct fitted models.
- Noted that confirmatory tests evaluate seed-2026 fits.
- Added Random Forest vote-fraction quantile convention note.
- Clarified: 20 distinct score evaluations conducted (11 test, 9 calibration); 2 sensitivity calibration matrices were never generated, with window size $\Delta$ applied during downstream aggregation.


---

## Detailed Disposition of GLM R3 Closure Corrections C10–C18

- **C10 (Scientific Report Checksum Table):** Refreshed Section 8 rows 01, 02, 05, and 09 against authoritative manifest hashes; eliminated stale checksums.
- **C11 (Submission Consistency Check):** Replaced obsolete consistency report with accurate 41-file historical archive census and Option B score-matrix packaging; purged 84-file claim.
- **C12 (Completion Report & Changelog):** Corrected evaluation count to 20 distinct evaluations (11 test, 9 calibration); purged 36,644 B supplement identities; updated changelog to Option B.
- **C13 (Audit CSV Inventory):** In `PHASE4_SCORE_MATRIX_AUDIT.csv`, marked absent sensitivity calibration matrices as `NOT GENERATED`. In `PHASE4_ARTIFACT_INTEGRITY_AUDIT.csv`, clarified that directories 02, 03, 05, and 13 are described by historical provenance but absent from the 41-file historical archive.
- **C14 (Rebuild Corrected Supplement):** Integrated updated reconciliation reports into `14_FINAL_AUDIT/`; rebuilt `PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip` containing all 25 files; verified 25/25 against manifest.
- **C15 (T4 Replicate Notation):** Standardized notation to `B = 10,000 bootstrap replicates, indexed b = 1, ..., 10,000`; removed erroneous `b = 4` reference.
- **C16 (Partition Counts):** Corrected holdout count to 52,918; documented validation convention ($77,436$ raw flows, $77,429$ valid monitored flows, excluding 7 unmonitored PortScan flows).
- **C17 (XGBoost Checkpoint and Score-Matrix Lineage):** Added explicit disclaimer regarding checkpoint byte-identity vs score-level divergence across seeds 2026–2028; clarified 11-column score re-serialization; replaced inaccurate "Direct match" claims.
- **C18 (Duplicate Manifests):** Documented that `PHASE4_FINAL_AUDIT_SHA256SUMS.txt` and `PHASE4_FINAL_DOCUMENTATION_SHA256SUMS.txt` are duplicate copies covering the same 23 documentation files.
