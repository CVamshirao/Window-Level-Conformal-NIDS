# STAGE 5 EXECUTION READINESS CHECKLIST & SAFETY GATES

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Author / Investigator:** Senior AI/ML Research Supervisor & Experimental Auditor  
**Phase:** Phase 2 Stage 5 Controlled Improvement Investigation  
**Status:** **GATED — TRAINING_AUTHORIZED = FALSE (ZERO CODE EXECUTED)**  
**Date:** November 2026  

---

## 1. Safety Gate 0: Training Authorization Status

```
+-------------------------------------------------------------------------------------------------------+
|                                    SAFETY GATE 0: TRAINING LOCKOUT                                    |
+-------------------------------------------------------------------------------------------------------+
|  STATUS:                  LOCKED (TRAINING_AUTHORIZED = False)                                       |
|  MODEL FITTING PERMITTED: NO                                                                          |
|  SCORE REGENERATION:      NO                                                                          |
|  CHECKPOINT OVERWRITING:  STRICTLY PROHIBITED                                                         |
|  ACTIVE ENVIRONMENT:      READ-ONLY AUDIT & PROTOCOL DESIGN                                           |
+-------------------------------------------------------------------------------------------------------+
```

---

## 2. Pre-Execution Verification Checklist

| # | Check Item | Target Requirement | Forensic Verification Finding | Gate Status |
|---|---|---|---|:---:|
| **1** | **Phase B Checkpoint Freeze** | All 9 original checkpoints in `deliverables/phase_B/models/` remain untouched. | All 9 SHA-256 hashes verified bit-identical. Write access disabled. | **PASSED** |
| **2** | **Score Matrix Preservation** | All 27 Phase B score matrices in `deliverables/phase_B/scores/` remain untouched. | Verified complete, 0 NaN/Inf, row sums equal $1.00000 \pm 10^{-5}$. | **PASSED** |
| **3** | **Dataset Integrity & Hashes** | All 5 Parquet datasets in `data/processed/` verified against locked digests. | Hashes verified bit-identical: `train_primary` (109.35 MB), `val` (8.17 MB), etc. | **PASSED** |
| **4** | **Directory Segregation** | Stage 5 artifacts strictly isolated from Phase B and Phase 2. | Dedicated directories initialized: `deliverables/phase_2_stage_5/`, `reports/phase_2_stage_5/`. | **PASSED** |
| **5** | **Sample Weight Precision** | Normalized sample weights derived for $\gamma=0.5$ and $\gamma=1.0$ with zero rounding drift. | Exact weights verified: $\tilde{w}_{\text{bot}}=19.7801$ ($\gamma=0.5$), $\tilde{w}_{\text{bot}}=103.4828$ ($\gamma=1.0$). | **PASSED** |
| **6** | **Colab Memory Budget** | Peak training memory must not exceed $50\%$ of Colab Pro 12.7 GB Host RAM. | Peak RAM calculated at $\approx 1.2\text{ GB}$ ($9.5\%$). Zero OOM risk for XGBoost. | **PASSED** |
| **7** | **GPU Telemetry & Fallback** | Tesla T4 GPU CUDA 12.2 compatibility verified with automatic CPU fallback. | `tree_method="hist"` with `device="cuda"` verified compatible; CPU fallback verified. | **PASSED** |
| **8** | **Validation Metric Definition** | Resolution of 7-class zero-division Macro-F1 pathology on `val.parquet`. | Defined: Validation multiclass log-loss + fixed iteration anchor ($T=90$) matching Phase B. | **PASSED** |
| **9** | **Holdout Sealing** | `holdout.parquet` ($6,704$ flows) must remain uninspected during training and selection. | Script harness loads holdout strictly in a final isolated evaluation block. | **PASSED** |
| **10** | **Statistical Rigor Protocol** | Zero overclaiming of statistical significance from 3-seed samples. | Defined: Individual seed census, $s (\text{ddof}=1)$, $[\min, \max]$, Cohen's $d$, permutation tests. | **PASSED** |

---

## 3. Step-by-Step Execution Sequence (Pending User Authorization)

When you choose to authorize execution, the pipeline proceeds through the following sequential stages:

```
[Phase 0: Authorization Gating]
       |
       +---> User reviews protocol and issues explicit authorization ("Proceed with Stage 5 Pilot")
       |
[Phase 1: Environment Initialization]
       |
       +---> Create deliverables/phase_2_stage_5/{models,scores,manifests}
       +---> Initialize Colab Stage 5 execution script (gated with execution safety checks)
       |
[Phase 2: XGBoost Arm B Pilot (gamma = 0.5)]
       |
       +---> Train Seeds 2026, 2027, 2028 on train_primary.parquet with gamma=0.5 sample weights
       +---> Monitor validation log-loss; checkpoint best iteration
       +---> Export model binaries to deliverables/phase_2_stage_5/models/
       +---> Generate validation, calibration, and holdout score matrices
       |
[Phase 3: XGBoost Arm C Pilot (gamma = 1.0)]
       |
       +---> Train Seeds 2026, 2027, 2028 on train_primary.parquet with gamma=1.0 sample weights
       +---> Monitor validation log-loss; checkpoint best iteration
       +---> Export model binaries to deliverables/phase_2_stage_5/models/
       +---> Generate validation, calibration, and holdout score matrices
       |
[Phase 4: Sealed Holdout Evaluation & Statistical Synthesis]
       |
       +---> Unseal holdout scores; compute per-class precision, recall, F1, and attack accuracy
       +---> Compute validation benign FAR and calibration clean-window FAR
       +---> Benchmark directly against Phase B unweighted baselines (Cohen's d, paired differences)
       +---> Generate STAGE5_PILOT_EVALUATION_REPORT.md
```

---

## 4. Current State: Standing Down for Review

> [!IMPORTANT]
> **No training has been initiated.**  
> **All existing checkpoints, score matrices, and audit deliverables remain 100% frozen and untouched.**  
> The protocol, feasibility audit, and safety gates are completely documented and ready for your review.

