# Chapter 3: Methodology and Mathematical Formulation

## 3.1 Problem Formalization and Mathematical Setting

### 3.1.1 Flow Space, Label Space, and Operational Time Windows
Let $\mathcal{X} \subseteq \mathbb{R}^d$ denote the $d$-dimensional continuous and discrete feature space representing statistical network flow characteristics, where $d = 74$ for the primary benchmark feature set. Let $\mathcal{Y} = \{0, 1, \dots, C\}$ denote the categorical label space, where:
- $y = 0$ corresponds to verified **`BENIGN`** background traffic.
- $y = c \in \{1, \dots, C\}$ corresponds to one of $C = 6$ active attack classes:
  1. `FTP-BRUTE` (FTP-Patator password guessing)
  2. `DOS-SLOWLORIS` (Low-rate application DoS Slowloris)
  3. `DOS-SLOWHTTPTEST` (Low-rate application DoS Slowhttptest)
  4. `DOS-GOLDENEYE` (Multi-thread HTTP DoS GoldenEye)
  5. `WEB` (Web Application Attacks: SQL Injection, XSS, Brute Force)
  6. `BOT` (ARES Botnet Command-and-Control)

Continuous network traffic is monitored over discrete chronological operational time windows:
$$\mathcal{W}_w = \left\{ (x_i, y_i, t_i) : t_i \in [T_{w}^{\text{start}}, T_{w}^{\text{end}}) \right\}, \quad w = 1, 2, \dots, W$$
where each complete operational window spans exactly $\Delta T = 15\text{ minutes}$ ($900\text{ seconds}$). Within window $w$, the total observed flow count is $N_w = |\mathcal{W}_w|$, and the subset of benign flows is denoted:
$$\mathcal{W}_w^{\text{benign}} = \{ (x_i, y_i) \in \mathcal{W}_w : y_i = 0 \}, \quad N_w^{\text{benign}} = |\mathcal{W}_w^{\text{benign}}|$$

### 3.1.2 Multi-Class Classifier and Decision Rules
Let $f : \mathcal{X} \to \Delta^{C}$ be a supervised multi-class scoring model (e.g., LightGBM, XGBoost, or Random Forest) trained on a disjoint training set $\mathcal{D}_{\text{train}}$, outputting a posterior probability vector over the simplex:
$$f(x) = \left[ \hat{P}_0(x), \hat{P}_1(x), \dots, \hat{P}_C(x) \right]^T, \quad \sum_{c=0}^C \hat{P}_c(x) = 1, \quad \hat{P}_c(x) \ge 0$$
An operational decision rule $\mathcal{D}$ maps the predicted probability vector $f(x)$ to an alert decision vector:
$$\mathbf{A}(x) = \left[ A_1(x), \dots, A_C(x) \right]^T \in \{0, 1\}^C$$
where $A_c(x) = 1$ indicates that the detector triggers a security alert for attack category $c$.

### 3.1.3 Operational False-Alarm Budgets and Window Loss
In a production SOC, security leadership pre-registers an operational **false-alarm budget** vector:
$$\mathbf{K} = [K_1, K_2, \dots, K_C]^T \in \mathbb{N}^C$$
representing the maximum allowable number of false alarms permitted for attack class $c$ within any 15-minute window. In accordance with governing methodology `NIDS_Methodology_Final_v3.2.3`, the target joint false-alarm budget is set to:
$$\mathbf{K} = [2, 3, 3, 3, 2, 2]^T$$
reflecting higher tolerance for low-rate probing and lower tolerance for high-severity intrusions (FTP brute-forcing, Web attacks, Botnet C2).

For any window $w$, the empirical false-alarm count for attack category $c$ is:
$$V_w(c) = \sum_{i \in \mathcal{W}_w^{\text{benign}}} A_c(x_i)$$
A **window false-alarm violation** occurs if the false-alarm count exceeds the permissible budget for *at least one* attack category:
$$\mathcal{E}_w = \bigcup_{c=1}^C \left\{ V_w(c) > K_c \right\}$$
The operational mandate is to guarantee that the joint window violation rate does not exceed a pre-specified significance budget $\alpha_{\text{joint}} = 0.01$:
$$P\left( \mathcal{E}_w \right) = P\left( \bigcup_{c=1}^C \{ V_w(c) > K_c \} \right) \le \alpha_{\text{joint}} = 0.01$$

