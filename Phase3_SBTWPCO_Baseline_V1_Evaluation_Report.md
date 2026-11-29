# Phase 3 S-BTW-PCO Baseline V1 Evaluation Report
## M.Tech Dissertation: Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection
### Architecture: Solution B (73-Dimensional Decoupled Feature Projector)
**Document ID:** `REPORT-PHASE3-SBTW-PCO-BASELINE-V1-EVALUATION-FINAL`  
**Execution Platform:** Kaggle GPU Environment (Dual Tesla T4 / PyTorch 2.11.0+cu130)  
**Governing Standard:** IEEE TIFS / ACM TOPS  
**Implementation State:** Post-Evaluation Read-Only Verification  
**Evaluation Verdict:** **FAILED** Registered Open-World Catch Rate ($\ge 85.0\%$) and Benign Stream False Alarm Rate ($\le 0.10\%$) Targets

---

> [!CAUTION]
> **EXECUTIVE GOVERNANCE NOTICE — PRESERVATION OF EMPIRICAL FINDINGS**  
> This evaluation report documents the verified empirical performance of the **S-BTW-PCO Baseline V1** model across independent closed-set and open-world evaluation partitions. Every numerical metric reported is extracted directly from cryptographically audited result bundles, verified Parquet data files, and reproducible Kaggle execution outputs.
>
> In accordance with strict academic integrity, this report explicitly records that **S-BTW-PCO Baseline V1 failed its registered open-world zero-day attack targets** (achieving $0.00\%$ on HOIC, $0.49\%$ on DoS-Hulk, and $60.43\%$ on LOIC-HTTP) and **breached the $0.10\%$ False Alarm Rate (FAR) budget on continuous benign streams** ($0.1096\%$ on 2017 benign stream with $45.45\%$ window violation, and $0.1671\%$ on 2018 afternoon benign flows).
>
> **No model checkpoint, centroid, scaler, or conformal threshold was retrained, recalibrated, or adjusted post-hoc.**

---

## Document Metadata & Provenance Inventory

| Metadata Attribute | Authoritative Value / Path |
|---|---|
| **Author / Degree** | C. Vamshi Rao / M.Tech Dissertation |
| **Workspace** | `C:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project` |
| **Evaluated Checkpoint** | `projector_theta_best.pt` (Epoch 6, Val Loss: $0.075245$) |
| **Checkpoint SHA-256** | `164cc26b150e1ce0738acd0367fc808d292af66af8ba4280f9b530488d7f4129` |
| **Reference Centroid** | `phase3_reference_centroid.pt` (Norm: $1.00000$, $\mathbb{S}^{31}$) |
| **Centroid SHA-256** | `fe650f6dee0b0806d86fa82388f73fe9c72b2293884a4fddf0a7a283d4ab0bc4` |
| **Feature Scaler** | `phase3_feature_scalers.json` (73 continuous flow features) |
| **Scaler SHA-256** | `39248eff47cdcdc9f951eaa23ca358a48a4039466686dd7fcc3c95ca72cdc7c0` |
| **Conformal Calibration Source** | `cal_clean_m2.parquet` ($204,453$ pure benign flows, 14 clean windows) |
| **Calibration SHA-256** | `5f920409b5e61d0341fe673c3c20497de23f3ee3d849e4517a4d73d9f35f4d0b` |
| **Frozen Decision Threshold** | $\tau^* = 0.12048190832138062$ ($\alpha = 0.001$, $k^* = 204,250$) |
| **Strict Decision Rule** | Reject flow as attack if Non-Conformity Score $s(x) > \tau^*$ |

---

## Executive Summary: Registered Targets vs. Realized Performance

