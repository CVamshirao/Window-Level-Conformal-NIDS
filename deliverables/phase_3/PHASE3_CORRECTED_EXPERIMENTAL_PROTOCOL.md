# Dissertation Phase 3 Experimental Protocol: S-BTW-PCO Evaluation & Benchmarking
## Multi-Seed Validation, Formal SOTA Baselines, and Corrected Statistical Testing

**Document ID:** `NIDS-PROTOCOL-PHASE3-CORRECTED-V2.0`  
**Execution Timestamp:** `2026-11-11T21:20:00+05:30`  
**Authoritative Repositories & Environments:**
- Local Dissertation Workspace: [`c:/Users/vamshi rao/.gemini/antigravity/scratch/Dissertation_Project`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project)
- Architecture Config: [`configs/phase_3/phase_3_architecture.yaml`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/configs/phase_3/phase_3_architecture.yaml)
- Partition Manifest: [`configs/phase_3/phase_3_partitions.yaml`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/configs/phase_3/phase_3_partitions.yaml)
**Target Hardware:** Google Colab NVIDIA Tesla T4 GPU (12.67 GB Host RAM, 15.0 GB VRAM)  
**Governing Standard:** IEEE Transactions on Information Forensics and Security / ACM Transactions on Privacy and Security (TOPS)  
**Verification Mandate:** **Strict Zero-Retraining of 18 Frozen Tree Checkpoints / Methodological Certification Pre-Implementation**

---

## 1. Experimental Objectives & Formal Hypotheses

Phase 3 evaluates the **Supervised Benign-Tail-Weighted Paired-Consistency Objective (S-BTW-PCO)** framework as an auxiliary security envelope around frozen tree backbones. The experimental campaign is designed to test three formal scientific hypotheses:

### Hypothesis 1 ($H_1$): Open-World Attack Catch Rate & False Alarm Preservation
> *Under a permanently frozen source-calibrated threshold $\lambda^*$ (calibrated on `cal_clean_m2` at nominal $\alpha = 0.001$), the S-BTW-PCO auxiliary reject-option will achieve an open-world attack catch rate $\ge 85.0\%$ across novel volumetric flooding campaigns (February 20 LOIC-HTTP and February 21 HOIC / LOIC-UDP), while preserving an empirical Benign False Alarm Rate $\text{FAR} \le 0.10\%$ across continuous benign test streams (`test_benign_2017` and `test_2018_afternoon`).*

### Hypothesis 2 ($H_2$): Closed-Set Discrimination Invariance
> *Because baseline tree ensembles remain strictly frozen in read-only mode, appending the S-BTW-PCO auxiliary rejection gate will preserve closed-set multi-class classification performance on the independent `test_2018_afternoon` partition, maintaining a Seven-Class Macro-F1 $\ge 0.8600$ (matching or exceeding the standalone baseline XGBoost of $0.8741$).*

### Hypothesis 3 ($H_3$): Superiority of Benign-Tail Weighting over Standard Metric Learning
> *Incorporating the dynamic benign-tail weighting factor $w(x)$ and variance regularizer $\mathcal{L}_{\text{tail}}$ ($\beta = 0.25$) will achieve a statistically significant reduction in Benign FAR on heavy-tailed network traffic compared to unweighted supervised contrastive learning ($\beta = 0.0, w(x) \equiv 1.0$), while maintaining equivalent or superior open-world attack catch rates.*

---

## 2. Benchmark Baselines & State-of-the-Art Comparisons

To establish rigorous scientific attribution, S-BTW-PCO is benchmarked against seven established state-of-the-art out-of-distribution (OOD) and anomaly detection baselines operating on the identical frozen backbone outputs and feature inputs:

### Table 1: Master Baseline Comparison Matrix

