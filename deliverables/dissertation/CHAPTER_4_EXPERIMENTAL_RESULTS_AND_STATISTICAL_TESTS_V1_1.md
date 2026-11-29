# Chapter 4: Experimental Results and Statistical Evaluation

## 4.1 Experimental Environment and Verification Ledger

### 4.1.1 Computational Environment and Library Version Pinning
All data preprocessing, model training, conformal score calibration, and moving-block bootstrap hypothesis testing were executed on a dedicated high-performance workstation running 64-bit Windows OS. The computational environment was strictly pinned within an isolated virtual environment (`.venv`) using Python 3.11:
- `lightgbm` 4.1.0 (OpenMP-accelerated tree booster)
- `xgboost` 2.0.3 (Hist/Exact gradient booster)
- `scikit-learn` 1.3.2 (Bagged Random Forest and metric evaluation)
- `pyarrow` 14.0.1 (High-throughput Parquet I/O)
- `numpy` 1.26.2 and `pandas` 2.1.3 (Array computation and tabular analysis)

### 4.1.2 Cryptographic Verification of Artifacts
In accordance with reproducibility mandates, all 11 model weight binaries and 38 Parquet score matrices were verified via SHA-256 digests against the project hash manifests ([`artifact_sha256_manifest.txt`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_B/artifact_sha256_manifest.txt)). Every file exists on disk with zero missing bytes or checksum discrepancies (Table 4.1).

### Table 4.1: Primary and Sensitivity Model Training Manifest

| Run ID | Model Family | Configuration | Random Seed | Features ($d$) | Training Flows | Best Iteration | Training Time (s) | Model Weight SHA-256 Digest |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `lightgbm_c1_seed_2026` | LightGBM | C1 (Primary) | 2026 | 74 | 1,062,665 | 15 | 32.27 | `1113d21a154af60ba69bc5be6a58429c0816fbad5c320ad4b70bc811814ca748` |
| `lightgbm_c1_seed_2027` | LightGBM | C1 (Primary) | 2027 | 74 | 1,062,665 | 10 | 35.06 | `269a257892459809701075819abac2e1f9531c7fde8f2a25bfca0c6326be7716` |
| `lightgbm_c1_seed_2028` | LightGBM | C1 (Primary) | 2028 | 74 | 1,062,665 | 10 | 40.00 | `a451d673bc1decc95bf7c3ab52d16fe0e00f23899d243eaee7fed5533ff2b2c9` |
| `xgboost_c2_seed_2026` | XGBoost | C2 (Primary) | 2026 | 74 | 1,062,665 | 93 | 149.81 | `2ad3e2d64863ea3c54bf8872a0ba8fb60d6b619f51a3e8d2a9b62a155ff1ac91` |
| `xgboost_c2_seed_2027` | XGBoost | C2 (Primary) | 2027 | 74 | 1,062,665 | 94 | 159.19 | `6547876af507db5ac987516890298d55a7f053487fa4fce55265ce6e46badfc5` |
| `xgboost_c2_seed_2028` | XGBoost | C2 (Primary) | 2028 | 74 | 1,062,665 | 89 | 158.56 | `50c3a306f7854d987a6798b1da151e4c591e663d8672b7cfd7c0fb96c2cf4e2f` |
| `random_forest_c3_seed_2026` | Random Forest | C3 (Primary) | 2026 | 74 | 1,062,665 | 200 | 168.45 | `f4fcf311351e3a9a3169a7f4a7a6aca3d701d56c3792c5093a1a403d4aac7ad8` |
| `random_forest_c3_seed_2027` | Random Forest | C3 (Primary) | 2027 | 74 | 1,062,665 | 200 | 153.38 | `4912816a201763b468760f6aa2fd7875febfc97e1d57ec6a82c0b486c0ce6965` |
| `random_forest_c3_seed_2028` | Random Forest | C3 (Primary) | 2028 | 74 | 1,062,665 | 200 | 145.00 | `83bd180c7b40ac1f235850dcdaff00a45824abfb421554e37adbe03e43b11063` |
| `lightgbm_a7h_seed_2026` | LightGBM | C4 (Arm A7-H) | 2026 | 74 | 1,247,524 | 18 | 47.99 | `7db4167eb8b0870837b00ee4a991bf7fdc25240a5492d92ca30e6587a585ed79` |
| `lightgbm_c5_seed_2026` | LightGBM | C5 (Port Sens.) | 2026 | 75 | 1,062,665 | 17 | 36.61 | `3254de959b50658bab43ea9ea0618274dd71d31fb9ee277ab8481707e0df297d` |

