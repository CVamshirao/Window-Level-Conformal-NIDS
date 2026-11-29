# PHASE 2: STAGE 3 TRAINING READINESS DECISION AND METHODOLOGY AUDIT SIGN-OFF

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Status:** Authoritative Stage 3 Readiness Decision  
**Training Gate:** **STRICTLY FROZEN — ZERO RETRAINING LAUNCHED PENDING EXPLICIT USER APPROVAL**  
**Date of Decision:** November 2026  

---

## 1. Formal Readiness Decision

```
+-------------------------------------------------------------------------------------------------------+
|                                    STAGE 3 GATE DECISION LEDGER                                       |
+-------------------------------------------------------------------------------------------------------+
| Decision Item                       | Status / Determination                                          |
+-------------------------------------+-----------------------------------------------------------------+
| Gate Recommendation                 | CONDITIONAL GO — SPECIFICATION COMPLETE & MATHEMATICALLY FROZEN |
| Operational Execution Status        | ZERO TRAINING LAUNCHED — STRICTLY FROZEN PENDING USER CONFIRM.  |
| Mathematical Rank Deficiencies      | FULLY RECONCILED AND TRANSPARENTLY BOUNDED                      |
| Upper-Tail Comparison & Tie Rule    | HARMONIZED TO STRICT INEQUALITY (S_test > tau + 10^-12)         |
| Exchangeability Epistemology        | FORMALLY ESTABLISHED AT 15-MINUTE WINDOW LEVEL                  |
| Primary Training Architecture       | OPTION A: UNIFIED POOLED TRAINING (9 PRIMARY RUNS FROM SCRATCH) |
| Historical Artifacts Preservation   | 100% PRESERVED AND UNMODIFIED (PHASE 1 ARTIFACTS FROZEN)        |
+-------------------------------------------------------------------------------------------------------+
```

**Official Gate Determination: CONDITIONAL GO FOR STAGE 3 SPECIFICATION.**  
The mathematical, methodological, and experimental foundations for Stage 3 multi-dataset training are 100% reconciled and frozen. In strict adherence to user instructions, **no model training has been launched**. Training remains on hold awaiting final user review and authorization of the four Phase 2 deliverables.

---

## 2. The Exact Primary Training Configuration

The primary Stage 3 experimental campaign will execute **Option A (Unified Pooled Multi-Dataset Training)**:

```
+-------------------------------------------------------------------------------------------------------+
|                                    PRIMARY STAGE 3 TRAINING SUITE                                     |
+-------------------------------------------------------------------------------------------------------+
| Model ID | Algorithm     | Fixed PRNG Seed | Training Scope                               | Target Features|
+----------+---------------+-----------------+----------------------------------------------+----------------+
| P2-LGB-1 | LightGBM      | 2026            | Unified Model-Fitting Train (3,466,190 flows)       | 73 Common Feat.|
| P2-LGB-2 | LightGBM      | 2027            | Unified Model-Fitting Train (3,466,190 flows)       | 73 Common Feat.|
| P2-LGB-3 | LightGBM      | 2028            | Unified Model-Fitting Train (3,466,190 flows)       | 73 Common Feat.|
| P2-XGB-1 | XGBoost       | 2026            | Unified Model-Fitting Train (3,466,190 flows)       | 73 Common Feat.|
| P2-XGB-2 | XGBoost       | 2027            | Unified Model-Fitting Train (3,466,190 flows)       | 73 Common Feat.|
| P2-XGB-3 | XGBoost       | 2028            | Unified Model-Fitting Train (3,466,190 flows)       | 73 Common Feat.|
| P2-RF-1  | Random Forest | 2026            | Unified Model-Fitting Train (3,466,190 flows)       | 73 Common Feat.|
| P2-RF-2  | Random Forest | 2027            | Unified Model-Fitting Train (3,466,190 flows)       | 73 Common Feat.|
| P2-RF-3  | Random Forest | 2028            | Unified Model-Fitting Train (3,466,190 flows)       | 73 Common Feat.|
+-------------------------------------------------------------------------------------------------------+
```

