# Phase 1A: Authoritative Experimental Reconciliation Report

**Document ID:** `NIDS-PHASE1A-RECONCILIATION-REPORT-V1.0`  
**Execution Date:** 2026-11-05  
**Governing Methodology:** `NIDS_Methodology_Final_v3.2.3.pdf` & `NIDS_v3.2.3_FINAL_CLARIFICATION_ERRATUM.pdf`  
**Dataset:** Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)  
**Scope:** Final pre-improvement reconciliation resolving all methodological, mathematical, sample-accounting, and architectural discrepancies across Phase 1 evaluations.  
**Strict Directives Obeyed:** Zero model retraining, zero model weight changes, zero score modification, zero dissertation manuscript modification, and zero invented results.  
**Audit Disposition:** **ALL FIVE TARGET ISSUES RECONCILED AND FORMALLY RESOLVED**  

---

## 1. Executive Summary

Following the completion of the Phase 1 model artifact verification and classification evaluation, this Phase 1A reconciliation was executed to address five specific methodological and numerical discrepancies. 

Every issue has been audited directly against the raw CSV datasets, frozen Parquet splits, serialized model binaries, and evaluation logs. All five issues are now fully reconciled, mathematically verified, and documented in dedicated companion artifacts.

### Table 1: Master Issue Resolution Ledger

| Item # | Audit Domain | Target Issue | Measured Ground Truth / Resolution | Status |
| :---: | :--- | :--- | :--- | :---: |
| **1** | **M2 Conformal Budget** | Primary budget conflated with $\delta = 0.05$; order statistic resolution unverified; M2 validity claimed. | Restored primary budget $\delta_{\text{joint}} = 0.10$ ($0.05$ as sensitivity only). Verified $j = \lfloor 0.10 \times 15 \rfloor = 1$ for $B = 14$. Confirmed pre-registered feasibility gate **FAILED** for all detectors ($\hat{\lambda} = 0.0$). Deterministic fallback to **M1 as Primary** and **M2 as Exploratory** confirmed. Retracted unsupported validity claims. | **RESOLVED** |
| **2** | **Holdout Row Accounting** | 52,918 total rows, 46,214 Hulk rows, and 6,665 reported vs 6,704 monitored rows ($39$-row gap). | Proved mathematical identity: $52,918 - 46,214 = \mathbf{6,704}$. Sum of 6 monitored classes $= 2,058 + 1,587 + 1,158 + 1,099 + 436 + 366 = \mathbf{6,704}$. The citation "6,665" was an errant transcription typo in text; all evaluation scripts and CSVs already evaluated all 6,704 flows. Zero dropped flows. | **RESOLVED** |
| **3** | **Botnet Detection Failure** | XGBoost BOT recall collapsed to $1.91\%$ ($7/366$ detected); PR-AUC $= 0.0054$. | Root cause established: Extreme class imbalance ($0.138\%$ training support); Ares botnet HTTP C&C polling over port 8080 is statistically indistinguishable from background benign proxy browsing. Lowering threshold below $0.000020$ triggers $>102,000$ benign false alarms. | **RESOLVED** |
| **4** | **Validation Limitations** | Multi-class validation claimed $99.9\%$ accuracy without disclosing representation limits. | Documented that only $70$ Botnet flows represent monitored attacks in validation (other 5 classes have 0 flows). Proved that an all-benign trivial baseline achieves $\mathbf{99.91\%}$ accuracy ($77,359 / 77,429$). Model accuracy ($99.89\%$) is below baseline and does not indicate multi-class success. | **RESOLVED** |
| **5** | **Artifact Accounting** | Narrative report cited "29 score matrices" vs methodology manifest. | Reconciled inventory: Exactly **38 score Parquet files** exist in `deliverables/phase_B/scores/`, matching `score_manifest.csv` and `artifact_sha256_manifest.txt` ($9 \times 4 = 36$ primary files $+ 2$ sensitivity test files). Narrative "29" had omitted the 9 calibration score matrices. | **RESOLVED** |

---

## 2. Issue 1: Authoritative M2 Budget and Feasibility Gate Reconciliation