| Baseline Method | Architecture / Formulation | Input Space | Threshold Calibration Strategy | Purpose in Benchmark |
| :--- | :--- | :---: | :--- | :--- |
| **1. Standalone XGBoost** | Frozen `XGB_Combined` ensemble | $\mathbb{R}^{73}$ | Fixed decision threshold $\tau = 0.5$ on $\sum_{k=1}^6 P(y=k \mid x)$ | Closed-set baseline; establishes the open-world volumetric blind spot. |
| **2. Standalone Random Forest** | Frozen `RF_Combined` ensemble | $\mathbb{R}^{73}$ | Fixed decision threshold $\tau = 0.5$ on $\sum_{k=1}^6 P(y=k \mid x)$ | Closed-set baseline; evaluates bag-of-trees behavior on zero-day attacks. |
| **3. Max-Softmax Probability (MSP)** | Hendrycks & Gimpel (2017):<br>$S_{\text{MSP}}(x) = 1 - \max_k \bar{P}_{\text{XGB}}(y=k \mid x)$ | $\bar{P}_{\text{XGB}} \in \Delta^7$ | Calibrated quantile on `cal_clean_m2` at $\alpha = 0.001$ | Standard baseline; tests whether posterior confidence solves open-world rejection. |
| **4. Energy-Based OOD Detection** | Liu et al. (2020):<br>$E(x) = -T \log \sum_{k=0}^6 \exp(z_{k,\text{XGB}}(x) / T)$<br>*(Evaluated strictly on XGBoost margin logits; no fake logits for RF)* | Margins $z_{\text{XGB}} \in \mathbb{R}^7$ | Calibrated quantile on `cal_clean_m2` at $\alpha = 0.001$ | Tests if log-sum-exp free energy distinguishes novel floods from benign traffic. |
| **5. Deep SVDD (One-Class)** | Ruff et al. (2018):<br>Hyperspherical center loss on raw normalized features | $\tilde{x}_{\text{norm}} \in \mathbb{R}^{73}$ | Calibrated radius $R^*$ on `cal_clean_m2` at $\alpha = 0.001$ | Pure one-class metric learning baseline without tree backbone guidance. |
| **6. Unweighted SupCon** | Khosla et al. (2020):<br>Contrastive projection ($w(x) \equiv 1.0, \beta = 0.0$) | $\Phi_{\text{robust}}(x) \in \mathbb{R}^{73}$ | Conformal quantile on `cal_clean_m2` at $\alpha = 0.001$ | Direct ablation baseline: tests representation learning without benign tail weighting. |
| **7. Mahalanobis Distance** | Lee et al. (2018):<br>$\mathcal{M}(x) = \min_k (\Phi(x) - \mu_k)^T \Sigma^{-1} (\Phi(x) - \mu_k)$ | $\Phi_{\text{robust}}(x) \in \mathbb{R}^{73}$ | Calibrated quantile on `cal_clean_m2` at $\alpha = 0.001$ | Standard generative distance baseline using tied covariance. |
| **8. S-BTW-PCO (Approved)** | Decoupled Projector $g_\theta$ with symmetric tail weighting + $\mathcal{L}_{\text{tail}}$ | $\Phi_{\text{robust}}(x) \in \mathbb{R}^{73}$ | Conformal quantile $\lambda^*$ on `cal_clean_m2` at $\alpha = 0.001$ | Evaluates approved decoupled conformal metric learning framework (Solution B). |

---

## 3. Exhaustive Ablation Matrix

To isolate the individual contribution of each architectural component, five systematic ablation experiments are executed:

### Table 2: Formal Ablation Matrix