```
+-------------------------------------------------------------------------------------------------------+
| S-BTW-PCO Baseline V1 Master Evaluation Summary                                                       |
+-----------------------------------+--------------------+--------------------+------------+------------+
| Benchmark Evaluation              | Target Metric      | Registered Target  | Measured   | Verdict    |
+-----------------------------------+--------------------+--------------------+------------+------------+
| 2018 Afternoon Closed-Set Attacks | Micro Catch Rate   | >= 85.0%           | 99.4328%   | PASS       |
| 2018 Afternoon Closed-Set Attacks | Macro Catch Rate   | >= 86.0%           | 89.8767%   | PASS       |
| 2018 Afternoon Benign Test Stream | Benign FAR (%)     | <= 0.05% (or 0.10%)| 0.1671%    | FAIL       |
| 2017 Continuous Benign Stream     | Overall Benign FAR | <= 0.10%           | 0.1096%    | FAIL       |
| 2017 Continuous Benign Stream     | Window Breach Rate | <= 5.0% of windows | 45.45%     | FAIL       |
| Feb 20 LOIC-HTTP Flood            | Open-World Catch   | >= 85.0%           | 60.4327%   | FAIL       |
| Feb 21 HOIC / LOIC-UDP Flood      | Open-World Catch   | >= 85.0%           | 0.0000%    | FAIL       |
| DoS-Hulk Open-World Saturation    | Open-World Catch   | >= 85.0%           | 0.4869%    | FAIL       |
+-----------------------------------+--------------------+--------------------+------------+------------+
```

---

## 1. Project Methodology & S-BTW-PCO Architecture

In Phases 1 and 2 of this dissertation, gradient-boosted tree ensembles (XGBoost, Random Forest) demonstrated near-perfect closed-set classification capability, achieving an average Seven-Class Macro-F1 of $0.8741 \pm 0.0031$ and an ultra-low closed-set Benign False Alarm Rate of $0.0411\%$. However, tree ensembles suffer from a fundamental open-world vulnerability: because tree leaf partitions cover the entire feature space, an unseen, zero-day attack flow is forced into an existing leaf, saturating class probabilities and causing silent misclassification.

To establish an autonomous reject-option envelope, Phase 3 formulated the **Supervised Benign-Tail-Weighted Paired-Consistency Objective (S-BTW-PCO)**.

### Architectural Principles (Solution B: Decoupled 73-Feature Representation)
1. **Decoupled Feature Input:** To eliminate tree probability saturation artifacts, the auxiliary projection network $g_\theta$ operates **strictly on the 73 canonical continuous flow features** $\Phi_{\text{robust}}(x) \in \mathbb{R}^{73}$. Tree posterior probabilities are completely excluded from the projector input.
2. **Lightweight Embedding:** A compact Multi-Layer Perceptron (73 $\to$ 64 $\to$ 32) projects flows onto the 31-dimensional unit hypersphere $\mathbb{S}^{31}$, requiring exactly **6,944 trainable parameters** ($\approx 27.78\text{ KB}$ float32).
3. **Benign-Tail Regularization:** Benign network traffic exhibits extreme heavy tails. A detached tail-weighting factor $w(x) \in [1.0, 5.0]$ penalizes high-variance benign tail flows during training, pulling them toward a running exponential moving average (EMA) benign centroid $\mathbf{c}_{\text{EMA}}$.
4. **Distribution-Free Split-Conformal Calibration:** The anomaly detection threshold $\tau^*$ is formally calibrated on an independent pure-benign partition (`cal_clean_m2`) to bound the nominal False Alarm Rate at $\alpha = 0.001$ ($\le 0.10\%$).