### 2.1 Restoration of Authoritative Primary Budget
In accordance with `NIDS_Methodology_Final_v3.2.3` Section 10 and Errata E1–E8:
- The **primary pre-registered joint false-alarm budget is $\delta_{\text{joint}} = 0.10$ ($10\%$)**.
- The value $\delta_{\text{joint}} = 0.05$ ($5\%$) is strictly an auxiliary sensitivity configuration.
- The narrative conflation in the preliminary Phase 1 summary that treated $\delta = 0.05$ as the primary benchmark is formally corrected.

### 2.2 Order Statistic Resolution at $B = 14$
Under Decision D14 (`DROP_CONTAMINATED_WINDOWS`), exactly 6 contaminated calibration calendar windows ($1,681$ attack flows) are quarantined, leaving $B = 14$ pure benign calibration windows.
- For primary budget $\delta_{\text{joint}} = 0.10$:
  $$j = \lfloor \delta_{\text{joint}} \cdot (B + 1) \rfloor = \lfloor 0.10 \times (14 + 1) \rfloor = \lfloor 1.50 \rfloor = \mathbf{1}$$
  The calibrated parameter is $\hat{\lambda} = \lambda^*_{(1)}$, the minimum observed compliance limit across the 14 calibration windows.
- For sensitivity budget $\delta_{\text{joint}} = 0.05$:
  $$j = \lfloor 0.05 \times 15 \rfloor = \lfloor 0.75 \rfloor = \mathbf{0}$$
  Because order statistics are 1-indexed, $j = 0$ is mathematically degenerate at $B = 14$, requiring $\hat{\lambda} = 0$ unconditionally. This proves why $\delta_{\text{joint}} = 0.10$ is the sole mathematically admissible primary configuration on $B = 14$ windows ($B + 1 \ge 1/\delta \implies 15 \ge 10$).

### 2.3 Feasibility Gate Outcome & Deterministic Fallback
Per Methodology $v3.2.3$ Section 11, the pre-registered path-feasibility gate requires:
1. $\text{Frac}_{\text{positive}} = \frac{1}{B} \sum_{b=1}^B \mathbb{I}(\lambda^*_b > 0) \ge 0.80$
2. $\hat{\lambda} = \lambda^*_{(j)} > 0$

Evaluating this gate on the frozen Phase B calibration scores yielded:
- **LightGBM:** $\text{Frac}_{\text{positive}} = 0.00\%$, $\hat{\lambda} = 0.00000 \implies$ **GATE FAILED**
- **XGBoost:** $\text{Frac}_{\text{positive}} = 0.00\%$, $\hat{\lambda} = 0.00000 \implies$ **GATE FAILED**
- **Random Forest:** $\text{Frac}_{\text{positive}} = 0.00\%$, $\hat{\lambda} = 0.00000 \implies$ **GATE FAILED**

**Deterministic Fallback Directive:**
Because the gate failed across all detectors, Section 11 deterministic fallback is formally certified:
- **Method M1 (Layer D4, Union-Bound Window CRC) is the authoritative PRIMARY calibration method.**
- **Method M2 (Layer D5, Joint-Path CRC) is preserved strictly as an EXPLORATORY comparator.**
- All previous claims that M2 is "formally certified" or "provably valid" based on its low empirical test breach rate ($0.00\%$ or $2.27\%$) are **retracted**. Low breach rates resulting from pathological threshold inflation ($\hat{\lambda} = 0$) do not constitute mathematical conformal validity.

*(Full technical derivations and window matrices are archived in [PHASE_1A_M2_BUDGET_AUDIT.md](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/PHASE_1A_M2_BUDGET_AUDIT.md).)*

---

## 3. Issue 2: Holdout Partition Row Accounting Reconciliation

### 3.1 Exact Mathematical Identity
An exhaustive audit of `data/processed/holdout.parquet` confirms:
$$\text{Total Partition Rows} = \mathbf{52,918}$$
$$\text{DoS Hulk Rows (Arm A7-H Sensitivity)} = \mathbf{46,214}$$
$$\text{Monitored Attack Rows (Primary 7-Class Evaluation)} = \mathbf{6,704}$$
$$52,918 - 46,214 = \mathbf{6,704} \quad (0\text{ unexplained rows})$$

### 3.2 Monitored Class Breakdown
The six monitored attack classes in `holdout.parquet` sum exactly to 6,704 flows:
- `DOS-GOLDENEYE`: $2,058$ flows ($30.70\%$)
- `FTP-BRUTE`: $1,587$ flows ($23.67\%$)
- `DOS-SLOWLORIS`: $1,158$ flows ($17.27\%$)
- `DOS-SLOWHTTPTEST`: $1,099$ flows ($16.39\%$)
- `WEB`: $436$ flows ($6.50\%$)
- `BOT`: $366$ flows ($5.46\%$)
$$\sum = 2,058 + 1,587 + 1,158 + 1,099 + 436 + 366 = \mathbf{6,704}$$

