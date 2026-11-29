# Chapter 5: Discussion, Trade-Offs, and Limitations

## 5.1 The Fundamental Trade-Off: The "Recall Price" of Conformal Guarantees

### 5.1.1 Mathematical Mechanics of Conformal Threshold Inflation
The central empirical discovery of this dissertation is the existence and quantification of the **"Recall Price"**—the inevitable reduction in true attack detection sensitivity incurred when calibrating a classifier to satisfy hard, distribution-free false-alarm budgets at the operational window scale.

To understand why this trade-off is mathematically unavoidable, consider the interaction between extreme class imbalance and the quantile inflation mechanism. In an enterprise operational window $w$, benign flows outnumber malicious flows by several orders of magnitude:
$$N_w^{\text{benign}} \in [5,000, \, 25,000], \quad N_w^{\text{attack}} \in [0, \, 200]$$
The empirical window false-alarm count for attack class $c$ is:
$$V_w(c; \tau_c) = \sum_{i \in \mathcal{W}_w^{\text{benign}}} \mathbb{I}\left( \hat{P}_c(x_i) \ge \tau_c \right)$$
Under baseline flow-level split conformal prediction (Layer D2), the threshold $\hat{\tau}_c^{\text{flow}}$ is chosen such that the marginal false-positive rate per benign flow is approximately $\alpha_c^{\text{flow}} \approx 0.01$. However, in a window with $N_w^{\text{benign}} = 20,000$, the expected false alarm count is:
$$\mathbb{E}[V_w(c)] \approx 20,000 \times 0.01 = 200 \text{ false alarms}$$
Because the operational budget allows at most $K_c \in \{2, 3\}$ false alarms, Layer D2 suffers an empirical window breach probability approaching $1.0$ (empirically measured between $52.27\%$ and $95.45\%$ in Chapter 4).

To suppress $V_w(c)$ below $K_c = 2$ in a window of $20,000$ flows, the effective per-flow false-positive rate must satisfy:
$$P(\hat{P}_c(x) \ge \tau_c \mid y = 0) \le \frac{K_c}{N_w^{\text{benign}}} = \frac{2}{20,000} = 0.0001 = 0.01\%$$
To achieve this extreme level of specificity, the window-level conformal calibration optimizer (M2) inflates the threshold vector:
$$\tau_c(\hat{\lambda}^*) = \hat{\tau}_c^{\text{flow}} + \hat{\lambda}^* (1.0 - \hat{\tau}_c^{\text{flow}})$$
driving the operational decision thresholds into the extreme upper tail of the predicted probability distribution ($\tau_c \to 0.95 - 0.99$).

### 5.1.2 Empirical Quantification of the Recall Penalty
Driving thresholds to the extreme upper tail guarantees that benign flows rarely trigger false alarms, achieving near-perfect window budget compliance ($\le 2.27\%$ violation across all models). However, it simultaneously eliminates the detector's ability to identify subtle or stealthy attack flows whose predicted probabilities fall in the moderate confidence range ($0.30 \le \hat{P}_c(x) \le 0.90$).

As documented in Table 4.4, the resulting loss in macro-averaged attack recall is severe:
- **LightGBM:** Drops from $67.40\%$ under M1 to $16.53\%$ under M2 (a drop of **$55.62$ percentage points**).
- **XGBoost:** Drops from $82.59\%$ under M1 to $59.88\%$ under M2 (a drop of **$23.15$ percentage points**).
- **Random Forest:** Drops from $82.19\%$ under M1 to $58.65\%$ under M2 (a drop of **$24.05$ percentage points**).

### 5.1.3 Asymmetric Impact on Minority vs. Volumetric Attack Categories
Crucially, the Recall Price is not distributed evenly across attack classes. Its severity depends directly on attack volume and behavioral distinctiveness:
1. **Volumetric & Repetitive Attacks (FTP-Patator, High-Rate DoS GoldenEye):** These attacks generate large numbers of structurally identical flows. Even under an extreme threshold $\tau_c = 0.98$, several attack flows in the campaign cross the threshold, ensuring that the intrusion incident itself is detected at the campaign level.
2. **Minority & Stealthy Attacks (Web Attacks, Infiltration, Botnet C2):** These attacks generate very few flows (often fewer than 10 flows per window) and closely resemble legitimate administrative traffic (e.g., HTTP POST requests or periodic DNS queries). Under M2's inflated thresholds, the predicted probabilities for these subtle flows fail to reach the extreme cutoff, causing them to be entirely missed.