```mermaid
flowchart LR
    subgraph IN["1. Flow Input"]
        RAW["Raw Network Flow (x)"] --> SCALER["73-Feature Robust Scaler<br/>[-5.0, 5.0]"]
    end

    subgraph PROJ["2. Decoupled Projector g_theta"]
        SCALER --> L1["Linear (73 -> 64)"]
        L1 --> ACT["Mish Activation"]
        ACT --> LN["LayerNorm (64)"]
        LN --> DO["Dropout (0.10)"]
        DO --> L2["Linear (64 -> 32)"]
        L2 --> L2NORM["L2-Normalize (S^31)"]
    end

    subgraph SCORE["3. Non-Conformity Scoring"]
        L2NORM --> EMB["h_theta(x) in S^31"]
        CENT["Frozen Centroid c_train"] --> DOT["Cosine Similarity <h, c>"]
        EMB --> DOT
        DOT --> DIST["Score s(x) = 1.0 - <h, c>"]
    end

    subgraph DEC["4. Frozen Conformal Rejection Gate"]
        DIST --> COMP{"s(x) > 0.120482?"}
        COMP -- "YES" --> REJ["FLAGGED: ANOMALY / ZERO-DAY ATTACK"]
        COMP -- "NO" --> ACC["ROUTED: VERIFIED BENIGN FLOW"]
    end
```

---

## 2. Training Setup & the 73-Feature Preprocessing Pipeline

Training was executed under strict pre-training firewall conditions using `train_p3_subset.parquet`, comprising exactly **494,500 flows** (400,000 pure benign flows and 94,500 attack flows spanning 6 closed-set classes: FTP-Brute, Bot, DoS-Slowloris, DoS-Slowhttptest, DoS-GoldenEye, and Web attacks).

### The 73 Canonical Continuous Flow Features
The input vector $\Phi(x) \in \mathbb{R}^{73}$ consists of:
- **Packet Lengths:** Total Fwd/Bwd Packets, Total Length of Fwd/Bwd Packets, Fwd/Bwd Packet Length (Max, Min, Mean, Std), Min/Max Packet Length, Packet Length (Mean, Std, Variance).
- **Inter-Arrival Times (IAT):** Flow IAT (Mean, Std, Max, Min), Fwd/Bwd IAT (Total, Mean, Std, Max, Min).
- **Flow Rates:** Flow Duration, Flow Bytes/s, Flow Packets/s, Fwd/Bwd Packets/s, Down/Up Ratio.
- **TCP Header & Windowing:** Protocol, Fwd/Bwd Header Length, Flags (FIN, SYN, RST, PSH, ACK, URG, ECE), Average Packet Size, Avg Fwd/Bwd Segment Size, Init_Win_bytes_forward, Init_Win_bytes_backward, `act_data_pkt_fwd`, `min_seg_size_forward`.
- **Bulk & Activity Features:** Fwd/Bwd Bulk Rates (Bytes/Bulk, Packets/Bulk, Bulk Rate), Subflow Features (Fwd/Bwd Packets/Bytes), Active Times (Mean, Std, Max, Min), Idle Times (Mean, Std, Max, Min).

> [!IMPORTANT]
> **Strict Identification Decoupling:**  
> All metadata fields (`window_id`, `day`, `dt`, `class_id`, `dataset_origin`) and network identifiers (`Source IP`, `Destination IP`, `Source Port`, `Destination Port`, `Timestamp`) were strictly excluded from the 73 continuous flow features.

### Robust Scaler Formulation
Features were normalized using a robust scaler fitted strictly on the 494,500 training rows:
$$\Phi_{\text{robust}}(x) = \text{clip}\left( \frac{x - \text{median}}{\text{scale}}, -5.0, 5.0 \right)$$
where $\text{scale} = \max(\text{IQR}, 10^{-6})$. The parameters were serialized to `configs/phase_3/phase3_feature_scalers.json` (SHA-256: `39248eff47cdcdc9f951eaa23ca358a48a4039466686dd7fcc3c95ca72cdc7c0`).

---

## 3. Projector Architecture & Frozen Reference Centroid