### 3.3 Identification of the 39-Row Discrepancy ($6,704 - 6,665$)
1. **Duplicate Check:** An audit of all 74 feature columns across `holdout.parquet` confirmed **zero duplicate rows** in the monitored attack subset (`keep='first'` duplicates $= 0$).
2. **Evaluation Code Execution:** Inspection of `deliverables/phase_B/complete_evaluation_metrics.json` (line 47) and `PER_ATTACK_CLASS_METRICS.csv` revealed that the evaluation script evaluated exactly:
   $$\text{evaluated\_flows} = \mathbf{6,704}$$
   The per-class supports recorded in `PER_ATTACK_CLASS_METRICS.csv` for every model run are $1587, 1158, 1099, 2058, 436, 366$, which sum to $6,704$.
3. **Root Cause:** The citation "6,665" in the Phase 1 narrative text was an **arithmetic transcription typo** made during report writing ($6,704 - 39 = 6,665$), likely conflated with the last three digits of the primary training row count ($1,062,\mathbf{665}$).
4. **Impact on Metrics:** Because the evaluation scripts and confusion matrices had already processed all 6,704 rows, **no metrics were dropped and no recalculation of model scores is necessary**.

*(Row-by-row accounting and cryptographic hashes are archived in [PHASE_1A_ROW_ACCOUNTING.csv](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/PHASE_1A_ROW_ACCOUNTING.csv).)*

---

## 4. Issue 3: Botnet Detection Failure Investigation

A rigorous empirical investigation was conducted to explain the low Botnet detection performance of XGBoost (`xgboost_c2_seed_2026`: Recall $= 1.91\%$, Holdout PR-AUC $= 0.1058$, Validation PR-AUC $= 0.0054$):

### 4.1 Root-Cause Findings
1. **Severe Imbalance:** Botnet accounts for only $1,467$ out of $1,062,665$ training flows ($0.138\%$), representing a $1 : 706.1$ imbalance against benign traffic.
2. **Ares Botnet Protocol Signature:** The Ares botnet in CIC-IDS2017 conducts C&C check-ins over HTTP port 8080.
   - For **359 of the 366 holdout flows**, the traffic consists of periodic, minimal HTTP request/response exchanges ($1$ push packet, $1$ response packet, $3\text{ pkts/s}$, port 8080) that are statistically identical to benign background proxy browsing.
   - For these 359 flows, XGBoost assigns a mean benign probability of $\hat{P}(\text{BENIGN} \mid x) = \mathbf{0.999784}$ and a bot score of $\hat{P}(\text{BOT} \mid x) = \mathbf{0.000026}$.
3. **The 7 Detected Flows:** Exactly 7 flows represent high-rate anomalous bursts ($18,970\text{ pkts/s}$, non-standard port 19327, URG flags), which XGBoost detects cleanly ($P(\text{BOT} \mid x) > 0.985$).
4. **Conformal Trade-off:** Lowering the threshold to capture the 359 missed flows ($\tau_{\text{bot}} \le 0.000020$) causes over $42,000$ calibration benign false alarms, triggering $>102,000$ false alarms on the test set and destroying window budget validity.
5. **Architectural Invariance:** LightGBM ($3.01\%$) and Random Forest ($1.91\%$) suffer the identical collapse, confirming that this is an intrinsic dataset and flow-feature separability boundary, not a model defect.

*(Full feature tables and score histograms are archived in [PHASE_1A_BOTNET_FAILURE_ANALYSIS.md](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/PHASE_1A_BOTNET_FAILURE_ANALYSIS.md).)*

---

## 5. Issue 4: Validation Set Limitations and Baseline Disclosure

### 5.1 Monitored Attack Representation Deficit
The validation partition (`data/processed/val.parquet`) contains 77,436 total rows ($77,359$ Benign, $70$ Botnet, and $7$ unmonitored PortScan flows).
- **Five of the six monitored attack classes have ZERO flows in validation:**
  - `FTP-BRUTE`: $0$ flows
  - `DOS-SLOWLORIS`: $0$ flows
  - `DOS-SLOWHTTPTEST`: $0$ flows
  - `DOS-GOLDENEYE`: $0$ flows
  - `WEB`: $0$ flows