---

## 3.2 Baseline Flow-Level Split Conformal Prediction (M1 / Layer D2)

### 3.2.1 Formulation of Flow-Level Non-Conformity
Under standard flow-level split conformal prediction (M1), calibration is performed on individual benign flows from a holdout calibration set $\mathcal{D}_{\text{cal}}^{\text{benign}} = \{(x_j, y_j = 0)\}_{j=1}^{n_{\text{cal}}}$. For each flow, the non-conformity score measures the model's confidence that the flow is malicious:
$$s_j = 1 - \hat{P}_0(x_j) = \sum_{c=1}^C \hat{P}_c(x_j)$$
For per-attack-type alerting, class-specific non-conformity scores are defined directly by the predicted attack probabilities:
$$s_{j, c} = \hat{P}_c(x_j), \quad c \in \{1, \dots, C\}$$

### 3.2.2 Quantile Threshold Determination
To satisfy a per-flow marginal false-positive budget $\alpha_c^{\text{flow}}$, classical conformal calibration computes the empirical quantile:
$$\hat{\tau}_c^{\text{flow}} = \text{Quantile}\left( 1 - \alpha_c^{\text{flow}}; \{ s_{1, c}, \dots, s_{n_{\text{cal}}, c} \} \cup \{\infty\} \right) = s_{(\lceil (n_{\text{cal}} + 1)(1 - \alpha_c^{\text{flow}}) \rceil), c}$$
The flow-level decision rule (Layer D2) triggers an alert if:
$$A_c^{\text{flow}}(x) = \mathbb{I}\left( \hat{P}_c(x) \ge \hat{\tau}_c^{\text{flow}} \right)$$

### 3.2.3 The Mathematical Inevitability of Window Violation Under Variable Volume
Suppose $A_c^{\text{flow}}(x_i)$ are independent Bernoulli trials with parameter $p_c \le \alpha_c^{\text{flow}}$. The false alarm count in window $w$ follows a Binomial distribution:
$$V_w(c) \sim \text{Binomial}(N_w^{\text{benign}}, p_c)$$
The probability that window $w$ breaches budget $K_c$ is:
$$P(V_w(c) > K_c \mid N_w^{\text{benign}}) = 1 - \sum_{k=0}^{K_c} \binom{N_w^{\text{benign}}}{k} p_c^k (1 - p_c)^{N_w^{\text{benign}} - k}$$
As benign traffic volume $N_w^{\text{benign}}$ grows during peak network hours:
$$\lim_{N_w^{\text{benign}} \to \infty} P(V_w(c) > K_c \mid N_w^{\text{benign}}) = 1.0$$
Because the empirical traffic volume in CIC-IDS2017 ranges from $1,200$ flows to over $26,000$ flows per 15-minute window, the fixed flow-level threshold $\hat{\tau}_c^{\text{flow}}$ guarantees that dense windows will experience frequent budget violations.

---

## 3.3 Proposed Window-Level Conformal Calibration Framework (M2 / Layer D5)

To resolve the scale mismatch, we formulate **Window-Level Conformal Calibration (M2)**. Rather than calibrating on individual flows, M2 calibrates directly across empirical time windows.

### 3.3.1 Clean Calibration Window Pool Definition ($B=14$, Decision D14)
Let the temporal calibration partition contain $W_{\text{cal}}$ nominal 15-minute windows. If an operational calibration window contains active attack flows injected during network penetration testing, those attack flows will generate true alarms that falsely inflate the observed violation counts $V_w(c)$, contaminating the calibration pool.