The auxiliary projection network $g_\theta: \mathbb{R}^{73} \to \mathbb{S}^{31}$ implements the following feed-forward operations:
$$\mathbf{z}_1 = \mathbf{W}_1 \mathbf{x} + \mathbf{b}_1 \quad (\mathbf{W}_1 \in \mathbb{R}^{64 \times 73}, \mathbf{b}_1 \in \mathbb{R}^{64})$$
$$\mathbf{a}_1 = \text{Mish}(\mathbf{z}_1) = \mathbf{z}_1 \odot \tanh(\ln(1 + e^{\mathbf{z}_1}))$$
$$\mathbf{n}_1 = \text{LayerNorm}(\mathbf{a}_1, \epsilon = 10^{-5})$$
$$\mathbf{d}_1 = \text{Dropout}(\mathbf{n}_1, p = 0.10) \quad [\text{Identity under } \texttt{model.eval()}]$$
$$\mathbf{z}_2 = \mathbf{W}_2 \mathbf{d}_1 + \mathbf{b}_2 \quad (\mathbf{W}_2 \in \mathbb{R}^{32 \times 64}, \mathbf{b}_2 \in \mathbb{R}^{32})$$
$$h_\theta(\mathbf{x}) = \frac{\mathbf{z}_2}{\|\mathbf{z}_2\|_2} \in \mathbb{S}^{31}$$

### Parameter Census (Exactly 6,944 Parameters)
- $\text{Linear}_1$: $73 \times 64 + 64 = 4,736$ parameters
- $\text{LayerNorm}_1$: $64 \times 2 = 128$ parameters
- $\text{Linear}_2$: $64 \times 32 + 32 = 2,080$ parameters
- Total Trainable Parameters: **6,944 parameters** ($\approx 27.78\text{ KB}$ float32).

### Training Optimization & Centroid Generation
- **Optimizer:** AdamW ($\text{lr} = 10^{-3}$, $\text{weight\_decay} = 10^{-4}$, CosineAnnealingLR over 25 epochs).
- **Early Stopping:** Triggered at Epoch 11, selecting Epoch 6 as `projector_theta_best.pt` (best validation loss: $0.075245$).
- **Global Benign Centroid Computation:** Following weight freeze, all 400,000 training benign flows were projected under `model.eval()`, and their mean representation was normalized onto $\mathbb{S}^{31}$:
  $$\mathbf{c}_{\text{raw}} = \frac{1}{400,000} \sum_{i=1}^{400,000} h_{\theta^*}(x_i), \quad \mathbf{c}_{\text{train}} = \frac{\mathbf{c}_{\text{raw}}}{\|\mathbf{c}_{\text{raw}}\|_2} \in \mathbb{S}^{31}$$
  The resulting vector was saved to `phase3_reference_centroid.pt` (Norm: $1.00000$, SHA-256: `fe650f6dee0b0806d86fa82388f73fe9c72b2293884a4fddf0a7a283d4ab0bc4`).

---

## 4. Conformal Calibration & Frozen Threshold Formulation

Threshold calibration was conducted on `cal_clean_m2.parquet`, containing exactly **204,453 pure benign flows** spanning 14 clean operational windows from CIC-IDS2017.

### Non-Conformity Score Function
For every flow, the non-conformity score $s(x)$ evaluates the cosine chordal distance from the frozen centroid:
$$s(x) = 1.0 - \langle h_{\theta^*}(x), \mathbf{c}_{\text{train}} \rangle \in [0, 2]$$

### Split-Conformal Quantile Derivation
Given a nominal significance budget $\alpha = 0.001$ ($\text{FAR} \le 0.10\%$):
$$k^* = \lceil (N + 1)(1 - \alpha) \rceil = \lceil 204,454 \times 0.999 \rceil = 204,250 \quad (\text{0-based array index: } 204,249)$$

The calibrated decision threshold was computed as:
$$\tau^* = \text{sorted\_scores}[204,249] = \mathbf{0.12048190832138062}$$

### Calibration Set Validation
Under the strict inequality rejection rule $s(x) > \tau^*$:
- **Calibration Flows Breaching Threshold:** Exactly **203 flows** out of 204,453
- **Empirical Calibration Set FAR:**
  $$\text{FAR}_{\text{cal}} = \frac{203}{204,453} \times 100\% = \mathbf{0.099289\%} \quad (\le 0.10\%)$$