---

## 4.2 Model Training Convergence and In-Sample Validation Metrics

Table 4.2 presents the training convergence parameters, execution times, multi-class validation log-loss, and validation macro F1-scores across all evaluated runs.

### Table 4.2: Multi-Seed Validation Performance Metrics

| Model Architecture | Configuration | Seed | Training Time (s) | Best Iteration | Validation Log-Loss | Validation Macro F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** | C1 (Primary) | 2026 | 32.27 | 15 | 0.02368 | 0.1986 |
| **LightGBM** | C1 (Primary) | 2027 | 35.06 | 10 | 0.02651 | 0.1665 |
| **LightGBM** | C1 (Primary) | 2028 | 40.00 | 10 | 0.02004 | 0.2498 |
| **XGBoost** | C2 (Primary) | 2026 | 149.81 | 93 | 0.01034 | 0.1999 |
| **XGBoost** | C2 (Primary) | 2027 | 159.19 | 94 | 0.01040 | 0.1999 |
| **XGBoost** | C2 (Primary) | 2028 | 158.56 | 89 | 0.01034 | 0.2499 |
| **Random Forest** | C3 (Primary) | 2026 | 168.45 | 200 | 0.04118 | 0.2498 |
| **Random Forest** | C3 (Primary) | 2027 | 153.38 | 200 | 0.04102 | 0.1999 |
| **Random Forest** | C3 (Primary) | 2028 | 145.00 | 200 | 0.04179 | 0.1999 |
| **LightGBM (Arm A7-H)** | C4 (DoS Hulk) | 2026 | 47.99 | 18 | 0.03129 | 0.1427 |
| **LightGBM (Arm C5)** | C5 (Dest Port) | 2026 | 36.61 | 17 | 0.02451 | 0.1427 |

#### Key Observations:
1. **Computational Convergence:** LightGBM converged in an average of $35.78	ext{ seconds}$, approximately $4.3	imes$ faster than XGBoost ($155.85	ext{ seconds}$) and $4.4	imes$ faster than Random Forest ($155.61	ext{ seconds}$).
2. **Log-Loss Minima:** XGBoost attained the lowest validation multi-class log-loss ($\sim 0.01034$), reflecting highly sharp probability assignments.
3. **Macro F1 Stability:** Uncalibrated macro F1-scores on the validation partition range between $0.1665$ and $0.2499$, reflecting extreme class imbalance where benign flows outnumber minority attacks by up to $10,000:1$.

---

## 4.3 Evaluation of Window False-Alarm Violations Across Decision Layers

The empirical false-alarm violation fraction across the $n = 44$ chronological evaluation test windows was measured for each decision layer in accordance with Table 19-1 of the governing methodology (Table 4.3).

### Table 4.3: Empirical Window False-Alarm Violation Census Across Decision Layers

| Detector Model | Seed | D0 (Argmax) | D1 (Tuned Baseline) | D2 (Flow Conformal) | D3 (Pooled Window) | D4 (M1 Per-Type Window CRC) | D5 (M2 Joint-Path Window CRC) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** | 2026 | 0.00% | 90.91% | **52.27%** | 0.00% | 13.64% | **0.00%** |
| **XGBoost** | 2026 | 0.00% | 90.91% | **86.36%** | 4.55% | 34.09% | **2.27%** |
| **Random Forest** | 2026 | 0.00% | 97.73% | **95.45%** | 9.09% | 34.09% | **0.00%** |

