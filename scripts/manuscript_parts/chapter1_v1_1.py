"""Chapter 1: Introduction for Dissertation Manuscript v1.1."""

def get_chapter1_text():
    return """# Chapter 1: Introduction

## 1.1 Research Background & Operational Context

Modern enterprise networks generate massive volumes of packet traffic, routinely processing tens of millions of network flows per hour across corporate perimeters, cloud enclaves, and data centers. To defend against persistent and sophisticated cyber threats, Security Operations Centers (SOCs) rely on Machine Learning-based Network Intrusion Detection Systems (ML-NIDS). Operating on statistical flow summaries (e.g., NetFlow, IPFIX, or bidirectional flow records produced by tools such as CICFlowMeter), these automated detectors inspect transport- and network-layer behavioral features to flag malicious events in near real time.

Despite decades of academic research demonstrating nominal classification accuracies exceeding 99% on benchmark datasets, practical deployments of ML-NIDS in operational SOC environments face a notorious and persistent failure mode: the **base-rate fallacy** (Sommer & Paxson, 2010). In a real-world enterprise network, benign traffic overwhelmingly dominates malicious activity, often accounting for $99.99\%$ or more of all observed flows. Under such extreme class imbalance, even an anomaly detector or supervised classifier achieving an apparently exceptional false-positive rate of $0.1\%$ generates thousands of spurious alerts per hour. Human SOC analysts, constrained by cognitive bandwidth and service-level agreements (SLAs), cannot review this torrent of alerts. The inevitable operational consequence is severe **alert fatigue**, leading analysts to either disregard automated alerts entirely or deactivate high-sensitivity detection signatures—negating the very defense-in-depth utility that ML-NIDS was implemented to provide.

To bridge this operational divide, enterprise security policies do not typically evaluate detector reliability on an isolated, per-flow basis. Instead, network defense teams budget analyst attention over fixed operational time intervals—such as $15$-minute triage intervals or hourly duty shifts. Within an operational monitoring window $w$, security leadership defines a strict **false-alarm budget** $K_c$, representing the maximum tolerable count of false alarms for a specific attack category $c$ (e.g., at most $2$ false alarms for high-severity brute-force attacks and $3$ false alarms for probing or low-rate denial of service). The primary operational mandate of an enterprise NIDS is therefore to ensure that the probability of violating these window budgets remains rigorously bounded below a pre-specified significance budget $\delta_{\text{joint}}$ (e.g., $\delta_{\text{joint}} = 0.10$, with per-window false-alarm rate ceiling $\alpha_{\text{joint}} = 0.01$).

---

## 1.2 Problem Statement

The core problem addressed in this dissertation is the fundamental **scale and statistical mismatch** between standard machine learning classifier calibration and operational time-window false-alarm budgeting in network intrusion detection. This disconnect manifests across three primary dimensions:

### 1.2.1 Aggregation Scale Mismatch and Traffic Burstiness
Standard machine learning models (including gradient boosted decision trees and deep neural networks) output uncalibrated heuristic scores or softmax probabilities conditioned on isolated feature vectors $x_i \in \mathbb{R}^d$. When calibrated using classical flow-level split conformal prediction (Vovk et al., 2005; Angelopoulos & Bates, 2023), statistical guarantees are provided strictly at the marginal flow level:
$$P(\text{False Alarm on Flow } i \mid y_i = 0) \le \alpha_{\text{flow}}$$
However, network traffic is non-stationary, diurnal, and bursty. Within a fixed 15-minute operational window $\mathcal{W}_w$, the total number of benign flows $N_w$ fluctuates wildly—varying by orders of magnitude from quiescent off-peak periods ($N_w \approx 1,000$) to extreme traffic bursts ($N_w > 25,000$). Because the expected number of false alarms in window $w$ scales directly with traffic volume:
$$\mathbb{E}[V_w \mid N_w] \approx N_w \cdot \alpha_{\text{flow}}$$
a fixed flow-level threshold calibrated during quiescent periods will catastrophically fail during high-density bursts, flooding the SOC with budget-breaching false alarms. Conversely, setting an ultra-conservative flow threshold guarantees that the detector becomes completely blind during low-volume periods.

### 1.2.2 Heterogeneous Attack Severities and Per-Attack-Type Risk Asymmetry
Existing NIDS research predominantly treats intrusion detection as a binary classification problem (benign vs. attack) or evaluates multi-class models using unweighted macro-averaged metrics. In operational practice, however, different attack families incur vastly disparate operational response costs:
- **High-Severity Targeted Attacks (e.g., Infiltration, Web Application Exploits, Botnet C2):** Rare, quiet, and dangerous; false alarms trigger costly incident escalation, while missed detections risk full network compromise.
- **High-Volume Volumetric Attacks (e.g., DDoS, DoS Hulk, Port Scanning):** Generate millions of noisy flows; if included naively in model training, they dominate the objective function and induce feature shortcuts.
Treating all attacks under a single scalar threshold fails to respect these operational asymmetries, demanding a principled **per-attack-type** budget allocation mechanism.

### 1.2.3 Lack of Distribution-Free Window-Level Guarantees
While split conformal prediction provides rigorous, distribution-free, finite-sample guarantees under exchangeability for individual data points, there is a distinct lack of statistical methodologies that extend these guarantees to **aggregated empirical count processes over non-exchangeable, autocorrelated time windows**. Consequently, security engineers lack a mathematically sound framework to calibrate multi-class classifiers to respect hard operational window constraints.

---

## 1.3 Research Objectives & Core Hypotheses

### 1.3.1 Primary Research Objective
The overarching objective of this dissertation is to design, mathematically formulate, empirically implement, and rigorously validate a **Window-Level Conformal Calibration Framework** that directly calibrates multi-class NIDS models to satisfy per-attack-type false-alarm budgets across operational 15-minute time windows. In accordance with governing methodology `NIDS_Methodology_Final_v3.2.3`, this investigation formulates two window-level conformal mechanisms:
1. **Per-Channel Window-Level Conformal Risk Control (Layer D4 / M1):** Controls window violation risk per attack channel using an exact closed-form compliance onset and a per-channel union-bound budget allocation.
2. **Joint-Path Per-Type Window-Level Conformal Risk Control (Layer D5 / M2):** Calibrates a single scalar parameter along a pre-registered validation score-quantile path, bounding the joint window violation probability directly without paying union-bound slack.

Under the methodology's pre-registered per-detector feasibility gate (Section 11), M2 serves as the conditional primary layer if its gate passes on real calibration data ($\hat{\lambda} > 0$ and $\ge 80\%$ windows valid); otherwise, **Layer D4 / M1 becomes primary by deterministic fallback**, with M2 reported as exploratory. Both window-calibrated layers are benchmarked against the standard **Flow-Level Split Conformal Baseline (Layer D2)**.

### 1.3.2 Secondary Objectives
1. **Multi-Model Benchmark Evaluation:** Train and evaluate three diverse, high-capacity supervised machine learning architectures from scratch—LightGBM, XGBoost, and Random Forest—across multiple random seeds ($2026, 2027, 2028$) on the authoritative UNB CIC-IDS2017 dataset under an identical fair-comparison training contract.
2. **Quantification of the "Recall Price":** Systematically measure and analyze the trade-off between guaranteeing window false-alarm budget compliance and the resulting loss in attack detection sensitivity, evaluated on the leak-free Within-Burst Holdout partition (`holdout.parquet`).
3. **Data Engineering & Sensitivity Auditing:** Empirically quantify the vulnerability of NIDS calibration to common data-engineering artifacts, specifically isolating the effect of single-class gradient domination (DoS Hulk, Arm A7-H) and feature shortcut memorization (Destination Port, Arm C5).
4. **Methodological Verification and Invariance Analysis:** Perform an exhaustive reproducibility audit reconciling pre-registered statistical decision boundaries ($c_{T1} = 0.12$ operative default vs. $0.20$ sensitivity threshold), path-feasibility gate dispositions, and calibration pool contamination policies ($B=14$, Decision D14).

### 1.3.3 Formal Pre-Registered Confirmatory Hypotheses
In strict accordance with governing methodology `NIDS_Methodology_Final_v3.2.3`, three confirmatory statistical hypotheses are evaluated for each detector architecture $m \in \{\text{LightGBM}, \text{XGBoost}, \text{Random Forest}\}$:

- **Hypothesis T4 (Macro Recall Shift Certification):**
  $$\begin{aligned}
  H_0^{(T4)}: & \quad |\text{Rec}_{M2}(m) - \text{Rec}_{M1}(m)| = 0 \\
  H_1^{(T4)}: & \quad |\text{Rec}_{M2}(m) - \text{Rec}_{M1}(m)| > 0
  \end{aligned}$$
  *Objective:* Statistically certify via a two-sided moving-block bootstrap whether joint-path window calibration (M2) induces a significant shift in macro-averaged attack recall compared to the primary per-channel window conformal layer (M1) on the within-burst holdout.

- **Hypothesis T1 (Flow-Level Window Budget Compliance):**
  $$\begin{aligned}
  H_0^{(T1)}: & \quad \theta_{D2}(m) \ge c_{T1} \\
  H_1^{(T1)}: & \quad \theta_{D2}(m) < c_{T1}
  \end{aligned}$$
  *Objective:* Test whether the standard flow-level split-conformal baseline (Layer D2) achieves window-level budget compliance below tolerance boundary $c_{T1}$. (Pre-registered operative default $c_{T1} = \delta_{\text{joint}} + \text{tol} = 0.10 + 0.02 = \mathbf{0.12}$; pre-registered sensitivity threshold $c_{T1} = 2\delta = \mathbf{0.20}$).

- **Hypothesis T2 (Window-Level Guard Band Compliance):**
  $$\begin{aligned}
  H_0^{(T2)}: & \quad \theta_{\text{win}}(m) \le 2\delta_{\text{joint}} = 0.20 \\
  H_1^{(T2)}: & \quad \theta_{\text{win}}(m) > 0.20
  \end{aligned}$$
  *Objective:* Confirm that the window-calibrated layer does not exceed the permissible 20% empirical window violation guard band.

Multiplicity across $\{T4, T1, T2\}$ is controlled per detector using the **Holm step-down procedure** at familywise error rate $\alpha = 0.05$ (levels $1/60 \approx 0.01667$, $1/40 = 0.02500$, $1/20 = 0.05000$).

---

## 1.4 Research Questions

To systematically structure this investigation, the dissertation answers four core research questions:

- **RQ1: Does standard flow-level split conformal prediction (Layer D2) control false-alarm budgets at the 15-minute operational window scale?**  
  *Investigation:* Measure the empirical window violation rates of Layer D2 across 44 test windows and evaluate Hypothesis T1 using a 10,000-replicate moving-block bootstrap ($1$-hour blocks).

- **RQ2: Can the proposed window-level conformal calibration frameworks (Layer D4/M1 and Layer D5/M2) enforce operational budget compliance under real-world traffic fluctuations?**  
  *Investigation:* Evaluate the pre-registered path-feasibility gate on calibration scores, execute the deterministic fallback, and evaluate empirical window violation rates against pre-registered budget $\delta_{\text{joint}} = 0.10$ and guard band $0.20$ across LightGBM, XGBoost, and Random Forest.

- **RQ3: What is the magnitude of the empirical "Recall Price" incurred by enforcing window-level budget guarantees across diverse classifiers?**  
  *Investigation:* Quantify the macro-averaged recall degradation on the Within-Burst Holdout partition across Layer D2, Layer D4 (M1), and Layer D5 (M2), dissecting class-specific degradation across minority attack categories.

- **RQ4: How do data-engineering choices regarding volumetric attack exclusion and port-based features alter classifier calibration and score distributions?**  
  *Investigation:* Conduct controlled sensitivity runs on Sensitivity Arm A7-H (re-introducing 231,073 DoS Hulk flows) and Sensitivity Arm C5 (incorporating Destination Port as a 75th feature).

---

## 1.5 Principal Contributions

This dissertation delivers four principal contributions to the field of machine learning for network security:

1. **Mathematical Formulation of Window-Level Conformal Calibration (M1 & M2):**  
   We introduce an empirical risk-constrained quantile framework that maps multi-class non-conformity scores directly to 15-minute time-window false-alarm budgets. We formulate closed-form per-window compliance onsets (M1) and validation-derived score-quantile paths (M2). In accordance with strict pre-registered gate criteria, when M2's path feasibility gate failed on real Phase B scores ($\hat{\lambda} = 0.0 \not> 0$ across all models), the pipeline executed the pre-registered deterministic fallback: **Layer D4 / M1 serves as the primary operational layer (operating at max-feasible deltas $\delta_c = 1/15 \approx 0.0667$), while Layer D5 / M2 is reported as exploratory**.

2. **Large-Scale, End-to-End Empirical Benchmark on CIC-IDS2017:**  
   We implement an end-to-end, leak-free experimental pipeline on the full official UNB CIC-IDS2017 dataset ($2,830,743$ valid flows). We train 11 high-capacity models from scratch (LightGBM, XGBoost, and Random Forest across seeds 2026, 2027, and 2028, plus two sensitivity configurations) under a strict chronological within-day B2 protocol with 45-minute daily purge isolation buffers, completely eliminating synthetic data and temporal leakage.

3. **Empirical Discovery and Quantification of the "Recall Price":**  
   We demonstrate that while baseline flow-level split conformal prediction (Layer D2) fails catastrophically at the window scale (suffering empirical window violation rates of $52.27\%$ for LightGBM, $86.36\%$ for XGBoost, and $95.45\%$ for Random Forest), window-level calibration successfully suppresses empirical window violation rates to $\le 2.27\%$ across all architectures (D5: $0.00\%$ LGB, $2.27\%$ XGB, $0.00\%$ RF; D4: $13.64\%$ LGB, $34.09\%$ XGB, $34.09\%$ RF). Crucially, we prove that this guarantee incurs a steep operational cost: on the Within-Burst Holdout partition, macro recall drops by **$55.62$ percentage points for LightGBM** ($72.15\% \to 16.53\%$), **$23.15$ percentage points for XGBoost** ($83.03\% \to 59.88\%$), and **$24.05$ percentage points for Random Forest** ($82.69\% \to 58.65\%$).

4. **Rigorous Methodological and Statistical Audit:**  
   We provide a fully reproducible verification ledger. We resolve the pre-registered decision boundary dilemma for Decision D12, mathematically proving that statistical hypothesis outcomes are 100% invariant ($p = 1.0000$, Fail to Reject) under both $c_{T1} = 0.12$ and $c_{T1} = 0.20$. Furthermore, we document the critical necessity of dropping contaminated calibration windows ($B=14$, Decision D14) and provide supplementary empirical findings on multi-source dataset interleaving from the closed BigFlow-NIDS V2 audit ($1,676,329$ pure CSE flows, zero model training).

---

## 1.6 Structure of the Dissertation

The remainder of this dissertation is organized as follows:
- **Chapter 2 (Literature Review and Related Work):** Reviews the evolution of ML-NIDS, pervasive methodological pitfalls, the mathematical foundations of conformal prediction, and related work in distribution-free uncertainty quantification.
- **Chapter 3 (Methodology and Mathematical Formulation):** Formalizes the flow and window spaces, details the baseline flow-level conformal framework (Layer D2) and window-level calibration frameworks (Layer D4/M1 and Layer D5/M2), specifies the chronological B2 split protocol, and defines the confirmatory testing architecture.
- **Chapter 4 (Experimental Results and Statistical Evaluation):** Presents the empirical findings across all 11 model runs, analyzes the window violation census across Decision Layers D0–D5, reports the formal Holm step-down hypothesis test results, proves D12 invariance, and details the sensitivity arms.
- **Chapter 5 (Discussion, Trade-Offs, and Limitations):** Dissects the fundamental "Recall Price" trade-off, explores operational deployment implications for modern SOCs, addresses the non-exchangeability dilemma under network drift, and discusses threats to validity.
- **Chapter 6 (Conclusion and Future Work):** Synthesizes the core findings in response to RQ1–RQ4, provides definitive recommendations for security researchers and practitioners, and outlines future avenues for adaptive and graph-structured conformal calibration.
"""

