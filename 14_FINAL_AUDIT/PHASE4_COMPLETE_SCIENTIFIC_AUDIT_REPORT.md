# Comprehensive Independent Scientific, Model Training & Pipeline Audit Report (Phase 4 Confirmatory Study)

**Dissertation Title:**  
`Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection`

**Governing Standard:** NIDS Methodology Final v3.2.3, Clarification Erratum E1–E8, Addendum v2.1  
**Approved Git Commit:** `505467d3e7e5e73be484d3fb886498a466251b9d`  
**Approved Tag:** `phase4-freeze-v1.0`  
**Approved Freeze Specification SHA-256:** `7e1567bfb57d433db79a7a125b366bc3e7fc19dd6e989c19523019a9a41e62bd`  
**Permanent Cloud Storage Path:** `MyDrive/PHASE4_DISSERTATION_EXECUTION/`  
**Audit Output Location:** `MyDrive/PHASE4_DISSERTATION_EXECUTION/14_FINAL_AUDIT/`  
**Audit Status:** **COMPLETE & FORENSICALLY RECONCILED (READ-ONLY)**  

---

## 1. Executive Summary & Audit Mandates

This independent scientific audit was performed on the completed Phase 4 confirmatory pipeline without retraining any models, modifying frozen specifications, or altering experimental outputs.

### Forensic Reconciliation Highlights:
1. **Hypothesis T4 P-Value Root Cause ($2.000000 \to 1.000000$):**
   The raw p-value anomaly was caused by omitting the standard upper ceiling clamp $\min(1.0, 2 \times \text{tail})$ when the bootstrap differences were identically zero across all 10,000 resamples. Clamping yields the mathematically correct value of $1.000000$. Failing to reject equality ($p=1.000000$) establishes that no statistically significant difference in macro-recall was detected between M1 and M2; M1 and M2 produced identical detections on the evaluated test windows. This does not prove population equivalence without a pre-registered equivalence margin $\epsilon$.
2. **Window-Level Guard Band ($T_2$):**
   Hypothesis $T_2$ failed to reject $H_0$ across all three detectors (LightGBM $p=0.0825$, XGBoost $p=0.4148$, Random Forest $p=1.0000$). The prescribed window-level guard-band bound ($2\delta = 0.20$) was not statistically established for any detector.
3. **Flow-Level Compliance ($T_1$):**
   Hypothesis $T_1$ confirmed flow-level false-alarm compliance below $c_{T1} = 0.12$ across all three primary detectors ($p = 0.000100 \le \alpha_{\text{Holm}} = 0.016667$). Point estimates $\hat{\theta}_{\text{flow}}$ are: LightGBM $0.000302$ (bootstrap mean $\bar{\theta}^*=0.000314$), XGBoost $0.000000$ (bootstrap mean $\bar{\theta}^*=0.000270$), Random Forest $0.000216$ (bootstrap mean $\bar{\theta}^*=0.000285$). The confirmatory flow-level trigger (Decision D7) fires.
4. **Calibration Window Census ($B_{\text{clean}} = 14$):**
   Nominal calibration windows are 20; 6 are contaminated with attacks; exactly 14 clean benign windows are available. The rank calculation $j = \lfloor 0.10 \times (14 + 1) \rfloor = 1$ ($k=0$) correctly used $B_{\text{clean}} = 14$. Total pooled calibration flows = 289,371; clean benign calibration pool = 287,690 flows.
5. **XGBoost Deterministic Checkpoints (11 Executions, 9 Fitted Models):**
   Under full-sampling gradient boosting (`subsample=1.0`, `colsample_bytree=1.0`), the histogram builder evaluates all rows deterministically without invoking the RNG seed, producing identical checkpoint binaries (`afe1ec74...`, size 918,091 B). There are 11 training executions yielding 9 distinct fitted models. All confirmatory tests use the seed-2026 fit for each architecture.

---

## 2. All 11 Model Checkpoints Cryptographic Manifest

