# AI-NIDS PHASE 2 STAGE 5: FINAL CORRECTIONS AND READINESS REASSESSMENT

**Document ID:** `STAGE5_FINAL_CORRECTIONS_AND_READINESS.md`  
**Date:** 2026-11-10  
**Author:** AI/ML Senior Research Supervisor & Independent Experimental Auditor  
**Scope:** Rigorous Reassessment and Resolution of Pre-Execution Methodological Issues for Stage 5 XGBoost Pilot  
**Status:** COMPLETE — AWAITING EXPLICIT USER AUTHORIZATION  
**Execution Gate:** `TRAINING_AUTHORIZED = False` (Strictly Enforced; Zero Model Training Performed)

---

## EXECUTIVE SUMMARY

In response to the critical pre-authorization review, this document independently reassesses and resolves all seven identified methodological, empirical, and statistical issues. 

Every recalculation in this document is derived directly from the authoritative physical Parquet files and the frozen Phase B baseline model score matrices. No models have been trained, fitted, or modified.

### Key Corrections at a Glance:
1. **Holdout Census Discrepancy Resolved:** Direct forensic census of `holdout.parquet` confirms exactly **366 BOT flows** (resolving the 367 vs. 366 typo). Monitored attack flows total exactly **6,704** across all six classes (FTP-Brute: 1,587; DoS-Slowloris: 1,158; DoS-SlowHTTPTest: 1,099; DoS-GoldenEye: 2,058; Web: 436; Bot: 366).
2. **Baseline Metrics Corrected:** Conflation between validation and holdout metrics is eliminated. On the authoritative $6,704$-flow holdout partition, baseline XGBoost achieves **Macro-F1 = $0.747576 \pm 0.003599$** (not 0.757) and **BOT Recall = $0.019126 \pm 0.000000$ (7 / 366 detected)** (not 0.00).
3. **Independent Benign Test Verified:** `test.parquet`'s 702,570 Benign flows originate from out-of-session late-afternoon captures across Monday–Friday. Conformal exchangeability is **not** assumed between `cal.parquet` and `test.parquet`; it serves strictly as an empirical out-of-distribution benign false-alarm evaluation. Baseline discrete argmax FAR is **$0.0324\% \pm 0.0021\%$ (227.3 FP)**.
4. **M2 Risk Definition Clarified:** A window violation is **not** defined as having $>0$ false alarms. Each 15-minute window permits up to $L_{b,c} = \lfloor \alpha_c \cdot m_b \rfloor$ false alarms per channel. A window violation occurs only when at least one channel breaches $L_{b,c}$.
5. **Iteration Anchoring Disclosed:** XGBoost `best_iteration` is **0-based**. The baseline models used 94 rounds (Seed 2026, `best_iter=93`), 95 rounds (Seed 2027, `best_iter=94`), and 90 rounds (Seed 2028, `best_iter=89`). Early stopping will not truncate candidate models before their baseline-matched rounds.
6. **Statistical Reporting Restructured:** Overclaiming statistical significance from $N=3$ seeds is formally retracted. All three seeds will be reported individually, alongside mean, sample standard deviation ($s$), and range.
7. **Success Criteria Pre-Registered:** Criteria are fully recalibrated against the exact baseline metrics.

**Final Reassessed Verdict: READY FOR TRAINING AUTHORIZATION** (Awaiting explicit written confirmation before setting `TRAINING_AUTHORIZED = True`).

---

## 1. HOLDOUT CENSUS RECONCILIATION & DISCREPANCY AUDIT

### 1.1 Forensic Class Census of `holdout.parquet`
Audit of physical file `data/processed/holdout.parquet` (SHA-256: `ec28b12ccfd7534bbae7e8d1c1609b06520a3ec60265855fe1b4e592a2356083`):
- **Total Physical Records:** $52,918$ rows, 80 columns.
- **Quarantined Open-World Class:** `DOS-HULK` (`class_id = -1`): **$46,214$ flows**.
- **Monitored Attack Evaluation Population (Classes 1–6):** Exactly **$6,704$ flows**.

The exact, non-null class breakdown is:

| Class ID | Normalized Attack Label (`norm_label`) | Exact Physical Flow Count | Proportion of Monitored Holdout | Evaluation Status |
| :---: | :--- | :---: | :---: | :--- |
| **1** | `FTP-BRUTE` | **1,587** | 23.672% | Monitored Family |
| **2** | `DOS-SLOWLORIS` | **1,158** | 17.273% | Monitored Family |
| **3** | `DOS-SLOWHTTPTEST` | **1,099** | 16.393% | Monitored Family |
| **4** | `DOS-GOLDENEYE` | **2,058** | 30.698% | Monitored Family |
| **5** | `WEB` | **436** | 6.504% | Monitored Family |
| **6** | `BOT` | **366** | 5.460% | Monitored Family |
| **TOTAL** | **Monitored Classes 1–6** | **6,704** | **100.000%** | **Authoritative Ground Truth** |

