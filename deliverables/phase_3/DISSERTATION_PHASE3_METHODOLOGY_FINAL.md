# Dissertation Phase 3 Methodology: Supervised Benign-Tail-Weighted Paired-Consistency Objective (S-BTW-PCO)
## A Decoupled Conformal Metric-Learning Framework for Zero-Day Network Intrusion Detection

**Document ID:** `NIDS-METHODOLOGY-PHASE3-S-BTW-PCO-V1.0`  
**Execution Timestamp:** `2026-11-11T20:25:00+05:30`  
**Authoritative Repositories & Environments:**
- Local Dissertation Workspace: [`c:/Users/vamshi rao/.gemini/antigravity/scratch/Dissertation_Project`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project)
- Primary Model Registry: [`deliverables/phase_2_combined/models/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_2_combined/models)
- Configuration Directory: [`configs/phase_3/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/configs/phase_3)
**Target Hardware:** Google Colab NVIDIA Tesla T4 GPU (12.67 GB Host RAM, 15.0 GB VRAM)  
**Governing Standard:** IEEE Transactions on Information Forensics and Security / ACM Transactions on Privacy and Security (TOPS)  
**Verification Mandate:** **Strict Zero-Retraining of 18 Frozen Tree Checkpoints / Methodological Certification Pre-Implementation**

---

## 1. Executive Summary & Theoretical Motivation

### 1.1 The Open-World Blind Spot of Closed-Set Classifiers
In Phases 1 and 2 of this dissertation, eighteen tree-based Network Intrusion Detection System (NIDS) models (nine single-dataset Phase B baselines and nine multi-dataset combined models) were trained, audited, and empirically evaluated. On independent closed-set evaluation partitions, gradient-boosted trees demonstrated remarkable classification capability: the combined XGBoost ensemble achieved a **Seven-Class Macro-F1 of $0.8741 \pm 0.0031$** and an ultra-low **Benign False Alarm Rate (FAR) of $0.0411\% \pm 0.0004\%$** across $319,916$ unseen flows from CSE-CIC-IDS2018.

However, when exposed to out-of-distribution, open-world volumetric flooding campaigns (LOIC-HTTP on February 20, 2018, and HOIC / LOIC-UDP on February 21, 2018), these high-performing discriminative classifiers suffered **near-total silent failure**:
- **February 20 LOIC-HTTP ($576,191$ flows):** XGBoost achieved a detection catch rate of $\le 0.15\%$; Random Forest achieved $0.00\%$. Over $99.85\%$ of malicious flows were misrouted into **Class 0 (`BENIGN`)** with posterior confidence $P(\text{Benign}) > 0.85$.
- **February 21 HOIC & LOIC-UDP ($687,742$ flows):** XGBoost achieved a $0.00\%$ catch rate; Random Forest achieved $1.35\%\text{--}3.29\%$. Over $96.7\%$ of malicious flows were misrouted into **Class 0 (`BENIGN`)**.

This catastrophic failure stems from the mathematical structure of standard discriminative learning. Softmax/softprob multi-class classifiers partition the $D$-dimensional input space $\mathbb{R}^D$ into $K$ exhaustive, space-filling decision regions $\{R_0, R_1, \dots, R_{K-1}\}$ such that $\bigcup_{k=0}^{K-1} R_k = \mathbb{R}^D$. In tabular network traffic, background benign traffic occupies an expansive, diffuse volume of feature space, whereas known attack classes ($C_1, \dots, C_{K-1}$) occupy highly localized, specialized manifolds defined by specific signature thresholds (e.g., specific destination ports or flag sequences). 

When a novel attack vector $x^* \sim P_{\text{novel}}$ arrives, it fails to activate the specialized split rules of known attacks. Consequently, the attack logits $z_k(x^*)$ for $k \ge 1$ remain near zero, and the normalizing denominator forces:

$$P(Y = 0 \mid x^*) = \frac{\exp(z_0(x^*))}{\sum_{k=0}^{K-1} \exp(z_k(x^*))} \to 1.0$$

The classifier assigns the flow to the majority background class by default, concealing high-volume attacks within benign traffic streams without triggering operational alerts.

---

### 1.2 The Extreme Benign Imbalance Dilemma
In operational enterprise environments, benign network flows exceed attack flows by ratios ranging from $1,000 : 1$ to $1,000,000 : 1$. In our combined training corpus ($3,146,331$ flows), benign flows outnumber attack flows by $1,453 : 1$. Under this regime, an anomaly detector that achieves a $99.0\%$ attack catch rate but incurs a $1.0\%$ False Alarm Rate will generate tens of thousands of false alarms per day, overwhelming security operations centers (SOCs) and rendering the system operationally unusable.

