# STAGE 5 BASELINE ANCHORS, SUCCESS CRITERIA, AND STATISTICAL RIGOR

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Author / Investigator:** Senior AI/ML Research Supervisor & Experimental Auditor  
**Phase:** Phase 2 Stage 5 Controlled Improvement Investigation  
**Status:** **READ-ONLY EVALUATION STANDARDS & STATISTICAL BOUNDARIES**  
**Date:** November 2026  

---

## 1. Frozen Reference Baseline Anchors (XGBoost Phase B)

All improvements in Stage 5 are benchmarked against the verified unweighted XGBoost baseline models (`xgboost_c2_seed_2026/2027/2028` in `deliverables/phase_B/models/`):

| Evaluation Metric | Phase B Seed 2026 | Phase B Seed 2027 | Phase B Seed 2028 | Baseline Mean $\pm$ Std ($s, \text{ddof}=1$) | Reference Baseline Role |
|---|:---:|:---:|:---:|:---:|---|
| **Holdout Attack Accuracy** ($N=6,704$) | $81.24\%$ | $82.29\%$ | $81.44\%$ | **81.66% ± 0.56%** | Overall 6-Attack Family Discrimination |
| **Holdout Macro-F1** (6 Attack Families) | $0.7449$ | $0.7517$ | $0.7461$ | **0.7476 ± 0.0036** | Unweighted Family Balance Anchor |
| **Holdout Weighted-F1** | $0.8535$ | $0.8596$ | $0.8538$ | **0.8556 ± 0.0034** | Support-Weighted Attack Balance |
| **Holdout Botnet Recall** ($N=366$) | **1.91% (7)** | **1.91% (7)** | **1.91% (7)** | **1.91% ± 0.00% (7.0 flows)** | **PRIMARY TARGET TO IMPROVE** |
| **Holdout DoS-Slowloris Recall** ($N=1,158$) | $68.39\%$ | $64.34\%$ | $64.25\%$ | **65.66% ± 2.37%** | Low-and-Slow Attack Anchor |
| **Holdout DoS-SlowHTTPTest Recall** ($N=1,099$) | $60.05\%$ | $69.61\%$ | $65.70\%$ | **65.12% ± 4.80%** | Low-and-Slow Confusion Anchor |
| **Holdout DoS-GoldenEye Recall** ($N=2,058$) | $96.70\%$ | $97.28\%$ | $96.70\%$ | **96.89% ± 0.34%** | Volumetric DoS Anchor |
| **Holdout FTP-Brute Recall** ($N=1,587$) | $99.56\%$ | $99.56\%$ | $99.56\%$ | **99.56% ± 0.00%** | Protocol Brute-Force Anchor |
| **Holdout Web Attack Recall** ($N=436$) | $95.64\%$ | $95.87\%$ | $95.64\%$ | **95.72% ± 0.13%** | Web Exploit Anchor |
| **Validation Benign FAR** ($N=77,359$) | **0.0155% (12)** | **0.0168% (13)** | **0.0168% (13)** | **0.0164% ± 0.0007%** | Clean Traffic False Alarm Floor |
| **Calibration Clean Window FAR** ($N=204,453$) | **0.000%** | **0.000%** | **0.000%** | **0.000% ± 0.000%** | Baseline Discrete Argmax FAR |

---

## 2. Proposed Research Targets (Pre-Declared Success Criteria)

> [!NOTE]
> Per supervisor directives, all success criteria are treated as **proposed research targets**, NOT guaranteed outcomes. Negative or partial findings remain authentic scientific results that will be honestly documented in the dissertation.

