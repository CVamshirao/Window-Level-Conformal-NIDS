# PHASE 2: PRIMARY MULTI-DATASET EXPERIMENT DESIGN AND TRAINING ARCHITECTURE

**Project:** M.Tech Dissertation Research Project  
**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  
**Status:** Frozen Experimental Protocol for Stage 3 Training  
**Date:** November 2026  

---

## 1. Executive Summary & Design Governance

The core empirical objective of Phase 2 is developing an improved multi-dataset Network Intrusion Detection System that combines the traffic characteristics and threat campaigns of **Official UNB CIC-IDS2017** and **Official AWS CSE-CIC-IDS2018**.

To eliminate ambiguity before launching Stage 3 model training, this document formally specifies:
1. The **Primary Multi-Dataset Training Architecture** (**Option A: Pooled Multi-Dataset Training**, 9 primary runs trained from scratch).
2. The **Supplementary Dataset-Specific Ablation Matrix** (**Option B: Separate Baselines**, leveraging the 9 frozen Phase 1 models for 2017 and 9 supplementary models for 2018).
3. The exact flow counts, feature matrices, date boundaries, and file paths for Training, Validation, Calibration, and Test partitions.
4. The rigorous separation of certified in-domain evaluations from uncertified cross-dataset transfer stress-tests.

---

## 2. Primary Multi-Dataset Architecture: Option A vs. Option B

```
+-------------------------------------------------------------------------------------------------------+
|                                    STAGE 3 TRAINING DESIGN MATRIX                                     |
+-------------------------------------------------------------------------------------------------------+
| Dimension                | Option A (PRIMARY SPECIFICATION)        | Option B (ABLATION / BENCHMARK)  |
+--------------------------+-----------------------------------------+----------------------------------+
| Training Scope           | Unified Pooled Multi-Dataset Training   | Dataset-Specific Isolated Models |
| Total Primary Runs       | EXACTLY 9 PRIMARY RUNS                  | 18 RUNS (9 for 2017 + 9 for 2018)|
| Primary Training Set     | 2017 Train + 2018 Train (4,562,665 candidate / 3,466,190 fitting)| 2017 Train OR 2018 Train         |
| Algorithms (from scratch)| LightGBM, XGBoost, Random Forest        | LightGBM, XGBoost, Random Forest |
| Fixed PRNG Seeds         | 2026, 2027, 2028                        | 2026, 2027, 2028                 |
| Model Inputs             | Exactly 73 Common Features              | Exactly 73 Common Features       |
| Primary Cal / Test Scope | Evaluated across 3 distinct suites      | Evaluated intra-dataset only     |
+-------------------------------------------------------------------------------------------------------+
```

### 2.1 The Authoritative Primary Configuration: Option A (Pooled Training)
In accordance with the Phase 2 charter to build a robust combined NIDS, the **authoritative primary training suite comprises exactly 9 new training runs**:
- **Algorithm 1: LightGBM** (Seeds: 2026, 2027, 2028) $\to$ 3 Primary Models
- **Algorithm 2: XGBoost** (Seeds: 2026, 2027, 2028) $\to$ 3 Primary Models
- **Algorithm 3: Random Forest** (Seeds: 2026, 2027, 2028) $\to$ 3 Primary Models

All 9 primary models are trained from scratch on the **Unified Pooled Multi-Dataset Training Partition** ($\mathcal{D}_{\text{train}}^{\text{pooled}}$), combining the campus enterprise environment (CIC-IDS2017) with the AWS EC2 cloud VPC environment (CSE-CIC-IDS2018).

### 2.2 Role of Option B (Dataset-Specific Models)
To provide rigorous scientific comparison and isolate the empirical benefit of multi-dataset pooling:
1. **CIC-IDS2017 Isolated Baseline:** Provided by the **9 frozen primary Phase 1 models** (LightGBM, XGBoost, RF on seeds 2026, 2027, 2028), preserved unchanged in `models/` and `deliverables/phase_b/`.
2. **CSE-CIC-IDS2018 Isolated Baseline:** 9 supplementary models trained strictly on $\mathcal{D}_{\text{train}}^{2018}$ (scheduled as an ablation suite following primary model training).

---

## 3. Exact Partition Census and Data Flow Accounting

All models operate on the **73 common feature schema** codified in `PHASE_2_FINAL_FEATURE_SCHEMA.csv`, omitting `Source Port` and `Destination Port`.