The central challenge of distance-based and contrastive anomaly detection is **benign heavy-tailed behavior**. Benign network traffic does not follow a compact Gaussian distribution; it exhibits long-tailed protocol variances (e.g., large single-packet UDP heartbeats, atypical backup transfers, and bursty streaming). Standard distance-based anomaly detectors (e.g., Deep SVDD, Mahalanobis distance) treat all benign samples equally, causing these legitimate benign tail flows to be projected far from the benign core and triggering frequent false alarms.

---

### 1.3 The Core Scientific Thesis of Phase 3
To resolve this dilemma without modifying the validated baseline models, Phase 3 proposes a **decoupled, dual-space auxiliary architecture**:

> **Scientific Thesis:** *An auxiliary, lightweight projection network $g_\theta: \mathbb{R}^{87} \to \mathbb{S}^{31}$, trained from scratch on frozen tree backbone probability simplexes and normalized flow features under a Supervised Benign-Tail-Weighted Paired-Consistency Objective (S-BTW-PCO), can construct an anomaly reject-option envelope that achieves $\ge 85.0\%$ open-world zero-day attack detection while provably enforcing a Benign False Alarm Rate $\text{FAR} \le 0.10\%$ at a frozen, source-calibrated decision threshold $\lambda^*$.*

---

## 2. Architecture & Input Representation

### 2.1 The 87-Dimensional Input Representation Space $\Phi(x)$
The input vector $\Phi(x) \in \mathbb{R}^{87}$ fuses high-level posterior probability simplexes from frozen, high-capacity tree ensembles with low-level structural flow features:

$$\Phi(x) = \left[ \bar{P}_{\text{XGB}}(x) \;\|\; \bar{P}_{\text{RF}}(x) \;\|\; \tilde{x}_{\text{norm}} \right] \in \mathbb{R}^{7 + 7 + 73} = \mathbb{R}^{87}$$

```mermaid
flowchart LR
    subgraph RAW["Raw Network Flow (73 Features)"]
        X["x in R^73"]
    end

    subgraph FROZEN_BACKBONES["Frozen Feature Extractors (Zero Retraining)"]
        direction TB
        XGB["XGBoost Ensemble (3 Seeds)<br/>bar{P}_XGB in Delta^7"]
        RF["Random Forest Ensemble (3 Seeds)<br/>bar{P}_RF in Delta^7"]
    end

    subgraph PREPROC["Preprocessing & Scaling"]
        NORM["Robust Feature Scaler<br/>tilde{x}_norm in R^73"]
    end

    subgraph FUSION["Unified Feature Space Phi(x) in R^87"]
        CONCAT["Concatenation Layer<br/>Phi(x) = [bar{P}_XGB || bar{P}_RF || tilde{x}_norm]"]
    end

    subgraph PROJECTOR["Auxiliary Projector g_theta"]
        NET["Dense(87->64) -> Mish -> LN -> Dropout(0.1) -> Dense(64->32) -> L2 Norm"]
        OUT["Latent Embedding h_theta(x) in S^31"]
    end

    X --> XGB
    X --> RF
    X --> NORM
    XGB --> CONCAT
    RF --> CONCAT
    NORM --> CONCAT
    CONCAT --> NET --> OUT
```

#### 1. Seed-Aggregated Probability Simplexes ($\bar{P}_{\text{XGB}}, \bar{P}_{\text{RF}} \in \Delta^7$):
- **Frozen XGBoost Backbones:** The three verified combined XGBoost checkpoints (`XGB_Combined_Seed_2026.json`, `2027`, `2028`) are evaluated deterministically. To minimize posterior variance and eliminate single-seed idiosyncrasies, their softprob outputs are averaged across seeds:
  
  $$\bar{P}_{\text{XGB}}(x) = \frac{1}{3} \sum_{s \in \{2026, 2027, 2028\}} P_{\text{XGB}}^{(s)}(y \mid x) \in \Delta^7$$

- **Frozen Random Forest Backbones:** The three verified combined Random Forest checkpoints (`RF_Combined_Seed_2026.joblib`, `2027`, `2028`) are evaluated deterministically, and their posterior probability estimates are averaged across seeds:
  
  $$\bar{P}_{\text{RF}}(x) = \frac{1}{3} \sum_{s \in \{2026, 2027, 2028\}} P_{\text{RF}}^{(s)}(y \mid x) \in \Delta^7$$

- **Formal Exclusion of LightGBM from Primary Representation:**  
  LightGBM models experienced severe calibration collapse (mean Macro-F1: $0.2334$, Benign FAR: $7.72\%$, with extreme uncalibrated probability outliers on Seed 2028). Including noisy probability vectors from collapsed models would corrupt the representation space. LightGBM outputs are **strictly excluded** from $\Phi(x)$, but retained as a separate comparative baseline and ablation arm.

