# STAGE 5 EXPERIMENTAL PROTOCOL: CONTROLLED CLASS-BALANCING & DATASET EXPANSION INVESTIGATION

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Author / Investigator:** Senior AI/ML Research Supervisor & Experimental Auditor  
**Phase:** Phase 2 Stage 5 Controlled Improvement Investigation  
**Status:** **PROPOSED PROTOCOL — PENDING SUPERVISOR AUTHORIZATION (READ-ONLY PREPARATION)**  
**Target Architecture:** XGBoost Priority Pilot (Hist Gradient Boosting) with Extension Paths to LightGBM and Random Forest  
**Date:** November 2026  

---

## 1. Research Hypothesis & Core Objectives

### 1.1 Problem Statement
The comprehensive dissertation audit established that the nine Phase B baseline models (`lightgbm_c1`, `xgboost_c2`, `random_forest_c3` across seeds 2026, 2027, 2028) suffer from near-zero Botnet intrusion detection under default discrete argmax:
- **Holdout Botnet Recall:** $1.91\% - 3.01\%$ ($7 - 11$ flows detected out of $366$).
- **Validation Botnet Recall:** $0.00\%$ ($0 / 70$) across 8 of 9 models (and $14.29\%$ on LightGBM Seed 2026).
- **Escape Rate:** Over $97\%$ of true Botnet flows are classified as **BENIGN** with $P(\text{BENIGN}) > 0.97$.

This failure is driven by an unweighted multiclass cross-entropy loss function operating under an extreme **$706.1 : 1$ prior class imbalance** ($1,035,835$ Benign vs. $1,467$ Bot flows in `train_primary.parquet`), combined with a distribution shift where holdout bot flows represent zero-payload probes.

### 1.2 Central Research Hypothesis
> **Hypothesis $H_1$:** Modifying the loss objective via controlled class-balanced sample weighting ($\gamma \in \{0.5, 1.0\}$) on the original CIC-IDS2017 corpus, OR expanding the training data to the combined 3.47M dual-corpus without weighting, will significantly elevate Botnet intrusion recall without collapsing benign false-alarm control below operational thresholds ($\text{FAR}_{\text{benign}} \le 0.10\%$).

### 1.3 Strict Factor Isolation (Non-Confounding Mandate)
To maintain academic rigor and causal attribution, **class weighting and dataset expansion must NEVER be applied simultaneously in the initial investigation**. Each intervention is tested in isolation against the frozen baseline.

---

## 2. Controlled Four-Arm Experimental Design

The experiment investigates four distinct, mutually isolated arms across three identical random seeds ($S \in \{2026, 2027, 2028\}$):

```
+-------------------------------------------------------------------------------------------------------+
|                                    PHASE 2 STAGE 5 EXPERIMENTAL ARMS                                  |
+-------------------------------------------------------------------------------------------------------+
|                                                                                                       |
|  [Arm A: Frozen Baseline]         CIC-IDS2017 Primary (N=1.06M)  | Unweighted (gamma=0.0)             |
|                                   Reference Baselines Frozen in deliverables/phase_B/models/          |
|                                                                                                       |
|  [Arm B: Mild Re-weighting]       CIC-IDS2017 Primary (N=1.06M)  | Square-Root Balancing (gamma=0.5)  |
|                                   Ratio w(BOT) / w(BENIGN) = 26.57x                                   |
|                                                                                                       |
|  [Arm C: Full Inverse Weighting]  CIC-IDS2017 Primary (N=1.06M)  | Exact Inverse Balancing (gamma=1.0)|
|                                   Ratio w(BOT) / w(BENIGN) = 706.09x                                  |
|                                                                                                       |
|  [Arm D: Data Expansion Pilot]    Combined Dual-Corpus (N=3.47M) | Unweighted (gamma=0.0)             |
|                                   Bot flows increase: 1,467 -> 173,181 (5.00% prior)                  |
|                                                                                                       |
+-------------------------------------------------------------------------------------------------------+
```

### Arm Specifications:

| Arm ID | Intervention Description | Training Corpus | Training Rows ($N$) | Loss Weighting Strategy | Weight Formula ($\gamma$) | Effective Bot:Benign Gradient Ratio |
|---|---|---|:---:|---|---|:---:|
| **Arm A** | **Frozen Reference Baseline** | `train_primary.parquet` | $1,062,665$ | Uniform / Unweighted | $w_k = 1.0$ ($\gamma = 0.0$) | **1.00×** (Standard prior penalty) |
| **Arm B** | **Mild Class Balancing** | `train_primary.parquet` | $1,062,665$ | Square-Root Inverse Frequency | $w_k \propto (N / (K \cdot N_k))^{0.5}$ | **26.57×** (Smooth regularization) |
| **Arm C** | **Full Inverse Balancing** | `train_primary.parquet` | $1,062,665$ | Classical Inverse Frequency | $w_k \propto N / (K \cdot N_k)$ | **706.09×** (Exact prior equalization) |
| **Arm D** | **Dual-Corpus Data Expansion** | `COMBINED_TRAIN_CORPUS` | $3,466,190$ | Uniform / Unweighted | $w_k = 1.0$ ($\gamma = 0.0$) | **17.5×** (Natural empirical frequency) |