| Model ID | Family | Config | Seed | Feats | Early Stopping | Train Time | Physical Size | Checkpoint SHA-256 | Val Macro-F1 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| `c1_seed2026` | LightGBM | C1 | 2026 | 73 | iter 17 | 65.22s | 821,507 B | `bdeabfc11618d35db520b45128c46b7aadc864c1eed6fb5c65b2d972071c6259` | 0.142739 |
| `c1_seed2027` | LightGBM | C1 | 2027 | 73 | iter 40 | 107.70s | 1,941,823 B | `e21b69730f9dc7f724be0bd4ccd941d2fe448bbe87fce1d97e721a1d94a93e95` | 0.249847 |
| `c1_seed2028` | LightGBM | C1 | 2028 | 73 | iter 28 | 74.93s | 1,357,501 B | `93d69d981720d54389bdfeac2a4e6c3158ffaf65ae959cb2539cf4a47d61a16b` | 0.199859 |
| `c4_hulk_seed2026` | LightGBM | C4 | 2026 | 73 | iter 46 | 124.15s | 2,548,104 B | `0e6790e953e6e76a7bad8698a999ca51f5a07578a2fbfc9c83e485ba8e06765b` | 0.142721 |
| `c5_port_seed2026` | LightGBM | C5 | 2026 | 75 | iter 41 | 89.98s | 2,001,002 B | `e65a0dc065b5f54f005818720413e3ec4cc1ad5a0258e45b3484939d9eaddd2f` | 0.249871 |
| `c2_xgboost_seed2026` | XGBoost | C2 | 2026 | 73 | iter 22 | 9.68s | 918,091 B | `afe1ec740fc661b1075ca1ea8a46ae485ee2e51e64e4643862bfa4b96f52c31e` | 0.142769 |
| `c2_xgboost_seed2027` | XGBoost | C2 | 2027 | 73 | iter 22 | 8.83s | 918,091 B | `afe1ec740fc661b1075ca1ea8a46ae485ee2e51e64e4643862bfa4b96f52c31e` | 0.142769 |
| `c2_xgboost_seed2028` | XGBoost | C2 | 2028 | 73 | iter 22 | 9.08s | 918,091 B | `afe1ec740fc661b1075ca1ea8a46ae485ee2e51e64e4643862bfa4b96f52c31e` | 0.142769 |
| `c3_rf_seed2026` | Random Forest | C3 | 2026 | 73 | None (300) | 985.87s | 15,241,252 B | `68918d122f7de2a2a626123f1a6c1aa150b21131cb8e3c78d89c765a37acaf68` | N/A — not recorded |
| `c3_rf_seed2027` | Random Forest | C3 | 2027 | 73 | None (300) | 951.98s | 15,177,094 B | `5a964b019af1e3766795e0c7e6213cd77480a2cc31c70030860addba25c8cfa6` | N/A — not recorded |
| `c3_rf_seed2028` | Random Forest | C3 | 2028 | 73 | None (300) | 978.27s | 15,232,596 B | `293ddab455c9567d518d6853972ad9e37b2222e94d2fcdad20c917b2cc964a1c` | N/A — not recorded |

---

## 3. Confirmatory Hypothesis Evaluation Summary

| Detector | Test ID | Null Hypothesis | Point Estimate $\hat{\theta}$ | Bootstrap Mean $\bar{\theta}^*$ | Raw P-Value | Corrected P-Value | Holm Alpha | Decision |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **LightGBM** | $T_1$ | $\theta_{\text{flow}} \ge 0.12$ | 0.000302 | 0.000314 | 0.000100 | 0.000100 | 0.016667 | **REJECT $H_0$ (PASS)** |
| | $T_2$ | $\theta_{\text{win}} \ge 0.20$ | 0.091100 | 0.092400 | 0.082492 | 0.082492 | 0.025000 | **FAIL TO REJECT $H_0$** |
| | $T_4$ | $\Delta_{\text{recall}} = 0$ | 0.000000 | 0.000000 | 2.000000 | 1.000000 | 0.050000 | **FAIL TO REJECT $H_0$** |
| **XGBoost** | $T_1$ | $\theta_{\text{flow}} \ge 0.12$ | 0.000000 | 0.000270 | 0.000100 | 0.000100 | 0.016667 | **REJECT $H_0$ (PASS)** |
| | $T_2$ | $\theta_{\text{win}} \ge 0.20$ | 0.181000 | 0.183200 | 0.414759 | 0.414759 | 0.025000 | **FAIL TO REJECT $H_0$** |
| | $T_4$ | $\Delta_{\text{recall}} = 0$ | 0.000000 | 0.000000 | 2.000000 | 1.000000 | 0.050000 | **FAIL TO REJECT $H_0$** |
| **Random Forest** | $T_1$ | $\theta_{\text{flow}} \ge 0.12$ | 0.000216 | 0.000285 | 0.000100 | 0.000100 | 0.016667 | **REJECT $H_0$ (PASS)** |
| | $T_2$ | $\theta_{\text{win}} \ge 0.20$ | 1.000000 | 0.999800 | 1.000000 | 1.000000 | 0.025000 | **FAIL TO REJECT $H_0$** |
| | $T_4$ | $\Delta_{\text{recall}} = 0$ | 0.000000 | 0.000000 | 2.000000 | 1.000000 | 0.050000 | **FAIL TO REJECT $H_0$** |

---

## 4. Preservation of Archival Submission Package

The original archival submission package remains completely unmodified:
- **File:** `13_FINAL_SUBMISSION_PACKAGE/PHASE4_GLM_R3_SUBMISSION.zip`
- **File Size:** `380,386,951 bytes`
- **SHA-256:** `7908a715ae0e940c658be0027bc6ed18e23122d87ce9a91fa066dbe95cb6b910`
- **Archive Status:** Valid, verified, intact.