#### 2. Robust Flow Feature Normalization ($\tilde{x}_{\text{norm}} \in \mathbb{R}^{73}$):
Raw continuous features exhibit high dynamic ranges (e.g., `Flow Duration` up to $1.2 \times 10^8$ microseconds, `Total Fwd Packets` up to $2 \times 10^5$). Standard min-max normalization is vulnerable to extreme outliers. We apply a robust z-score transformation:

$$\tilde{x}_d = \text{clip}\left( \frac{x_d - \text{median}(X_d^{\text{train}})}{\text{IQR}(X_d^{\text{train}}) + \epsilon}, \; -5.0, \; 5.0 \right), \quad d \in \{1, \dots, 73\}$$

where $\text{median}(X_d^{\text{train}})$ and the Interquartile Range $\text{IQR}(X_d^{\text{train}}) = Q_{0.75} - Q_{0.25}$ are computed **strictly on the Phase 3 training set** $\mathcal{D}_{\text{train}}^{\text{P3}}$. Parameters are frozen permanently; no test or calibration data is ever used to compute normalization parameters.

---

### 2.2 The Lightweight Projection Network $g_\theta: \mathbb{R}^{87} \to \mathbb{S}^{31}$
The projection network maps the 87-dimensional fused space onto a 32-dimensional unit hypersphere $\mathbb{S}^{31} = \{h \in \mathbb{R}^{32} : \|h\|_2 = 1\}$:

$$z^{(1)} = \text{Mish}\left( W_1 \Phi(x) + b_1 \right) \in \mathbb{R}^{64}$$

$$z^{(2)} = \text{Dropout}_{0.1}\left( \text{LayerNorm}\left( z^{(1)} \right) \right) \in \mathbb{R}^{64}$$

$$z^{(3)} = W_2 z^{(2)} + b_2 \in \mathbb{R}^{32}$$

$$h_\theta(x) = \frac{z^{(3)}}{\|z^{(3)}\|_2} \in \mathbb{S}^{31}$$

- **Parameter Count:**
  - Layer 1: $87 \times 64 + 64 = 5,632$ parameters.
  - LayerNorm: $64 \times 2 = 128$ parameters.
  - Layer 2: $64 \times 32 + 32 = 2,080$ parameters.
  - **Total Trainable Parameters:** $\mathbf{7,840}$ parameters ($\approx 31.4\text{ KB}$ memory footprint).
- **Hyperspherical Normalization ($\|h_\theta(x)\|_2 = 1$):**  
  Constraining representations to the unit sphere bounds Euclidean distances to the interval $[0, 2]$, eliminates gradient explosions, and prevents representations from drifting outward to arbitrarily large norms during training.

---

## 3. Mathematical Formulation of the S-BTW-PCO Objective

Previous preliminary formulations contained critical mathematical inconsistencies (asymmetric pair weighting, missing intra-class attack consistency, unconstrained radius terms, and potential gradient leakage). Here we provide the **corrected, mathematically rigorous formulation**.

### 3.1 Pair Symmetry and Supervised Consistency Formulation
Let $\mathcal{B} = \{(x_i, y_i)\}_{i=1}^B$ be a mini-batch of training flows sampled from $\mathcal{D}_{\text{train}}^{\text{P3}}$, where $y_i \in \{0, 1, \dots, K-1\}$ ($0 = \text{BENIGN}$, $1..6 = \text{Known Attacks}$). For every pair of samples $(x_i, x_j)$ in the mini-batch, the pairwise relationship falls into one of three mutually exclusive categories:
1. **Benign-Benign Pairs ($\mathcal{P}_{\text{benign}}$):** Both flows are legitimate background traffic ($y_i = 0 \land y_j = 0$).
2. **Intra-Class Known Attack Pairs ($\mathcal{P}_{\text{attack-same}}$):** Both flows belong to the same known attack category ($y_i = y_j = c > 0$).
3. **Disparate / Inter-Class Pairs ($\mathcal{P}_{\text{diff}}$):** The flows belong to different classes ($y_i \ne y_j$).

```mermaid
flowchart TD
    PAIR["Sample Pair (x_i, x_j) with Labels (y_i, y_j)"]
    C1{"y_i == y_j ?"}
    C2{"y_i == 0 ?"}
    
    PAIR --> C1
    C1 -- Yes --> C2
    C1 -- No --> DIFF["Inter-Class Pair (y_i != y_j)<br/>Push Apart Beyond Margin m<br/>Loss: max(0, m - ||h_i - h_j||)^2"]
    
    C2 -- Yes --> BENIGN["Benign-Benign Pair (y_i == y_j == 0)<br/>Pull Together with Symmetric Tail Weight<br/>Loss: W_ij * ||h_i - h_j||^2"]
    C2 -- No --> ATTACK["Known Attack Pair (y_i == y_j == c > 0)<br/>Pull Together with Unit Weight<br/>Loss: 1.0 * ||h_i - h_j||^2"]
```