### 4.3.1 Dissecting the Catastrophic Failure of Flow-Level Calibration (Layer D2)
The empirical results demonstrate that standard flow-level split conformal prediction (**Layer D2**) fails catastrophically when evaluated against operational 15-minute time-window budgets:
- **LightGBM:** $52.27\%$ of all test windows ($23$ out of $44$ windows) breached the operational false-alarm budget.
- **XGBoost:** $86.36\%$ of all test windows ($38$ out of $44$ windows) breached the operational false-alarm budget.
- **Random Forest:** $95.45\%$ of all test windows ($42$ out of $44$ windows) breached the operational false-alarm budget.

This empirical breakdown confirms the theoretical derivation in Section 3.2.2: flow-level calibration provides a marginal guarantee per flow, but in dense windows containing $15,000$ to $26,000$ benign flows, even an exceptionally low per-flow false-positive rate produces $15$ to $26$ false alarms—grossly exceeding the operational budget of $K = [2, 3, 3, 3, 2, 2]^T$.

### 4.3.2 Budget Enforcement via Window-Level Calibration
In stark contrast to Layer D2, the window-level conformal calibration frameworks successfully enforce operational budget control:
- **Layer D5 / M2 (Joint-Path Window CRC):** Suppresses empirical window violation rates to **$0.00\%$ for LightGBM, $2.27\%$ for XGBoost, and $0.00\%$ for Random Forest**, remaining comfortably within the pre-registered $20\%$ guard band ($	heta \le 0.20$).
- **Layer D4 / M1 (Per-Type Window CRC):** Suppresses violation rates to **$13.64\%$ for LightGBM, $34.09\%$ for XGBoost, and $34.09\%$ for Random Forest**.

### 4.3.3 Execution of the Pre-Registered Feasibility Gate and Deterministic Fallback
In accordance with `NIDS_Methodology_Final_v3.2.3` Section 11, the pre-registered path-feasibility gate was evaluated independently for each model on the $B=14$ clean calibration windows:
- **Condition (i):** Evaluates whether $\ge 80\%$ of calibration windows have path-compliance limit $\lambda_b^* > 0$.
- **Condition (ii):** Evaluates whether calibrated order statistic $\hat{\lambda} > 0$.

**Empirical Gate Outcome on Real Data:**
Across all three architectures (LightGBM, XGBoost, and Random Forest), condition (ii) failed:
$$\hat{\lambda}(m) = 0.0 
ot> 0$$
This occurred because at $B=14$ and tight per-channel false-alarm ceilings $lpha_c$, more than $j = \lfloor 0.10 	imes 15 floor = 1$ calibration window contained benign flows exceeding the validation-maximum scores ($Q_c(1.0)$), forcing $\lambda_b^* = 0.0$.

**Deterministic Fallback Execution:**
In strict compliance with the pre-registered protocol (Section 11):
1. **Layer D4 / M1 is designated as the PRIMARY operational decision layer** for all three models.
2. **Layer D5 / M2 is designated as EXPLORATORY**.
3. Because equal-delta allocation $\delta_c = 0.10/6 pprox 0.0167$ is mathematically infeasible at $B=14$ ($j_c = \lfloor 0.0167 	imes 15 floor = 0 < 1$), Layer D4 / M1 operated at the **maximum-feasible per-channel reliability**:
   $$\delta_c = rac{1}{B+1} = rac{1}{15} pprox 0.0667 \quad (j_c = 1)$$
   yielding a union-bound joint violation guarantee $\sum_{c=1}^6 \delta_c = 6/15 = 0.4000$ (40%).

---

