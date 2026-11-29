# Research Methodology Documentation Pack

**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Document Type:** Pre-Writing Preparation Deliverable C  
**Governing Standard:** NIDS Methodology Final v3.2.3, Clarification Erratum E1–E8, Phase 4 Freeze v1.0  
**Approved Commit:** `505467d3e7e5e73be484d3fb886498a466251b9d`  
**Classification:** Consolidated Technical and Mathematical Formulation Reference  

---

## 1. Methodological Foundation and Governing Evolution

The research methodology governing this dissertation represents the culmination of a rigorous multi-stage standardization process:
1. **Methodology v3.2.3:** Standardized the formal mathematical formulation of Window-Level Conformal Calibration (Method M2), the 73-feature canonical schema, the 15-minute operational window scale, and the dual-branch parallel architecture.
2. **Clarification Errata E1–E8:**
   - **E1 (Partition Accounting):** Reconciled the 39-row holdout boundary and isolated 46,214 DoS-Hulk flows as open-world traffic (Class -1).
   - **E2 (Clean Calibration Pool):** Fixed $B_{\text{clean}} = 14$ clean benign 15-minute windows for Method M2 quantile ranking ($j = \lfloor 0.10 \times 15 \rfloor = 1$).
   - **E3 (Port Purge Enforcement):** Mandated the permanent excision of `Source Port` and `Destination Port` across all training and evaluation pipelines.
   - **E4 (Full-Sampling Determinism):** Clarified deterministic checkpoint duplication under XGBoost histogram building with `subsample=1.0` and `colsample_bytree=1.0`.
   - **E5 (Hypothesis T4 P-Value Clamping):** Established the mathematical upper clamp $\min(1.0, 2 \times \text{tail}) = 1.000000$ when bootstrap test statistics are identically zero.
   - **E6 (Strict Decision Boundary):** Codified strict inequality $s(x) > \tau_c$ for alarm generation; exact boundary equality $s(x) = \tau_c$ produces 0 alarms.
   - **E7 (Zero-Synthetic Guarantee):** Restricted all empirical research outputs strictly to authentic PCAP network captures.
   - **E8 (Epistemological Separation):** Strictly separated independent software QA verification (Outcome A) from empirical scientific findings (Outcome B).

---

## 2. Mathematical Formalization of Problem Setting

### 2.1 Flow Space and Operational Telemetry
Let $\mathcal{X} \subset \mathbb{R}^{73}$ denote the 73-dimensional continuous feature space of port-excised network bidirectional flow statistics. Let $\mathcal{Y} = \{0, 1, \dots, 6\}$ denote the discrete label space:
- $y = 0$: Benign background network traffic.
- $y \in \{1, \dots, 6\}$: Monitored attack categories:
  - $1$: FTP-Brute Force
  - $2$: DoS-Slowloris
  - $3$: DoS-SlowHTTPTest
  - $4$: DoS-GoldenEye
  - $5$: Web Attacks (Brute Force, XSS, SQL Injection)
  - $6$: Botnet Command-and-Control (ARES)

### 2.2 Operational Window Partitions
Network traffic flows arrive continuously over time $t$. Let $\mathcal{W}_k$ denote a discrete operational time window of duration $\Delta t = 15\text{ minutes}$:
$$\mathcal{W}_k = \{(x_i, y_i, t_i) : t_i \in [t_k, t_k + \Delta t)\}$$
Let $N_k = |\mathcal{W}_k|$ denote the total number of flows in window $k$, and let $N_k^{(0)} = |\{(x, y) \in \mathcal{W}_k : y = 0\}|$ denote the count of benign flows.

### 2.3 Operational Risk Function and Budget Constraint
In operational SOC deployment, analysts are overwhelmed by false alarm bursts. For each attack channel $c \in \{1, \dots, 6\}$, let $\hat{y}_c(x) \in \{0, 1\}$ denote the binary alarm decision. The window-level empirical false-alarm rate for channel $c$ is:
$$\widehat{\text{FAR}}_k^{(c)} = \frac{1}{N_k^{(0)}} \sum_{i \in \mathcal{W}_k : y_i = 0} \hat{y}_c(x_i)$$
The aggregate window false-alarm rate across all monitored attack channels is:
$$\widehat{\text{FAR}}_k = \sum_{c=1}^6 \widehat{\text{FAR}}_k^{(c)}$$
The operational objective is to enforce an aggregate false-alarm budget cap $\alpha \le 0.010$ (1.0% maximum false alarm rate) across all continuous operational monitoring windows:
$$P\left(\widehat{\text{FAR}}_k \le \alpha\right) \ge 1 - \delta$$
where $\delta = 0.10$ denotes the allowable violation probability under finite-sample guarantees.

---

## 3. Dual-Branch Decoupled Architecture

The architecture enforces a strict parallel separation between the supervised tree ensembles and the metric space projector:

```
                          Canonical Flow Telemetry (x in R^73)
                                          |
                   +----------------------+----------------------+
                   |                                             |
                   v                                             v
        [ Branch A: Supervised ]                      [ Branch B: Metric Space ]
        Phase 2: Tree Ensembles                       Phase 3: Decoupled Projector
        (LightGBM / XGBoost / RF)                     (MLP: 73 -> 64 -> 32, 6,944 params)
                   |                                             |
                   v                                             v
        Posterior Probabilities                      Cosine Non-Conformity Score
          P(y = c | x) in Delta^6                      s(x) = 1 - cos(theta) in [0, 2]
                   |                                             |
                   +----------------------+----------------------+
                                          |
                                          v
                              [ Downstream Gate ]
                        Phase 4: Conformal Calibration
                        (72 Frozen Thresholds tau_c)
                                          |
                                          v
                        Decision: Alert iff s(x) > tau_c
```