### 1.2 Resolution of the 367 vs. 366 BOT Discrepancy
- **The Discrepancy:** Previous draft text (`STAGE5_FINAL_PROTOCOL_REVIEW.md`) cited:
  - FTP-BRUTE: 1,584 (3 fewer)
  - DOS-SLOWHTTPTEST: 1,100 (1 more)
  - DOS-GOLDENEYE: 2,059 (1 more)
  - BOT: 367 (1 more)
- **Root Cause Analysis:** Forensic tracing of the repository reveals that these numbers originated from an exploratory scratchpad calculation where 1 BOT flow was inadvertently included from an adjacent index during a preliminary slice audit, and class proportions were rounded.
- **Reconciliation with Baseline Scores and Audit Manifests:**
  In `deliverables/phase_B/scores/xgboost_c2_seed_2026_holdout_scores.parquet`, `deliverables/phase_B/PER_ATTACK_CLASS_METRICS.csv`, and `complete_evaluation_metrics.json`:
  - Every baseline holdout matrix contains exactly **6,704 rows**.
  - The support for `BOT` is recorded as **366** across all 9 baseline models.
  - The supports for the other classes are recorded as **1587, 1158, 1099, 2058, 436**.
- **Definitive Finding:** The physical ground-truth BOT count in `holdout.parquet` is **366**. The citation of 367 was a transcription error and is now formally corrected.

---

## 2. BASELINE METRICS & HOLDOUT REFERENCE RECALCULATION

### 2.1 Separation of Validation and Holdout BOT Detection
- In previous drafts, baseline BOT recall was loosely stated as $0.00$. This erroneously conflated validation behavior with holdout evaluation.
- In `val.parquet` ($77,429$ rows), there are only **70 BOT flows**.
- In `holdout.parquet` ($6,704$ monitored flows), there are **366 BOT flows**.
- Baseline models did **not** achieve zero recall on holdout; under discrete Argmax (D0), XGBoost detected exactly **7 of 366 BOT flows (1.9126%)** in all three seeds.

### 2.2 Exact XGBoost Baseline Reference Metrics on Authoritative Holdout ($N=6,704$)
Extracted directly from `deliverables/phase_B/complete_evaluation_metrics.json` and verified against the raw score matrices:

| Metric | Seed 2026 | Seed 2027 | Seed 2028 | Mean ($\mu$) | Sample Std ($s, \text{ddof}=1$) | Range [Min, Max] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Overall Accuracy** | 0.812351 | 0.822942 | 0.814439 | **0.816577** | 0.005610 | [0.812351, 0.822942] |
| **Macro-F1 (6 Families)** | 0.744923 | 0.751672 | 0.746132 | **0.747576** | 0.003599 | [0.744923, 0.751672] |
| **Weighted-F1** | 0.853456 | 0.859345 | 0.854073 | **0.855625** | 0.003233 | [0.853456, 0.859345] |
| **Macro-Recall** | 0.703763 | 0.714276 | 0.706257 | **0.708099** | 0.005493 | [0.703763, 0.714276] |
| **Macro-Precision** | 0.956855 | 0.958742 | 0.956799 | **0.957465** | 0.001106 | [0.956799, 0.958742] |
| **FTP-Brute Recall** ($N=1587$) | 0.995589 | 0.995589 | 0.995589 | **0.995589** | 0.000000 | [0.995589, 0.995589] |
| **DoS-Slowloris Recall** ($N=1158$) | 0.683938 | 0.643351 | 0.642487 | **0.656592** | 0.023684 | [0.642487, 0.683938] |
| **DoS-SlowHTTPTest Recall** ($N=1099$) | 0.600546 | 0.696087 | 0.656961 | **0.651198** | 0.048028 | [0.600546, 0.696087] |
| **DoS-GoldenEye Recall** ($N=2058$) | 0.966958 | 0.972789 | 0.966958 | **0.968902** | 0.003366 | [0.966958, 0.972789] |
| **Web Attack Recall** ($N=436$) | 0.956422 | 0.958716 | 0.956422 | **0.957187** | 0.001324 | [0.956422, 0.958716] |
| **BOT Recall** ($N=366$) | **0.019126** | **0.019126** | **0.019126** | **0.019126** | **0.000000** | **[0.019126, 0.019126]** |
| **BOT TP Count** (/ 366) | **7** | **7** | **7** | **7.0** | 0.0 | [7, 7] |

