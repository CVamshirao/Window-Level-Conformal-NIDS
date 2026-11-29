# STAGE 5 DATASET, BOUNDARY ISOLATION, AND ANTI-LEAKAGE AUDIT

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Author / Investigator:** Senior AI/ML Research Supervisor & Experimental Auditor  
**Phase:** Phase 2 Stage 5 Controlled Improvement Investigation  
**Status:** **READ-ONLY DATASET INTEGRITY & PROTOCOL BOUNDARY SPECIFICATION**  
**Date:** November 2026  

---

## 1. Physical Dataset Inventory & Cryptographic Hashes

Every Parquet partition used in Stage 5 has been forensically verified directly from `data/processed/`. All files match their authoritative bit-identical states:

| Partition File | Physical Path | File Size | Monitored Rows | Monitored Class Distribution | Cryptographic SHA-256 Digest | Status |
|---|---|:---:|:---:|---|---|:---:|
| **`train_primary.parquet`** | `data/processed/train_primary.parquet` | $109.35\text{ MB}$ | $1,062,665$ | Benign: $1,035,835$, FTP: $6,351$, Slowloris: $4,633$, SlowHTTP: $4,400$, GoldenEye: $8,235$, Web: $1,744$, **Bot: 1,467** | `a4981b62a7fcb1bf078ab375446f5cf9080ca60794e8874cd546988a925731cc` | **LOCKED** |
| **`train_2018_primary.parquet`** | `data/processed/train_2018_primary.parquet` | $210.59\text{ MB}$ | $2,403,525$ | Benign: $2,000,000$, Bot: $171,714$, FTP: $116,016$, SlowHTTP: $83,934$, GoldenEye: $24,905$, Slowloris: $6,594$, Web: $362$ | `c90842eb68429437a60b671a6ba77787ce7437d0caa971c40c56f6f659f90d33` | **LOCKED** |
| **`val.parquet`** | `data/processed/val.parquet` | $8.17\text{ MB}$ | $77,429$ | **Benign: 77,359 (99.91%), Bot: 70 (0.090%)**. (7 PortScan quarantined) | `5f501ed63c45393d2290f8c6830c061cb250c013c22e1431b2f74b65fa52da70` | **SEALED** |
| **`cal.parquet`** | `data/processed/cal.parquet` | $29.80\text{ MB}$ | $287,695$ | **Benign: 287,690, Slowloris: 5**. (1,676 open-world quarantined; **14 clean windows = 204,453 pure benign flows**) | `5f920409b5e61d0341fe673c3c20497de23f3ee3d849e4517a4d73d9f35f4d0b` | **SEALED** |
| **`holdout.parquet`** | `data/processed/holdout.parquet` | $3.79\text{ MB}$ | $6,704$ | **Benign: 0 (0.0%)**, GoldenEye: $2,058$, FTP: $1,587$, Slowloris: $1,158$, SlowHTTP: $1,099$, Web: $436$, **Bot: 366 (5.46%)**. (46,214 DoS-Hulk quarantined) | `ec28b12ccfd7534bbae7e8d1c1609b06520a3ec60265855fe1b4e592a2356083` | **SEALED** |

---

## 2. Anti-Leakage Feature Guarantees & Schema Compliance

### 2.1 Permanent Exclusion of Network Identifiers
In strict adherence to Methodology v3.2.3, the canonical **73 flow features** exclude all transmission-layer sockets and host identifiers:
- `Source IP` / `src_ip`: Permanently Purged.
- `Destination IP` / `dst_ip`: Permanently Purged.
- `Source Port` / `src_port`: Permanently Purged.
- `Destination Port` / `dst_port`: Permanently Purged.
- `Timestamp` / `Flow ID`: Permanently Purged.

**Scientific Justification:**  
If destination port 80/443 or source port 21 were retained, tree ensembles trivially memorize fixed server sockets, attaining artificial 100% precision. Excising ports forces models to partition based purely on physical flow kinematics (packet length distributions, inter-arrival dynamics, TCP window sizes, subflow counts).

### 2.2 Temporal Purge Gaps & Cross-Day Isolation
- Training data is sourced strictly from Tuesday and Wednesday captures (July 4–5, 2017).
- Validation and Holdout data are sourced strictly from Thursday and Friday captures (July 6–7, 2017).
- A minimum **44,625-minute temporal buffer gap** separates training flow records from validation and holdout records.
- Zero 5-tuple overlap exists across any partition boundary.