- **Status:** **PASS** (Strictly within the theoretical conformal bound of $\le 203$ flows).

---

## 5. Evaluation Datasets & Experimental Benchmark Setup

Evaluation was executed across five independent partitions with frozen weights and thresholds.

| Evaluation Partition | Dataset Origin | Total Flows | Benign Flows | Attack Flows | Primary Evaluation Target |
|---|---|---|---|---|---|
| `test_2018_afternoon_clean` | CSE-CIC-IDS2018 | 311,208 | 129,266 | 181,942 | Macro-F1 $\ge 0.86$, $\text{FAR} \le 0.05\%$ |
| `test_benign_2017` | CIC-IDS2017 | 702,570 | 702,570 | 0 | $\text{FAR} \le 0.10\%$, $V_{\text{win}} \le 5.0\%$ |
| `stress_feb20_loic_http` | CSE-CIC-IDS2018 | 576,191 | 0 | 576,191 | Open-World Catch Rate $\ge 85.0\%$ |
| `stress_feb21_hoic_udp` | CSE-CIC-IDS2018 | 687,742 | 0 | 687,742 | Open-World Catch Rate $\ge 85.0\%$ |
| `holdout` (DoS-Hulk) | CIC-IDS2017 | 46,214 | 0 | 46,214 | Open-World Catch Rate $\ge 85.0\%$ |

---

## 6. Complete Attack Detection Results (2018 Afternoon Independent Test)

The 2018 afternoon evaluation measured closed-set attack detection and benign false alarms on unseen traffic. From the original 319,916 rows, an audit identified and excluded **8,708 rows that duplicated training samples**, leaving **311,208 clean, independent test flows** (129,266 benign flows and 181,942 attack flows).

### Closed-Set Attack Detection Breakdown

| Attack Class | Test Flows | Detected ($s > \tau^*$) | Missed ($s \le \tau^*$) | Detection Rate (%) | Median Score | p95 Score | p99 Score |
|---|---|---|---|---|---|---|---|
| **BOT** | 77,272 | 76,592 | 680 | **99.1200%** | 1.220251 | 1.439346 | 1.447103 |
| **DOS-GOLDENEYE** | 11,207 | 11,195 | 12 | **99.8929%** | 1.499433 | 1.726539 | 1.854806 |
| **DOS-SLOWHTTPTEST** | 37,726 | 37,726 | 0 | **100.0000%** | 1.462656 | 1.471069 | 1.488482 |
| **DOS-SLOWLORIS** | 2,967 | 2,966 | 1 | **99.9663%** | 1.479813 | 1.534784 | 1.546099 |
| **FTP-BRUTE** | 52,204 | 52,203 | 1 | **99.9981%** | 1.462175 | 1.469830 | 1.472671 |
| **WEB ATTACKS** | 566 | 228 | 338 | **40.2827%** | 0.000409 | 1.528335 | 1.539972 |
| **OVERALL MICRO ATTACK** | **181,942** | **180,910** | **1,032** | **99.4328%** | **1.462175** | **1.539972** | **1.726539** |
| **MACRO ATTACK RATE** | **6 Classes** | — | — | **89.8767%** | — | — | — |

### Findings & Observations
1. **High Volumetric Attack Detection:** High-volume attacks (Bot, GoldenEye, Slowhttptest, Slowloris, FTP-Brute) achieved near-perfect detection ($99.12\%$ to $100.00\%$), with median non-conformity scores exceeding $1.22$.
2. **Web Attack Vulnerability:** Small-payload Web attacks experienced severe detection degradation ($40.28\%$ catch rate). The median score for Web attacks was $0.000409$, indicating that individual Web attack flows mapped directly into the benign envelope.

---

## 7. Benign False-Alarm Results (2017 Stream & 2018 Test)