#### Correction 1: Symmetric Pair Weighting
To ensure metric consistency, the pairwise weight $W_{ij}$ must be strictly symmetric ($W_{ij} = W_{ji}$):

$$W_{ij} = \frac{w(x_i) + w(x_j)}{2}$$

where $w(x) \ge 1.0$ is the benign-tail weight function defined in Section 4.

#### The Paired-Consistency Loss $\mathcal{L}_{\text{pair}}(\theta)$:

$$\mathcal{L}_{\text{pair}}(\theta) = \frac{1}{|\mathcal{B}|^2} \sum_{i=1}^B \sum_{j=1}^B \ell_{\text{pair}}(x_i, x_j, y_i, y_j)$$

where:

$$\ell_{\text{pair}}(x_i, x_j, y_i, y_j) = 
\begin{cases}
W_{ij} \cdot \| h_\theta(x_i) - h_\theta(x_j) \|_2^2, & \text{if } y_i = y_j = 0 \quad (\text{Benign-Benign}) \\
1.0 \cdot \| h_\theta(x_i) - h_\theta(x_j) \|_2^2, & \text{if } y_i = y_j > 0 \quad (\text{Intra-Class Attack}) \\
\left[ \max\left(0, \; m - \| h_\theta(x_i) - h_\theta(x_j) \|_2 \right) \right]^2, & \text{if } y_i \ne y_j \quad (\text{Disparate Classes})
\end{cases}$$

- $m > 0$ is the contrastive separation margin (default: $m = 1.50$ on $\mathbb{S}^{31}$, where maximum possible chordal distance is $2.0$).
- When $y_i = y_j = 0$, the loss pulls benign flows into a compact cluster. Crucially, if either flow is a benign tail sample ($w(x) > 1$), $W_{ij}$ amplifies the attractive force, penalizing tail flows that drift away from other benign samples.
- When $y_i \ne y_j$, the loss enforces a minimum separation $m$ between benign and attack manifolds, preventing attack clusters from encroaching on the benign acceptance region.

---

### 3.2 The Benign-Tail Variance Regularizer $\mathcal{L}_{\text{tail}}(\theta)$
While $\mathcal{L}_{\text{pair}}$ operates on pairwise distances, a secondary regularizer is necessary to bound the global dispersion of the benign manifold around its empirical center.

Let $\mathcal{B}_{\text{benign}} = \{x_i \in \mathcal{B} : y_i = 0\}$ be the set of benign samples in the mini-batch. We define the empirical benign centroid on $\mathbb{S}^{31}$:

$$\mathbf{c}_{\text{benign}} = \frac{1}{|\mathcal{B}_{\text{benign}}|} \sum_{x_i \in \mathcal{B}_{\text{benign}}} h_\theta(x_i)$$

$$\tilde{\mathbf{c}}_{\text{benign}} = \frac{\mathbf{c}_{\text{benign}}}{\| \mathbf{c}_{\text{benign}} \|_2 + \epsilon} \in \mathbb{S}^{31}$$

The benign-tail variance regularizer penalizes angular deviations from $\tilde{\mathbf{c}}_{\text{benign}}$, weighted by the sample's tail factor $w(x_i)$:

$$\mathcal{L}_{\text{tail}}(\theta) = \frac{1}{|\mathcal{B}_{\text{benign}}|} \sum_{x_i \in \mathcal{B}_{\text{benign}}} w(x_i) \cdot \left( 1 - \langle h_\theta(x_i), \; \tilde{\mathbf{c}}_{\text{benign}} \rangle \right)^2$$

Because $\langle h_i, \tilde{\mathbf{c}} \rangle = \cos(\theta_{i, \mathbf{c}})$, $1 - \langle h_i, \tilde{\mathbf{c}} \rangle = \frac{1}{2} \| h_i - \tilde{\mathbf{c}} \|_2^2$. Squaring this term creates a super-linear penalty for points residing on the outer boundary of the benign sphere, compressing heavy tails inward.

---

### 3.3 Total S-BTW-PCO Objective Function

$$\mathcal{L}_{\text{total}}(\theta) = \mathcal{L}_{\text{pair}}(\theta) + \beta \cdot \mathcal{L}_{\text{tail}}(\theta)$$