---

## 3. Strict Functional Roles & Boundary Enforcement

To prevent methodological data leakage and academic overfitting, each partition is bound to a single immutable role:

```
+-------------------+      +-------------------+      +-------------------+      +-------------------+
|  TRAINING CORPUS  |      |    VALIDATION     |      |    CALIBRATION    |      |      HOLDOUT      |
|    (N=1.06M /     |      |    (N=77,429)     |      |    (N=204,453)    |      |     (N=6,704)     |
|      3.47M)       |      |                   |      |                   |      |                   |
+-------------------+      +-------------------+      +-------------------+      +-------------------+
          |                          |                          |                          |
          v                          v                          v                          v
  Gradient Updates &         Early Stopping &           Conformal False-Alarm      Unseen Final Test:
  Tree Construction Only     Iteration Selection        Risk Verification Only     Sealed Until After
                             (BENIGN + BOT Only)        (14 Clean Windows Only)    Model Completion
```

1. **Training Partition:** Used strictly for loss minimization, gradient updates, and tree leaf partitioning.
2. **Validation Partition:** Used strictly for model checkpointing and early-stopping monitoring. **Never used for sample weight derivation or threshold optimization.**
3. **Calibration Partition:** Reserved strictly for window-level empirical risk evaluation under Method M2.
4. **Holdout Partition:** **Sealed completely.** Evaluated strictly once per model run after training and calibration are frozen. Never used to adjust hyperparameters, re-tune weights, or select early-stopping iterations.

---

## 4. Deep Analysis: The Validation Partition Limitation

### 4.1 The Structural Deficiency of `val.parquet`
Forensic analysis confirms that `val.parquet` contains **ONLY TWO CLASSES**:
- Class 0 (BENIGN): $77,359$ flows ($99.910\%$)
- Class 6 (BOT): $70$ flows ($0.090\%$)
- Classes 1 (FTP-Brute), 2 (Slowloris), 3 (SlowHTTPTest), 4 (GoldenEye), 5 (Web): **0 flows (0.000%)**

### 4.2 Mathematical Pathology of Naive 7-Class Macro-F1 Early Stopping
If standard 7-class Macro-F1 is evaluated on `val.parquet`:
$$\text{Macro-F1}_7 = \frac{1}{7} \sum_{c=0}^6 \text{F1}_c$$
Because classes $1, 2, 3, 4, 5$ have zero support, their F1 scores are formally undefined and mapped to $0.0$ (`zero_division=0`). Consequently:
- Even if a model achieves perfect detection on Benign ($\text{F1}_0 = 1.0$) and Bot ($\text{F1}_6 = 1.0$), the maximum possible 7-class Macro-F1 is:
  $$\text{Macro-F1}_7^{\max} = \frac{1.0 + 0 + 0 + 0 + 0 + 0 + 1.0}{7} = \frac{2}{7} \approx 0.28571$$
- When Bot recall is 0, $\text{Macro-F1}_7 = \frac{1.0}{7} \approx 0.14286$.
- Furthermore, because classes 1–5 are entirely absent from validation, **early stopping driven by validation metrics provides ZERO feedback on whether Slowloris, SlowHTTPTest, or GoldenEye trees are converging or overfitting**.

### 4.3 Stage 5 Remediation: Statistically Justified Validation Procedures
To resolve this limitation without altering the frozen validation dataset, Stage 5 defines two permissible validation tracking policies:

#### Primary Policy: Multiclass Log-Loss (`eval_metric='mlogloss'`)
- Tracks validation cross-entropy on the monitored validation flows:
  $$\mathcal{L}_{\text{val}} = - \frac{1}{N_{\text{val}}} \sum_{i=1}^{N_{\text{val}}} \log P(Y = y_i \mid \boldsymbol{x}_i)$$
- Advantages: Smooth, continuous, penalized directly by confident misclassifications, and avoids zero-division anomalies.
- Early Stopping: `early_stopping_rounds = 50`, minimizing validation log-loss.

#### Secondary Policy: Preserved Iteration Budget (Fixed Epoch Anchor)
- In Phase B baseline runs, unweighted XGBoost converged at iterations **89, 93, 94** across the three seeds.
- If validation early stopping triggers prematurely due to minority Bot fluctuations, models will also be evaluated at a fixed budget of $T = 90$ boosting rounds to guarantee direct structural comparability with Phase B baselines.