This asymmetric vulnerability demonstrates that **strict window false-alarm budget compliance inherently privileges high-volume attacks while penalizing the detection of stealthy, advanced persistent threats (APTs)**.

---

## 5.2 Operational Implications for Modern Security Operations Centers (SOCs)

### 5.2.1 Resolving the Operational Dilemma: A Tiered SOC Architecture
The discovery of the Recall Price presents a fundamental operational dilemma:
- Deploying flow-level calibration (M1 / D2) floods the SOC with hundreds of false alarms per window, inducing alert fatigue.
- Deploying window-level calibration (M2 / D5) eliminates alert fatigue but misses low-confidence stealthy attacks.

To resolve this dilemma in production environments, we propose a **Tiered Alerting Architecture** that decouples automated blocking from human triage:

```
[ Incoming Network Flows (15-Minute Operational Window) ]
                         │
                         ▼
        ┌──────────────────────────────────┐
        │  Layer D2: Flow Conformal (M1)   │
        │      (High-Recall Baseline)       │
        └─────────────────┬────────────────┘
                          │
         Candidate Alerts │ (P_c >= tau_flow)
                          ▼
        ┌──────────────────────────────────┐
        │  Layer D5: Window Conformal (M2) │
        │     (Strict Budget Enforcer)     │
        └───────┬──────────────────┬───────┘
                │                  │
    High Conf.  │                  │ Moderate Conf.
(P_c >= tau_M2) │                  │ (tau_flow <= P_c < tau_M2)
                ▼                  ▼
       ┌─────────────────┐ ┌──────────────────────────────┐
       │ Tier 1 Escalation│ │ Tier 2 Telemetry Cache       │
       │ Automated Block │ │ Context for Correlation Engines│
       │ PagerDuty Alert │ │ (SIEM / XDR Graph Analysis)  │
       └─────────────────┘ └──────────────────────────────┘
```

1. **Tier 1 (Automated Escalation & Blocking):** Alerts triggered under the strict window-level calibrated threshold (Layer D5) are guaranteed to respect the SOC's false-alarm budget ($K \le 2$). These alerts trigger immediate high-priority paging and automated firewall blocking.
2. **Tier 2 (Telemetry Correlation Cache):** Candidate detections that pass the flow-level threshold (Layer D2) but fall below the window threshold are routed to an internal SIEM/XDR telemetry cache. They do not page human analysts directly, but serve as high-value contextual evidence for downstream graph correlation engines and multi-stage attack detection pipelines.

---

## 5.3 Statistical Validity and the Non-Exchangeability Dilemma

### 5.3.1 Temporal Covariate Shift and Diurnal Drift
A foundational theoretical pillar of conformal prediction is the **exchangeability assumption**: observations are assumed to be independent and identically distributed (i.i.d.) or conditionally exchangeable given their order statistics.

In enterprise network monitoring, exchangeability is routinely violated by physical phenomena:
1. **Diurnal Human Activity:** Network flow density oscillates heavily between business hours (09:00–17:00) and night hours, shifting marginal feature distributions (packet lengths, flow inter-arrival times).
2. **Transient Protocol Bursts:** Automated enterprise tasks (e.g., scheduled database backups, antivirus signature updates) create massive localized spikes in specific port and protocol traffic.

### 5.3.2 Why Finite-Sample Guarantees Cannot Be Claimed Unconditionally
Because network traffic exhibits temporal non-exchangeability, **no statistical framework can claim unconditional finite-sample coverage guarantees over future non-stationary time horizons without explicit assumptions on the data-generating process**.