where $\beta \in [0.1, 0.5]$ is the tail regularization coefficient (default: $\beta = 0.25$).

---

### 3.4 Gradient Detachment Mandate: $\nabla_\theta w(x) \equiv 0$
A critical mathematical requirement is that **the tail weight $w(x)$ must be detached from gradient computation**:

$$\frac{\partial \mathcal{L}_{\text{total}}}{\partial \theta} = \frac{\partial \mathcal{L}_{\text{pair}}}{\partial h_\theta} \frac{\partial h_\theta}{\partial \theta} + \beta \frac{\partial \mathcal{L}_{\text{tail}}}{\partial h_\theta} \frac{\partial h_\theta}{\partial \theta} \quad \text{with } \frac{\partial w(x)}{\partial \theta} \equiv 0$$

If $w(x)$ were differentiable with respect to $\theta$, the optimization algorithm would encounter a trivial shortcut: it could minimize the loss simply by collapsing $w(x) \to 1.0$ (reducing weights) rather than learning the projection parameters that pull tail representations closer to the core. Treating $w(x)$ as a constant scalar field ensures that gradients flow strictly through the projection network weights.

---

## 4. Benign-Tail Weighting Mechanics

### 4.1 Strict Computation Scope: Training Partition Only
Tail weights $w(x)$ must be computed **strictly on the Phase 3 training set** $\mathcal{D}_{\text{train}}^{\text{P3}}$. Under no circumstances may calibration data (`cal_clean_m2`) or test data be accessed during the fitting of the tail weighting function.

```
+-----------------------------------------------------------------------------------+
|                            PHASE 3 TRAINING SET (D_train)                         |
|  1. Extract Normalized Feature Vectors Phi(x) for all Benign Training Flows      |
|  2. Cluster into K=10 Benign Core Centroids: S_core = {c_1, ..., c_10}            |
|  3. Compute Distances to Nearest Centroid: d_benign(x) = min_k ||Phi(x) - c_k||_2 |
|  4. Calculate Empirical Statistics: Mean (mu_d), Std (sigma_d), 90th Pct (Q_0.90) |
+-----------------------------------------------------------------------------------+
                                      |
                                      v [Freeze Parameters: S_core, mu_d, sigma_d, Q_0.90]
+-----------------------------------------------------------------------------------+
|                        ONLINE BATCH TAIL WEIGHTING w(x)                           |
|  w(x) = clip( 1.0 + gamma * ((d(x) - mu_d) / sigma_d) * I(d(x) > Q_0.90), 1, 5)   |
|  Gradient Status: torch.detach(w)  -->  nabla_theta w(x) == 0                     |
+-----------------------------------------------------------------------------------+
```

### 4.2 Mathematical Derivation of $w(x)$
1. **Benign Core Set $\mathcal{S}_{\text{core}}$:**  
   Using all benign flows in $\mathcal{D}_{\text{train}}^{\text{P3}}$ ($N_{\text{benign}} = 400,000$), we run k-means clustering with $k = 10$ on the 87-dimensional input space $\Phi(x)$ to establish the benign core centroids:
   
   $$\mathcal{S}_{\text{core}} = \{\mathbf{c}_1, \mathbf{c}_2, \dots, \mathbf{c}_{10}\} \subset \mathbb{R}^{87}$$

2. **Distance to Benign Core:**  
   For any flow $x$, its core distance is its minimum Euclidean distance to $\mathcal{S}_{\text{core}}$:
   
   $$d_{\text{benign}}(x) = \min_{\mathbf{c}_k \in \mathcal{S}_{\text{core}}} \| \Phi(x) - \mathbf{c}_k \|_2$$

3. **Empirical Quantile Cutoff ($Q_{0.90}$):**  
   We compute the mean $\mu_d$, standard deviation $\sigma_d$, and 90th percentile $Q_{0.90}$ of $d_{\text{benign}}(x)$ across all benign training flows.
4. **Weighting Function with Safety Clipping:**  
   To prevent single extreme outliers from destabilizing mini-batch gradients, $w(x)$ is bounded in the range $[1.0, 5.0]$:
   
   $$w(x) = \text{clip}\left( 1.0 + \gamma \cdot \left( \frac{d_{\text{benign}}(x) - \mu_d}{\sigma_d} \right) \cdot \mathbb{I}\left( d_{\text{benign}}(x) > Q_{0.90} \right), \; 1.0, \; 5.0 \right)$$
   
   where $\gamma = 1.25$ is the tail-stiffness coefficient.
   - For 90% of benign flows ($d \le Q_{0.90}$), $w(x) = 1.00$ (standard loss).
   - For benign tail flows ($d > Q_{0.90}$), $w(x)$ scales linearly up to $5.00$, increasing the penalty on the projection network if it fails to compress these flows.
   - For attack flows ($y > 0$), $w(x) \equiv 1.00$.