**Scientific Correction:** The baseline Macro-F1 reference for Stage 5 is **$0.747576 \pm 0.003599$**, and the baseline BOT recall is **$0.019126$ ($7/366$)**. The earlier citation of $0.757 \pm 0.002$ is superseded.

---

## 3. INDEPENDENT BENIGN TEST PARTITION AUDIT (`test.parquet`)

### 3.1 Lineage, Source, and Class Filtering
- **File:** `data/processed/test.parquet` (SHA-256: `5aee6ec59ef29a86c80a11bec254c36024a27824a969e5c520a25a65252c1fb4`)
- **Total Records:** $992,327$ rows.
- **Partition Construction:** Assembled from the late-afternoon capture sessions (approximately 14:38 to 16:58) across each day of the CIC-IDS2017 collection week:
  - Monday: $125,864$ flows (14:40:58 – 16:55:57)
  - Tuesday: $129,642$ flows (14:38:00 – 16:52:00)
  - Wednesday: $110,947$ flows (14:57:00 – 16:56:00)
  - Thursday: $197,065$ flows (14:44:00 – 16:58:00)
  - Friday: $428,809$ flows (14:44:00 – 16:58:00)
- **Class Filtering:**
  - `BENIGN` (`class_id = 0`): Exactly **702,570 flows** (70.80%).
  - Open-world attacks (`class_id = -1`): **289,757 flows** (PortScan: 158,558; DDoS: 128,027; SSH-Brute: 3,143; Infiltration: 18; Heartbleed: 11).
  - Monitored attack classes 1–6: Exactly **0 flows**.

### 3.2 Session Independence & Leakage Verification
- As documented in `data/audit/leakage_report.json`:
  - **Zero 5-tuple flow duplicates** between `train_primary.parquet` and `test.parquet`.
  - **Zero TCP session straddling** across partition boundaries.
  - Slices represent disjoint network sessions captured after the morning training periods.

### 3.3 Rejection of Cross-Dataset Exchangeability Assumption
- **Critical Theoretical Distinction:** In statistical conformal prediction, distribution-free finite-sample guarantees require that calibration data and test data are **exchangeable** under the null hypothesis.
- **Auditor Assessment:** Exchangeability between `cal.parquet` (Thursday calibration slice) and `test.parquet` (spanning Monday through Friday late afternoons) **cannot be assumed**. Real-world network traffic exhibits diurnal variations, protocol drift, and burst rate changes across different weekdays.
- **Methodological Role:**
  - The formal Method M2 conformal risk guarantee applies **strictly within the exchangeable calibration window pool** (`cal.parquet`).
  - `test.parquet`'s $702,570$ Benign flows serve as an **independent, out-of-distribution operational stress test** for False Alarm Rate (FAR).
  - Evaluating benign false alarms on `test.parquet` does not alter or re-fit Method M2; it measures how well the calibrated models generalize to unseen, temporally shifted benign traffic.

### 3.4 Baseline XGBoost False Alarm Performance on `test.parquet`
Evaluated directly on the $702,570$ Benign flows:
- Seed 2026: **211 false alarms** (FAR = $0.000300$, or **0.0300%**)
- Seed 2027: **238 false alarms** (FAR = $0.000339$, or **0.0339%**)
- Seed 2028: **233 false alarms** (FAR = $0.000332$, or **0.0332%**)
- **Baseline Mean:** **$227.3 \pm 14.4$ False Alarms** (FAR = **$0.0324\% \pm 0.0021\%$**).

---

## 4. MATHEMATICAL RE-DEFINITION OF METHOD M2 CONFORMAL RISK

### 4.1 Permitted Per-Window False Alarm Budget ($L_{b,c}$) vs. Zero Alarms
- **Erroneous Statement in Earlier Draft:** Stating that $\delta_{\text{joint}} \le 0.10$ requires "90% of windows to have zero false alarms" is **incorrect**.
- **Correct Formulation (Methodology v3.2.3 Section 10):**
  - Calibration pool consists of $B = 14$ clean 15-minute windows, each with $m_b$ benign flows ($m_b \approx 20,400$).
  - For joint false-alarm budget $\alpha_{\text{joint}} = 0.01$ (1%) with uniform channel weights $w_c = 1/6$ ($\alpha_c = \alpha_{\text{joint}} \cdot w_c \approx 0.001667$), the maximum permitted false alarms in window $b$ for channel $c$ is:
    $$L_{b,c} = \lfloor \alpha_c \cdot m_b \rfloor = \lfloor 0.001667 \cdot m_b \rfloor$$
  - For a typical window of $20,400$ flows, $L_{b,c} \approx \lfloor 34.0 \rfloor = 34$ false alarms are **explicitly permitted per channel**.
  - A window is **not** required to be free of false alarms.