| Ablation Arm | Experimental Manipulation | Research Question Tested | Expected Outcome |
| :--- | :--- | :--- | :--- |
| **Ablation A: Feature Representation** | Compare 4 input configurations:<br>1. Normalized Features only: $\Phi_{\text{robust}}(x) \in \mathbb{R}^{73}$ (Approved Solution B)<br>2. Backbone Probabilities only: $\Phi_{\text{prob}}(x) \in \mathbb{R}^{14}$<br>3. Raw Fused Representation: $\Phi(x) \in \mathbb{R}^{87}$<br>4. Fused with Uniform Convex Combination Smoothing: $\tilde{\Phi}(x) \in \mathbb{R}^{87}$ (Solution A) | Does combining backbone probability simplexes with raw structural features improve open-world separability without leakage? | Decoupled 73D representation (Solution B) provides absolute architectural immunity to tree probability leakage while maintaining optimal open-world catch rate. |
| **Ablation B: Tail Weighting Dynamics** | Compare 4 regularizer settings:<br>1. $\beta = 0.0, w(x) \equiv 1.0$ (Unweighted SupCon)<br>2. $\beta = 0.10, w(x) \in [1, 5]$<br>3. $\beta = 0.25, w(x) \in [1, 5]$ (Primary)<br>4. $\beta = 0.50, w(x) \in [1, 5]$ | How critically does benign-tail weighting prevent false alarms on heavy-tailed network streams? | Setting $\beta = 0.25$ compresses benign tail flows, reducing Benign FAR from $\approx 0.85\%$ to $\le 0.08\%$. |
| **Ablation C: LightGBM Inclusion** | Compare primary 73-d input with 80-d input incorporating collapsed LightGBM probabilities $\bar{P}_{\text{LGBM}} \in \Delta^7$ | Does incorporating outputs from the collapsed LightGBM ensemble degrade projector performance? | Incorporating collapsed LightGBM probabilities degrades representation stability and increases FAR, empirically justifying complete decoupling. |
| **Ablation D: Latent Projection Dimension** | Evaluate latent hypersphere dimensions:<br>$d \in \{16, 32, 64\}$ on $\mathbb{S}^{d-1}$ | What is the optimal latent dimensionality to balance representation capacity against overfitting? | $d = 32$ achieves optimal trade-off; $d = 16$ suffers underfitting, while $d = 64$ increases inference latency without metric gain. |
| **Ablation E: Threshold Significance Sweep** | Sweep nominal calibration budget:<br>$\alpha \in \{10^{-4}, 5\times 10^{-4}, 10^{-3}, 5\times 10^{-3}, 10^{-2}\}$ | What is the exact operational trade-off curve between Benign FAR and open-world catch rate? | Traces empirical Pareto frontier, confirming $\alpha = 0.001$ yields the optimal operational balance. |

---

## 4. Multi-Partition Evaluation Protocol

The evaluation is executed across the eight audited dataset partitions established in the data split audit:

```mermaid
flowchart TD
    subgraph STAGE1["Stage 1: Training & Validation"]
        D_TR["train_p3_subset (494,500 flows)<br/>80.9% Benign, 19.1% Stratified Attacks"]
        D_VAL["val_p3_subset (99,400 flows)<br/>Early Stopping & Loss Convergence"]
    end

    subgraph STAGE2["Stage 2: Frozen Conformal Calibration"]
        D_CAL["cal_clean_m2 (204,453 clean benign flows)<br/>Compute Non-Conformity Scores S(x)<br/>Establish Frozen Conformal Quantile lambda* (alpha = 0.001)"]
    end

    subgraph STAGE3["Stage 3: Frozen Cross-Domain Evaluation"]
        D_CLS["1. Closed-Set: test_2018_afternoon (319,916 flows)"]
        D_FAR["2. Continuous Benign: test_benign_2017 (702,570 flows)"]
        D_OW1["3. Zero-Day Stress 1: stress_feb20_loic_http (576,191 flows)"]
        D_OW2["4. Zero-Day Stress 2: stress_feb21_hoic_udp (687,742 flows)"]
        D_OW3["5. Quarantined Stress 3: holdout_hulk_openworld (46,214 flows)"]
    end

    STAGE1 --> STAGE2 --> STAGE3
```

### Table 3: Partition-Specific Evaluation Metrics and Targets