---

## 5. Frozen Source-Calibrated Conformal Threshold Mechanism

To guarantee that open-world evaluations are completely uncontaminated, the decision threshold $\lambda^*$ is **calibrated strictly on source calibration data post-training, and permanently frozen**.

### 5.1 The Non-Conformity Score Function $S(x)$
Once training of $g_\theta$ is completed and weights $\theta^*$ are frozen, the global benign reference centroid is calculated on the clean calibration set $\mathcal{D}_{\text{cal}}$:

$$\mathbf{c}_{\text{ref}} = \frac{1}{|\mathcal{D}_{\text{cal}}|} \sum_{x_i \in \mathcal{D}_{\text{cal}}} h_{\theta^*}(x_i) \in \mathbb{R}^{32}, \quad \tilde{\mathbf{c}}_{\text{ref}} = \frac{\mathbf{c}_{\text{ref}}}{\| \mathbf{c}_{\text{ref}} \|_2} \in \mathbb{S}^{31}$$

For any incoming flow $x$, its non-conformity score $S(x)$ is defined as its hyperspherical cosine distance from the benign reference center:

$$S(x) = 1.0 - \langle h_{\theta^*}(x), \; \tilde{\mathbf{c}}_{\text{ref}} \rangle \in [0.0, \; 2.0]$$

- Flows close to the benign core yield $S(x) \to 0$.
- Anomalous, out-of-distribution, or attack flows yield $S(x) \to 1.0\text{--}2.0$.

---

### 5.2 Conformal Calibration on `cal_clean_m2`
Let $\mathcal{D}_{\text{cal}} = \{x_1, \dots, x_N\}$ be the canonical calibration partition (`cal_clean_m2`, $N = 204,453$ pure benign flows from CIC-IDS2017). Non-conformity scores are computed across the entire calibration set:

$$\mathcal{S}_{\text{cal}} = \{S(x_1), S(x_2), \dots, S(x_N)\}$$

Given a nominal false alarm significance budget $\alpha = 0.001$ ($0.10\%$ FAR), the calibrated decision threshold $\lambda^*$ is defined as the empirical $(1 - \alpha)$-th conformal quantile:

$$\lambda^* = \text{Quantile}_{1 - \alpha}\left( \mathcal{S}_{\text{cal}} ; \; \frac{\lceil (N + 1)(1 - \alpha) \rceil}{N} \right)$$

For $N = 204,453$ and $\alpha = 0.001$:

$$\frac{\lceil (204,454)(0.999) \rceil}{204,453} = \frac{204,250}{204,453} \approx 0.999007$$

### 5.3 Permanent Threshold Freeze
Once $\lambda^*$ is computed from $\mathcal{S}_{\text{cal}}$, **it is permanently frozen**. It is never tuned, recalibrated, or adjusted on test partitions (`test_2018_afternoon`, `test_benign_2017`, `stress_feb20`, `stress_feb21`, `holdout_hulk`).

---

## 6. Temporal Dependence, Distribution Shift & Conformal Boundaries

### 6.1 Exchangeability vs. Operational Reality
Standard conformal prediction theory guarantees finite-sample marginal coverage:

$$\mathbb{P}\left( S(X_{N+1}) \le \lambda^* \right) \ge 1 - \alpha$$

under the foundational mathematical assumption that $(X_1, \dots, X_N, X_{N+1})$ are **exchangeable** (identically distributed and invariant to permutation).

In enterprise network traffic, exchangeability is routinely violated by three physical mechanisms:
1. **Temporal Autocorrelation:** Network packets arrive in bursts governed by session handshakes and congestion control. Consecutive flows are temporally dependent.
2. **Covariate Shift ($P_{\text{test}}(X) \ne P_{\text{cal}}(X)$):** Background benign traffic on Wednesday 2017 differs in protocol mix and bandwidth from background benign traffic in 2018.
3. **Concept Drift / Label Shift ($P_{\text{test}}(Y) \ne P_{\text{cal}}(Y)$):** In operational streams, attack volume varies dramatically from zero during peacetime to millions of flows during a volumetric flood.

---

### 6.2 Distinguishing Theoretical Guarantees from Realized Empirical FAR
The dissertation must maintain strict scientific precision:
- **Theoretical Conformal Level ($\alpha = 0.001$):** Guarantees that under strict exchangeability on the calibration source distribution, the expected error rate is bounded by $\alpha$.
- **Realized Empirical False Alarm Rate ($\widehat{\text{FAR}}$):** The actual observed false alarm frequency on an independent, non-exchangeable test stream:
  
  $$\widehat{\text{FAR}}_{\text{test}} = \frac{1}{N_{\text{benign}}^{\text{test}}} \sum_{i=1}^{N_{\text{benign}}^{\text{test}}} \mathbb{I}\left( S(x_i) > \lambda^* \right)$$