In strict compliance with **Decision D14** (`DROP_CONTAMINATED_WINDOWS`), all calendar calibration windows containing active attacks are identified and dropped:
$$\mathcal{B}_{\text{clean}} = \left\{ w \in \{1, \dots, W_{\text{cal}}\} : \sum_{i \in \mathcal{W}_w} \mathbb{I}(y_i \neq 0) = 0 \right\}$$
Across the five capture days of CIC-IDS2017, the nominal 20 calibration windows contain exactly 6 contaminated windows:
1. `Tuesday_W22` (14:08–14:23): Contains $1,308$ SSH-Patator flows $\to$ **DROPPED**
2. `Wednesday_W23` (14:12–14:27): Contains $5$ DoS slowloris flows $\to$ **DROPPED**
3. `Thursday_W22` (14:14–14:29): Contains $3$ Infiltration flows $\to$ **DROPPED**
4. `Friday_W20` (13:44–13:59): Contains $116$ PortScan flows $\to$ **DROPPED**
5. `Friday_W21` (13:59–14:14): Contains $111$ PortScan flows $\to$ **DROPPED**
6. `Friday_W22` (14:14–14:29): Contains $138$ PortScan flows $\to$ **DROPPED**

Dropping these 6 contaminated windows yields an uncontaminated calibration pool of exactly:
$$B = |\mathcal{B}_{\text{clean}}| = \mathbf{14 \text{ clean calibration windows}}$$
- **Monday (4 clean windows):** `Monday_W20`, `Monday_W21`, `Monday_W22`, `Monday_W23`
- **Tuesday (3 clean windows):** `Tuesday_W20`, `Tuesday_W21`, `Tuesday_W23`
- **Wednesday (3 clean windows):** `Wednesday_W21`, `Wednesday_W22`, `Wednesday_W24`
- **Thursday (3 clean windows):** `Thursday_W20`, `Thursday_W21`, `Thursday_W23`
- **Friday (1 clean window):** `Friday_W19` (0-based W18 / canonical W19)

$B = 14$ strictly satisfies the theoretical sample size floor ($B \ge 9$) required to compute finite-sample non-trivial quantiles.

### 3.3.2 Quantile Inflation and Optimization Algorithm
To guarantee that the joint window violation rate across $\mathcal{B}_{\text{clean}}$ satisfies the budget:
$$\frac{1}{B} \sum_{w \in \mathcal{B}_{\text{clean}}} \mathbb{I}\left( \bigcup_{c=1}^C \{ V_w(c; \boldsymbol{\tau}) > K_c \} \right) \le \alpha_{\text{joint}}$$
M2 introduces a parameterized threshold vector $\boldsymbol{\tau}(\lambda) = [\tau_1(\lambda), \dots, \tau_C(\lambda)]^T$, where:
$$\tau_c(\lambda) = \min\left( 1.0, \, \hat{\tau}_c^{\text{flow}} + \lambda \cdot (1.0 - \hat{\tau}_c^{\text{flow}}) \right), \quad \lambda \in [0, 1]$$
Here, $\lambda \ge 0$ acts as a **temperature-like quantile inflation factor**:
- When $\lambda = 0$, $\boldsymbol{\tau}(0) = \hat{\boldsymbol{\tau}}^{\text{flow}}$ (reverting to baseline flow-level conformal Layer D2).
- As $\lambda \to 1$, $\tau_c(\lambda) \to 1.0$, progressively suppressing false alarms until zero alarms are triggered.

The optimal inflation factor $\hat{\lambda}^*$ is found by solving the constrained optimization problem:
$$\begin{aligned}
\hat{\lambda}^* = \min_{\lambda \in [0, 1]} & \quad \lambda \\
\text{subject to} & \quad \frac{1}{B} \sum_{w \in \mathcal{B}_{\text{clean}}} \mathbb{I}\left( \bigcup_{c=1}^C \{ V_w(c; \boldsymbol{\tau}(\lambda)) > K_c \} \right) \le \alpha_{\text{joint}}
\end{aligned}$$
In our implementation, if baseline flow thresholds already breach the budget on $\mathcal{B}_{\text{clean}}$, the optimizer inflates $\lambda$ along a discrete grid $\Lambda = \{0.00, 0.01, \dots, 1.00\}$ until the joint empirical window violation constraint is satisfied.