| Evaluation Stage | Partition Name | Total Flows | Target Metric | Target Performance | Baseline Comparison |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **Closed-Set Verification** | `test_2018_afternoon` | 319,916 | Seven-Class Macro-F1<br>Benign FAR (%) | **$\text{Macro-F1} \ge 0.8600$**<br>**$\text{FAR} \le 0.05\%$** | Standalone XGBoost: $0.8741$<br>Random Forest: $0.8441$ |
| **Continuous Benign Stream** | `test_benign_2017` | 702,570 | Empirical Benign FAR (%)<br>Window Breach Rate ($V_{\text{window}}$) | **$\text{FAR} \le 0.10\%$**<br>**$V_{\text{window}} \le 5.0\%$** across 44 windows | Baseline D0: $0.00\%$ (argmax)<br>D2 Conformal: $85.6\%$ breach |
| **Open-World Stress 1** | `stress_feb20_loic_http` | 576,191 | Zero-Day LOIC-HTTP Catch Rate (%)<br>Window Catch Distribution | **Catch Rate $\ge 85.0\%$**<br>$\le 15.0\%$ routed to Benign | Standalone XGBoost: $0.08\%$ catch<br>Random Forest: $0.00\%$ catch |
| **Open-World Stress 2** | `stress_feb21_hoic_udp` | 687,742 | Zero-Day HOIC & LOIC-UDP Catch Rate (%)<br>Window Catch Distribution | **Catch Rate $\ge 85.0\%$**<br>$\le 15.0\%$ routed to Benign | Standalone XGBoost: $0.00\%$ catch<br>Random Forest: $1.35\%$ catch |
| **Quarantined Stress 3** | `holdout_hulk_openworld` | 46,214 | DoS-Hulk Saturation Catch Rate (%) | **Catch Rate $\ge 90.0\%$** | Baseline XGBoost: $12.42\%$ |

---

## 5. Statistical Testing Protocol & Accounting Rules

### 5.1 Operational Window-Level Statistical Evaluation
In network traffic analysis, individual flows within high-volume flooding campaigns are highly autocorrelated, making single-flow statistical significance tests invalid. We adopt **operational 15-minute time windows** as the discrete experimental units:
1. **Benign Stability:** Evaluated across the **44 consecutive 15-minute windows** of `test_benign_2017`. Window violation rate $V_{\text{window}}$ measures the fraction of windows where $\text{FAR}_{\text{window}} > \alpha$.
2. **Open-World Attack Windows:**  
   - February 20 LOIC-HTTP campaign is partitioned into **$W = 26$ discrete 15-minute operational windows**.
   - February 21 HOIC and LOIC-UDP campaign is partitioned into **$W = 28$ discrete 15-minute operational windows**.
   - Catch rates are computed per window. For each model, we report the window-level mean, standard deviation, and non-parametric bootstrap 95% confidence intervals (1,000 bootstrap resamples).
3. **Paired Comparisons:**  
   Window-level catch rates between S-BTW-PCO and baseline methods are compared using the two-sided Wilcoxon signed-rank test across the $W = 26$ and $W = 28$ operational windows at significance level $\alpha_{\text{stat}} = 0.01$.

### 5.2 Flow-Level Paired McNemar Test
For overall binary detection decisions (Attack vs. Benign), we compute the McNemar test with Edwards' continuity correction on discordant pairs:

$$\chi^2 = \frac{(|n_{01} - n_{10}| - 1)^2}{n_{01} + n_{10}} \sim \chi_1^2$$

where $n_{01}$ represents flows caught by S-BTW-PCO but missed by the baseline, and $n_{10}$ represents flows caught by the baseline but missed by S-BTW-PCO.

### 5.3 Seven-Class Macro-F1 Accounting Rules Under Anomaly Rejection
In closed-set evaluation (`test_2018_afternoon`), any flow where the reject gate triggers ($S(x) > \lambda^*$) is handled under strict accounting rules:
- **Case 1: Ground Truth is `BENIGN` ($y = 0$):**  
  If $S(x) > \lambda^*$, the flow is an empirical False Alarm. It is accounted as a **False Negative for Class 0 ($\text{FN}_0$)**. It directly penalizes Class 0 Precision, Recall, and F1.