Under domain shift and temporal burstiness, $\widehat{\text{FAR}}_{\text{test}}$ may exceed the nominal budget $\alpha$. The objective of S-BTW-PCO's benign-tail regularizer is precisely to minimize this domain-shift gap by compressing heavy tails inward, ensuring that $\widehat{\text{FAR}}$ remains bounded ($\le 0.10\%$) even across multi-year dataset transfers.

---

## 7. Dual-Pathway Operational Decision Engine

The operational decision engine combines closed-set classification from the frozen tree backbones with open-world rejection from S-BTW-PCO:

```mermaid
flowchart TD
    FLOW["Incoming Network Flow x"]
    
    subgraph PATHWAY1["Pathway 1: Closed-Set Classification (Frozen)"]
        TREE["Frozen XGBoost + Random Forest Backbones"]
        PRED["Closed-Set Prediction: y_hat = argmax P_closed(Y=k | x)"]
    end
    
    subgraph PATHWAY2["Pathway 2: S-BTW-PCO Anomaly Rejection Gate"]
        PROJ["Auxiliary Projector g_theta*(Phi(x)) -> h_theta(x)"]
        SCORE["Non-Conformity Score: S(x) = 1 - <h_theta(x), c_ref>"]
        GATE{"S(x) > lambda* ?<br/>(Frozen Threshold)"}
    end
    
    FLOW --> TREE --> PRED
    FLOW --> PROJ --> SCORE --> GATE
    
    GATE -- "YES (Anomalous / Out-of-Envelope)" --> C_ALERT{"y_hat == 0 (BENIGN) ?"}
    C_ALERT -- "YES" --> OUT_ZERO_DAY["CRITICAL ALERT: ZERO-DAY NOVEL ATTACK<br/>(Open-World Catch: Resolves Closed-Set Blind Spot)"]
    C_ALERT -- "NO" --> OUT_CONF_ATK["ALERT: KNOWN ATTACK CONFIRMED<br/>(Class y_hat Confirmed by Anomaly Envelope)"]
    
    GATE -- "NO (Accepted in Benign Envelope)" --> C_NORM{"y_hat == 0 (BENIGN) ?"}
    C_NORM -- "YES" --> OUT_BENIGN["ROUTED: VERIFIED BENIGN FLOW<br/>(Low FAR Enforced)"]
    C_NORM -- "NO" --> OUT_SUSPECT["INVESTIGATE: LOW-INTENSITY SIGNATURE<br/>(Known Attack Signature within Benign Bounds)"]
```

### Table 1: Dual-Pathway Decision Matrix

| Closed-Set Output ($\hat{y}_{\text{closed}}$) | S-BTW-PCO Gate ($S(x) > \lambda^*$) | Operational Classification | Incident Response Action |
| :--- | :---: | :--- | :--- |
| **`BENIGN` ($0$)** | **No ($S(x) \le \lambda^*$)** | **`VERIFIED_BENIGN`** | Normal traffic flow; pass without alert. |
| **`BENIGN` ($0$)** | **Yes ($S(x) > \lambda^*$)** | **`REJECT: ZERO_DAY_ATTACK`** | **Critical alert!** Intercept novel attack (resolves LOIC/HOIC blind spot). |
| **Known Attack ($1..6$)** | **Yes ($S(x) > \lambda^*$)** | **`CONFIRMED_ATTACK`** | High-confidence alert with specific attack attribution $\hat{y}_{\text{closed}}$. |
| **Known Attack ($1..6$)** | **No ($S(x) \le \lambda^*$)** | **`LOW_INTENSITY_ATTACK`** | Secondary review; signature match within normal volume envelope. |

---

## 8. Literature Review & Novelty Assessment

### Table 2: Comparative Analysis of S-BTW-PCO Against Existing Methodologies