---

## 3.4 Decision Hierarchy (Layers D0 through D5)

To systematically isolate the contribution of each calibration component, the methodology defines an explicit six-layer decision hierarchy:

1. **Layer D0 (Uncalibrated Argmax):**  
   Standard maximum a posteriori decision rule:
   $$A_c^{(D0)}(x) = \mathbb{I}\left( c = \arg\max_{k \in \{0, \dots, C\}} \hat{P}_k(x) \land c \neq 0 \right)$$
2. **Layer D1 (Flow-Tuned Baseline):**  
   Heuristic class-specific probability thresholds tuned on the Validation partition to maximize validation F1-score without formal coverage guarantees.
3. **Layer D2 (Flow-Level Split Conformal Baseline):**  
   Standard split-conformal quantile thresholds $\hat{\tau}_c^{\text{flow}}$ calibrated marginally on benign calibration flows at significance $\alpha_c$.
4. **Layer D3 (Pooled Non-Conformity):**  
   Conformal calibration using a single pooled scalar anomaly score $s(x) = 1 - \hat{P}_0(x)$ against a unified scalar budget $K_{\text{total}} = \sum_{c=1}^C K_c$.
5. **Layer D4 (M1 Flow with Per-Class Margins):**  
   Class-specific flow-level conformal prediction incorporating Bonferroni correction $\alpha_c = \alpha_{\text{joint}} / C$.
6. **Layer D5 (M2 Window-Calibrated Conformal):**  
   The proposed window-level calibrated threshold vector $\boldsymbol{\tau}(\hat{\lambda}^*)$ optimized over the 14 clean calibration windows.

---

## 3.5 Primary Dataset & Experimental Data Pipeline

### 3.5.1 Official UNB CIC-IDS2017 Ingestion & Cryptographic Verification
The experimental pipeline ingests the complete official UNB CIC-IDS2017 distribution (`GeneratedLabelledFlows.zip`). The archive SHA-256 digest (`7bdbef286f8893f31c6db12105fa097fa5c2dcc6733179037a08129d150ea27a`) and all 8 constituent CSV files are cryptographically verified before processing (Table 3.1).

### Table 3.1: Official UNB CIC-IDS2017 Raw CSV File Census and SHA-256 Digests

| Raw CSV File Name | File Size (Bytes) | Valid Rows | SHA-256 Digest |
| :--- | :---: | :---: | :--- |
| `Monday-WorkingHours.pcap_ISCX.csv` | 268,649,908 | 529,918 | `96f26aea87d513073769b48ce204c2921791149e1c6225f7db65a3fed7973820` |
| `Tuesday-WorkingHours.pcap_ISCX.csv` | 174,696,560 | 445,909 | `ae9c88e10c41a8eb1ff454ae98bc513454925097d0b0b57180f94e79de445815` |
| `Wednesday-workingHours.pcap_ISCX.csv` | 285,642,925 | 692,703 | `ed538e85b84181e8897dedb3d37d365982f44b27eccd67c477581a8b65f3d170` |
| `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv` | 92,030,223 | 170,366 | `e3deaff483d18b53b100a441dff9b8919416df8876b4edcc0f0d1e4bf48397d0` |
| `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv` | 108,723,183 | 288,602 | `d74238e054023c8bd4d8056650463cadb25c100fb0e26ebd4272c07b5c022c4b` |
| `Friday-WorkingHours-Morning.pcap_ISCX.csv` | 75,386,737 | 191,033 | `c061cd98f39d8054aeaed6244a5129a20b3985983d0d022b860ae8aa07fe8d21` |
| `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv` | 101,874,777 | 286,467 | `7e2ddaa80a5849ba629463296b6128436c161b4a32e8034bb5beae06b0c45e08` |
| `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv` | 96,101,069 | 225,745 | `1f779b4f0d78f9225554c4de53b5a2c07912b60dcd136ee4c5c1d0d2496b7cc4` |
| **Total Corpus Baseline** | **1,203,065,382** | **2,830,743** | *Sanitized physical baseline* |