### Key Architectural Invariants:
1. **Parallel Execution:** Phase 2 and Phase 3 run independently on the same 73-dimensional input vector $x$.
2. **Zero Upstream Dependency:** The Phase 3 neural projector does not receive, process, or condition upon the posterior probability simplex generated by Phase 2.
3. **Decoupled Scoring:** Phase 3 maps inputs into a unit hypersphere $\mathbb{S}^{31}$ where the non-conformity score $s(x)$ measures metric angular distance from the empirical Benign reference centroid $c_{\text{benign}}$:
   $$s(x) = 1 - \frac{\phi(x) \cdot c_{\text{benign}}}{\|\phi(x)\|_2 \|c_{\text{benign}}\|_2} \in [0, 2]$$

---

## 4. Calibration Regimes: Method M1 vs. Method M2

### 4.1 Method M1: Baseline Flow-Level Inductive Conformal Prediction
- **Calibration Unit:** Individual flows $(x_i, y_i) \in \mathcal{D}_{\text{cal}}$.
- **Quantile Computation:** Computes the standard marginal quantile $\hat{q}_{1-\alpha_c}$:
  $$\tau_c^{(M1)} = \text{Quantile}\left(1 - \alpha_c; \{s(x_i) : y_i = 0\} \cup \{\infty\}\right)$$
- **Theoretical Flaw:** Guaranteed to bound marginal expectation $\mathbb{E}[\text{FAR}] \le \alpha$, but provides **zero finite-sample protection against spatial or temporal clustering**. During high-volume or bursty network intervals, empirical window violations spike to $52.3\% - 95.5\%$, inducing severe analyst alert fatigue.

### 4.2 Method M2: Proposed Window-Level Conformal Calibration
- **Calibration Unit:** Empirical clean 15-minute time windows $\mathcal{W}_1, \dots, \mathcal{W}_B \in \mathcal{D}_{\text{cal}}$ ($B_{\text{clean}} = 14$).
- **Window Loss Measurement:** For each window $b$ and candidate threshold $\tau$, measures the empirical false-alarm count $L_b(\tau) = \sum_{i \in \mathcal{W}_b : y_i = 0} \mathbb{I}(s(x_i) > \tau)$.
- **Finite-Sample Quantile Selection:** Selects the conservative rank index $j = \lfloor \delta (B + 1) \rfloor$:
  $$\tau_c^{(M2)} = \inf \left\{\tau \in \mathbb{R} : \frac{1}{B} \sum_{b=1}^B \mathbb{I}(L_b(\tau) > \text{Budget}_c) \le \delta \right\}$$
- **Budget Allocation Policies:**
  1. **Uniform Allocation:** $\alpha_c = \alpha_{\text{total}} / 6 \approx 0.167\%$ per channel.
  2. **Severity-Weighted Allocation:** $\alpha_c \propto w_c$, allocating larger false-alarm budgets to stealthy or critical vectors (Botnet, Web Attacks) while tightening budgets on noisy volumetric channels.

---

## 5. Confirmatory Hypothesis Testing Protocol

### 5.1 Moving-Block Bootstrap Specifications
- **Replicate Count:** $B = 10,000$ bootstrap resamples.
- **Block Length:** 1-hour temporal blocks ($L = 4$ consecutive 15-minute windows) to preserve short-term autocorrelation and diurnal packet burstiness.
- **Target Partition:** Primary Test Windows (`test.parquet`, $N = 206,826$ flows).

### 5.2 Familywise Error Rate (FWER) Control
All confirmatory hypothesis tests are ordered and evaluated under the pre-registered **Holm Step-Down Procedure** at nominal level $\alpha = 0.05$:
- **Rank 1 Test ($T_1$):** Adjusted significance threshold $\alpha_1 = \alpha / 3 = 0.016667$.
- **Rank 2 Test ($T_2$):** Adjusted significance threshold $\alpha_2 = \alpha / 2 = 0.025000$.
- **Rank 3 Test ($T_4$):** Adjusted significance threshold $\alpha_3 = \alpha / 1 = 0.050000$.

---

## 6. Decision Hierarchy (Layers D0 through D5)

| Layer | Architecture / Decision Rule | Formal Decision Logic | Calibration Target |
| :--- | :--- | :--- | :--- |
| **Layer D0** | Uncalibrated Discrete Argmax | $\hat{y} = \arg\max_{c} P(y=c \mid x)$ | None (Standard Baseline) |
| **Layer D1** | Flow-Tuned Heuristic Thresholds | Alert if $P(y=c \mid x) > \gamma_c$ | Fixed empirical threshold |
| **Layer D2** | Marginal Flow Conformal Baseline | Alert if $s(x) > \tau_c^{(M1)}$ | Marginal flow-level $\mathbb{E}[\text{FAR}] \le \alpha$ |
| **Layer D3** | Pooled Non-Conformity Conformal | Alert if $s_{\text{pooled}}(x) > \tau_{\text{pooled}}$ | Aggregate unchannelized flow rate |
| **Layer D4** | Method M1 with Per-Class Margins | Alert if $s(x) > \tau_c^{(M1, \text{weighted})}$ | Per-channel flow budget |
| **Layer D5** | Method M2 Window-Calibrated Conformal | Alert if $s(x) > \tau_c^{(M2)}$ | Operational window breach $P(\text{FAR}_w > \alpha) \le \delta$ |