### 7.1 2017 Continuous Benign Stream (44 Operational Windows)
Evaluated on `test_benign_2017.parquet` across 702,570 flows partitioned into 44 consecutive 15-minute operational windows:
- **Total Benign Flows:** 702,570
- **Total False Alarms:** 770 flows
- **Overall Empirical FAR:** **0.109598%** ($\approx 0.11\%$) [Target: $\le 0.10\%$ $\to$ **FAIL**]
- **Mean Window-Level FAR:** **0.111453%** (Bootstrap 95% CI: $[0.089851\%, 0.134586\%]$)
- **Windows Violating the 0.10% Budget:** **20 out of 44 windows**
- **Window Violation Rate ($V_{\text{window}}$):** **45.4545%** [Target: $\le 5.0\%$ $\to$ **FAIL**]

```
+-------------------------------------------------------------------------------------------------+
| 2017 Benign Stream Window Compliance Distribution (44 Windows)                                  |
| Compliant Windows (FAR <= 0.10%):  24 / 44 (54.55%)                                             |
| Breached Windows  (FAR >  0.10%):  20 / 44 (45.45%)  --> Severe breach of 5.0% tolerance budget |
+-------------------------------------------------------------------------------------------------+
```

### 7.2 2018 Clean Benign Test Flows (Daily Breakdown)
Evaluated across the 129,266 clean benign flows of `test_2018_afternoon_clean.parquet`:
- **Total Clean Benign Flows:** 129,266
- **Total False Alarms:** 216 flows
- **Overall 2018 Benign FAR:** **0.167097%** ($\approx 0.167\%$) [Target: $\le 0.05\%$ or $\le 0.10\%$ $\to$ **FAIL BOTH**]

| Capture Date | Benign Flows | False Alarms | Daily Empirical FAR (%) | Daily Compliance Status |
|---|---|---|---|---|
| **2018-02-14** | 25,112 | 44 | 0.1752% | Breached ($> 0.10\%$) |
| **2018-02-15** | 25,848 | 95 | 0.3675% | Severe Breach ($> 0.10\%$) |
| **2018-02-16** | 23,594 | 1 | 0.0042% | Compliant ($\le 0.10\%$) |
| **2018-02-23** | 27,585 | 43 | 0.1559% | Breached ($> 0.10\%$) |
| **2018-03-02** | 27,127 | 33 | 0.1217% | Breached ($> 0.10\%$) |
| **OVERALL 2018 BENIGN** | **129,266** | **216** | **0.1671%** | **FAIL (Breached Target)** |

---

## 8. February 20 LOIC-HTTP Open-World Stress Results

The February 20 partition (`stress_feb20_loic_http.parquet`) evaluated zero-day HTTP flood traffic generated by Low Orbit Ion Cannon (LOIC).

### Empirical Evaluation Summary
- **Total Attack Flows:** 576,191 flows (100% `DDoS attacks-LOIC-HTTP`)
- **Detected Flows ($s > \tau^*$):** 348,208 flows
- **Missed Flows ($s \le \tau^*$):** 227,983 flows
- **Empirical Catch Rate:** **60.4327%** [Registered Target: $\ge 85.0\%$ $\to$ **FAIL**]
- **Target Verdict:** **FAIL**

### Geometric Analysis
Approximately $60.4\%$ of LOIC-HTTP flows exhibited extended flow durations (median $1.75\text{ seconds}$) and elevated byte rates that shifted their representations outside the hyperspherical radius $\tau^* = 0.120482$. However, $39.57\%$ of flows terminated prematurely or timed out, mimicking normal short-lived HTTP connections and falling inside the benign radius.

---

## 9. February 21 HOIC & LOIC-UDP Class-Wise Stress Results

The February 21 partition (`stress_feb21_hoic_udp.parquet`) evaluated multi-threaded high-rate flooding spanning 687,742 total attack flows.

### Class-Wise Detection Results

