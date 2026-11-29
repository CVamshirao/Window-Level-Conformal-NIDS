# Actionable Items & Information Required From Vamshi

**Project Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Audit Date:** November 23, 2026  
**Auditor:** Antigravity Research Audit Agent  
**Audit Target:** Cross-Phase Provenance, Reproducibility, and Baseline Verification (Phase 2 & Phase 3)

---

## 1. Overview & Context

This document itemizes all external artifacts, Google Drive files, Colab notebooks, and procedural clarifications that are currently **inaccessible in the local workspace** (`C:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\`) or require explicit user confirmation for the final M.Tech dissertation submission.

Items are categorized by priority:
- **Priority 1 (Mandatory for Complete Local Archive / External Audit Defense)**
- **Priority 2 (Recommended for Codebase Completeness & Thesis Artifact Packaging)**
- **Priority 3 (Strategic Decisions for Phase 4 / Post-Baseline Engineering)**

---

## 2. Priority 1: Mandatory for External Reproducibility Defense

### Item 1.1: Final Phase 2 Combined Training Notebook (`.ipynb`)
- **Item Description:** `Phase2_Stage3_Combined_Training_Pipeline.ipynb` (the authoritative notebook that trained the approved 9-model ensemble on 3,146,331 flows across seeds 2026, 2027, 2028).
- **Current Status:** Located exclusively on Google Colab / Google Drive; NOT present in the local repository.
  - Colab URI: `https://colab.research.google.com/drive/1gjT5_ZNOBDowAdlIRZ4_SzMG-IIE2HLE`
  - Manifest Reference: `PHASE_2_COMBINED_MODEL_PARAMETER_MANIFEST.json`
- **Why It Is Needed:** The local folder contains `Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb`, which is an *intermediate development generation* (3,466,190 rows). An external examiner checking local `.ipynb` files will observe a discrepancy between the 3.46M row notebook and the 3.14M row final report unless the final notebook is physically placed in the repository.
- **Action Required From Vamshi:**
  1. Open Colab notebook `1gjT5_ZNOBDowAdlIRZ4_SzMG-IIE2HLE`.
  2. Click **File -> Download -> Download .ipynb**.
  3. Save the file directly to:  
     `c:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\notebooks\phase_2\Phase2_Stage3_Combined_Training_Pipeline.ipynb`

---

### Item 1.2: Clarification on Formal 2018 FAR Evaluation Standard
- **Item Description:** Target False Alarm Rate (FAR) specification for CSE-CIC-IDS2018 benign evaluation.
- **Current Status:**
  - `RESEARCH_PROTOCOL_SPECIFICATION.md` Table 3 specifies: $\text{FAR} \le 0.05\%$.
  - Section 5 text, hypothesis statements, and narrative summaries specify: $\text{FAR} \le 0.10\%$ (1 false alarm per 1,000 flows).
  - Measured Phase 3 Baseline V1 clean test FAR: **$0.1671\%$** (216 false alarms out of 129,266 benign flows).
- **Why It Is Needed:** Baseline V1 breached both thresholds ($0.1671\% > 0.10\% > 0.05\%$). In the dissertation, you must state which target was the primary binding hypothesis to maintain strict academic integrity.
- **Action Required From Vamshi:**
  - Confirm whether the formal target in your dissertation text should be documented as $\le 0.10\%$ (with Table 3 noted as an aspirational ultra-low target) or strictly $\le 0.05\%$.

---

## 3. Priority 2: Recommended for Local Model Packaging

### Item 2.1: Phase 2 Trained Model Binary Checkpoints (`.ubj`, `.pkl`)
- **Item Description:** Binary model files for the 9 Phase 2 combined classifiers:
  - LightGBM: `lgb_c1_s2026.ubj`, `lgb_c1_s2027.ubj`, `lgb_c1_s2028.ubj`
  - XGBoost: `xgb_c2_s2026.ubj`, `xgb_c2_s2027.ubj`, `xgb_c2_s2028.ubj`
  - Random Forest: `rf_c3_s2026.pkl`, `rf_c3_s2027.pkl`, `rf_c3_s2028.pkl`
- **Current Status:** Stored in Google Drive at `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/`. Their parameters and MD5/SHA hashes are recorded in `PHASE_2_COMBINED_MODEL_PARAMETER_MANIFEST.json`.
- **Why It Is Needed:** If an examiner requests live demonstration or re-scoring of Phase 2 models on local machines, the binary files will be needed. (For thesis documentation, the parameter manifest and evaluation score manifests are already sufficient).
- **Action Required From Vamshi:**
  - If local offline inference is required, copy the `models/` directory from Google Drive into `Dissertation_Project\models\phase_2_combined\`. Otherwise, approve leaving them archived on Google Drive as referenced in the manifest.

---

### Item 2.2: Archived Score Distributions for Visualizations
- **Item Description:** Raw cosine distance arrays (`.npy`) for Phase 3 evaluation partitions:
  - Clean test 2018 afternoon ($311,208$ scores)
  - Continuous benign stream 2017 ($702,570$ scores across 44 windows)
  - Stress Feb 20 ($576,191$ scores)
  - Stress Feb 21 ($687,742$ scores)
  - Holdout DoS-Hulk ($46,214$ scores)
- **Current Status:** Computed during Kaggle notebook execution of `phase-3-evaluation-notebook.ipynb`. Summary statistics, quantiles, and confusion matrices are captured in `PHASE_3_BASELINE_V1_CONFIRMATORY_REPORT.json`.
- **Why It Is Needed:** Needed if you plan to generate KDE density plots or ROC curves directly in Python for the dissertation figures.
- **Action Required From Vamshi:**
  - Confirm whether the summary quantiles (p10, p25, p50, p75, p90, p99) in the JSON report are sufficient for dissertation tables, or if the raw Kaggle `.npy` output files should be downloaded.

---

## 4. Priority 3: Strategic Decisions for Dissertation Methodology

### Item 3.1: Resolution of Open-World Generalization Failure Modes
- **Item Description:** Physical findings show:
  1. **February 21 HOIC & LOIC-UDP:** $0.0000\%$ detection rate ($0 / 687,742$ detected; all 687,742 misclassified below threshold as unflagged flows; scores tightly clustered at median $0.0075$ vs. $\tau^* = 0.1205$).
  2. **DoS-Hulk (CIC-IDS2017):** $0.4869\%$ detection rate ($225 / 46,214$ detected; median score $0.0381$ vs. $\tau^* = 0.1205$).
  3. **February 20 LOIC-HTTP:** $60.4287\%$ detection rate ($348,185 / 576,191$ detected).
  4. **Benign False Alarm Rate:** $0.1096\%$ (2017, with 45.45% window violations) and $0.1671\%$ (2018 clean test).
- **Context:** S-BTW-PCO Baseline V1 was frozen. The code matches the mathematical specification exactly; the poor performance is **not** an implementation bug, but an intrinsic inductive bias of training exclusively with benign push-loss without hard attack negative boundaries or multi-cluster centroids.
- **Action Required From Vamshi:**
  - In your dissertation narrative, frame Phase 3 Baseline V1 as an objective baseline establishing the exact limits of one-class / paired-consistency representation learning under domain shift, providing clear empirical motivation for future work (e.g., dual-encoder contrastive learning or multi-modal tail calibration).

---

## 5. Verification Checklist for Vamshi

| Check | Item | Location | Action |
|---|---|---|---|
| [ ] | Download Final Colab Notebook | Colab `1gjT5_ZNOBDowAdlIRZ4_SzMG-IIE2HLE` | Save to `notebooks/phase_2/` |
| [ ] | Clarify 2018 FAR target standard | Dissertation Section 3 / Table 3 | Confirm 0.10% vs 0.05% primary |
| [ ] | Approve Google Drive model archive | Google Drive `Dissertation_Phase2/deliverables/` | Keep remote vs download |
| [ ] | Accept Baseline V1 empirical findings | Audit Report & Results Table | Adopt honest scientific framing |