- **Case 2: Ground Truth is Known Attack ($y = c > 0$):**  
  If $S(x) > \lambda^*$, the flow is confirmed as an attack.
  - If the backbone prediction matches ($\hat{y}_{\text{closed}} = c$), it is accounted as a **True Positive ($\text{TP}_c$)**.
  - If the backbone misrouted it to another attack $k \ne c$, it is accounted as a misclassification between attack classes.
- **Case 3: Ground Truth is Known Attack ($y = c > 0$) Misrouted to `BENIGN` ($\hat{y}_{\text{closed}} = 0$):**  
  If $S(x) > \lambda^*$, the flow is intercepted by the rejection gate. It is accounted as an **Anomaly-Intercepted Attack**. In 7-class Macro-F1, it cannot be credited to class $c$ without specific class attribution, but it is **not counted as a benign flow**.

---

## 6. Execution Environment & Computational Engineering Targets

### 6.1 Google Colab Hardware Specification
- **Accelerator:** NVIDIA Tesla T4 GPU (16 GB GDDR6 VRAM, 2,560 CUDA cores).
- **Host System:** Google Colab Linux Container (Ubuntu 22.04 LTS, 12.67 GB System RAM, 2 vCPUs).
- **Framework:** PyTorch 2.4.0+cu121, Scikit-Learn 1.5.0, PyArrow, NumPy.

### 6.2 Pre-Experimental Computational Targets (Not Measured Claims)
All hardware numbers are pre-experimental engineering targets. Actual execution metrics will be recorded in the execution manifest:
- **Trainable Parameters:** $6,944$ parameters ($\approx 27.78\text{ KB}$ float32, Solution B 73D Decoupled).
- **Mini-Batch Size:** $B = 1,024$ flows.
- **Target Training Duration:** Estimated $4\text{--}8\text{ minutes}$ for 25 epochs on Tesla T4.
- **Target Peak Resource Ceilings:**
  - Host RAM: Ceiled at $9.5\text{ GB}$ (75% of container capacity).
  - GPU VRAM: Ceiled at $2.0\text{ GB}$ (peak forward pass footprint $< 500\text{ MB}$).
- **Target Inference Throughput:** Estimated $< 0.20\text{ ms}$ per batch of 1,024 flows ($> 5 \times 10^6$ flows/sec batched GPU inference).

---

## 7. Artifact & Manifest Specifications

All Phase 3 execution artifacts must be saved under dedicated directory paths:
1. **Model Checkpoints:** `deliverables/phase_3/models/S_BTW_PCO_Projector_Seed_{seed}.pt`
2. **Score Matrices:** `deliverables/phase_3/scores/` (Parquet files containing $S(x)$ scores and dual-pathway routing labels).
3. **Execution Manifest:** `deliverables/phase_3/manifests/PHASE3_EXECUTION_MANIFEST.csv` (recording exact seed, training duration, peak RAM, peak VRAM, final loss, frozen threshold $\lambda^*$, and checkpoint SHA-256 hash).
4. **Summary Metrics:** `deliverables/phase_3/manifests/PHASE3_BENCHMARK_RESULTS.csv` (recording all baseline and ablation performance metrics across seeds).

---

## 8. Implementation Readiness Status

> [!CAUTION]
> **PROTOCOL STATUS: BLOCKED PENDING RESOLUTION OF BLOCKER 1**  
> Execution of this experimental protocol is held until the in-sample probability leakage blocker is formally evaluated and verified via an offline non-training calibration check. Zero baseline models may be modified.

---

*Certified Corrected Experimental Protocol*  
*Dissertation Project — Autonomous NIDS Benchmark Pipeline*