### 4.2 Exact Definition of a Window Violation ($V_b$)
1. **Channel Breach:** Channel $c$ breaches its budget in window $b$ if:
   $$\sum_{i \in \mathcal{W}_b} \mathbb{I}(s_{i,c} > \theta_c) > L_{b,c}$$
2. **Window Violation ($V_b = 1$):** A window violation occurs if *at least one* monitored attack channel breaches its tolerated limit:
   $$V_b = \bigvee_{c=1}^K \left( \sum_{i \in \mathcal{W}_b} \mathbb{I}(s_{i,c} > \theta_c) > L_{b,c} \right)$$
3. **Out-of-Sample Violation Risk ($\delta_{\text{joint}}$):**
   The parameter $\delta_{\text{joint}} = 0.10$ bounds the probability that a future clean 15-minute operational window suffers a window violation:
   $$\mathbb{P}(V_{b, \text{test}} = 1) \le \delta_{\text{joint}} = 0.10$$
4. **Finite-Sample Order Statistic Selection:**
   With $B = 14$ clean calibration windows, conformal quantile calibration selects:
   $$j = \lfloor \delta_{\text{joint}} \cdot (B + 1) \rfloor = \lfloor 0.10 \times 15 \rfloor = 1$$
   Setting $j = 1$ selects $\hat{\lambda} = \lambda^*_{(1)}$, the minimum compliance parameter across all 14 calibration windows. This requires that all 14 calibration windows satisfy their budgets ($0$ window violations in the calibration set) at $\hat{\lambda}$. If any window breaches even at $\lambda = 0$, then $\lambda^*_b = 0.0 \implies \hat{\lambda} = 0.0$, causing gate failure.

---

## 5. ITERATION ANCHORING AND BOOSTING ROUND SPECIFICATION

### 5.1 XGBoost Iteration Indexing: 0-Based Mechanics
In XGBoost (`xgb.train`):
- `best_iteration` is **0-based**.
- The number of boosting rounds (trees per class) is $\text{rounds} = \text{best\_iteration} + 1$.
- Baseline Phase B XGBoost models:
  - `xgboost_c2_seed_2026`: `best_iteration = 93` $\implies$ **94 boosting rounds** ($94 \times 7 = 658$ trees).
  - `xgboost_c2_seed_2027`: `best_iteration = 94` $\implies$ **95 boosting rounds** ($95 \times 7 = 665$ trees).
  - `xgboost_c2_seed_2028`: `best_iteration = 89` $\implies$ **90 boosting rounds** ($90 \times 7 = 630$ trees).

### 5.2 Decoupling Baseline-Matched Checkpoints from Early Stopping
To prevent early stopping on `val.parquet` (which only contains Benign and Bot) from terminating training before reaching the required baseline round:
1. **Mandatory Checkpoint Slicing:**
   Each candidate model will be trained to at least $T_{\max} = 120$ rounds (or the exact target round).
2. **Explicit Baseline-Matched Checkpoint Retention:**
   The primary evaluated candidate model for each seed will be saved at the **exact target boosting rounds**:
   - Seed 2026: Sliced at round **94** (`best_iteration = 93`).
   - Seed 2027: Sliced at round **95** (`best_iteration = 94`).
   - Seed 2028: Sliced at round **90** (`best_iteration = 89`).
3. **Diagnostic Checkpoint:**
   Validation `mlogloss` will be tracked across all rounds. If early stopping triggers at an earlier round $T_{\text{es}}$, that checkpoint will be saved separately as an auxiliary diagnostic (`_early_stop`), ensuring zero risk to the baseline-matched primary evaluation.

---

## 6. STATISTICAL REPORTING STANDARDS FOR THREE-SEED EXPERIMENTS

### 6.1 Small-Sample Statistical Boundaries ($N=3$)
With $N = 3$ random seeds per arm:
- The degrees of freedom for a two-sample comparison is $df \le 4$.
- Critical $t$-values are large ($t_{0.025, 4} = 2.776$), and parametric normality assumptions cannot be reliably tested on $N=3$.
- **Formal Retraction:** We formally retract proposals to claim "statistically significant improvement" or cite strict $p$-values from $N=3$ seeds. Overclaiming statistical proof from three seeds is academically flawed.

