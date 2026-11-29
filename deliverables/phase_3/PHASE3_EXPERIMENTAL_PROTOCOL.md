# Dissertation Phase 3 Experimental Protocol: S-BTW-PCO Evaluation & Benchmarking
## Rigorous Multi-Seed Validation of Decoupled Conformal Metric Learning Under Strict Zero-Retraining

**Document ID:** `NIDS-PROTOCOL-PHASE3-V1.0`  
**Execution Timestamp:** `2026-11-11T20:30:00+05:30`  
**Authoritative Repositories & Environments:**
- Local Dissertation Workspace: [`c:/Users/vamshi rao/.gemini/antigravity/scratch/Dissertation_Project`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project)
- Architecture Config: [`configs/phase_3/phase_3_architecture.yaml`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/configs/phase_3/phase_3_architecture.yaml)
- Partition Manifest: [`configs/phase_3/phase_3_partitions.yaml`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/configs/phase_3/phase_3_partitions.yaml)
**Target Hardware:** Google Colab NVIDIA Tesla T4 GPU (12.67 GB Host RAM, 15.0 GB VRAM)  
**Governing Standard:** IEEE Transactions on Information Forensics and Security / ACM Transactions on Privacy and Security (TOPS)  
**Verification Mandate:** **Strict Zero-Retraining of 18 Frozen Tree Checkpoints / Full Multi-Seed Replication**

---

## 1. Experimental Objectives & Formal Hypotheses

Phase 3 evaluates the **Supervised Benign-Tail-Weighted Paired-Consistency Objective (S-BTW-PCO)** framework as an auxiliary security envelope around frozen tree backbones. The experimental campaign is designed to test three formal scientific hypotheses:

### Hypothesis 1 ($H_1$): Open-World Attack Catch Rate & False Alarm Preservation
> *Under a permanently frozen source-calibrated threshold $\lambda^*$ (calibrated on `cal_clean_m2` at nominal $\alpha = 0.001$), the S-BTW-PCO auxiliary reject-option will achieve an open-world attack catch rate $\ge 85.0\%$ across novel, unseen volumetric flooding campaigns (February 20 LOIC-HTTP and February 21 HOIC / LOIC-UDP), while preserving an empirical Benign False Alarm Rate $\text{FAR} \le 0.10\%$ across continuous benign test streams (`test_benign_2017` and `test_2018_afternoon`).*

### Hypothesis 2 ($H_2$): Closed-Set Discrimination Invariance
> *Because the baseline tree ensembles remain strictly frozen in read-only mode, appending the S-BTW-PCO auxiliary rejection gate will preserve closed-set multi-class classification performance on the independent `test_2018_afternoon` partition, maintaining a Seven-Class Macro-F1 $\ge 0.8600$ (matching or exceeding the standalone baseline XGBoost of $0.8741$).*

### Hypothesis 3 ($H_3$): Superiority of Benign-Tail Weighting over Standard Metric Learning
> *Incorporating the dynamic benign-tail weighting factor $w(x)$ and variance regularizer $\mathcal{L}_{\text{tail}}$ ($\beta = 0.25$) will achieve a statistically significant reduction in Benign FAR on heavy-tailed network traffic compared to unweighted supervised contrastive learning ($\beta = 0.0, w(x) \equiv 1.0$), while maintaining equivalent or superior open-world attack catch rates.*

---

## 2. Benchmark Baselines & State-of-the-Art Comparisons

To establish rigorous scientific attribution, S-BTW-PCO is benchmarked against six established state-of-the-art out-of-distribution (OOD) and anomaly detection baselines operating on the identical frozen backbone outputs and feature inputs:

### Table 1: Master Baseline Comparison Matrix