### 3.5.2 Data Sanitization: Null Stripping, Deduplication, and Median Imputation
1. **Trailing Null Stripping:** In `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`, $288,602$ empty lines following row 170,366 were excised.
2. **Exact Duplicate Removal:** $203$ duplicate flows were identified across the dataset ($39$ in Train, $164$ in remaining partitions), yielding $2,830,540$ unique flows.
3. **Median Imputation of Non-Finite Features:** Exactly $2,867$ flows contained `NaN` or `+Inf` values in `Flow Bytes/s` or `Flow Packets/s`. Zero rows were dropped; all values were imputed using statistics computed strictly from the Training partition:
   - Median `Flow Bytes/s`: $1998.6676$
   - Median `Flow Packets/s`: $81.1754$
4. **Primary Feature Set:** Exactly $74$ baseline features were retained (Table 3.6), strictly excluding IP addresses, timestamps, flow IDs, and `Destination Port` (which is evaluated exclusively in Sensitivity Arm C5).

### 3.5.3 Chronological B2 Within-Day Splitting Protocol
To prevent temporal leakage while ensuring representation across all five capture sessions, the experimental pipeline executes the **chronological B2 within-day split protocol** (50% Train, 10% Validation, 15% Calibration, 25% Test within each day):

```
+---------------------------------------------------------------------------------------------------+
|                                  TYPICAL CAPTURE DAY (e.g. MONDAY)                                 |
+---------------------+-------+-------------+-------+-----------------+-------+---------------------+
|      TRAIN (50%)    | PURGE |  VAL (10%)  | PURGE |    CAL (15%)    | PURGE |      TEST (25%)     |
|   Windows W01-W14   |  W15  |   W16-W17   |  W18  |     W19-W22     |  W23  |       W24-W32       |
|    (210 minutes)    | 15 min|   (30 min)  | 15 min|     (60 min)    | 15 min|      (135 minutes)  |
+---------------------+-------+-------------+-------+-----------------+-------+---------------------+
```

### Table 3.2: Chronological B2 Within-Day Temporal Split Partitioning Schedule

| Partition Name | Nominal Ratio | Complete Windows ($15$-min) | Benign Flows | Attack Flows | Total Valid Flows | Flow Allocation | Methodological Role |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **TRAIN** | 50% | 71 | 1,035,835 | 264,607 | 1,300,442 | 45.9404% | Model parameter optimization |
| **PURGE BUFFERS** | — | 15 (3 / day) | 148,390 | 1,524 | 149,914 | 5.2959% | Inter-partition leakage barriers |
| **VALIDATION** | 10% | 11 | 77,359 | 77 | 77,436 | 2.7356% | Hyperparameter & threshold tuning |
| **CALIBRATION** | 15% | 20 | 287,690 | 1,681 | 289,371 | 10.2224% | Conformal quantile score calibration |
| **TEST** | 25% | 44 | 702,570 | 289,757 | 992,327 | 35.0552% | Final confirmatory evaluation |
| **INCOMPLETE** | — | 5 (tail) | 21,253 | 0 | 21,253 | 0.7508% | Sub-15 min tail remainders |
| **Corpus Total** | **100%** | **166** | **2,273,097** | **557,646** | **2,830,743** | **100.0000%** | **Full empirical accounting** |

### 3.5.4 Primary Training Population Construction
The primary model training cohort is derived from the $1,300,442$ raw training flows as follows:
1. Deduplication removes $39$ duplicate records ($38$ benign, $1$ DoS Hulk) $\to 1,300,403$ flows.
2. **Policy Exclusion of DoS Hulk (Addendum v2.1, Correction 4):** $231,073$ DoS Hulk flows are excluded to prevent single-class gradient monopolization $\to 1,069,330$ flows.
3. **Campaign-Level Holdout Extraction (Methodology Section A2):** The 20% chronological tail of active training attack campaigns is extracted into an independent holdout partition ($-6,665$ flows: FTP-Patator $-1,587$, DoS slowloris $-1,158$, DoS Slowhttptest $-1,099$, DoS GoldenEye $-2,019$, Web Attack $-436$, Bot $-366$).
4. **Final Primary Training Population:** Strictly **$1,062,665$ flows** ($1,035,835$ benign + $26,830$ attack flows across 6 attack classes).