### 2.1 Training Details:
- **Algorithms:** LightGBM (`LGBMClassifier`), XGBoost (`XGBClassifier`), and Random Forest (`RandomForestClassifier`), all trained strictly from scratch without pretrained weights or embeddings.
- **Input Dimensions:** Exactly **73 common features** mapped via `PHASE_2_FINAL_FEATURE_SCHEMA.csv`. `Source Port` and `Destination Port` are strictly omitted.
- **Dataset Composition:** Unified Pooled Training Set ($\mathcal{D}_{\text{train}}^{\text{pooled}}$) combining:
  - CIC-IDS2017 Training Slice: $1,037,302$ flows ($1,035,835$ benign, $1,467$ Ares Botnet).
  - CSE-CIC-IDS2018 Training Slice: $3,500,000$ flows ($2,000,000$ systematic sample of benign, $1,500,000$ attack flows).
  - Total Physical Candidate Corpus: **$4,562,665$ physical network flows** ($3,466,190$ seven-class model-fitting flows).
- **Preprocessing:** Median imputation and 99.9th percentile outlier clipping fitted **strictly on $\mathcal{D}_{\text{train}}^{\text{pooled}}$** and applied frozen downstream.

---

## 3. Achievable M1 and M2 Guarantees & Finite-Sample Rank Limitations

Conformal rank resolution is constrained by calibration size $B$. For $K = 6$ monitored channels and primary nominal budget $\delta_{\text{joint}} = 0.10$:

```
+-------------------------------------------------------------------------------------------------------+
|                                    CONFORMAL CALIBRATION GUARANTEE AUDIT                              |
+-------------------------------------------------------------------------------------------------------+
| Calibration Pool         | Clean Windows (B) | M1 Per-Channel Bound | M1 Union Bound  | M2 Joint Bound|
+--------------------------+-------------------+----------------------+-----------------+---------------+
| CIC-IDS2017 Cal          | 14                | 1/15 = 0.0667 (6.67%)| 6/15 = 0.4000   | 1/15 = 0.0667 |
| CSE-CIC-IDS2018 Cal      | 53                | 1/54 = 0.0185 (1.85%)| 6/54 = 0.1111   | 5/54 = 0.0926 |
| Combined Cal Pool        | 67 (= 14 + 53)    | 1/68 = 0.0147 (1.47%)| 6/68 = 0.0882   | 6/68 = 0.0882 |
| Theoretical Requirement  | >= 59 clean win.  | <= 1/60 = 0.0167     | <= 0.1000       | <= 0.1000     |
+-------------------------------------------------------------------------------------------------------+
```

### 3.1 Transparent Declarations:
1. **CIC-IDS2017 ($B = 14$):**
   - **M1 (Union Bound):** Finite-sample resolution cannot certify $\delta_{\text{joint}} \le 0.10$. The tightest mathematically certified bound is $\delta_{\text{joint}} \le \mathbf{0.4000}$.
   - **M2 (Joint Path):** Because M2 evaluates a scalar joint path index without union-bound inflation, setting $j = 1$ certifies $\delta_{\text{joint}} \le \frac{1}{15} \approx \mathbf{0.0667} \le 0.10$. M2 is the primary mechanism achieving the nominal budget, conditional on the feasibility gate passing. If the gate fails, fallback to M1 (reporting 0.40) is mandatory.
2. **CSE-CIC-IDS2018 ($B = 53$):**
   - **M1 (Union Bound):** Certifies $\delta_{\text{joint}} \le \frac{6}{54} = \frac{1}{9} \approx \mathbf{0.1111}$ ($11.11\%$). Can reach certified $0.1000$ if expanded by 6 clean windows to $B = 59$.
   - **M2 (Joint Path):** Permitted breaches $j = 5 \implies \delta_{\text{joint}} \le \frac{5}{54} \approx \mathbf{0.0926} \le 0.10$.
3. **Upper-Tail Decision Rule:**
   - Formally locked to strict inequality:
     $$\text{Alarm if and only if } S_{\text{test}} > \tau_c + 10^{-12}$$
   - Weak inequality ($\ge$) on tied/zero-inflated scores causes catastrophic false alarms and is permanently deprecated.

---

## 4. Exchangeability Assumptions and Epistemic Boundaries

1. **Unit of Exchangeability:** The exchangeability unit is the **15-minute operational window $\mathcal{W}_b$**, NOT the individual flow. Flow-level exchangeability is demonstrably false due to TCP/UDP session autocorrelation.
2. **Necessary Conditions:** Permutation symmetry of window maximum vectors $\boldsymbol{M}_b$, absolute purity of calibration windows under Decision D14, stationarity of background traffic, and zero data leakage.
3. **Role of Diagnostics:** Autocorrelation (ACF), two-sample KS, and Mann-Kendall trend tests are executed. Passing diagnostics confirms **failure to detect gross violations**, but **does not prove exchangeability**.
4. **Behavior under Violation:** Coverage degrades gracefully by Total Variation distance $d_{\text{TV}}(P_{\text{cal}}, P_{\text{test}})$ (Barber et al., 2023).
5. **Cross-Dataset Boundary:** Conformal finite-sample guarantees apply **intra-dataset only**. Cross-dataset transfer across campus and AWS cloud networks violates exchangeability and is declared strictly as an **uncertified empirical generalization stress-test**.

