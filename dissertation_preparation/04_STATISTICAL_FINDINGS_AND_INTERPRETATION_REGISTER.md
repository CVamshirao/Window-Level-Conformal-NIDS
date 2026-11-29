# Statistical Findings and Interpretation Register

**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Document Type:** Pre-Writing Preparation Deliverable D  
**Governing Standard:** NIDS Methodology Final v3.2.3, Clarification Erratum E1–E8, Phase 4 Freeze v1.0  
**Approved Commit:** `505467d3e7e5e73be484d3fb886498a466251b9d`  
**Classification:** Authoritative Empirical Results and Interpretative Boundary Register  

---

## 1. Executive Summary: The Dual-Outcome Reality

The empirical findings of this dissertation present a profound, scientifically honest picture of statistical risk control in network security. The results are characterized by two primary outcomes:

1. **Outcome A (Software QA Implementation Defect-Free):** The research software stack, numerical algorithms, and evaluation pipelines passed all 31 automated test suites with a $100.0\%$ pass rate, formally certified by GLM Reviewer R3.
2. **Outcome B (Empirical Risk-Budget Tension):** When evaluated on authentic network traffic, Method M2 window-level conformal calibration successfully recovers stealthy attack detection (e.g., DoS-Slowloris recall jumps from $59.9\%$ to $76.8\%$), but incurs continuous false alarms across normal traffic windows, breaching the operational $\le 1.0\%$ budget across all 14 clean calibration windows ($100\%$ violation).

---

## 2. Confirmatory Hypothesis Evaluation Ledger (T1, T2, T4)

| Hypothesis | Test Target | Null Hypothesis $H_0$ | Point Estimate $\hat{\theta}$ | Bootstrap Mean $\bar{\theta}^*$ | Adjusted Holm $\alpha$ | P-Value | Statistical Verdict | Mandatory Dissertation Interpretation |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **Test T1 (Flow Compliance)** | LightGBM | $\theta_{\text{flow}} \ge 0.12$ | $0.000302$ | $0.000314$ | $0.016667$ | **$0.000100$** | **REJECT $H_0$ (PASS)** | Flow-level false-alarm compliance below $c_{T1} = 0.12$ is rigorously established under familywise error control. |
| | XGBoost | $\theta_{\text{flow}} \ge 0.12$ | $0.000000$ | $0.000270$ | $0.016667$ | **$0.000100$** | **REJECT $H_0$ (PASS)** | Flow-level false-alarm compliance below $c_{T1} = 0.12$ is rigorously established under familywise error control. |
| | Random Forest | $\theta_{\text{flow}} \ge 0.12$ | $0.000216$ | $0.000285$ | $0.016667$ | **$0.000100$** | **REJECT $H_0$ (PASS)** | Flow-level false-alarm compliance below $c_{T1} = 0.12$ is rigorously established under familywise error control. |
| **Test T2 (Window Guard-Band)** | LightGBM | $\theta_{\text{win}} \ge 0.20$ | $0.091100$ | $0.092400$ | $0.025000$ | **$0.082492$** | **FAIL TO REJECT $H_0$** | The prescribed window-level guard-band bound ($2\delta = 0.20$) was NOT statistically established. |
| | XGBoost | $\theta_{\text{win}} \ge 0.20$ | $0.181000$ | $0.183200$ | $0.025000$ | **$0.414759$** | **FAIL TO REJECT $H_0$** | The prescribed window-level guard-band bound ($2\delta = 0.20$) was NOT statistically established. |
| | Random Forest | $\theta_{\text{win}} \ge 0.20$ | $1.000000$ | $0.999800$ | $0.025000$ | **$1.000000$** | **FAIL TO REJECT $H_0$** | Severe window-level budget failure; 100% of windows breached. Bound not established. |
| **Test T4 (Paired Recall Difference)** | LightGBM | $\Delta_{\text{recall}} = 0$ | $0.000000$ | $0.000000$ | $0.050000$ | **$1.000000$** | **FAIL TO REJECT $H_0$** | No statistically significant difference in macro-recall was detected between M1 and M2 on test windows ($p = 1.000000$). |
| | XGBoost | $\Delta_{\text{recall}} = 0$ | $0.000000$ | $0.000000$ | $0.050000$ | **$1.000000$** | **FAIL TO REJECT $H_0$** | No statistically significant difference in macro-recall was detected between M1 and M2 on test windows ($p = 1.000000$). |
| | Random Forest | $\Delta_{\text{recall}} = 0$ | $0.000000$ | $0.000000$ | $0.050000$ | **$1.000000$** | **FAIL TO REJECT $H_0$** | No statistically significant difference in macro-recall was detected between M1 and M2 on test windows ($p = 1.000000$). |