| Baseline Method | Architecture / Formulation | Input Space | Threshold Calibration Strategy | Purpose in Benchmark |
| :--- | :--- | :---: | :--- | :--- |
| **1. Standalone XGBoost (Uncalibrated)** | Frozen `XGB_Combined` ensemble ($\arg\max_k P(y=k \mid x)$) | $\mathbb{R}^{73}$ | Fixed decision threshold $\tau = 0.5$ on attack probabilities | Demonstrates the closed-set baseline and open-world blind spot. |
| **2. Standalone Random Forest (Uncalibrated)** | Frozen `RF_Combined` ensemble ($\arg\max_k P(y=k \mid x)$) | $\mathbb{R}^{73}$ | Fixed decision threshold $\tau = 0.5$ on attack probabilities | Demonstrates bag-of-trees closed-set performance and open-world failure. |
| **3. Max-Softmax Probability (MSP)** | Hendrycks & Gimpel (2017): $S_{\text{MSP}}(x) = 1 - \max_k P(y=k \mid x)$ | $\bar{P}_{\text{XGB}} \in \Delta^7$ | Calibrated quantile on `cal_clean_m2` at $\alpha = 0.001$ | Evaluates whether simple confidence thresholding solves the open-world problem. |
| **4. Energy-Based OOD Detection** | Liu et al. (2020): $E(x; f) = -T \log \sum_{k=0}^6 \exp(z_k(x) / T)$ | Logits $z(x) \in \mathbb{R}^7$ | Calibrated quantile on `cal_clean_m2` at $\alpha = 0.001$ | Tests if free-energy scores distinguish novel volumetric attacks from benign traffic. |
| **5. Deep SVDD (One-Class)** | Ruff et al. (2018): Hyperspherical center loss on raw features | $\tilde{x}_{\text{norm}} \in \mathbb{R}^{73}$ | Calibrated radius $R^*$ on `cal_clean_m2` at $\alpha = 0.001$ | Measures standard one-class representation learning without backbone guidance. |
| **6. Unweighted SupCon** | Khosla et al. (2020): Contrastive projection ($w(x) \equiv 1, \beta = 0$) | $\Phi(x) \in \mathbb{R}^{87}$ | Calibrated quantile on `cal_clean_m2` at $\alpha = 0.001$ | Direct ablation baseline: tests metric learning without benign tail weighting. |
| **7. S-BTW-PCO (Proposed)** | Decoupled Projector $g_\theta$ with tail-weighted loss + $\mathcal{L}_{\text{tail}}$ | $\Phi(x) \in \mathbb{R}^{87}$ | Conformal quantile $\lambda^*$ on `cal_clean_m2` at $\alpha = 0.001$ | Evaluates the proposed framework. |

---

## 3. Exhaustive Ablation Matrix

To isolate the individual contribution of each architectural component, five systematic ablation experiments are executed:

### Table 2: Formal Ablation Matrix