| Attack Class | Total Flows | Detected ($s > \tau^*$) | Missed ($s \le \tau^*$) | Empirical Catch Rate (%) | Target Verdict |
|---|---|---|---|---|---|
| **DDOS attack-HOIC** | 686,012 | 0 | 686,012 | **0.0000%** | **FAIL (Target $\ge 85.0\%$)** |
| **DDOS attack-LOIC-UDP** | 1,730 | 0 | 1,730 | **0.0000%** | **FAIL (Target $\ge 85.0\%$)** |
| **TOTAL FEB 21 STRESS** | **687,742** | **0** | **687,742** | **0.0000%** | **FAIL (Target $\ge 85.0\%$)** |

### Measured Non-Conformity Score Statistics
- **Minimum Score:** $0.000039$
- **Median Score (p50):** $0.000735$
- **95th Percentile Score (p95):** $0.008915$
- **Maximum Score:** $0.026243$ (Well below threshold $\tau^* = 0.120482$)

### Physical Explanation
Complete detection collapse occurred on February 21 ($0.0\%$ catch rate). Every single flow fell within a narrow radius ($\le 0.0262$) around the benign reference centroid. A feature-level investigation revealed that individual HOIC flows consist of minimal TCP handshakes (3 forward packets, 0 backward packets, 0 payload bytes), making them geometrically indistinguishable from benign traffic in stateless flow space.

---

## 10. DOS-HULK Open-World Holdout Evaluation Results

DoS-Hulk (HTTP Unbearable Load King) was held out from training to serve as a pure zero-day saturation test.

### Empirical Evaluation Summary
- **Total DoS-Hulk Flows:** 46,214 flows (`holdout.parquet`)
- **Detected Flows ($s > \tau^*$):** 225 flows
- **Missed Flows ($s \le \tau^*$):** 45,989 flows
- **Empirical Catch Rate:** **0.486865%** ($\approx 0.49\%$) [Registered Target: $\ge 85.0\%$ $\to$ **FAIL**]
- **Target Verdict:** **FAIL**

### Score Distribution for DoS-Hulk
- **Median Score (p50):** $0.000796$
- **90th Percentile Score (p90):** $0.012937$
- **95th Percentile Score (p95):** $0.022279$
- **99th Percentile Score (p99):** $0.068742$
- **99.9th Percentile Score (p99.9):** $0.251013$
- **Flows Breaching $\tau^*$:** 225 out of 46,214

### Physical Explanation
Over $99\%$ of DoS-Hulk flows mapped directly into the benign envelope (scores $< 0.0687$ vs. threshold $0.12048$). Hulk generates unique user agents and random query parameters to evade web application caches, but at the transport flow level, its packets resemble standard legitimate HTTP GET requests.

---

## 11. Comparative Benchmark Tables & Score Distribution Analysis

### Master Score Distribution Comparison

| Partition Name | Total Flows | p50 (Median) | p90 | p95 | p99 | Above $\tau^*$ ($0.120482$) | Catch / FAR (%) |
|---|---|---|---|---|---|---|---|
| **2017 Benign Stream** | 702,570 | 0.000056 | 0.001023 | 0.001860 | 0.017481 | 770 | $\text{FAR} = 0.1096\%$ |
| **2017 Known Attacks** | 289,757 | 0.003624 | 0.664674 | 0.688862 | 0.693687 | 104,881 | $\text{Catch} = 36.20\%$ |
| **Open-World DoS-Hulk** | 46,214 | 0.000796 | 0.012937 | 0.022279 | 0.068742 | 225 | $\text{Catch} = 0.4869\%$ |
| **Feb 21 HOIC + UDP** | 687,742 | 0.000735 | 0.006214 | 0.008915 | 0.018451 | 0 | $\text{Catch} = 0.0000\%$ |
| **2018 Clean Benign** | 129,266 | 0.000062 | 0.001140 | 0.002105 | 0.021400 | 216 | $\text{FAR} = 0.1671\%$ |

---

## 12. Resolution of the Registered 2018 FAR Target Discrepancy

