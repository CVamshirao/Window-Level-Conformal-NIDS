# PHASE 2: FINAL STAGE 3 GO / NO-GO READINESS DECISION & AUDIT REPORT

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Phase:** Phase 2 — Multi-Dataset Development (CIC-IDS2017 + CSE-CIC-IDS2018)  
**Status:** Authoritative Pre-Colab Audit Gate Determination  
**Training Execution Gate:** **STRICTLY BLOCKED — ZERO RETRAINING EXECUTED PENDING USER APPROVAL**  
**Date of Decision:** November 2026  

---

## 1. Executive Gate Determination

```
+-------------------------------------------------------------------------------------------------------+
|                                    STAGE 3 GATE SUMMARY DETERMINATION                                 |
+-------------------------------------------------------------------------------------------------------+
| Gate Dimension                      | Status / Verification Evidence                                  |
+-------------------------------------+-----------------------------------------------------------------+
| Final Gate Determination            | CONDITIONAL GO — SPECIFICATION FULLY AUDITED & RECONCILED       |
| Hardware Execution Status           | ZERO TRAINING EXECUTED — STRICTLY FROZEN PENDING AUTHORIZATION  |
| Phase 1 Artifacts Integrity         | ZERO MODIFICATION — Models, scores, and manuscripts frozen      |
| Method M2 Configuration             | RESTORED: Severity weights (3/9, 1/9, 1/9, 1/9, 2/9, 1/9), lam=3|
| Method M2 Breakpoint Mathematics    | VERIFIED: Strict inequality I(v_i < Omega) unit tested on RF/ties|
| Early Stopping Engine               | CORRECTED: Validation Macro-F1 controls LGBM and XGB (p=50)     |
| XGBoost Metric Control              | ISOLATED: disable_default_eval_metric=1, mlogloss cannot stop   |
| Random Forest Architecture          | PRESERVED: 300 trees, max_depth=None, min_samples_leaf=1 (CPU) |
| 2018 Class Counts Reconciliation    | RESOLVED: Canonical 60% split yields 116,016, 6,594, 83,934 flows|
| Model-Fitting Training Corpus       | FULLY RECONCILED: Exactly 3,466,190 flows (430,355 attacks)     |
| Physical Candidate Ingestion Pool   | FULLY RECONCILED: Exactly 4,562,665 flows (1,096,475 excluded OW)|
| Numerical Score Precision           | STRENGTHENED: float32 features for fit, float64 for all scores  |
| Colab Hardware Acceleration Probes  | AUDITED: Pre-flight CUDA checks for LGBM & XGB, no silent switch|
| Random Forest Heap Profiling        | IDENTIFIED: 6.5 - 8.0 GB persistent heap, 12-15 GB peak RAM     |
| VRAM Leakage Clarification          | RETRACTED: Zero-leakage claims purged; explicit caching noted   |
| Evaluation Regimes (R1, R2, R3)     | PRESERVED: 5-min within-day R2; causal calendar ordering for '18|
+-------------------------------------------------------------------------------------------------------+
```

**Official Gate Determination: CONDITIONAL GO FOR SPECIFICATION.**  
All methodological, mathematical, algorithmic, and infrastructure requirements have been systematically reconciled against NIDS Methodology Final v3.2.3. In strict compliance with instructions, **no models have been trained or retrained**. We await your explicit authorization before launching Stage 3 execution.

---

## 2. Forensic Audit of All Corrections Applied

### Correction 1: Restoration of Governing Method M2 Severity Weights & Quantile Path
- **Discrepancy:** Previous draft configurations had introduced an equal-weight $w_c = 1.0$ parameterization that conflicted with Methodology v3.2.3 Section 11.
- **Correction Applied:** Formally restored the pre-registered severity weights:
  $$\boldsymbol{w} = \left(\frac{3}{9}, \frac{1}{9}, \frac{1}{9}, \frac{1}{9}, \frac{2}{9}, \frac{1}{9}\right)$$
  for Channel 1 (`FTP-BRUTE`, $w_1 = 3/9$), Channel 2 (`DOS-SLOWLORIS`, $w_2 = 1/9$), Channel 3 (`DOS-SLOWHTTPTEST`, $w_3 = 1/9$), Channel 4 (`DOS-GOLDENEYE`, $w_4 = 1/9$), Channel 5 (`WEB`, $w_5 = 2/9$), and Channel 6 (`BOT`, $w_6 = 1/9$).
- **Restoration of $\lambda_{\max} = 3.0$:** At $\lambda = 3.0$, the highest severity channel sweeps down to $1 - 3(1/3) = 0.0$, covering the complete valid empirical quantile support $[0, 1]$.
- **Verification Evidence:** Executed unit test suite `scripts/test_m2_severity_quantiles.py`. Verified that across continuous exponential distributions, massive ties at zero ($90\%$ zeros), and discrete Random Forest vote fractions ($k/300$), evaluating $\theta_c(\lambda)$ at $\lambda < \lambda^*$ guarantees $\theta_c(\lambda) \ge \Omega_{b,c}$ with zero false-alarm violations.