```
+-------------------------------------------------------------------------------------------------------+
|                                    PHASE 2 PARTITION DATA FLOW LEDGER                                 |
+-------------------------------------------------------------------------------------------------------+
| Partition / Split Identifier    | Source Dataset(s)    | Benign Flows  | Monitored Attack | Total Flows |
+---------------------------------+----------------------+---------------+------------------+-------------+
| Train: 2017 Component           | CIC-IDS2017          | 1,035,835     | 1,467 (Bot)      | 1,037,302   |
| Train: 2018 Component           | CSE-CIC-IDS2018      | 2,000,000*    | 1,500,000        | 3,500,000   |
| **TOTAL PRIMARY TRAIN (Option A Candidate)**| **Combined 2017+2018**| **3,035,835** | **1,526,830**    | **4,562,665**|
| **TOTAL 7-CLASS MODEL-FITTING CORPUS**| **Combined 2017+2018**| **3,035,835** | **430,355**      | **3,466,190**|
+---------------------------------+----------------------+---------------+------------------+-------------+
| Val: 2017 Partition             | CIC-IDS2017          | 77,359        | 70 (Bot)         | 77,429      |
| Val: 2018 Partition             | CSE-CIC-IDS2018      | 300,000       | 52,243           | 352,243     |
| **Combined Validation Pool**     | **Combined 2017+2018**| **377,359**   | **52,313**       | **429,672** |
+---------------------------------+----------------------+---------------+------------------+-------------+
| Cal: 2017 Clean Pool (B = 14)   | CIC-IDS2017          | 287,690       | 0 (Pure Benign)  | 287,690     |
| Cal: 2018 Clean Pool (B = 53)   | CSE-CIC-IDS2018      | ~200,000      | 0 (Pure Benign)  | ~200,000    |
| **Combined Cal Pool (B = 67)**  | **Combined 2017+2018**| **~487,690**  | **0 (Pure Benign)**| **~487,690**|
+---------------------------------+----------------------+---------------+------------------+-------------+
| Test: 2017 Uncapped Partition   | CIC-IDS2017          | 702,570       | 289,757          | 992,327     |
| Test: 2018 Uncapped Partition   | CSE-CIC-IDS2018      | ~2,200,000    | ~300,000         | ~2,500,000  |
| **Combined Test Uncapped**      | **Combined 2017+2018**| **~2,902,570**| **~589,757**     | **~3,492,327**|
+-------------------------------------------------------------------------------------------------------+
*Note: 2018 benign training traffic is systematically downsampled from 13.48M to 2.00M flows using seed 2026.
 Calibration and Test partitions are strictly UNCAPPED (100% evaluated).
```

### 3.1 Training Partition Construction ($\mathcal{D}_{\text{train}}^{\text{pooled}}$)
- **CIC-IDS2017 Train Slice:** Spans Monday (all), Tuesday morning (FTP), Wednesday morning (DoS), Thursday morning (Web), and Friday morning early Botnet ($1,467$ flows). Total = $1,037,302$ flows.
- **CSE-CIC-IDS2018 Train Slice:** Spans the first 60% of single-day campaigns (14-Feb, 15-Feb, 16-Feb, 02-Mar) and full campaign Day A for multi-day attacks (20-Feb LOIC, 22-Feb Web, 28-Feb Infiltration). Benign traffic is sampled systematically across all 10 days to $2,000,000$ flows. Total = $3,500,000$ flows.
- **Total Unified Training Set:** Exactly **$4,562,665$ candidate flows** ($3,466,190$ seven-class model-fitting flows). Stale preliminary figure of $4,537,302$ is superseded.

### 3.2 Preprocessing and Imputation Scope
- Imputation medians for `Flow Bytes/s` and `Flow Packets/s` are fitted **strictly on $\mathcal{D}_{\text{train}}^{\text{pooled}}$**.
- The 99.9th percentile outlier clipping limits are computed **strictly on $\mathcal{D}_{\text{train}}^{\text{pooled}}$**.
- These fitted parameters are saved to `deliverables/phase_2/models/fitted_scaler_pooled.joblib` and applied frozen to all Validation, Calibration, and Test splits.

---

## 4. Evaluation and Calibration Suite Architecture

Each of the 9 primary pooled models is evaluated across **four distinct experimental evaluation suites**, providing complete visibility into in-domain performance, joint calibration, and cross-dataset robustness:

```
+-------------------------------------------------------------------------------------------------------+
|                                    EVALUATION SUITE EXECUTION MATRIX                                  |
+-------------------------------------------------------------------------------------------------------+
| Suite ID | Evaluation Suite Name          | Calibration Pool         | Test Evaluation Partition      |
+----------+--------------------------------+--------------------------+--------------------------------+
| Suite 1  | In-Domain CIC-IDS2017 (Cert.)  | 2017 Cal (B = 14)        | 2017 Test (44 windows, uncapped)|
| Suite 2  | In-Domain CSE-CIC-IDS2018 (Cert)| 2018 Cal (B = 53)        | 2018 Test (Held-out uncapped)  |
| Suite 3  | Combined Multi-Dataset Joint   | Combined Cal (B = 67)    | Combined Test (Uncapped)       |
| Suite 4  | Cross-Dataset Transfer (Stress)| 2017 Cal OR 2018 Cal     | Alternate Dataset Test         |
+-------------------------------------------------------------------------------------------------------+
```

### 4.1 Suite 1: In-Domain CIC-IDS2017 Evaluation (Certified Finite-Sample)
- **Calibration Data:** 2017 Clean Calibration Windows ($B = 14$ windows, $287,690$ benign flows).
- **Test Data:** 2017 Uncapped Test Partition ($44$ windows, $992,327$ total flows).
- **M1 Finite-Sample Resolution:** $\delta_c = 1/15 \approx 0.0667$; 6-channel union bound $\delta_{\text{joint}} \le 0.4000$.
- **M2 Joint-Path Guarantee:** Permitted breaches $j=1$; certifies $\delta_{\text{joint}} \le 1/15 \approx 0.0667 \le 0.10$ conditional on feasibility gate passing.

### 4.2 Suite 2: In-Domain CSE-CIC-IDS2018 Evaluation (Certified Finite-Sample)
- **Calibration Data:** 2018 Clean Calibration Windows ($B = 53$ windows, $\approx 200,000$ benign flows).
- **Test Data:** 2018 Uncapped Held-out Test Partition ($\approx 2,500,000$ total flows).
- **M1 Finite-Sample Resolution:** $\delta_c = 1/54 \approx 0.0185$; 6-channel union bound $\delta_{\text{joint}} \le 0.1111$.
- **M2 Joint-Path Guarantee:** Permitted breaches $j=5$; certifies $\delta_{\text{joint}} \le 5/54 \approx 0.0926 \le 0.10$.

### 4.3 Suite 3: Combined Multi-Dataset Evaluation
- **Calibration Data:** Combined clean windows from both datasets ($B = 14 + 53 = 67$ windows).
- **Test Data:** Pooled evaluation traces from both 2017 and 2018 test sets.
- **M1 Finite-Sample Resolution:** $\delta_c = 1/68 \approx 0.0147$; 6-channel union bound $\delta_{\text{joint}} \le 6/68 \approx \mathbf{0.0882} \le 0.10$.
- **Exchangeability Status:** Conditionally valid under intra-environment stratification; serves as the unified system evaluation benchmark.

### 4.4 Suite 4: Cross-Dataset Generalization Stress-Test (Uncertified)
- Evaluates models calibrated in one environment against traffic from the opposite environment:
  - 2017 Cal $\to$ 2018 Test
  - 2018 Cal $\to$ 2017 Test
- **Epistemic Classification:** **Strictly uncertified empirical stress-test**. Exchangeability is violated due to domain shift between university campus and AWS cloud networks.

---

## 5. Verification of Methodological Constraints

All Stage 3 model training activities strictly enforce the following frozen constraints:

1. **$K = 6$ Monitored Channels:** Classifiers train on $C = 7$ classes (`BENIGN`, `FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, `WEB`, `BOT`). Open-world categories (`Hulk`, `DDoS`, `PortScan`, `SSH`, `Infiltration`, `Heartbleed`) are omitted from training loss.
2. **Exactly 73 Features:** Features mapped strictly per `PHASE_2_FINAL_FEATURE_SCHEMA.csv`. `Source Port` and `Destination Port` omitted.
3. **From-Scratch Training:** Zero pretrained weights, foundation models, or external embeddings.
4. **Three Independent Seeds:** PRNG seeds 2026, 2027, 2028 fixed across all algorithms.
5. **No Modifications to Historical Artifacts:** Phase 1 models, scores, and reports remain frozen.
6. **Strict Threshold Decision Rule:** $S_{\text{test}} > \tau_c + 10^{-12}$.
7. **M2 Feasibility Gate:** Mandatory fallback to M1 if the validation path fails calibration compliance.