---

## 3. Mathematical Formulation of Sample Weights

For Arm B and Arm C, sample weights are computed per class $k \in \{0, \dots, 6\}$ using the generalized smoothed class-balancing function:

$$w_k(\gamma) = \left( \frac{N}{K \cdot N_k} \right)^\gamma$$

To preserve the global optimization learning rate and prevent gradient explosion, weights are normalized such that the sum of sample weights equals the total number of training flows $N$:

$$\tilde{w}_k(\gamma) = w_k(\gamma) \times \frac{N}{\sum_{j=0}^{K-1} N_j \cdot w_j(\gamma)}$$

### Exact Empirical Weight Values for CIC-IDS2017 Primary Training ($N = 1,062,665, K = 7$):

| Class ID | Class Label | Sample Count ($N_k$) | Prior Probability | Normalized Weight $\tilde{w}_k$ ($\gamma = 0.5$) | Normalized Weight $\tilde{w}_k$ ($\gamma = 1.0$) |
|:---:|---|:---:|:---:|:---:|:---:|
| **0** | **BENIGN** | $1,035,835$ | $97.475\%$ | **0.7444** | **0.1466** |
| **1** | **FTP-BRUTE** | $6,351$ | $0.598\%$ | **9.5065** | **23.9032** |
| **2** | **DOS-SLOWLORIS** | $4,633$ | $0.436\%$ | **11.1304** | **32.7670** |
| **3** | **DOS-SLOWHTTPTEST** | $4,400$ | $0.414\%$ | **11.4213** | **34.5021** |
| **4** | **DOS-GOLDENEYE** | $8,235$ | $0.775\%$ | **8.3486** | **18.4346** |
| **5** | **WEB** | $1,744$ | $0.164\%$ | **18.1414** | **87.0466** |
| **6** | **BOT** | $1,467$ | $0.138\%$ | **19.7801** | **103.4828** |

In training, each sample $i \in \{1, \dots, N\}$ receives sample weight $s_i = \tilde{w}_{y_i}$.

---

## 4. Priority Pilot: XGBoost Model Configuration

Because XGBoost was conclusively established as the strongest and most stable baseline across all 9 Phase B runs ($81.66\%$ holdout accuracy, $s < 0.56\%$), Stage 5 executes the **initial pilot exclusively on XGBoost**.

### Frozen XGBoost Hyperparameter Specification:
- **Framework:** `xgboost.XGBClassifier`
- **Objective:** `multi:softprob` (`num_class=7`)
- **Tree Method:** `hist` (Histogram-optimized tree building)
- **Accelerator Target:** NVIDIA CUDA (`device="cuda"`) with automatic CPU fallback (`device="cpu"`)
- **Tree Depth (`max_depth`):** 8
- **Learning Rate (`learning_rate` / `eta`):** 0.1
- **Minimum Child Weight (`min_child_weight`):** 5
- **Subsample Ratio (`subsample`):** 0.8
- **Colsample By Tree (`colsample_bytree`):** 0.8
- **Maximum Estimators (`n_estimators`):** 1000
- **Random Seeds:** 2026, 2027, 2028
- **Sample Weight Injection:** Passed via `sample_weight` vector to `.fit(X_train, y_train, sample_weight=sample_weights)`

---

## 5. Experiment Count & Storage Isolation

### 5.1 Experiment Matrix
The initial pilot requires **6 new model training runs** (Arm B and Arm C across 3 seeds), with Arm D (3 runs) executed as a follow-up if authorized:
- **Arm B (XGBoost, $\gamma=0.5$):** 3 runs (Seeds 2026, 2027, 2028)
- **Arm C (XGBoost, $\gamma=1.0$):** 3 runs (Seeds 2026, 2027, 2028)
- *(Optional Arm D Pilot, unweighted 3.47M):* 3 runs (Seeds 2026, 2027, 2028)

Total priority pilot runs: **6 runs**.

### 5.2 Strict Directory & Artifact Isolation
All Stage 5 artifacts are segregated into distinct namespaces to prevent any contamination of Phase B baselines:
- **Model Checkpoints:** `deliverables/phase_2_stage_5/models/xgboost_arm{B,C,D}_seed_{2026,2027,2028}/model.json`
- **Run Manifests:** `deliverables/phase_2_stage_5/models/xgboost_arm{B,C,D}_seed_{2026,2027,2028}/run_manifest.json`
- **Score Matrices:** `deliverables/phase_2_stage_5/scores/xgboost_arm{B,C,D}_seed_{2026,2027,2028}_{val,cal,holdout}_scores.parquet`
- **Audit Reports:** `reports/phase_2_stage_5/`
- **Phase B Frozen Repository:** `deliverables/phase_B/` remains **100% READ-ONLY**. Zero files modified or overwritten.