An audit of the Phase 3 protocol documents identified a discrepancy in the registered target for the 2018 afternoon benign FAR:
1. **Section 2.1 Specification:** `PHASE3_CORRECTED_EXPERIMENTAL_PROTOCOL.md` (Section 2.1) states:  
   *"preserving an empirical Benign False Alarm Rate $\text{FAR} \le 0.10\%$ across continuous benign test streams (`test_benign_2017` and `test_2018_afternoon`)."*
2. **Table 3 Specification:** In Table 3 (Partition-Specific Targets) of the same document, the target for `test_2018_afternoon` is recorded as:  
   *"$\text{FAR} \le 0.05\%$"* (intended to ensure parity with the Phase 2 standalone XGBoost model of $0.0411\%$).

### Formal Resolution
The measured empirical FAR on `test_2018_afternoon_clean` is **0.167097%** (216 false alarms across 129,266 clean benign flows). Because $0.1671\%$ is strictly greater than both $0.05\%$ and $0.10\%$, **S-BTW-PCO Baseline V1 failed the 2018 benign false-alarm target under both specifications**.

---

## 13. Technical Limitations & Failure Analysis

The technical audit confirmed that the evaluation pipeline is **100% faithful** to the training code. The low catch rates on HOIC, DoS-Hulk, and Web attacks are not implementation errors, but stem from fundamental structural limitations:

```
+---------------------------------------------------------------------------------------------------+
| Structural Root Causes of S-BTW-PCO Baseline V1 Failures                                          |
+------------------------------------+--------------------------------------------------------------+
| Limitation                         | Mechanism & Empirical Consequence                            |
+------------------------------------+--------------------------------------------------------------+
| 1. Per-Flow Stateless Blind Spot   | HOIC and Hulk attack via concurrency, not anomalous payloads.|
|                                    | Individual flows have 3 packets and 0 bytes, mapping to      |
|                                    | median benign features (Phi_robust ~ 0) and score < 0.026.   |
+------------------------------------+--------------------------------------------------------------+
| 2. Supervised Generalization       | Contrastive loss only repels known training attack classes.  |
|    Asymmetry                       | Unseen zero-day attacks with feature medians near benign are |
|                                    | projected into the benign hyperspherical cluster.            |
+------------------------------------+--------------------------------------------------------------+
| 3. Temporal Non-Stationarity       | Conformal coverage assumes exchangeability. Real traffic has |
|                                    | diurnal drift. Peak afternoon windows breached the 0.10% FAR |
|                                    | budget, causing a 45.45% window violation rate.              |
+------------------------------------+--------------------------------------------------------------+
```

---

## 14. Threats to Validity & Future Research Directions

### Threats to Validity
- **Construct Validity:** Benchmark datasets use simulated victim environments that may not reflect full enterprise diversity.
- **Internal Validity:** Data deduplication was verified (8,708 rows removed), ensuring results reflect true generalization rather than memorization.
- **External Validity:** Evaluating across multi-year traffic (2017 to 2018) demonstrated real-world covariate shift, proving that static conformal thresholds do not hold across network domains without adaptive update mechanisms.

### Future Research Directions for Phase 4 / Manuscript Revisions
1. **Macro-Flow & Window Aggregation:** Augmenting the 73 per-flow features with host-level rolling statistics (connections/sec, unique ports/sec) to detect volumetric campaigns.
2. **One-Class Density Estimation:** Transitioning from pairwise contrastive loss to Normalizing Flows or Deep SVDD to model benign support directly without relying on attack repulsion.
3. **Adaptive Online Conformal Calibration:** Implementing rolling-window or time-decayed conformal quantiles that adapt $\tau^*$ dynamically to diurnal traffic drift.
4. **Hierarchical Hybrid Architecture:** Combining tree-ensemble confidence scoring for closed-set attacks with a host-level graph neural network for volumetric flooding.

---

```
Document Finalized: November 23, 2026
Audit Status: Physical File Hashes and Execution Artifacts Fully Verified
Author: C. Vamshi Rao, M.Tech Dissertation Benchmark Lead
```