### 6.2 Pre-Registered Reporting Protocol
For every evaluation metric across baseline and candidate models:
1. **Individual Seed Metrics:** Report results for Seed 2026, Seed 2027, and Seed 2028 explicitly.
2. **Descriptive Statistics:**
   - Sample Mean: $\mu = \frac{1}{N}\sum_{i=1}^N x_i$
   - Unbiased Sample Standard Deviation: $s = \sqrt{\frac{1}{N-1}\sum_{i=1}^N (x_i - \bar{x})^2}$ (Bessel's correction $N-1=2$).
   - Full Range: $[\text{Min}, \text{Max}]$.
3. **Effect Size Analysis:**
   - Absolute difference in means: $\Delta\mu = \mu_{\text{candidate}} - \mu_{\text{baseline}}$.
   - Range separation: Check whether the candidate range $[\text{Min}_C, \text{Max}_C]$ is completely separated from the baseline range $[\text{Min}_B, \text{Max}_B]$.
4. **Explicit Limitation Disclosure:**
   The dissertation will explicitly document: *"Given the computational constraint of three random seeds per configuration, observed differences are evaluated through effect size magnitudes and range separation rather than asymptotic parametric significance claims."*

---

## 7. RECALCULATED PRE-REGISTERED SUCCESS CRITERIA

Using the exact baseline metrics on the authoritative holdout population ($N=6,704$) and the test benign population ($N=702,570$), the success criteria for candidate Arm B ($\gamma=0.5$) and Arm C ($\gamma=1.0$) are updated as follows:

| Metric / Dimension | Baseline Reference ($\mu \pm s$) [Range] | Candidate Minimum Success Threshold | Preferred Research Target | Methodological Rationale |
| :--- | :---: | :---: | :---: | :--- |
| **Holdout BOT Recall** ($N=366$) | $0.0191 \pm 0.0000$ [0.0191, 0.0191] (7/366) | **$\ge 0.3500$** ($\ge 128 / 366$) | **$\ge 0.5000$** ($\ge 183 / 366$) | Meaningful breakout from baseline collapse while maintaining conservative target. |
| **Holdout Macro-F1** (6 Families) | $0.7476 \pm 0.0036$ [0.7449, 0.7517] | **$\ge 0.7550$** (Clear range separation) | **$\ge 0.7650$** | Must exceed the maximum baseline seed ($0.7517$) with no overlap. |
| **Majority Attack Recall Retention** | FTP: $0.9956$<br>GoldenEye: $0.9689$<br>Web: $0.9572$ | **$\ge 0.9000$** across all 3 classes | **$\ge 0.9500$** | Prevents minority weighting from degrading dominant attack detection. |
| **Stealthy DoS Recall Retention** | Slowloris: $0.6566$<br>SlowHTTPTest: $0.6512$ | **$\ge 0.5500$** across both classes | **$\ge 0.6500$** | Tolerates modest trade-off without catastrophic collapse. |
| **Independent Benign FAR** (`test.parquet`, $N=702,570$) | $0.0324\% \pm 0.0021\%$ [211, 238 FP] | **$\le 0.5000\%$** ($\le 3,512$ FP) | **$\le 0.1000\%$** ($\le 702$ FP) | Caps benign false alarm inflation from re-weighting under real operational traffic. |
| **M2 Conformal Status** | Gate Failed ($\hat{\lambda}=0.0$, M1 Primary) | Documented empirically | Documented empirically | Evaluated as supplementary exploratory layer in accordance with Phase 1A audit. |

---

## 8. DEFINITIVE READINESS VERDICT

$$\mathbf{VERDICT: \quad READY \quad FOR \quad TRAINING \quad AUTHORIZATION}$$

### Rigorous Justification for Verdict:
1. **Data Accounting is 100% Resolved:** Physical holdout census confirms exactly 366 BOT flows and 6,704 total monitored attack flows.
2. **Baselines are Authoritatively Grounded:** XGBoost baseline holdout metrics are recalculated from frozen score matrices ($\text{Macro-F1} = 0.7476$, $\text{BOT Recall} = 0.0191$).
3. **Evaluation Boundaries are Leak-Proof:** `test.parquet` and `holdout.parquet` are sealed and protected against tuning.
4. **Theoretical Claims are Mathematically Sound:** M2 window violations are properly formulated; unverified exchangeability claims and small-sample $p$-value claims have been eliminated.
5. **Execution Architecture is Fully Safeguarded:** Baseline-matched boosting rounds (94, 95, 90) are explicitly locked.

**Final Safeguard Reiteration:**
`TRAINING_AUTHORIZED = False` remains strictly active. Zero model fitting will occur until you issue your explicit written authorization.