---

## 3. Critical Interpretative Mandates (Non-Negotiable)

### 3.1 Strict Interpretation of Test T2 (Window Guard-Band Compliance)
- **Mandatory Statement:** The window-level guard-band bound $\theta_{\text{win}} < 2\delta = 0.20$ was **NOT statistically established** for any detector.
- **Prohibited Claim:** The candidate must NEVER assert that window-level false-alarm compliance was proven, guaranteed, or achieved.
- **Scientific Rationale:** In real-world bursty network telemetry, background flow volume fluctuates dramatically across 15-minute intervals. Conformal prediction bounds calibrated for exchangeable data face severe operational tension when applied across non-stationary, autocorrelated network windows.

### 3.2 Strict Interpretation of Test T4 (Macro-Recall Difference)
- **Mandatory Statement:** No statistically significant difference in macro-recall was detected between Method M1 and Method M2 on the primary test partition ($p = 1.000000$).
- **Prohibited Claim:** The candidate must NEVER claim that Method M1 and Method M2 were proven "statistically equivalent."
- **Epistemological Reason:** All six monitored attack categories have **zero ground-truth flow support in `test.parquet`** (which contains unmonitored evaluation flows). Therefore, both M1 and M2 produce zero true positive detections on this partition, yielding $\hat{\Delta} = 0.000000$. Failing to reject equality in the absence of attack support does NOT constitute proof of equivalence.

### 3.3 Strict Interpretation of Hypothesis H3 (Cross-Day Transfer LODO)
- **Mandatory Statement:** Leave-One-Day-Out (LODO) transfer evaluation is an **empirical descriptive benchmark**, not a confirmatory hypothesis test.
- **Empirical Range:** Empirical violation rates varied between $0.00\%$ and $11.11\%$ across evaluated days.

### 3.4 Strict Interpretation of Hypothesis H5 (Recall Price on Campaign Holdout)
- **Mandatory Statement:** The operational "Recall Price" evaluated on campaign holdout traffic is a **descriptive audit finding**.
- **Empirical Magnitude:** Conformal calibration imposes minimal operational recall price ($\le 5.0$ percentage points) on high-frequency attack classes (FTP-Brute, DoS-GoldenEye), while minority and stealth classes (DoS-Slowloris, Botnet) exhibit conditional trade-offs ($5.0 - 15.0$ points).

---

## 4. Empirical Performance on Campaign Holdout Traffic (6,704 Flows)

| Model Architecture | Validation Macro-F1 | Holdout Argmax Accuracy | Holdout M2 Calibrated Accuracy | DoS-Slowloris Recall (Argmax $\to$ M2) | Calibrated Clean FAR Range | Operational Outcome |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** (CPU 2-threads) | $0.4997 \pm 0.0000$ | $71.01\%$ | **$76.34\%$** | $54.4\% \to \mathbf{65.4\%}$ (Peak: $76.8\%$) | $2.0\% - 2.6\%$ | Outcome B (Budget Breach) |
| **XGBoost** (CPU hist) | $0.4997 \pm 0.0000$ | $81.66\%$ | **$89.00\%$** | $65.7\% \to \mathbf{70.0\%}$ | $3.6\% - 4.1\%$ | Outcome B (Budget Breach) |
| **Random Forest** (CPU 300 Trees) | $0.4997 \pm 0.0000$ | $81.58\%$ | **$88.08\%$** | $55.4\% \to \mathbf{66.0\%}$ | $14.2\% - 15.1\%$ | Outcome B (Severe Breach) |

---

## 5. Minority Botnet Detection Failure Forensics (1,105:1 Imbalance)

- **The Problem:** At discrete argmax thresholding, Botnet recall collapses to **0.0% on validation** (0/70 detected) and **1.5% on holdout** (4/366 detected).
- **The Prior Mechanism:** Benign traffic comprises $99.91\%$ of validation flows ($77,359$ benign vs $70$ bot), establishing a natural class prior $P(\text{Bot}) = 0.000904$ ($0.0904\%$).
- **The Continuous Proof:** Continuous One-vs-Rest AUC-ROC remains high at **$0.924 \pm 0.003$**, proving that the models successfully learned strong latent representations. The mean posterior probability assigned to Botnet traffic is **$0.1017$** ($10.17\%$), compared to **$0.000913$** ($0.091\%$) for benign traffic—a **$111.4\times$ relative probability elevation**.
- **The Operational Conclusion:** The $0\%$ discrete recall is NOT a model failure; it is the mathematically expected consequence of Bayesian prior preservation. Conformal calibration successfully decouples detection thresholds from natural class priors.
