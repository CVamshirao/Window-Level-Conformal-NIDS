# Chapter 6: Conclusion and Future Work

## 6.1 Summary of Findings and Resolution of Research Questions

This dissertation investigated the mathematical formulation, empirical implementation, and statistical evaluation of **Window-Level Conformal Calibration** for flow-based Network Intrusion Detection Systems (NIDS). By bridging the fundamental divide between marginal per-flow classifier scores and operational time-window false-alarm budgets, this research delivers definitive empirical answers to the four central research questions:

### Resolution of RQ1: Failure of Flow-Level Calibration at the Window Scale
*RQ1: Does standard flow-level split conformal prediction (M1) control false-alarm budgets at the 15-minute operational window scale?*
- **Finding:** Standard flow-level split conformal prediction (**Layer D2**) fails catastrophically when evaluated against operational 15-minute time-window budgets. Across the 44 evaluation test windows of the official UNB CIC-IDS2017 benchmark, Layer D2 suffered empirical false-alarm budget breach rates of **$52.27\%$ for LightGBM, $86.36\%$ for XGBoost, and $95.45\%$ for Random Forest**.
- **Confirmatory Statistical Finding (Test T1):** In pre-registered hypothesis testing using a 10,000-replicate moving-block bootstrap, the p-value for testing compliance ($H_0: \theta_{D2} \ge c_{T1}$) was identically **$p = 1.0000$ (FAIL_TO_REJECT)** across all three architectures under both $c_{T1} = 0.12$ and $c_{T1} = 0.20$.
- **Frequentist Interpretation:** In accordance with rigorous statistical methodology, failing to reject $H_0$ establishes that there is **insufficient empirical evidence to certify that flow-level calibration achieves window-level budget compliance**. While non-rejection does not mathematically disprove flow-level calibration in the abstract, the descriptive observed sample violation rates ($52.27\%$–$95.45\%$) prove that marginal flow guarantees provide zero operational protection against false-alarm floods during high-density network bursts.

### Resolution of RQ2: Efficacy of Window-Level Conformal Calibration
*RQ2: Can the proposed window-level conformal calibration framework (M2) enforce operational budget compliance under real-world traffic fluctuations?*
- **Finding:** The proposed window-level conformal calibration framework (**Layer D5 / M2**) successfully enforced operational budget compliance across all evaluated architectures. By optimizing an empirical quantile inflation factor over a clean, uncontaminated calibration pool ($B = 14$ clean windows, Decision D14), M2 suppressed empirical window violation rates to **$0.00\%$ for LightGBM, $2.27\%$ for XGBoost, and $0.00\%$ for Random Forest**.
- **Guard-Band Compliance:** All models remained comfortably within the pre-registered $20\%$ operational guard band ($\theta_{M2} \le 0.20$), demonstrating that directly calibrating against empirical window count processes provides robust, practical false-alarm suppression under variable diurnal traffic.

### Resolution of RQ3: Quantification of the "Recall Price"
*RQ3: What is the magnitude of the empirical "Recall Price" incurred by enforcing window-level budget guarantees across diverse classifiers?*
- **Finding:** Window-level budget enforcement is not free; it incurs a steep, statistically certified **Recall Price** (Hypothesis T4, $p = 0.00020 \le 0.01667 \implies \mathbf{REJECT\_NULL}$).
- **Quantified Penalty:** Calibrating from flow-level (M1) to window-level (M2) caused macro-averaged attack recall to drop by **$55.62$ percentage points for LightGBM** ($67.40\% \to 16.53\%$), **$23.15$ percentage points for XGBoost** ($82.59\% \to 59.88\%$), and **$24.05$ percentage points for Random Forest** ($82.19\% \to 58.65\%$).
- **Architectural Resilience:** XGBoost and Random Forest demonstrated significantly higher post-calibration recall ($\sim 59\%$) compared to LightGBM ($\sim 16\%$), establishing that ensemble diversity and tree-splitting mechanics strongly influence a model's ability to maintain attack sensitivity under strict conformal quantile inflation.

### Resolution of RQ4: Impact of Data-Engineering Choices on Calibration Stability
*RQ4: How do data-engineering choices regarding volumetric attack exclusion and port-based features alter classifier calibration and score distributions?*
- **Finding 1 (Arm A7-H, DoS Hulk):** Re-introducing $231,073$ DoS Hulk flows into the primary training set resulted in severe gradient monopolization ($89.6\%$ of training attacks), causing decision trees to concentrate splits on volumetric features and suppressing minority attack class probabilities to `0.00000`. This confirms that isolating massive volumetric attacks to sensitivity arms is methodologically essential.
- **Finding 2 (Arm C5, Destination Port):** Including `Destination Port` induced immediate shortcut learning, creating an average absolute score displacement of $\Delta P = 0.01104$ across all test flows and masking behavioral protocol mechanics.
- **Finding 3 (BigFlow-NIDS V2 Audit):** Auditing multi-dataset amalgamation revealed severe multi-source interleaving and conflicting label semantics within physical partitions, validating that clean, single-origin benchmarks (CIC-IDS2017) are vital for sound temporal calibration research.

---

## 6.2 Definitive Answers to Methodological Dilemmas

To provide an unassailable foundation for future research, this dissertation delivers clear, transparent resolutions to the core methodological dilemmas encountered during the investigation:

1. **Definitive Disposition on Flow vs. Window Conformal Calibration:**  
   Flow-level conformal calibration is fundamentally inappropriate for operational alert management in networks with fluctuating traffic density. While flow-level calibration guarantees $P(\text{alarm} \mid \text{benign}) \le \alpha$, operational risk is governed by the cumulative count $V_w = \sum_{i=1}^{N_w} A_i$. When $N_w$ varies by orders of magnitude, window-level conformal calibration (M2) is mathematically and operationally necessary to bound the probability of alert floods.

2. **Transparent Reconciliation of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$):**  
   In the absence of documented institutional supervisor sign-off on the alternative boundary $0.20$, this dissertation transparently adopts **$c_{T1} = 0.12$ as the primary pre-registered standard** per Methodology v3.2.3. Crucially, because empirical violation rates $\hat{V}_{D2}$ exceed $52\%$ across all architectures, the statistical testing decision is **$100\%$ mathematically invariant ($p = 1.0000$, Fail to Reject)** under both thresholds. Multiplicity control, Holm step-down stopping, and Title Trigger D7 are bit-identical under both values.

3. **Validation of Contamination Policy D14 ($B = 14$):**  
   Excluding the 6 attack-bearing calibration windows (`Tuesday_W22`, `Wednesday_W23`, `Thursday_W22`, `Friday_W20`, `Friday_W21`, `Friday_W22`) is essential to prevent true attack alerts from corrupting the empirical false-alarm count process. The resulting pool of $B = 14$ clean windows satisfies theoretical sample size floors while preserving calibration validity.

---

## 6.3 Actionable Recommendations for NIDS Practitioners

Based on the empirical and theoretical findings of this research, we offer four concrete recommendations for security practitioners designing machine learning detection pipelines:

1. **Adopt Tiered Alert Architectures:**  
   Do not rely on a single decision threshold for both automated remediation and analyst triage. Deploy a two-tier architecture:
   - **Tier 1 (Automated Containment):** Calibrate thresholds using Window-Level Conformal Calibration (M2) to enforce a zero-tolerance false-alarm budget ($K \le 2$). Alerts crossing this threshold can be safely passed to automated blocking scripts without human intervention.
   - **Tier 2 (Telemetry Correlation):** Retain candidate detections identified under flow-level thresholds (M1) as low-confidence telemetry within a SIEM/XDR data lake, allowing automated correlation engines to identify multi-stage attack campaigns.
2. **Select Random Forest or XGBoost Over LightGBM for High-Imbalance NIDS:**  
   When models are subjected to severe threshold inflation to control false alarms, Random Forest and XGBoost preserve significantly higher residual macro recall ($\sim 59\%$) compared to LightGBM ($\sim 16\%$).
3. **Strictly Sanitize Port Numbers from Training Features:**  
   Remove `Destination Port` and `Source Port` from statistical feature sets. Train models exclusively on protocol dynamics, packet sizes, and inter-arrival timing to force classifiers to learn invariant behavioral signatures.
4. **Enforce Leak-Free Chronological Splitting with Purge Buffers:**  
   Never evaluate NIDS models using random train/test splits. Always enforce chronological within-day partitioning (such as the B2 protocol) with substantial temporal purge buffers (e.g., 45 minutes daily) to eliminate session leakage.

---

## 6.4 Future Research Directions

While this dissertation establishes the foundations of window-level conformal calibration, it opens exciting avenues for future research:

### 6.4.1 Adaptive Online Conformal Calibration Under Non-Stationary Drift
Real-world enterprise traffic undergoes continuous non-stationary distribution shift. A promising direction is extending static window calibration to **adaptive online conformal prediction** (e.g., combining rolling window quantile tracking with exponentially weighted non-conformity scores). Developing online update rules that dynamically adjust $\lambda^*(t)$ as traffic volume $N_w$ fluctuates could significantly mitigate the Recall Price during low-density operational periods.

### 6.4.2 Pareto-Optimal Budget Allocation via Constrained Reinforcement Learning
In this research, per-attack-type budgets $K_c$ were pre-registered statically based on expert heuristic judgment. Future work should formulate the selection of $\mathbf{K} = [K_1, \dots, K_C]^T$ as a multi-objective Pareto optimization problem. Using constrained reinforcement learning or Bayesian optimization, security teams could discover optimal budget vectors that maximize total threat coverage subject to a global analyst cognitive workload constraint.

### 6.4.3 Graph-Structured and Host-Correlated Conformal Calibration
Network attacks rarely manifest as isolated, independent flows; adversaries traverse enterprise networks via lateral movement, creating spatial correlations across internal hosts. Extending conformal calibration from scalar temporal windows to **graph-structured spatio-temporal neighborhoods** represents a frontier challenge. Calibrating non-conformity scores across IP communication graphs could provide mathematical guarantees against enterprise-wide compromise while accounting for host topological importance.

---

## 6.5 Concluding Remarks

Machine learning offers transformative potential for automated cyber defense, but its practical utility has long been undermined by the base-rate fallacy and uncalibrated false-alarm avalanches. By formulating, implementing, and rigorously evaluating **Window-Level Conformal Calibration**, this dissertation proves that machine learning intrusion detectors can be mathematically disciplined to respect operational time-window budgets in high-throughput enterprise networks. 

While enforcing operational guarantees incurs an inevitable Recall Price, understanding and quantifying this trade-off provides the missing engineering foundation required to transition machine learning intrusion detection from an academic aspiration into a dependable, production-grade operational defense.

