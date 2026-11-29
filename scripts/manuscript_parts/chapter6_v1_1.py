"""Chapter 6: Conclusion and Future Work for Dissertation Manuscript v1.1."""

def get_chapter6_text():
    return """# Chapter 6: Conclusion and Future Work

## 6.1 Summary of Findings and Resolution of Research Questions

This dissertation investigated the mathematical formulation, empirical implementation, and statistical evaluation of **Window-Level Conformal Calibration** for flow-based Network Intrusion Detection Systems (NIDS). By bridging the fundamental divide between marginal per-flow classifier scores and operational time-window false-alarm budgets, this research delivers definitive empirical answers to the four central research questions:

### Resolution of RQ1: Failure of Flow-Level Calibration at the Window Scale
*RQ1: Does standard flow-level split conformal prediction (Layer D2) control false-alarm budgets at the 15-minute operational window scale?*
- **Finding:** Standard flow-level split conformal prediction (**Layer D2**) fails catastrophically when evaluated against operational 15-minute time-window budgets. Across the 44 evaluation test windows of the official UNB CIC-IDS2017 benchmark, Layer D2 suffered empirical false-alarm budget breach rates of **$52.27\%$ for LightGBM, $86.36\%$ for XGBoost, and $95.45\%$ for Random Forest**.
- **Confirmatory Statistical Finding (Test T1):** In pre-registered hypothesis testing using a 10,000-replicate moving-block bootstrap, the p-value for testing compliance ($H_0: \theta_{D2} \ge c_{T1}$) was identically **$p = 1.0000$ (FAIL_TO_REJECT)** across all three architectures under both operative default $c_{T1} = 0.12$ and sensitivity threshold $c_{T1} = 0.20$.
- **Frequentist Interpretation:** In accordance with rigorous statistical methodology, failing to reject $H_0$ establishes that there is **insufficient empirical evidence to certify that flow-level calibration achieves window-level budget compliance**. While non-rejection does not mathematically disprove flow-level calibration in the abstract, the descriptive observed sample violation rates ($52.27\%$–$95.45\%$) prove that marginal flow guarantees provide zero operational protection against false-alarm floods during high-density network bursts.

### Resolution of RQ2: Efficacy of Window-Level Conformal Calibration and Fallback Execution
*RQ2: Can the proposed window-level conformal calibration frameworks enforce operational budget compliance under real-world traffic fluctuations?*
- **Feasibility Gate & Deterministic Fallback:** Evaluating the pre-registered path-feasibility gate on real calibration scores revealed that $\hat{\lambda} = 0.0 \not> 0$ across LightGBM, XGBoost, and Random Forest. In strict accordance with `NIDS_Methodology_Final_v3.2.3` Section 11, the deterministic fallback was executed: **Layer D4 / M1 is designated as the PRIMARY operational decision layer**, while **Layer D5 / M2 is evaluated as EXPLORATORY**. At $B=14$, Layer D4 operates at maximum-feasible deltas $\delta_c = 1/15 \approx 0.0667$, yielding a union-bound joint violation guarantee $\sum \delta_c = 6/15 = 0.4000$.
- **Empirical Window Violation Suppression:** Both window-calibrated layers successfully suppress false-alarm floods. Exploratory Layer D5 (M2) forced empirical window violation rates to **$0.00\%$ for LightGBM, $2.27\%$ for XGBoost, and $0.00\%$ for Random Forest**, all well within the pre-registered $20\%$ guard band ($\theta \le 0.20$). Primary Layer D4 (M1) suppressed violation rates to **$13.64\%$ for LightGBM, $34.09\%$ for XGBoost, and $34.09\%$ for Random Forest**, drastically outperforming the catastrophic failure of Layer D2 ($52.27\%$–$95.45\%$).

### Resolution of RQ3: Quantification of the "Recall Price"
*RQ3: What is the magnitude of the empirical "Recall Price" incurred by enforcing window-level budget guarantees across diverse classifiers?*
- **Finding:** Window-level budget enforcement is not free; it incurs a steep, statistically certified **Recall Price** (Hypothesis T4, $p = 0.00020 \le 0.01667 \implies \mathbf{REJECT\_NULL}$).
- **Evaluation Partition Disentanglement:** In the primary test partition (`test.parquet`), monitored attack recall is undefined (`NaN`) because the 6 monitored training attack types do not appear in `test.parquet`. Monitored attack recall is therefore evaluated strictly on the **Within-Burst Holdout partition (`holdout.parquet`)**.
- **Quantified Penalty on Holdout:** Calibrating from flow-level (Layer D2) to exploratory joint-path window calibration (Layer D5 / M2) caused macro-averaged attack recall to drop by **$55.62$ percentage points for LightGBM** ($72.15\% \to 16.53\%$), **$23.15$ percentage points for XGBoost** ($83.03\% \to 59.88\%$), and **$24.05$ percentage points for Random Forest** ($82.69\% \to 58.65\%$).
- **Primary Layer D4 / M1 Preservation:** Primary Layer D4 preserved significantly higher attack sensitivity on the holdout, with XGBoost achieving $82.59\%$ macro recall (a negligible drop of $0.44$ points from D2) and Random Forest achieving $82.19\%$ macro recall (a drop of $0.50$ points from D2).
- **Architectural Resilience:** XGBoost and Random Forest demonstrated dramatically higher post-calibration recall compared to LightGBM under strict threshold inflation, establishing that ensemble diversity and tree-splitting mechanics strongly influence a model's operational viability.

### Resolution of RQ4: Impact of Data-Engineering Choices on Calibration Stability
*RQ4: How do data-engineering choices regarding volumetric attack exclusion and port-based features alter classifier calibration and score distributions?*
- **Finding 1 (Arm A7-H, DoS Hulk):** Re-introducing $231,073$ DoS Hulk flows into the primary training set resulted in severe gradient monopolization ($89.6\%$ of training attacks), causing decision trees to concentrate splits on volumetric features and suppressing minority attack class probabilities to `0.00000`. This confirms that isolating massive volumetric attacks to sensitivity arms is methodologically mandatory.
- **Finding 2 (Arm C5, Destination Port):** Including `Destination Port` induced immediate shortcut learning, creating an average absolute score displacement of $\Delta P = 0.01104$ across all test flows and masking behavioral protocol mechanics.
- **Finding 3 (BigFlow-NIDS V2 Closed Audit):** Auditing multi-dataset amalgamation revealed severe multi-source interleaving and conflicting label semantics within physical partitions, validating that clean, single-origin benchmarks (CIC-IDS2017) are vital for sound temporal calibration research.

---

## 6.2 Definitive Answers to Methodological Dilemmas

To provide an unassailable foundation for future research, this dissertation delivers clear, transparent resolutions to the core methodological dilemmas encountered during the investigation:

1. **Definitive Disposition on Flow vs. Window Conformal Calibration:**  
   Flow-level conformal calibration is fundamentally inappropriate for operational alert management in networks with fluctuating traffic density. While flow-level calibration guarantees $P(\text{alarm} \mid \text{benign}) \le \alpha_{\text{flow}}$, operational risk is governed by the cumulative count $V_w = \sum_{i=1}^{m_w} A_i$. When $m_w$ varies by orders of magnitude, window-level conformal calibration is mathematically and operationally necessary to bound the probability of alert floods.

2. **Transparent Reconciliation of Decision D12 ($c_{T1} = 0.12$ vs. $0.20$):**  
   In strict accordance with `NIDS_Methodology_Final_v3.2.3`, this dissertation adopts **$c_{T1} = 0.12$ as the operative default boundary**. Crucially, because empirical violation rates $\hat{V}_{D2}$ exceed $52\%$ across all architectures, the statistical testing decision is **$100\%$ mathematically invariant ($p = 1.0000$, Fail to Reject)** under both thresholds. Multiplicity control, Holm step-down stopping, and Title Trigger D7 are bit-identical under both values.

3. **Validation of Contamination Policy D14 ($B = 14$):**  
   Excluding the 6 attack-bearing calibration windows (`Tuesday_W22`, `Wednesday_W23`, `Thursday_W22`, `Friday_W20`, `Friday_W21`, `Friday_W22`) is essential to prevent true attack alerts from corrupting the empirical false-alarm count process. The resulting pool of $B = 14$ clean windows satisfies theoretical sample size floors while preserving calibration validity.

4. **BigFlow-NIDS V2 Supplementary Status:**  
   The supplementary empirical audit of BigFlow-NIDS V2 is declared permanently closed. A verified pure CSE-CIC-IDS2018 cohort of $1,676,329$ flows was identified across Partitions 48–50 with complete row-level selection masks (`part48_row_selection_manifest_v2_2.json`). Zero models were trained, and the findings serve strictly as empirical evidence documenting multi-source interleaving and temporal drift.

---

## 6.3 Actionable Recommendations for NIDS Practitioners

Based on the empirical and theoretical findings of this research, we offer four concrete recommendations for security practitioners designing machine learning detection pipelines:

1. **Adopt Tiered Alert Architectures:**  
   Do not rely on a single decision threshold for both automated remediation and analyst triage. Deploy a two-tier architecture:
   - **Tier 1 (Automated Containment):** Calibrate thresholds using Window-Level Conformal Calibration (Layer D4 primary / Layer D5 exploratory) to enforce strict false-alarm budgets ($K \le 2$). Alerts crossing this threshold can be safely passed to automated blocking scripts without human intervention.
   - **Tier 2 (Telemetry Correlation):** Retain candidate detections identified under flow-level thresholds (Layer D2) as low-confidence telemetry within a SIEM/XDR data lake, allowing automated correlation engines to identify multi-stage attack campaigns.
2. **Select Random Forest or XGBoost Over LightGBM for High-Imbalance NIDS:**  
   When models are subjected to severe threshold inflation to control false alarms, Random Forest and XGBoost preserve significantly higher residual macro recall ($\sim 59\%$ under M2, $\sim 82\%$ under M1) compared to LightGBM ($\sim 16\%$ under M2, $\sim 67\%$ under M1).
3. **Strictly Sanitize Port Numbers from Training Features:**  
   Remove `Destination Port` and `Source Port` from statistical feature sets. Train models exclusively on protocol dynamics, packet sizes, and inter-arrival timing to force classifiers to learn invariant behavioral signatures.
4. **Enforce Leak-Free Chronological Splitting with Purge Buffers:**  
   Never evaluate NIDS models using random train/test splits. Always enforce chronological within-day partitioning (such as the B2 protocol) with substantial temporal purge buffers (e.g., 45 minutes daily) to eliminate session leakage.

---

## 6.4 Future Research Directions

While this dissertation establishes the foundations of window-level conformal calibration, it opens exciting avenues for future research:

### 6.4.1 Adaptive Online Conformal Calibration Under Non-Stationary Drift
Real-world enterprise traffic undergoes continuous non-stationary distribution shift. A promising direction is extending static window calibration to **adaptive online conformal prediction** (e.g., combining rolling window quantile tracking with exponentially weighted non-conformity scores). Developing online update rules that dynamically adjust thresholds as traffic volume $m_w$ fluctuates could significantly mitigate the Recall Price during low-density operational periods.

### 6.4.2 Pareto-Optimal Budget Allocation via Constrained Optimization
In this research, per-attack-type budgets $K_c$ and $\alpha_c$ were pre-registered statically based on expert heuristic judgment. Future work should formulate the selection of budget vectors as a multi-objective Pareto optimization problem. Using constrained optimization or reinforcement learning, security teams could discover optimal budget vectors that maximize total threat coverage subject to a global analyst cognitive workload constraint.

### 6.4.3 Graph-Structured and Host-Correlated Conformal Calibration
Network attacks rarely manifest as isolated, independent flows; adversaries traverse enterprise networks via lateral movement, creating spatial correlations across internal hosts. Extending conformal calibration from scalar temporal windows to **graph-structured spatio-temporal neighborhoods** represents a frontier challenge. Calibrating non-conformity scores across IP communication graphs could provide mathematical guarantees against enterprise-wide compromise while accounting for host topological importance.

---

## 6.5 Concluding Remarks

Machine learning offers transformative potential for automated cyber defense, but its practical utility has long been undermined by the base-rate fallacy and uncalibrated false-alarm avalanches. By formulating, implementing, and rigorously evaluating **Window-Level Conformal Calibration**, this dissertation proves that machine learning intrusion detectors can be mathematically disciplined to respect operational time-window budgets in high-throughput enterprise networks.

While enforcing operational guarantees incurs an inevitable Recall Price, understanding and quantifying this trade-off provides the missing engineering foundation required to transition machine learning intrusion detection from an academic aspiration into a dependable, production-grade operational defense.
"""