---

## 3.6 Model Architectures and Training Regimes

Three distinct model families are trained from scratch using the primary feature set ($d=74$):
1. **LightGBM (Configuration C1):** GBDT with gradient-based one-side sampling (GOSS), max depth $8$, num leaves $63$, learning rate $0.05$, multi-class cross-entropy loss, and early stopping on validation loss/macro F1.
2. **XGBoost (Configuration C2):** Exact greedy tree booster with max depth $6$, learning rate $0.10$, subsample ratio $0.8$, column subsample $0.8$, and early stopping.
3. **Random Forest (Configuration C3):** Ensemble of $200$ fully grown de-correlated decision trees with square-root feature subsampling (`max_features='sqrt'`).

Each architecture is trained across three independent random seeds ($2026, 2027, 2028$) to ensure numerical stability and reproducibility.

---

## 3.7 Confirmatory Statistical Testing Protocol

### 3.7.1 Moving-Block Bootstrap ($10,000$ Replicates, 1-Hour Blocks)
To evaluate hypotheses without imposing parametric assumptions on temporally autocorrelated window processes, confirmatory testing employs a **moving-block bootstrap** (Kunsch, 1989):
- **Window Sequence:** $n = 44$ chronological test evaluation windows.
- **Block Length:** $L = 4$ consecutive 15-minute windows (representing 1 physical hour of continuous traffic).
- **Wrap-Around:** Circular block sampling is implemented to guarantee uniform inclusion probability across window boundaries.
- **Replicates:** Exactly $B_{\text{boot}} = 10,000$ independent pseudo-time-series are generated for each test statistic.

### 3.7.2 Pre-Registered Hypotheses and Holm Step-Down Procedure
For each detector architecture, the confirmatory family $F(m) = \{T4, T1, T2\}$ is evaluated with Holm step-down familywise error rate control at $\alpha = 0.05$:
- **Rank 1 (T4: Macro Recall Shift):** Tests whether window calibration significantly alters macro recall ($|\text{Rec}_{M2} - \text{Rec}_{M1}| > 0$). Evaluated at Holm threshold $\alpha / 3 = 0.01667$.
- **Rank 2 (T1: Flow-Level Compliance):** Tests whether flow-level calibration satisfies the window budget ($\theta_{D2} < c_{T1}$). Evaluated at Holm threshold $\alpha / 2 = 0.02500$.
- **Rank 3 (T2: Window Guard Band):** Tests whether window calibration breaches the 20% guard band ($\theta_{M2} > 0.20$). Evaluated at Holm threshold $\alpha / 1 = 0.05000$.

Under Holm's step-down principle, testing terminates at the first non-rejected hypothesis in the chain.

### 3.7.3 Methodological Reconciliation of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$)
The governing methodology `NIDS_Methodology_Final_v3.2.3` (Sections 8 and 27) establishes the pre-registered default threshold:
$$c_{T1} = \delta_{\text{joint}} + \text{tol} = 0.10 + 0.02 = \mathbf{0.12}$$
While project decision record `phase_B_decision_record_v1.0.md` logged an alternative choice of $c_{T1} = 2\delta = \mathbf{0.20}$, no institutional supervisor sign-off on this modification exists in the repository.

To maintain strict academic integrity, this dissertation designates **$c_{T1} = 0.12$ as the primary authoritative pre-registered standard**, and designates $c_{T1} = 0.20$ as an invariant sensitivity boundary. As proven in Chapter 4, because empirical violation rates $\hat{V}_{D2}$ exceed $52\%$ across all architectures, the statistical hypothesis outcome is **$100\%$ mathematically invariant ($p = 1.0000$, Fail to Reject)** under both thresholds.