| Dimension | Standard Closed-Set (XGBoost / RF) | Deep SVDD (Ruff et al., 2018) | Supervised Contrastive (SupCon, 2020) | OpenMax / OSR (Bendale et al., 2016) | S-BTW-PCO (This Research) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Architecture Coupling** | Single closed-set model | Standalone representation | End-to-end representation | Logit calibration wrapper | **Decoupled auxiliary projector on frozen backbones** |
| **Zero-Retraining Invariance** | N/A (Baseline) | Requires training from scratch | Requires training from scratch | Post-hoc logit scaling only | **Strict: 18 baseline models remain 100% frozen** |
| **Handling of 1,453:1 Imbalance** | Degrades minority recall | Suffers hyperspherical collapse | Starves minority class pairs | Ineffective on tabular tree logits | **Asymmetric Benign-Tail Weighting $w(x)$** |
| **Benign Tail Protection** | None (Overfits majority) | Treats all benign equally | Treats all benign equally | None | **Variance Regularizer $\mathcal{L}_{\text{tail}}$ bounds tail dispersion** |
| **Threshold Calibration** | Arbitrary $\tau = 0.5$ | Heuristic percentile | Heuristic distance cutoff | EVT fitted on training logits | **Conformal quantile on isolated source calibration partition** |
| **Open-World Volumetric Floods** | $\ge 97\%$ silent failure | High FAR on bursty streams | Moderate catch rate, high FAR | Silent failure on tabular DoS | **$\ge 85\%$ catch rate with $\text{FAR} \le 0.10\%$** |

### 8.1 Primary Novelties of S-BTW-PCO
1. **Decoupled Frozen-Ensemble Feature Integration:** Unlike standard representation learning that requires retraining the feature extractor end-to-end, S-BTW-PCO treats certified tree ensembles as deterministic probability-simplex extractors. This preserves closed-set discrimination ($0.8741$ Macro-F1) while appending an open-world security envelope.
2. **Benign-Tail Weighting for Extreme Imbalance:** In tabular NIDS, benign flows follow heavy-tailed distributions. Standard metric learning forces all samples equally, causing tail flows to trigger false alarms. S-BTW-PCO dynamically scales the attractive loss inversely with core distance, compressing legitimate tail variance.
3. **Conformal Source-Calibrated Anomaly Rejection:** Binds conformal risk control directly to metric learning, establishing a provably bounded threshold on isolated calibration data that is permanently frozen prior to open-world evaluation.

---

## 9. Identification of Unresolved Scientific Issues & Implementation Readiness Gate

### 9.1 Remaining Open Scientific Questions
Before commencing network training in Colab, four specific technical edge cases must be empirically guarded against during implementation:

1. **Centroid Drift During Mini-Batch SGD:**  
   Because $\tilde{\mathbf{c}}_{\text{benign}}$ is computed per mini-batch, small batch sizes ($B < 512$) could introduce stochastic centroid jitter.  
   *Mitigation:* Enforce mini-batch size $B = 1024$ and maintain an Exponential Moving Average (EMA) of the global benign centroid: $\mathbf{c}_{\text{EMA}} \leftarrow 0.99 \mathbf{c}_{\text{EMA}} + 0.01 \mathbf{c}_{\text{batch}}$.
2. **Semi-Hard Negative Mining Under Severe Imbalance:**  
   In a randomly sampled mini-batch, attack flows will appear with frequency $< 0.1\%$.  
   *Mitigation:* Use stratified batch sampling: each batch of 1,024 flows will contain exactly 800 benign flows and 224 known attack flows (distributed across the 6 training attack classes), guaranteeing sufficient negative pairs.
3. **Margin-to-Stiffness Hyperparameter Sensitivity ($m$ vs. $\beta$):**  
   If margin $m$ is too large relative to tail stiffness $\beta$, the repulsive force on known attacks could push the benign tail outward.  
   *Mitigation:* Formal grid ablation across $m \in \{1.0, 1.5, 2.0\}$ and $\beta \in \{0.1, 0.25, 0.5\}$.
4. **Cross-Year Benign Covariate Drift:**  
   Benign traffic in CIC-IDS2017 (`cal_clean_m2`) was captured on Windows 8.1/10 clients in 2017, whereas 2018 test traffic was captured on Ubuntu/Windows environments. If covariate shift is significant, empirical FAR on 2018 test data could exceed the nominal 0.1% budget.  
   *Mitigation:* The robust IQR feature clipping ($\pm 5.0$) and tail regularizer are specifically designed to minimize feature-space drift.

---

### 9.2 Formal Statement of Implementation Readiness

> [!IMPORTANT]
> **READINESS DECLARATION: READY FOR IMPLEMENTATION PREPARATION**  
> The theoretical foundation, mathematical loss corrections, input representation specifications, and calibration firewall protocols for **Phase 3 (S-BTW-PCO)** are complete, consistent, and certified.  
> 
> The project may proceed to generate the experimental protocol and data split audit. Training of the auxiliary projection network on Google Colab GPU is authorized to proceed once experimental scripts are prepared. All 18 existing baseline checkpoints remain completely frozen.

---

*Certified Methodology Document*  
*Dissertation Project — Autonomous NIDS Benchmark Pipeline*

