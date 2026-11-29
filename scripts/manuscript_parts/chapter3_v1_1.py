"""Chapter 3: Methodology and Mathematical Formulation for Dissertation Manuscript v1.1."""

def get_chapter3_text():
    return """# Chapter 3: Methodology and Mathematical Formulation

## 3.1 Problem Formalization and Statistical Setting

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
$$\mathcal{W}_w^{\text{benign}} = \{ (x_i, y_i) \in \mathcal{W}_w : y_i = 0 \}, \quad m_w = |\mathcal{W}_w^{\text{benign}}|$$

### 3.1.2 Multi-Class Classifier and Decision Rules
Let $f^{(m)} : \mathcal{X} \to \Delta^{C}$ be a supervised multi-class scoring model for detector $m \in \{\text{LightGBM}, \text{XGBoost}, \text{Random Forest}\}$ trained on a disjoint training set $\mathcal{D}_{\text{train}}$, outputting a posterior probability vector over the simplex:
$$f^{(m)}(x) = \left[ \hat{P}_0(x), \hat{P}_1(x), \dots, \hat{P}_C(x) \right]^T, \quad \sum_{c=0}^C \hat{P}_c(x) = 1, \quad \hat{P}_c(x) \ge 0$$
For each attack channel $c \in \{1, \dots, C\}$, the non-conformity score is taken directly from the model's predicted probability:
$$s_c^{(m)}(x) = \hat{P}_c(x)$$
No post-hoc probability smoothing, temperature scaling, or isotonic calibration is applied between the model and the conformal layer, preserving the frozen-score principle (Assumption W2).

An operational decision rule maps $f^{(m)}(x)$ to an alert decision vector $\mathbf{A}(x) = [A_1(x), \dots, A_C(x)]^T \in \{0, 1\}^C$, where $A_c(x) = 1$ indicates that an alert is triggered for attack channel $c$.

### 3.1.3 Operational False-Alarm Budgets and Window Loss
In a production SOC, security leadership establishes operational false-alarm constraints defined across two distinct scales:
1. **Within-Window False-Alarm Fraction Ceiling ($\alpha_c$):** The maximum permissible fraction of benign flows inside window $b$ that may trigger false alarms for channel $c$.
   For a candidate threshold $\theta$, the empirical benign false-alarm fraction in window $b$ is:
   $$F_{b,c}(\theta) = \frac{1}{m_b} \sum_{i \in \mathcal{W}_b^{\text{benign}}} \mathbb{I}\left( s_{i,c} > \theta \right)$$
   The per-channel window violation indicator is the binary $0/1$ loss:
   $$V_{b,c}(\theta) = \mathbb{I}\left( F_{b,c}(\theta) > \alpha_c \right)$$
   In accordance with `NIDS_Methodology_Final_v3.2.3` Section 12, the pre-registered within-window budgets are set to:
   - Uniform Allocation ($K=6$): $\alpha_c = 1/600 \approx 0.00167$
   - Severity-Weighted Allocation ($1:1:1:3:2:1$ across GoldenEye, Slowloris, Slowhttptest, FTP-Brute, Web, Bot): $\alpha_{\text{FTP}} = 3/800 = 0.00375$, $\alpha_{\text{WEB}} = 2/800 = 0.00250$, $\alpha_{\text{DoS}} = 1/800 = 0.00125$.
   On the event that every channel complies, the window's total benign false-alarm fraction satisfies:
   $$\sum_{c=1}^C F_{b,c}(\theta_c) \le \sum_{c=1}^C \alpha_c = \alpha_{\text{joint}} = 0.01$$

2. **Window-Violation Probability Budget ($\delta_{\text{joint}}$):** The maximum allowable probability that a monitoring window breaches its budget for *at least one* attack channel:
   $$P\left( \bigcup_{c=1}^C \{ V_{b,c}(\theta_c) = 1 \} \right) \le \delta_{\text{joint}} = 0.10$$
   *Critical Methodological Distinction:* $\alpha_c$ and $\alpha_{\text{joint}}$ live on the within-window score-FPR scale (flow fractions), whereas $\delta_c$ and $\delta_{\text{joint}}$ live on the probability-of-window-violation scale (how often a window fails). They are never conflated.

---

## 3.2 Baseline Flow-Level Split Conformal Prediction (Layer D2)

### 3.2.1 Formulation of Flow-Level Non-Conformity
Under classical split conformal prediction (Layer D2), calibration is performed marginally across individual benign flows pooled from the calibration partition $\mathcal{D}_{\text{cal}}^{\text{benign}} = \{(x_j, y_j = 0)\}_{j=1}^{n_{\text{cal}}}$. For each flow and attack channel $c$, the non-conformity score is $s_{j,c} = \hat{P}_c(x_j)$.

To satisfy a marginal per-flow false-positive budget $\alpha_c^{\text{flow}}$, classical conformal calibration computes the empirical quantile:
$$\hat{\tau}_c^{\text{flow}} = \text{Quantile}\left( 1 - \alpha_c^{\text{flow}}; \{ s_{1,c}, \dots, s_{n_{\text{cal}},c} \} \cup \{\infty\} \right) = s_{(\lceil (n_{\text{cal}} + 1)(1 - \alpha_c^{\text{flow}}) \rceil), c}$$
The flow-level decision rule (Layer D2) triggers an alert if:
$$A_c^{\text{flow}}(x) = \mathbb{I}\left( \hat{P}_c(x) \ge \hat{\tau}_c^{\text{flow}} \right)$$

### 3.2.2 The Mathematical Inevitability of Window Violation Under Variable Volume
Under exchangeability of individual flows, Layer D2 guarantees that the marginal probability of a false alarm on any single benign flow is bounded:
$$P\left( \hat{P}_c(x) \ge \hat{\tau}_c^{\text{flow}} \mid y = 0 \right) \le \alpha_c^{\text{flow}}$$
However, this per-flow guarantee provides no control over cumulative false-alarm counts in time windows of varying volume. Let $m_w$ be the number of benign flows in window $w$. The empirical false alarm count is $K_w(c) = \sum_{i=1}^{m_w} \mathbb{I}(\hat{P}_c(x_i) \ge \hat{\tau}_c^{\text{flow}})$. The expected false alarm count scales directly with window traffic density:
$$\mathbb{E}[K_w(c) \mid m_w] \approx m_w \cdot \alpha_c^{\text{flow}}$$
In CIC-IDS2017, $m_w$ fluctuates from $1,200$ flows in off-peak windows to over $26,000$ flows during high-density bursts. Even if $\alpha_c^{\text{flow}} = 0.001$ ($0.1\%$), a window with $20,000$ benign flows will produce on average $20$ false alarms—grossly exceeding the operational budget of $K_c \in \{2, 3\}$ false alarms. As traffic volume grows:
$$\lim_{m_w \to \infty} P(K_w(c) > K_c \mid m_w) = 1.0$$
Consequently, flow-level conformal calibration guarantees catastrophic failure at the operational window scale whenever traffic exhibits burstiness.

---

## 3.3 Proposed Window-Level Conformal Calibration Frameworks

To resolve the aggregation scale mismatch, `NIDS_Methodology_Final_v3.2.3` establishes two window-level conformal calibration frameworks that operate directly on 15-minute time windows as the exchangeable units.

### 3.3.1 Clean Calibration Window Pool Definition ($B=14$, Decision D14)
Let the temporal calibration partition contain $W_{\text{cal}}$ nominal 15-minute windows. If an operational calibration window contains active attack flows injected during penetration testing, those attack flows generate true alerts that artificially inflate the observed violation counts $V_{b,c}$, severely corrupting calibration.

In strict compliance with **Decision D14** (`DROP_CONTAMINATED_WINDOWS`), all calibration windows containing active attack flows are identified and dropped:
$$\mathcal{B}_{\text{clean}} = \left\{ b \in \{1, \dots, W_{\text{cal}}\} : \sum_{i \in \mathcal{W}_b} \mathbb{I}(y_i \neq 0) = 0 \right\}$$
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

$B = 14$ strictly satisfies the theoretical sample size floor ($B+1 \ge 1/\delta_{\text{joint}} \implies 15 \ge 10$) required for finite-sample quantile estimation.

### 3.3.2 Closed-Form Per-Window Compliance Onset (Improvement 1)
For any window $b \in \mathcal{B}_{\text{clean}}$ with benign scores $s_{(1),c} \ge s_{(2),c} \ge \dots \ge s_{(m_b),c}$ sorted descending for channel $c$, let:
$$k_{b,c} = \lfloor \alpha_c \cdot m_b \rfloor$$
denote the maximum allowable number of false alarms in window $b$.
Then, exactly:
$$F_{b,c}(\theta) \le \alpha_c \iff \theta \ge s_{(k_{b,c} + 1), c}$$
Because for any $\theta < s_{(k_{b,c} + 1), c}$, at least $k_{b,c} + 1$ flows exceed $\theta$, and $(k_{b,c} + 1)/m_b > \alpha_c$ by definition of the floor. Conversely, for $\theta \ge s_{(k_{b,c} + 1), c}$, at most $k_{b,c}$ flows exceed $\theta$. Ties only lower the strict-exceedance count, ensuring exactness on discrete score lattices.

We define the **per-window compliance onset**:
$$\theta_{b,c}^* = s_{(k_{b,c} + 1), c} \quad \left( \text{the } (k_{b,c} + 1)\text{-th largest benign score in } \mathcal{W}_b \text{ on channel } c \right)$$
The binary window violation loss is therefore equivalent to a threshold comparison against the onset:
$$V_{b,c}(\theta) = \mathbb{I}\left( \theta < \theta_{b,c}^* \right)$$

### 3.3.3 Layer D4 / M1: Per-Channel Window-Level CRC (Union-Bound Allocation)
Under Layer D4 (Method M1), each channel $c$ is allocated an individual window-violation probability budget $\delta_c$. With $B$ calibration windows, let:
$$j_c = \lfloor \delta_c \cdot (B + 1) \rfloor$$
The calibrated threshold $\theta_c^{\text{M1}}$ is selected as the $j_c$-th largest of the compliance onsets $\{\theta_{b,c}^*\}_{b=1}^B$.
Feasibility requires $j_c \ge 1$, i.e., $\delta_c(B + 1) \ge 1$. If $j_c < 1$, the channel cannot be calibrated at budget $\delta_c$ and must close loudly.

**Theorem (Marginal Window Validity, M1):** If the $B$ calibration windows and a new evaluation window are exchangeable as units with the score function frozen, then:
$$P\left( F_{\text{new},c}(\theta_c^{\text{M1}}) > \alpha_c \right) \le \frac{j_c}{B + 1} \le \delta_c$$
By the union bound across all $C$ channels:
$$P\left( \bigcup_{c=1}^C \{ V_{\text{new},c}(\theta_c^{\text{M1}}) = 1 \} \right) \le \sum_{c=1}^C \delta_c$$

### 3.3.4 Layer D5 / M2: Joint-Path Per-Type Compliance Along a Validation Quantile Path
To eliminate the conservative slack of the union bound ($\sum \delta_c$), Method M2 binds all $C$ channels to a single scalar parameter $\lambda$ along a pre-registered allocation path:
1. **Validation-Derived Quantile Path:** From a separate validation split (disjoint from calibration windows), let $Q_c(p)$ be the empirical benign-score quantile function of channel $c$ computed on pooled validation benign flows.
2. **Channel Weights & Domain:** Pre-registered weights $w_c > 0$ with $\sum_{c=1}^C w_c = 1$. The domain of $\lambda$ is $[0, \lambda_{\max}]$, where $\lambda_{\max} = \min_c (1/w_c)$.
3. **Quantile Path Definition:**
   $$\theta_c(\lambda) = Q_c(1 - \lambda \cdot w_c) \quad \left( \text{clamped below at } Q_c(0) \right)$$
   Because each $Q_c$ is non-decreasing, $\theta_c(\lambda)$ is non-increasing in $\lambda$. Consequently, the false-alarm exceedance fraction $F_{b,c}(\theta_c(\lambda))$ is non-decreasing in $\lambda$.
4. **Per-Calibration-Window Path-Compliance Limit:** For each calibration window $b \in \mathcal{B}_{\text{clean}}$, define:
   $$\lambda_b^* = \sup \left\{ \lambda \in [0, \lambda_{\max}] : F_{b,c}(\theta_c(\lambda)) \le \alpha_c, \, \forall c \in \{1, \dots, C\} \right\}$$
   Window $b$ complies with all channel budgets for all $\lambda \le \lambda_b^*$, and violates at least one budget for $\lambda > \lambda_b^*$.
5. **Calibrated Inflation Parameter $\hat{\lambda}$:**
   Let $j = \lfloor \delta_{\text{joint}} \cdot (B + 1) \rfloor$. Set $\hat{\lambda}$ to the $j$-th smallest of $\{\lambda_b^*\}_{b=1}^B$.
   The resulting calibrated thresholds are:
   $$\theta_c^{\text{M2}} = \theta_c(\hat{\lambda}) = Q_c(1 - \hat{\lambda} \cdot w_c)$$

**Theorem (Joint Per-Type Window Validity, M2):** Under window exchangeability:
$$P\left( \text{at least one channel exceeds its window budget at } \hat{\lambda} \right) \le \frac{j}{B + 1} \le \delta_{\text{joint}}$$
with a single budget $\delta_{\text{joint}}$ and *no summation over channels*.

### 3.3.5 Pre-Registered Feasibility Gate and Deterministic Fallback Logic
In accordance with `NIDS_Methodology_Final_v3.2.3` Section 11, Method M2 is primary for model $m$ if and only if its **pre-registered path-feasibility gate** passes on real calibration scores:
1. **Condition (i):** At least $80\%$ of calibration windows have $\lambda_b^*(m) > 0$.
2. **Condition (ii):** The calibrated parameter $\hat{\lambda}(m) > 0$.

**Deterministic Fallback Disposition:**
If the path gate fails for model $m$, **Layer D4 / M1 becomes the PRIMARY operational decision layer for model $m$**, and Layer D5 / M2 is reported as exploratory.
Furthermore, at $B = 14$, an equal-delta allocation $\delta_c = \delta_{\text{joint}} / C = 0.10 / 6 \approx 0.0167$ is mathematically infeasible ($j_c = \lfloor 0.0167 \times 15 \rfloor = 0 < 1$). Therefore, M1 operates at its **maximum-feasible per-channel reliability**:
$$\delta_c = \frac{1}{B + 1} = \frac{1}{15} \approx 0.0667 \quad (j_c = 1)$$
yielding a union-bound joint violation guarantee:
$$\sum_{c=1}^6 \delta_c = \frac{6}{15} = 0.4000 \quad (40\%)$$
The dissertation reports this weaker joint bound transparently as the cost of per-channel calibration under small window counts.

---

## 3.4 Decision Hierarchy (Layers D0 through D5)

To systematically isolate the contribution of each calibration component, the methodology defines an explicit six-layer decision hierarchy:

1. **Layer D0 (Uncalibrated Argmax):**  
   Standard maximum a posteriori decision rule:
   $$A_c^{(D0)}(x) = \mathbb{I}\left( c = \arg\max_{k \in \{0, \dots, C\}} \hat{P}_k(x) \land c \neq 0 \right)$$
   Serves as the uncalibrated reference baseline (no budget guarantees).

2. **Layer D1 (Validation-Tuned Per-Channel Baseline):**  
   Heuristic class-specific probability thresholds tuned on the Validation partition to maximize validation F1-score without formal coverage guarantees. Represents standard machine learning engineering practice.

3. **Layer D2 (Flow-Level Split Conformal Baseline):**  
   Standard split-conformal quantile thresholds $\hat{\tau}_c^{\text{flow}}$ calibrated marginally on individual benign calibration flows at significance $\alpha_c^{\text{flow}}$. Provides marginal per-flow guarantees; serves as the falsification baseline for Hypothesis T1.

4. **Layer D3 (Pooled Window-Level Calibration):**  
   Calibrates a single scalar threshold on pooled maximum non-conformity $\max_c s_c(x)$ against a unified window budget $\alpha_{\text{joint}}$. Isolates the benefit of temporal windowing from per-attack-type budgeting.

5. **Layer D4 = M1 (Per-Type Window-Level CRC with Union-Bound Allocation):**  
   Window-level conformal risk control using per-channel compliance onsets $\theta_{b,c}^*$ and order statistic rank $j_c = \lfloor \delta_c(B+1) \rfloor$. Enforces per-channel window budgets; serves as the **PRIMARY** operational layer under the deterministic fallback.

6. **Layer D5 = M2 (Joint-Path Per-Type Window-Level CRC):**  
   Window-level conformal risk control along the validation score-quantile path $\theta_c(\lambda) = Q_c(1 - \lambda w_c)$ with order statistic rank $j = \lfloor \delta_{\text{joint}}(B+1) \rfloor$. Evaluated as **EXPLORATORY** following path-feasibility gate execution.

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
4. **Primary Feature Set:** Exactly $74$ baseline features were retained, strictly excluding IP addresses, timestamps, flow IDs, and `Destination Port` (evaluated exclusively in Sensitivity Arm C5).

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
| **VALIDATION** | 10% | 11 | 77,359 | 77 | 77,436 | 2.7356% | Hyperparameter tuning & M2 path |
| **CALIBRATION** | 15% | 20 | 287,690 | 1,681 | 289,371 | 10.2224% | Conformal quantile score calibration |
| **TEST** | 25% | 44 | 702,570 | 289,757 | 992,327 | 35.0552% | Final confirmatory evaluation |
| **INCOMPLETE** | — | 5 (tail) | 21,253 | 0 | 21,253 | 0.7508% | Sub-15 min tail remainders |
| **Corpus Total** | **100%** | **166** | **2,273,097** | **557,646** | **2,830,743** | **100.0000%** | **Full empirical accounting** |

### 3.5.4 Primary Training Population Construction
The primary model training cohort is derived from the $1,300,442$ raw training flows as follows:
1. Deduplication removes $39$ duplicate records ($38$ benign, $1$ DoS Hulk) $\to 1,300,403$ flows.
2. **Policy Exclusion of DoS Hulk (Addendum v2.1, Correction 4):** $231,073$ DoS Hulk flows are excluded to prevent single-class gradient monopolization $\to 1,069,330$ flows.
3. **Campaign-Level Holdout Extraction (Methodology Section 15):** The 20% chronological tail of active training attack campaigns is extracted into an independent holdout partition (`holdout.parquet`, $52,918$ flows total, of which $6,665$ are attacks: FTP-Patator $-1,587$, DoS slowloris $-1,158$, DoS Slowhttptest $-1,099$, DoS GoldenEye $-2,019$, Web Attack $-436$, Bot $-366$).
4. **Final Primary Training Population:** Strictly **$1,062,665$ flows** ($1,035,835$ benign + $26,830$ attack flows across 6 attack classes).

---

## 3.6 Model Architectures and Training Regimes

Three distinct model families are trained from scratch using the primary feature set ($d=74$) under an identical fair-comparison training contract (Methodology Section 17):
1. **LightGBM (Configuration C1):** GBDT with gradient-based one-side sampling (GOSS), num leaves $64$, learning rate $0.10$, multi-class cross-entropy loss, and early stopping on validation macro F1 (patience 50 rounds).
2. **XGBoost (Configuration C2):** Histogram-based tree booster (`tree_method='hist'`), max depth $10$, learning rate $\eta = 0.10$, multi-class softprob objective, and early stopping on validation macro F1 (patience 50 rounds).
3. **Random Forest (Configuration C3):** Ensemble of $300$ de-correlated bagged decision trees with square-root feature subsampling (`max_features='sqrt'`).

Each architecture is trained across three independent random seeds ($2026, 2027, 2028$) to evaluate training stability.

---

## 3.7 Confirmatory Statistical Testing Protocol

### 3.7.1 Moving-Block Bootstrap ($10,000$ Replicates, 1-Hour Blocks)
To evaluate hypotheses without imposing parametric assumptions on temporally autocorrelated window processes, confirmatory testing employs a **moving-block bootstrap** (Kunsch, 1989; Methodology Section 8):
- **Window Sequence:** $n = 44$ chronological test evaluation windows.
- **Block Length:** $L = 4$ consecutive 15-minute windows (representing 1 physical hour of continuous traffic).
- **Wrap-Around:** Circular block sampling is implemented to guarantee uniform inclusion probability across window boundaries.
- **Replicates:** Exactly $R = 10,000$ independent pseudo-time-series are generated for each detector family using pre-registered seeds ($2029$ for LightGBM, $2030$ for XGBoost, $2031$ for Random Forest).

### 3.7.2 Pre-Registered Confirmatory Hypotheses and p-Value Formulations
For each detector architecture $m$, the confirmatory family $F(m) = \{T1, T2, T4\}$ is evaluated:

1. **Test T1 (Flow-Level Compliance at Window Scale):**
   $$H_0^{(T1)}: \theta_{D2} \ge c_{T1} \quad \text{vs.} \quad H_1^{(T1)}: \theta_{D2} < c_{T1}$$
   Effective p-value is the one-sided upper-tail fraction of bootstrap replicates:
   $$p_{T1} = \frac{1}{R} \sum_{r=1}^R \mathbb{I}\left( V^*(r) \ge c_{T1} \right)$$
   subject to the Monte-Carlo zero-tail floor convention $1/(R+1) \approx 0.0001$.
   - **Operative Default Boundary:** $c_{T1} = \delta_{\text{joint}} + \text{tol} = 0.10 + 0.02 = \mathbf{0.12}$
   - **Sensitivity Boundary:** $c_{T1} = 2\delta_{\text{joint}} = \mathbf{0.20}$

2. **Test T2 (Window Guard-Band Compliance):**
   $$H_0^{(T2)}: \theta_{\text{win}} \le 2\delta_{\text{joint}} = 0.20 \quad \text{vs.} \quad H_1^{(T2)}: \theta_{\text{win}} > 0.20$$
   Effective p-value is the one-sided lower-tail fraction at the guard-band boundary:
   $$p_{T2} = \frac{1}{R} \sum_{r=1}^R \mathbb{I}\left( V^*(r) \le 2\delta_{\text{joint}} \right)$$

3. **Test T4 (Macro Recall Shift Certification):**
   $$H_0^{(T4)}: |\text{Rec}_{M2} - \text{Rec}_{M1}| = 0 \quad \text{vs.} \quad H_1^{(T4)}: |\text{Rec}_{M2} - \text{Rec}_{M1}| > 0$$
   Effective p-value is the two-sided paired block bootstrap tail fraction on identical resampled blocks:
   $$p_{T4} = \frac{2}{R} \min\left( \sum_{r=1}^R \mathbb{I}(\Delta^*(r) \le 0), \, \sum_{r=1}^R \mathbb{I}(\Delta^*(r) \ge 0) \right)$$
   capped at $1.0$, with zero-tail floor $2/(R+1)$.

### 3.7.3 Holm Step-Down Familywise Error Rate Control ($\alpha = 0.05$)
Within each detector's confirmatory family $F(m)$, the three effective p-values are sorted ascending $p(1) \le p(2) \le p(3)$ and compared against Holm thresholds:
$$\alpha_{\text{Holm}}(j) = \frac{0.05}{3 - j + 1} \implies \left\{ \frac{0.05}{3} \approx 0.01667, \, \frac{0.05}{2} = 0.02500, \, \frac{0.05}{1} = 0.05000 \right\}$$
The step-down procedure stops at the first non-rejection. Only rejected hypotheses carry formal confirmatory language.

### 3.7.4 Validity Qualification: First-Order Bootstrap vs. Finite-Sample Conformal Guarantees
In strict accordance with `NIDS_Methodology_Final_v3.2.3` Section 8, the dissertation maintains two named, separate error hierarchies:
1. **Conformal Budget Hierarchy:** Exact distribution-free finite-sample coverage guarantees holding per window under the exchangeability assumption (exact rank order statistics).
2. **Confirmatory Inference Hierarchy:** Asymptotic hypothesis testing controlled at nominal familywise $\alpha = 0.05$ via the moving-block bootstrap (first-order valid under mixing conditions). No exact finite-sample validity is claimed for bootstrap hypothesis tests.
"""