---

## 5. Total Experiment Census: Primary vs. Supplementary Runs

```
+-------------------------------------------------------------------------------------------------------+
|                                    COMPLETE DISSERTATION MODEL ECOSYSTEM                              |
+-------------------------------------------------------------------------------------------------------+
| Experiment Suite                 | Algorithms & Seeds      | Model Count | Training Status            |
+----------------------------------+-------------------------+-------------+----------------------------+
| Phase 1 CIC-IDS2017 Primary      | 3 algos x 3 seeds (2026-8)| 9 models   | FROZEN HISTORICAL BASELINE |
| Phase 1 Sensitivity Runs         | LightGBM seeds 2029-30  | 2 models    | FROZEN HISTORICAL BASELINE |
| **Phase 2 Primary Runs (Opt. A)**| **3 algos x 3 seeds**   | **9 models**| **PENDING STAGE 3 APPROVAL**|
| Phase 2 CSE-2018 Baseline (Opt. B)| 3 algos x 3 seeds (2026-8)| 9 models   | Supplementary Ablation     |
+----------------------------------+-------------------------+-------------+----------------------------+
| **TOTAL ECOSYSTEM RUNS**         |                         | **29 models**| 11 Frozen, 9 Primary, 9 Abl.|
+-------------------------------------------------------------------------------------------------------+
```

---

## 6. Verification of Preserved Methodological Constraints

Every constraint imposed by NIDS Methodology Final v3.2.3 and user instructions has been verified:

| Constraint Number | Preserved Constraint Specification | Verification Result |
| :---: | :--- | :---: |
| **C1** | $K = 6$ monitored attack channels plus background benign ($C=7$ classes) | **PASS** |
| **C2** | Open-world attacks (Hulk, DDoS, PortScan, SSH, Infiltration, Heartbleed) omitted from training loss | **PASS** |
| **C3** | Exactly 73 common model features extracted by name | **PASS** |
| **C4** | Destination Port and Source Port strictly excluded from model inputs | **PASS** |
| **C5** | Training-only fitted median imputation and 99.9th percentile clipping | **PASS** |
| **C6** | Zero pretrained models, foundation weights, or external embeddings | **PASS** |
| **C7** | LightGBM, XGBoost, and Random Forest trained strictly from scratch | **PASS** |
| **C8** | Three fixed PRNG seeds: 2026, 2027, 2028 | **PASS** |
| **C9** | Existing 11 Phase 1 models, scores, and predictions 100% preserved | **PASS** |
| **C10** | BigFlow-NIDS V2.2 strictly excluded from model training | **PASS** |
| **C11** | Primary $\delta_{\text{joint}} = 0.10$; Sensitivity $\delta_{\text{joint}} = 0.05$ preserved | **PASS** |
| **C12** | M2 feasibility gate mandatory fallback to M1 enforced; failed gate never certified | **PASS** |
| **C13** | Cross-dataset conformal validity never asserted (uncertified stress-test only) | **PASS** |

---

## 7. Next Steps for Stage 3 Execution (Upon User Authorization)

Once the user approves this readiness package:
1. **Partition Generation (`scripts/build_phase_2_partitions.py`):**
   - Extract the 73 common features from 2017 and 2018 raw files.
   - Assemble `train_candidate_pool.parquet` ($4,562,665$ flows), `train_model_fitting.parquet` ($3,466,190$ flows), `val_pooled.parquet`, `cal_clean.parquet`, and uncapped test parquets.
   - Fit and freeze the training preprocessor (`fitted_scaler_pooled.joblib`).
2. **Model Training (`scripts/run_phase_2_training.py`):**
   - Train LightGBM, XGBoost, and Random Forest on seeds 2026, 2027, 2028 (9 primary runs).
   - Save artifacts to `deliverables/phase_2/models/`.
3. **Score Matrix Generation & Conformal Calibration (`scripts/run_phase_2_calibration.py`):**
   - Compute non-conformity scores across Validation, Calibration, and Test partitions.
   - Evaluate Layer D1, D2, D3, D4 (M1), and D5 (M2 with feasibility gate).
   - Generate confusion matrices, window violation ledgers, and empirical breach curves.

**STATUS: READY AND WAITING FOR USER AUTHORIZATION TO PROCEED.**