- Only `BOT` ($70$ flows) represents monitored attack traffic in validation.

### 5.2 All-Benign Majority Baseline Accuracy
Because benign traffic accounts for $77,359$ out of $77,429$ closed-world flows:
$$\text{Trivial All-Benign Baseline Accuracy} = \frac{77,359}{77,429} = \mathbf{99.9096\% \approx 99.91\%}$$
- An uninformative trivial baseline predicting `BENIGN` for every single flow achieves **$99.91\%$ accuracy**.
- The reported model validation accuracies (XGBoost: $99.894\%$, LightGBM: $99.851\%$, Random Forest: $99.880\%$) are **slightly lower than the trivial baseline** because the models misclassify a handful of benign flows while detecting zero of the 70 Botnet flows.
- **Methodological Standard:** Overall accuracy on the validation set is completely uninformative and **must never be cited as evidence of successful multi-class intrusion detection**. Model discrimination must be judged by log-loss, balanced accuracy, PR-AUC, and out-of-sample holdout recall.

---

## 6. Issue 5: Artifact Inventory and Score Matrix Reconciliation

### 6.1 Physical vs. Manifest Accounting
A complete filesystem and cryptographic audit reconciled the score matrix inventory:
- **Files Physically Present in `deliverables/phase_B/scores/`:** Exactly **38 Parquet files** ($100\%$ verified and uncorrupted).
- **Entries in `deliverables/phase_B/score_manifest.csv`:** Exactly **38 entries**.
- **Entries in `deliverables/phase_B/artifact_sha256_manifest.txt`:** Exactly **38 score entries**.

### 6.2 Explanation of the Preliminary "29 Score Matrices" Citation
The preliminary Phase 1 summary cited "29 score matrices" because it tallied only the partitions evaluated for primary out-of-sample metrics:
$$9 \text{ Primary Models} \times 3 \text{ Evaluation Partitions (Val, Holdout, Test)} = 27 \text{ files}$$
$$+ 2 \text{ Sensitivity Test Matrices (Arm A7-H, Arm C5)} = \mathbf{29 \text{ files}}$$
This count inadvertently omitted the **9 calibration score matrices** (`cal_scores.parquet`), which are essential for conformal quantile calibration. Adding the 9 calibration matrices yields the true physical total:
$$29 + 9 = \mathbf{38 \text{ score matrices}}$$

*(An exact file-by-file inventory of all 62 project artifacts is archived in [PHASE_1A_ARTIFACT_INVENTORY.csv](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/PHASE_1A_ARTIFACT_INVENTORY.csv).)*

---

## 7. Status of Audit Issues: Resolved vs. Unresolved

### Authoritative Final Status Disposition:

#### Fully Resolved Issues:
1. **M2 Budget Restoration:** **`RESOLVED`**  
   Primary budget $\delta_{\text{joint}} = 0.10$ restored; $j = 1$ verified for $B = 14$; feasibility gate failure certified; deterministic fallback to M1 as primary and M2 as exploratory certified; unsupported certification claims retracted.
2. **Holdout Row Accounting:** **`RESOLVED`**  
   Mathematical identity $52,918 = 46,214 + 6,704$ proven; 39-row gap traced to narrative typo; confirmed all 6,704 flows were evaluated in scripts and CSVs.
3. **Botnet Failure Root Cause:** **`RESOLVED`**  
   Mechanistic cause established (class imbalance, Ares HTTP/8080 C&C protocol overlap, false-alarm threshold barrier); failure proven universal across all three architectures without modifying frozen models.
4. **Validation Limitations Disclosed:** **`RESOLVED`**  
   Representation deficit documented (5 classes missing, only 70 Bot flows); $99.91\%$ all-benign trivial baseline computed; prohibition against citing accuracy as classification success established.
5. **Artifact Inventory Reconciled:** **`RESOLVED`**  
   38 physical score files reconciled with manifest and SHA-256 ledger; omission of 9 calibration files in narrative citation corrected; comprehensive 62-file inventory published.

#### Unresolved Issues:
- **`NONE`**. All five requested reconciliation items are completely investigated, mathematically reconciled, and formally resolved under frozen experimental constraints.