### Correction 2: Validation Macro-F1 Early Stopping for LightGBM and XGBoost
- **Discrepancy:** XGBoost was previously configured with `eval_metric='mlogloss'`, allowing logarithmic loss to govern early stopping rather than classification detection balance across minority attack classes.
- **Correction Applied:**
  - **LightGBM:** Configured custom evaluation metric `lgb_macro_f1_eval` with `metric='None'`, ensuring that early stopping (`stopping_rounds=50`) is strictly governed by 7-class validation Macro-F1.
  - **XGBoost:** Configured custom evaluation metric `xgb_macro_f1_eval` with `disable_default_eval_metric=1`, `maximize=True`, and `early_stopping_rounds=50`, completely preventing `mlogloss` from prematurely halting training.
  - **Random Forest:** Maintained strictly at 300 trees without early stopping.
- **Verification Evidence:** Executed unit test suite `scripts/test_early_stopping_macro_f1.py`. Proved that LightGBM stopped at round 25 with Macro-F1 $0.4741$ and XGBoost stopped at round 48 with Macro-F1 $0.5036$, both strictly driven by Macro-F1 maximization.

### Correction 3: Resolution of 2018 Monitored Attack Class-Count Discrepancies
- **Discrepancy:** Conflicting numbers had appeared between preliminary draft tables ($116,013$ for FTP-Brute, $6,591$ for Slowloris, $83,940$ for Slowhttptest) and the dataset ledger ($116,016$, $6,594$, $83,934$).
- **Forensic Investigation & Resolution:**
  - Total canonical raw flows in CSE-CIC-IDS2018:
    - FTP-BruteForce: Exactly $193,360$ flows.
    - DoS attacks-Slowloris: Exactly $10,990$ flows.
    - DoS attacks-SlowHTTPTest: Exactly $139,890$ flows.
  - Applying the authoritative $60\%$ chronological training split:
    - FTP-Brute: $193,360 \times 0.60 = \mathbf{116,016\text{ flows}}$ (the draft figure $116,013$ had an offset of $-3$).
    - DoS-Slowloris: $10,990 \times 0.60 = \mathbf{6,594\text{ flows}}$ (the draft figure $6,591$ had an offset of $-3$).
    - DoS-Slowhttptest: $139,890 \times 0.60 = \mathbf{83,934\text{ flows}}$ (the draft figure $83,940$ had an offset of $+6$).
  - Net Offset: $(-3) + (-3) + (+6) = \mathbf{0}$.
  - The total monitored training attack flows in 2018 is invariant at **$403,525\text{ flows}$**.
  - Combined with 2017 training attacks ($26,830$), the total monitored attack flows is exactly **$430,355\text{ flows}$**.
  - Combined with benign training flows ($3,035,835$), the total 7-class model-fitting corpus is exactly **$3,466,190\text{ flows}$**.
- **Verification Evidence:** Codified in `PHASE_2_FINAL_CLASS_CENSUS.csv`.

### Correction 4: Strengthening Score Precision (Float32 Features vs Float64 Scores)
- **Correction Applied:**
  - Feature matrices $X$ are stored in `float32` during model fitting to maintain memory guardbands ($\approx 1.01\text{ GB}$ RAM).
  - Posterior probability scores $\hat{P} \in [0, 1]^7$ are generated and stored in **`float64`** (53 bits of mantissa).
- **Technical Justification:** Double precision prevents truncation of small probability differences, eliminates artificial score ties near $0.0$ and $1.0$, preserves discrete Random Forest vote fractions ($k/300$), and ensures perfectly monotonic quantile order statistics across platforms.

### Correction 5: Colab Hardware Acceleration & Explicit Fallback Policy
- **Correction Applied:**
  - Cell 1 of the notebook executes active probes for CUDA support in LightGBM and XGBoost.
  - **No Silent Fallback Rule:** If GPU acceleration is unavailable, the pipeline records `HARDWARE_SWITCH_DETECTED = True` and writes the exception traceback to `PHASE_2_STAGE3_MODEL_MANIFEST.csv`, completely eliminating silent CPU execution.

### Correction 6: Memory Profiling and Retraction of Zero-Leakage Claims
- **Correction Applied:**
  - Retracted the unsupported claim of "guaranteed zero VRAM leakage". Documented that CUDA contexts retain virtual memory pools.
  - Documented that Random Forest with 300 unpruned trees requires $6.5\text{--}8.0\text{ GB}$ of persistent heap memory, reaching $12\text{--}15\text{ GB}$ during parallel fitting.
  - Established pre-fit memory assertions and chunked $100,000$-row score generation.