In this dissertation, we explicitly avoid making unsupported claims of universal finite-sample guarantees. Instead, our methodological claims are grounded strictly in:
1. **Empirical Risk Control on Clean Calibration Pools:** M2 guarantees that on the observed clean calibration pool ($B=14$ windows), the empirical false-alarm budget is mathematically satisfied.
2. **Moving-Block Bootstrap Robustness:** By evaluating test window sequences using moving blocks ($L=4$ windows, $10,000$ replicates), our confirmatory hypothesis tests explicitly model and preserve local serial autocorrelation, providing distribution-free confidence intervals under stationary block processes.

---

## 5.4 Methodological Lessons: Benchmark Hygiene and Dataset Design

The empirical auditing conducted across this research program yielded critical insights into dataset design and benchmark hygiene for security machine learning:

### 5.4.1 The Critical Necessity of Dropping Contaminated Windows ($B=14$, Decision D14)
In empirical NIDS benchmarks, calibration partitions constructed from chronological splits inevitably overlap with penetration testing exercises. In CIC-IDS2017, $6$ out of the $20$ calibration windows contained active attack flows injected by the researchers.

If these contaminated windows are retained during window-level calibration:
- True attack alarms are misclassified as false alarms.
- The calibration algorithm observes artificially inflated violation counts $V_w(c)$.
- The optimizer over-inflates $\hat{\lambda}^*$, driving thresholds to pathological levels and destroying model sensitivity.
Dropping contaminated calibration windows is therefore not merely an implementation detail, but a fundamental methodological prerequisite for valid window-level conformal calibration.

### 5.4.2 The Hazards of Automated Multi-Dataset Concatenation (BigFlow-NIDS)
As documented in our supplementary audit of BigFlow-NIDS V2 (Chapter 4, Section 4.8), merging disparate public datasets to achieve scale introduces severe physical interleaving and semantic collisions:
- In BigFlow-NIDS V2, individual Parquet files contain interleaved records from BoT-IoT, UNSW-NB15, and CSE-CIC-IDS2018.
- These constituent datasets represent fundamentally incompatible network topologies (IoT sensor networks vs. enterprise campuses).
- Training models on such chimeric datasets encourages classifiers to learn dataset provenance artifacts rather than intrinsic attack behaviors.
This finding reinforces the foundational validity of utilizing **UNB CIC-IDS2017**, carefully audited and sanitized, as the authoritative benchmark for temporal NIDS evaluation.

### 5.4.3 Feature Sanitization: The Role of Port Numbers and Volumetric Outliers
Our controlled sensitivity experiments deliver definitive warnings:
- **Exclusion of Destination Port (Arm C5):** Including port numbers allows tree models to memorize services rather than protocol mechanics ($\Delta P = 0.01104$), creating brittle models that fail under port remapping.
- **Exclusion of DoS Hulk (Arm A7-H):** Retaining massive volumetric attacks in multi-class training causes gradient monopolization ($89.6\%$ of training attacks), suppressing the predicted probabilities of subtle minority classes to `0.00000`.

---

## 5.5 Threats to Validity and Limitations

To maintain academic rigor, the conclusions of this dissertation must be interpreted in light of specific empirical and contextual limitations:

1. **Emulated Enterprise Environment:** CIC-IDS2017 was recorded in an emulated testbed environment at the University of New Brunswick. While the testbed incorporated multi-server subnets and realistic user behavior profiles (B-profiles), it cannot fully capture the infinite complexity, software diversity, and background noise of a global multi-tenant enterprise network.
2. **Fixed Window Resolution:** The experimental evaluation was conducted strictly at a $\Delta T = 15\text{-minute}$ window granularity. While 15 minutes represents a standard operational triage cycle in industry SOCs, the sensitivity of calibration parameters $\lambda^*$ to shorter (e.g., 1-minute) or longer (e.g., 1-hour) window resolutions remains an empirical variable.
3. **Dataset Inherent Label Noise:** As established by Engelen et al. (2021), CIC-IDS2017 contains known packet extraction truncation errors and label misclassifications (specifically within the Friday PortScan and Web Attack captures). While our sanitization pipeline eliminated trailing nulls, duplicate records, and non-finite values, underlying packet capture artifacts cannot be fully excised without re-synthesizing raw PCAPs.
4. **Single-Campus Network Topology:** All evaluation flows originated from a single institutional network topology. Evaluating cross-network generalizability will require multi-campus temporal captures that preserve raw packet timestamps.