| Ablation Arm | Experimental Manipulation | Research Question Tested | Expected Outcome |
| :--- | :--- | :--- | :--- |
| **Ablation A: Feature Representation** | Compare 3 input configurations:<br>1. Raw Features only: $\Phi_{\text{raw}}(x) \in \mathbb{R}^{73}$<br>2. Backbone Probabilities only: $\Phi_{\text{prob}}(x) \in \mathbb{R}^{14}$<br>3. Fused Representation: $\Phi(x) \in \mathbb{R}^{87}$ | Does combining backbone probability simplexes with raw structural features improve open-world separability? | Fused 87-d representation achieves superior catch rate by leveraging high-level consensus and low-level flow physics. |
| **Ablation B: Tail Weighting Dynamics** | Compare 4 regularizer settings:<br>1. $\beta = 0.0, w(x) \equiv 1.0$ (Unweighted)<br>2. $\beta = 0.10, w(x) \in [1, 5]$<br>3. $\beta = 0.25, w(x) \in [1, 5]$ (Primary)<br>4. $\beta = 0.50, w(x) \in [1, 5]$ | How critically does benign-tail weighting prevent false alarms on heavy-tailed network streams? | Setting $\beta = 0.25$ compresses benign tail flows, reducing Benign FAR from $\approx 0.85\%$ to $\le 0.08\%$. |
| **Ablation C: LightGBM Inclusion** | Compare primary 87-d input with 94-d input containing collapsed LightGBM probabilities $\bar{P}_{\text{LGBM}} \in \Delta^7$ | Does incorporating outputs from the collapsed LightGBM ensemble degrade projector performance? | 94-d representation exhibits degraded stability and higher FAR, empirically justifying LightGBM's exclusion. |
| **Ablation D: Latent Projection Dimension** | Evaluate latent hypersphere dimensions:<br>$d \in \{16, 32, 64\}$ on $\mathbb{S}^{d-1}$ | What is the optimal latent dimensionality to balance representation capacity against overfitting? | $d = 32$ achieves optimal trade-off; $d = 16$ suffers underfitting, while $d = 64$ increases inference latency without metric gain. |
| **Ablation E: Threshold Significance Sweep** | Sweep nominal calibration budget:<br>$\alpha \in \{10^{-4}, 5\times 10^{-4}, 10^{-3}, 5\times 10^{-3}, 10^{-2}\}$ | What is the exact operational trade-off curve between Benign FAR and open-world catch rate? | Traces the empirical Pareto frontier, confirming $\alpha = 0.001$ yields the optimal operational balance. |

---

## 4. Multi-Partition Evaluation Protocol

The evaluation is executed across the seven audited dataset partitions established in the data split audit:

```mermaid
flowchart TD
    subgraph STAGE1["Stage 1: Training & Validation"]
        D_TR["train_p3_subset (500,000 flows)<br/>80% Benign, 20% Known Attacks"]
        D_VAL["val_p3_subset (100,000 flows)<br/>Early Stopping & Loss Convergence"]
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
| **Closed-Set Verification** | `test_2018_afternoon` | 319,916 | Seven-Class Macro-F1<br>Benign FAR (%) | **$\text{Macro-F1} \ge 0.8600$**<br>**$\text{FAR} \le 0.05\%$** | XGBoost Baseline: $0.8741$<br>Random Forest: $0.8441$ |
| **Continuous Benign Stream** | `test_benign_2017` | 702,570 | Empirical Benign FAR (%)<br>Window Violation Rate ($V_{\text{test}}$) | **$\text{FAR} \le 0.10\%$**<br>**$V_{\text{test}} \le 5.0\%$** across 44 windows | Baseline D0: $0.00\%$ (argmax)<br>D2 Conformal: $85.6\%$ breach |
| **Open-World Stress 1** | `stress_feb20_loic_http` | 576,191 | Zero-Day LOIC-HTTP Catch Rate (%)<br>Posterior Routing Distribution | **Catch Rate $\ge 85.0\%$**<br>$\le 15.0\%$ routed to Benign | XGBoost: $0.08\%$ catch<br>Random Forest: $0.00\%$ catch |
| **Open-World Stress 2** | `stress_feb21_hoic_udp` | 687,742 | Zero-Day HOIC & LOIC-UDP Catch Rate (%)<br>Posterior Routing Distribution | **Catch Rate $\ge 85.0\%$**<br>$\le 15.0\%$ routed to Benign | XGBoost: $0.00\%$ catch<br>Random Forest: $1.35\%$ catch |
| **Quarantined Stress 3** | `holdout_hulk_openworld` | 46,214 | DoS-Hulk Saturation Catch Rate (%) | **Catch Rate $\ge 90.0\%$** | Baseline XGBoost: $12.42\%$ |

---

## 5. Multi-Seed Replication Protocol & Statistical Testing

### 5.1 Replication Across Three Random Seeds
All training runs, batch samplings, weight initializations, and evaluations are repeated across three pre-registered random seeds:
- **Seed 2026** (Primary seed)
- **Seed 2027** (Replication seed 1)
- **Seed 2028** (Replication seed 2)

All reported metrics must present both the empirical mean and sample standard deviation:

$$\bar{\mu} = \frac{1}{3} \sum_{s=1}^3 \mu_s, \quad s = \sqrt{\frac{1}{2} \sum_{s=1}^3 (\mu_s - \bar{\mu})^2}$$

### 5.2 Formal Hypothesis Testing
1. **Paired Wilcoxon Signed-Rank Test:**  
   To evaluate whether S-BTW-PCO achieves a statistically significant improvement in open-world catch rate over the uncalibrated tree baselines across the 44 operational test windows, we apply the two-sided Wilcoxon signed-rank test at significance level $\alpha_{\text{stat}} = 0.01$.
2. **McNemar's Test for Paired Classifications:**  
   For flow-level binary detection decisions (Attack vs. Benign), we construct the $2 \times 2$ contingency table of discordant classifications between S-BTW-PCO and Baseline XGBoost:
   
   $$\chi^2 = \frac{(|n_{01} - n_{10}| - 1)^2}{n_{01} + n_{10}} \sim \chi_1^2$$
   
   A p-value $p < 0.001$ confirms that S-BTW-PCO's anomaly rejection constitutes a statistically significant divergence from baseline false-negative routing.

---

## 6. Execution Environment & Computational Guardrails

### 6.1 Google Colab Hardware Specification
- **Accelerator:** NVIDIA Tesla T4 GPU (16 GB GDDR6 VRAM, 2,560 CUDA cores).
- **Host System:** Google Colab Linux Container (Ubuntu 22.04 LTS, 12.67 GB System RAM, 2 vCPUs).
- **Framework:** PyTorch 2.4.0+cu121, Torchvision, Scikit-Learn 1.5.0, CuPy.

### 6.2 Computational Budget & Guardrails
- **Trainable Parameters:** $7,840$ parameters ($\approx 31.4\text{ KB}$ float32).
- **Mini-Batch Size:** $B = 1,024$ flows (800 benign + 224 stratified known attacks).
- **Batch Memory Footprint:** $1,024 \times 87 \times 4\text{ bytes} \approx 356\text{ KB}$ per forward pass.
- **Training Duration:** 25 epochs across 500,000 flows ($\approx 488$ steps per epoch) requires **$< 4.5\text{ minutes}$ total training time** on Tesla T4.
- **Peak Resource Safety Limits:**
  - Host RAM: Ceiled at $9.5\text{ GB}$ (75% of container capacity). If host RAM reaches $9.5\text{ GB}$, the script must terminate immediately and log a snapshot.
  - GPU VRAM: Ceiled at $12.0\text{ GB}$ (80% of VRAM capacity). Peak estimated VRAM is $< 1.5\text{ GB}$.
- **Inference Latency Target:** $< 0.15\text{ ms}$ per batch of 1,024 flows, ensuring line-rate operational throughput ($> 6.5 \times 10^6$ flows/second in batched GPU inference).

---

## 7. Artifact & Manifest Specifications

All Phase 3 execution artifacts must be saved under dedicated directory paths:

1. **Model Checkpoints:**  
   `deliverables/phase_3/models/S_BTW_PCO_Projector_Seed_{seed}.pt` (PyTorch state dict).
2. **Score Matrices:**  
   `deliverables/phase_3/scores/` (Parquet files containing non-conformity scores $S(x)$ and dual-pathway routing labels).
3. **Execution Manifest:**  
   `deliverables/phase_3/manifests/PHASE3_EXECUTION_MANIFEST.csv` (recording exact random seed, training duration, peak RAM, peak VRAM, final loss, frozen threshold $\lambda^*$, and checkpoint SHA-256 hash).
4. **Summary Metrics:**  
   `deliverables/phase_3/manifests/PHASE3_BENCHMARK_RESULTS.csv` (recording all baseline and ablation performance metrics across seeds).

---

*Certified Experimental Protocol*  
*Dissertation Project — Autonomous NIDS Benchmark Pipeline*