---

## 3. Authoritative Class Census for Model Fitting ($N = 3,466,190$)

The verified 7-class model-fitting dataset comprises:

| Class ID | Canonical Label | CIC-IDS2017 Flows | CSE-CIC-IDS2018 Flows | Combined Model-Fitting Flows | Relative Share |
|:---:|---|:---:|:---:|:---:|:---:|
| **0** | **BENIGN** | $1,035,835$ | $2,000,000$ | **$3,035,835$** | $87.5842\%$ |
| **1** | **FTP-BRUTE** | $6,351$ | $116,016$ | **$122,367$** | $3.5303\%$ |
| **2** | **DOS-SLOWLORIS** | $4,633$ | $6,594$ | **$11,227$** | $0.3239\%$ |
| **3** | **DOS-SLOWHTTPTEST** | $4,400$ | $83,934$ | **$88,334$** | $2.5484\%$ |
| **4** | **DOS-GOLDENEYE** | $8,235$ | $24,905$ | **$33,140$** | $0.9561\%$ |
| **5** | **WEB** | $1,744$ | $362$ | **$2,106$** | $0.0608\%$ |
| **6** | **BOT** | $1,467$ | $171,714$ | **$173,181$** | $4.9963\%$ |
| **Total** | **All 7 Classes** | **$1,062,665$** | **$2,403,525$** | **$3,466,190$** | **$100.0000\%$** |

*Note: The candidate extraction pool contains $4,562,665$ physical rows ($1,062,665$ from 2017 + $3,500,000$ from 2018). Exactly $1,096,475$ flows belong to open-world attack categories (DDoS-LOIC-HTTP, DDoS-HOIC, DDoS-LOIC-UDP, Infiltration, SSH-Brute) and are strictly excluded from model fitting.*

---

## 4. Ledger of Unresolved Issues & Operational Risks

```
+-------------------------------------------------------------------------------------------------------+
|                                    OPERATIONAL RISK & READINESS LEDGER                                |
+-------------------------------------------------------------------------------------------------------+
| Dimension           | Issue Description                       | Mitigation / Protocol                 |
+---------------------+-----------------------------------------+---------------------------------------+
| Colab RAM Limits    | Standard Colab instances (12.7 GB RAM)  | High-RAM instance (51 GB) is strongly|
|                     | have narrow headroom for Random Forest  | recommended. Aggressive gc.collect()  |
|                     | fitting (12-15 GB peak RAM).            | is enforced before calling .fit().    |
+---------------------+-----------------------------------------+---------------------------------------+
| GPU VRAM Context    | CUDA allocator may retain VRAM after    | Sequential seed training with gc calls;|
|                     | LightGBM/XGBoost completion.            | explicit memory logging before each fit.|
+---------------------+-----------------------------------------+---------------------------------------+
| Network Disconnect  | Long-running training in Colab could    | Checkpointed saving directly to Google|
|                     | disconnect ephemeral browser sessions.  | Drive after every single model fit.   |
+---------------------+-----------------------------------------+---------------------------------------+
| Execution Status    | Accidental automated model training.    | Protected by hard safety gate in Cell 6|
|                     |                                         | (TRAINING_AUTHORIZED = False).        |
+---------------------+-----------------------------------------+---------------------------------------+
```

---

## 5. Authoritative Gate Sign-Off

```
+-------------------------------------------------------------------------------------------------------+
|                                    FINAL EXECUTION GATE SIGN-OFF                                      |
+-------------------------------------------------------------------------------------------------------+
| Review Item                         | Sign-off Status                                                 |
+-------------------------------------+-----------------------------------------------------------------+
| Method M2 Severity Weights & Path   | APPROVED (w = (3/9, 1/9, 1/9, 1/9, 2/9, 1/9), lambda_max=3)     |
| Strict Breakpoint Quantile Math     | APPROVED (Verified by unit tests on RF votes & tied zeros)      |
| Macro-F1 Early Stopping Harness     | APPROVED (Verified in LightGBM and XGBoost; patience=50)        |
| 2018 Attack Counts Reconciliation   | APPROVED (116,016, 6,594, 83,934; total 3,466,190 fitting flows)|
| Float32 Features / Float64 Scores   | APPROVED (Implemented in notebook and score manifests)          |
| Colab Hardware Acceleration & Probe | APPROVED (Pre-flight probes, no silent fallback)                |
| Random Forest Memory Guardbands     | APPROVED (Heap analysis documented; memory checks enabled)      |
| Model Training Execution Status     | STRICTLY BLOCKED — ZERO TRAINING EXECUTED PENDING USER TRIGGER  |
+-------------------------------------+-----------------------------------------------------------------+
```

**STATUS: READY FOR STAGE 3 EXECUTION PENDING YOUR EXPLICIT AUTHORIZATION.**