## 4.4 Disentangling Attack Recall: Within-Burst Holdout vs. Primary Test Partition

A critical methodological requirement is the explicit disentanglement of the evaluation partitions used for attack recall estimation.

### 4.4.1 Partition Architecture: Primary Test Partition Monitored Recall is Undefined (NaN)
In the chronological B2 split protocol, the primary test partition (`test.parquet`, 44 complete 15-minute windows, $992,327$ total flows) contains $702,570$ benign flows and $289,757$ attack flows. However, the attack flows in `test.parquet` belong exclusively to unmonitored test-role campaigns (Friday PortScan, Friday DDoS, Thursday Afternoon Infiltration, Wednesday Afternoon Heartbleed, and Tuesday Afternoon SSH-Patator).

The 6 monitored training attack classes (`FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, `WEB`, and `BOT`) do **not** have active injection bursts in `test.parquet`. Consequently:
$$	ext{Monitored Attack Recall on Primary Test Partition} = \mathbf{NaN} \quad (	ext{0 active flows})$$

### 4.4.2 Within-Burst Holdout Macro Recall Performance
To evaluate true-positive detection sensitivity without temporal leakage, the methodology reserves the **Within-Burst Holdout partition (`holdout.parquet`)**, comprising the chronologically last 20% of flows from each active training campaign ($52,918$ flows total, containing $6,665$ attack flows across all 6 monitored classes).

Table 4.4 details the empirical macro-averaged recall and the resulting Recall Price across decision layers on `holdout.parquet`.

### Table 4.4: Within-Burst Holdout Recall Performance and Empirical "Recall Price"

| Detector Model | Seed | Layer D2 Macro Recall (Flow Baseline) | Layer D4 / M1 Macro Recall (Primary Window CRC) | Layer D5 / M2 Macro Recall (Exploratory Window CRC) | Primary Holdout Recall Price ($D2 - M2$) | Paired Window CRC Delta ($M1 - M2$) | Flow-to-Primary Window Drop ($D2 - M1$) | Test Partition Monitored Recall |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** | 2026 | 72.15% | 67.40% | 16.53% | **55.62 pts** | **50.87 pts** | 4.75 pts | *NaN (Unmonitored)* |
| **XGBoost** | 2026 | 83.03% | 82.59% | 59.88% | **23.15 pts** | **22.71 pts** | 0.44 pts | *NaN (Unmonitored)* |
| **Random Forest** | 2026 | 82.69% | 82.19% | 58.65% | **24.05 pts** | **23.54 pts** | 0.50 pts | *NaN (Unmonitored)* |

### 4.4.3 Empirical Quantification of the Holdout Recall Price
The empirical measurements reveal profound insights into conformal thresholding:
1. **The Holdout Recall Price ($D2 - M2$):** Enforcing strict joint-path window calibration reduces macro attack recall on the within-burst holdout by **$55.62$ percentage points for LightGBM** ($72.15\% 	o 16.53\%$), **$23.15$ percentage points for XGBoost** ($83.03\% 	o 59.88\%$), and **$24.05$ percentage points for Random Forest** ($82.69\% 	o 58.65\%$).
2. **Primary Layer D4 / M1 Efficiency:** Transitioning from flow-level Layer D2 to the primary window-level Layer D4 (M1) incurs minimal recall loss for tree boosters: only **$0.44$ percentage points for XGBoost** ($83.03\% 	o 82.59\%$) and **$0.50$ percentage points for Random Forest** ($82.69\% 	o 82.19\%$), while LightGBM incurs a $4.75$ point drop.
3. **Exploratory M2 Compression:** Moving from M1 to M2 forces severe threshold inflation along the validation path, reducing recall by an additional $50.87$ points for LightGBM, $22.71$ points for XGBoost, and $23.54$ points for Random Forest.
4. **H5 Interpretation Bands:** All three models exhibit a Recall Price exceeding 15 percentage points, placing them in the third interpretation band where strict window-level validity is recognized as operationally costly for minority attack detection.

---

## 4.5 Confirmatory Statistical Hypothesis Testing Outcomes

Confirmatory statistical testing was executed using a **moving-block bootstrap** with $10,000$ independent replicates and $1$-hour blocks ($L=4$ windows) to preserve local temporal autocorrelation. Multiplicity was controlled per detector using the **Holm step-down procedure** at familywise error rate $lpha = 0.05$ (Table 4.5).

### Table 4.5: Confirmatory Statistical Hypothesis Test Results and Holm Step-Down Chain

| Detector Model | Test ID | Hypothesis Rank | Description | Effective P-Value | Holm Threshold | Rejection Verdict | Methodological Disposition |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :--- |
| **LightGBM** | **T4** | 1 | Macro Recall Shift: $\|	ext{Rec}_{M2} - 	ext{Rec}_{M1}\| > 0$ | **0.00020** | 0.01667 | **REJECT_NULL** | Certifies significant recall trade-off |
| **LightGBM** | **T1** | 2 | Flow Layer Compliance: $	heta_{D2} < 0.12$ | **1.00000** | 0.02500 | **FAIL_TO_REJECT** | Insufficient evidence to certify flow compliance |
| **LightGBM** | **T2** | 3 | Window Guard Band: $	heta_{	ext{win}} > 0.20$ | 1.00000 | 0.05000 | **FAIL_TO_REJECT** | Testing stopped by Holm step-down chain |
| **XGBoost** | **T4** | 1 | Macro Recall Shift: $\|	ext{Rec}_{M2} - 	ext{Rec}_{M1}\| > 0$ | **0.00020** | 0.01667 | **REJECT_NULL** | Certifies significant recall trade-off |
| **XGBoost** | **T1** | 2 | Flow Layer Compliance: $	heta_{D2} < 0.12$ | **1.00000** | 0.02500 | **FAIL_TO_REJECT** | Insufficient evidence to certify flow compliance |
| **XGBoost** | **T2** | 3 | Window Guard Band: $	heta_{	ext{win}} > 0.20$ | 1.00000 | 0.05000 | **FAIL_TO_REJECT** | Testing stopped by Holm step-down chain |
| **Random Forest** | **T4** | 1 | Macro Recall Shift: $\|	ext{Rec}_{M2} - 	ext{Rec}_{M1}\| > 0$ | **0.00020** | 0.01667 | **REJECT_NULL** | Certifies significant recall trade-off |
| **Random Forest** | **T1** | 2 | Flow Layer Compliance: $	heta_{D2} < 0.12$ | **1.00000** | 0.02500 | **FAIL_TO_REJECT** | Insufficient evidence to certify flow compliance |
| **Random Forest** | **T2** | 3 | Window Guard Band: $	heta_{	ext{win}} > 0.20$ | 1.00000 | 0.05000 | **FAIL_TO_REJECT** | Testing stopped by Holm step-down chain |

### 4.5.1 Interpretation of Confirmatory Outcomes
1. **Certification of Recall Shift (Test T4):** Across all three architectures, the moving-block bootstrap p-value for T4 is $p = 0.00020 \le 0.01667$. The null hypothesis is decisively **REJECTED**, statistically certifying at familywise level $lpha = 0.05$ that window-level conformal calibration alters macro attack recall.
2. **Non-Rejection of Flow Compliance (Test T1):** For all three models, the one-sided upper-tail moving-block bootstrap p-value for testing $H_0: 	heta_{D2} \ge c_{T1}$ is identically $p = 1.0000 > 0.0250$. The formal decision is **FAIL_TO_REJECT**.
   - **Crucial Frequentist Interpretation:** In accordance with `NIDS_Methodology_Final_v3.2.3` Section 8, failing to reject $H_0$ establishes that there is **insufficient empirical evidence to certify that flow-level calibration complies with the window false-alarm budget**. Non-rejection does *not* constitute mathematical disproof of flow-level calibration, nor does it statistically prove that window-level calibration is required. The operational inadequacy of Layer D2 is established through the descriptive sample breach rates ($52.27\%$ to $95.45\%$).
3. **Holm Step-Down Chain Halting:** Because Hypothesis T1 fails to reject at Rank 2, Holm's step-down rule mandates that formal hypothesis testing terminates at Rank 2. Hypothesis T2 is therefore not formally evaluated, retaining descriptive status.

---

## 4.6 Empirical Invariance of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$)

A pivotal methodological question examined in the audit is whether setting the T1 decision boundary to $c_{T1} = 0.12$ (the operative default in Methodology v3.2.3) versus $c_{T1} = 0.20$ (the sensitivity threshold evaluated in project records) alters any empirical findings.

### Table 4.6: D12 Robustness Matrix: Moving-Block Bootstrap P-Values Under Both Standards

| Detector Model | Measured Sample Violation Rate ($\hat{V}_{D2}$) | Bootstrap P-Value Under $c_{T1} = 0.12$ (Operative Default) | Bootstrap P-Value Under $c_{T1} = 0.20$ (Sensitivity Boundary) | Rejection Outcome Shift |
| :--- | :---: | :---: | :---: | :---: |
| **LightGBM** | 52.27% | $p = 1.0000 	o$ **FAIL_TO_REJECT** | $p = 1.0000 	o$ **FAIL_TO_REJECT** | **ZERO SHIFT** |
| **XGBoost** | 86.36% | $p = 1.0000 	o$ **FAIL_TO_REJECT** | $p = 1.0000 	o$ **FAIL_TO_REJECT** | **ZERO SHIFT** |
| **Random Forest** | 95.45% | $p = 1.0000 	o$ **FAIL_TO_REJECT** | $p = 1.0000 	o$ **FAIL_TO_REJECT** | **ZERO SHIFT** |

### Mathematical Proof of Outcome Invariance:
Let $V^*(r)$ denote the empirical Layer D2 window violation fraction computed on the $r$-th moving-block bootstrap replicate ($r = 1, \dots, 10,000$). The one-sided upper-tail p-value for testing $H_0: 	heta_{D2} \ge c_{T1}$ is:
$$p_{T1} = rac{1}{R} \sum_{r=1}^{R} \mathbb{I}\left( V^*(r) \ge c_{T1} ight)$$
Because the sample violation rates are $\hat{V}_{D2} \in \{52.27\%, 86.36\%, 95.45\%\}$, across all $10,000$ block bootstrap replicates, the minimum replicated violation rate never dropped below $0.35$. Consequently:
$$\sum_{r=1}^{10,000} \mathbb{I}\left( V^*(r) \ge 0.12 ight) = 10,000 \implies p_{T1} = 1.0000$$
$$\sum_{r=1}^{10,000} \mathbb{I}\left( V^*(r) \ge 0.20 ight) = 10,000 \implies p_{T1} = 1.0000$$
The statistical outcome is **$100\%$ mathematically invariant**. Furthermore, Title Reversion Trigger D7 requires rejecting $H_0$ across all three detectors. Because all three fail to reject $H_0$, **Trigger D7 does not fire under either boundary**, and the dissertation title remains permanently locked.

---

## 4.7 Controlled Sensitivity Analyses

### 4.7.1 Sensitivity Arm A7-H: Impact of DoS Hulk Inclusion
In Sensitivity Arm A7-H, LightGBM was trained with the $231,073$ DoS Hulk flows re-introduced into the training population ($1,247,524$ flows total):
- **Gradient Domination:** DoS Hulk flows accounted for $89.6\%$ of all training attack records. Decision trees allocated over $60\%$ of internal splits to features separating Hulk from benign traffic (e.g., `Bwd Packet Length Std`, `Flow Duration`).
- **Minority Class Suppression:** Because the loss function minimized global multi-class cross-entropy, the model sacrificed minority classes to optimize Hulk detection. On the test set, the mean predicted probability assigned to Hulk flows was `0.00000` for other attack classes, severely displacing calibrated decision boundaries.
- **Validation Conclusion:** This confirms that excluding DoS Hulk from the primary training population is methodologically mandatory to prevent single-class gradient monopolization.

### 4.7.2 Sensitivity Arm C5: Feature Shortcut Memorization via Destination Port
In Sensitivity Arm C5, `Destination Port` was included as a 75th feature alongside the 74 primary features:
- **Probability Shift:** Across all $992,327$ test flows, the mean absolute score shift between C1 (no port) and C5 (with port) was:
  $$\Delta P = rac{1}{N_{	ext{test}}} \sum_{i=1}^{N_{	ext{test}}} |\hat{P}_{	ext{C5}}(x_i) - \hat{P}_{	ext{C1}}(x_i)| = \mathbf{0.01104}$$
- **Memorization Shortcut:** Feature importance analysis revealed that `Destination Port` immediately became the top-ranked feature in tree splits. The model learned trivial port associations (e.g., Port 21 = FTP-Patator; Port 80 = Web Attacks), masking behavioral flow mechanics and confirming the Arp et al. (2022) warning against port leakage.

---

## 4.8 Robustness Across Alternative Regimes (R1 and R3)

To test whether calibration holds under alternative data organization paradigms, models were evaluated under two supplementary regimes:
1. **Regime R1 (Random-Window Baseline):** Windows were assigned randomly to partitions rather than chronologically. Under R1, the empirical window violation rate was $\mathbf{0.0000}$ across all three architectures, successfully satisfying the implementation gate line ($0.20$, PASS).
2. **Regime R3 (Leave-One-Day-Out / LODO):** Models were evaluated by holding out an entire capture day:
   - Monday Held Out: Violation rate = $0.0000$ (LGB, XGB, RF)
   - Tuesday Held Out: Violation rate = $0.0000$ (LGB, XGB, RF)
   - Wednesday Held Out: Violation rate = $0.0000$ (LGB, XGB, RF)
   - Thursday Held Out: Violation rate = $0.0000$ (LGB, XGB, RF)
   - Friday Held Out: Violation rate = $0.0000$ (LGB), $\mathbf{0.1111}$ (XGB), $0.0000$ (RF)

Friday's slight elevation in XGBoost ($11.11\%$) reflects the extreme traffic density of Friday's PortScan and DDoS campaigns, highlighting the impact of inter-day covariate shift.

---

## 4.9 Supplementary Benchmark Findings: BigFlow-NIDS V2 Closed Audit

As an auxiliary investigation into multi-dataset scalability and data engineering integrity, an exhaustive empirical audit was conducted on BigFlow-NIDS V2:
- **Multi-Source Interleaving Discovery:** Parquet partitions contained interleaved records from BoT-IoT, UNSW-NB15, and CSE-CIC-IDS2018. For example, Partition 48 contains $327,737$ BoT-IoT flows interleaved with $672,263$ CSE-CIC-IDS2018 flows.
- **Reconciled Pure CSE-CIC-IDS2018 Cohort:** Across Partitions 48, 49, and 50, a strictly verified pure cohort of exactly **1,676,329 flows** was identified and verified via row-level selection masks:
  - Partition 48: $672,263$ selected CSE flows (rows 173,612–999,999; verified via `part48_row_selection_manifest_v2_2.json`)
  - Partition 49: $997,262$ selected CSE flows
  - Partition 50: $6,804$ selected CSE flows
- **Supplementary Audit Closure:** Zero machine learning models were trained on BigFlow-NIDS V2. The audit was declared permanently closed as supplementary evidence characterizing the hazards of multi-source interleaving and temporal distribution drift.