| Objective Domain | Target Metric | Baseline Anchor | Proposed Target Threshold | Research Justification & Trade-Off Boundary |
|---|---|:---:|:---:|---|
| **Primary Intrusion Target** | **Holdout Botnet Recall** | $1.91\%$ ($7$ flows) | **> 50.0% (≥ 183 flows)** | Recovers minority stealth botnet intrusions by eliminating the $706:1$ prior suppression penalty. |
| **Low-and-Slow Target** | **Holdout Slowloris Recall** | $65.66\%$ | **> 70.0% (≥ 811 flows)** | Reduces cross-protocol confusion with SlowHTTPTest without reintroducing port identifiers. |
| **Detection Preservation** | **Volumetric & Brute Recalls** | FTP: $99.6\%$, Gold: $96.9\%$ | **FTP ≥ 99.0%, Gold ≥ 95.0%** | Ensures boosting gradients do not degrade established high-performing attack detectors. |
| **False-Alarm Constraint 1** | **Validation Benign FAR** | $0.016\%$ | **≤ 0.100% (≤ 77 false alarms)** | Strict operational ceiling on validation false alarms ($77,359$ clean flows). |
| **False-Alarm Constraint 2** | **Calibration Clean Window FAR** | $0.000\%$ | **≤ 1.000% (≤ 2,044 alarms)** | Aligns with the registered Method M2 budget ($\alpha_{\text{joint}} \le 0.01$). |
| **Global Ensemble Health** | **Holdout Macro-F1 (6 Attacks)** | $0.7476$ | **≥ 0.7500** | Prevents pathological collapse of overall multi-attack discrimination. |
| **Ensemble Seed Stability** | **Cross-Seed Standard Deviation** | $s < 0.56\%$ | **s < 5.0% across all metrics** | Guards against seed volatility and training instability under high loss weights. |

---

## 3. Statistical Testing & Sample Size Rigor

### 3.1 The Low-Power Limitation of Three Random Seeds ($N=3$)
In standard machine learning literature, claiming statistical significance from a two-tailed Student's t-test with $N = 3$ random seeds ($\text{degrees of freedom } \nu = 2$) is statistically problematic:
- At $\alpha = 0.05$ and $\nu = 2$, the critical value is $t_{\text{crit}} = 4.303$.
- A test with only 3 observations has negligible statistical power ($1 - \beta \ll 0.5$) unless the effect size is massive ($\text{Cohen's } d > 3.0$).
- Overclaiming "statistical significance ($p < 0.05$)" on 3 seeds is a recognized flaw that paper reviewers and dissertation examiners routinely penalize.

### 3.2 Authoritative Reporting Protocol for Stage 5
To maintain unassailable academic credibility, Stage 5 mandates the following statistical reporting standards:
1. **Full Transparent Census:** Report individual metrics for all three seeds ($2026, 2027, 2028$) explicitly in all summary tables.
2. **Sample Statistics:** Always report sample standard deviation with Bessel's correction:
   $$s = \sqrt{\frac{1}{N - 1} \sum_{i=1}^N (x_i - \bar{x})^2}, \quad \text{ddof} = 1$$
3. **Range Reporting:** Report exact empirical minimum and maximum bounds: $[\min, \max]$.
4. **Effect Size Estimation:** Compute standardized mean difference (Cohen's $d$) against Phase B baseline:
   $$d = \frac{\bar{x}_{\text{Stage5}} - \bar{x}_{\text{PhaseB}}}{s_{\text{pooled}}}, \quad s_{\text{pooled}} = \sqrt{\frac{s_{\text{Stage5}}^2 + s_{\text{PhaseB}}^2}{2}}$$
5. **Exact Permutation Testing:** If p-values are reported, compute the exact two-sample permutation distribution across the $\binom{6}{3} = 20$ permutations rather than assuming asymptotic normality.

---

## 4. Immutable Evaluation Stopping Rule (Holdout Sealing)

> [!IMPORTANT]
> **Strict Non-Iterative Evaluation Guarantee:**
> 1. Holdout evaluation on `holdout.parquet` ($6,704$ attack flows) is performed **EXACTLY ONCE** per arm after all 3 seeds are fitted and checkpoints are written.
> 2. **Zero Holdout-Based Hyperparameter Tuning:** Under no circumstances will holdout results be inspected to tune $\gamma$, adjust tree depth, or modify learning rates.
> 3. If an arm fails to meet the proposed target criteria (e.g. if Arm C triggers $>0.10\%$ false alarms), that failure is documented as an authentic empirical finding of the dissertation. No post-hoc adjustments are permitted.

