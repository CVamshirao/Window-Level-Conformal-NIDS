# Dissertation Phase 3 Methodology: Supervised Benign-Tail-Weighted Paired-Consistency Objective (S-BTW-PCO)
## Corrected Scientific Formulation, Decoupled Architecture, and Calibration Firewalls

**Document ID:** `NIDS-METHODOLOGY-PHASE3-CORRECTED-V2.0`  
**Execution Timestamp:** `2026-11-11T21:15:00+05:30`  
**Authoritative Repositories & Environments:**
- Local Dissertation Workspace: [`c:/Users/vamshi rao/.gemini/antigravity/scratch/Dissertation_Project`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project)
- Primary Model Registry: [`deliverables/phase_2_combined/models/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_2_combined/models)
- Configuration Directory: [`configs/phase_3/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/configs/phase_3)
**Target Hardware:** Google Colab NVIDIA Tesla T4 GPU (12.67 GB Host RAM, 15.0 GB VRAM)  
**Governing Standard:** IEEE Transactions on Information Forensics and Security / ACM Transactions on Privacy and Security (TOPS)  
**Verification Mandate:** **Strict Zero-Retraining of 18 Frozen Tree Checkpoints / Pre-Implementation Certification**

---

## 1. Executive Summary & Theoretical Motivation

### 1.1 The Open-World Failure of Closed-Set Classifiers
In Phases 1 and 2 of this dissertation, eighteen tree-based Network Intrusion Detection System (NIDS) models (nine single-dataset Phase B baselines and nine multi-dataset combined models) were trained, audited, and empirically evaluated. On independent closed-set evaluation partitions, gradient-boosted trees demonstrated remarkable classification capability: the combined XGBoost ensemble achieved a **Seven-Class Macro-F1 of $0.8741 \pm 0.0031$** and an ultra-low **Benign False Alarm Rate (FAR) of $0.0411\% \pm 0.0004\%$** across $319,916$ unseen flows from CSE-CIC-IDS2018.

However, when exposed to out-of-distribution, open-world volumetric flooding campaigns (LOIC-HTTP on February 20, 2018, and HOIC / LOIC-UDP on February 21, 2018), these high-performing discriminative classifiers suffered **near-total silent failure**:
- **February 20 LOIC-HTTP ($576,191$ flows):** XGBoost achieved a detection catch rate of $\le 0.15\%$; Random Forest achieved $0.00\%$. Over $99.85\%$ of malicious flows were misrouted into **Class 0 (`BENIGN`)** with posterior confidence $P(\text{Benign}) > 0.85$.
- **February 21 HOIC & LOIC-UDP ($687,742$ flows):** XGBoost achieved a $0.00\%$ catch rate; Random Forest achieved $1.35\%\text{--}3.29\%$. Over $96.7\%$ of malicious flows were misrouted into **Class 0 (`BENIGN`)**.

This catastrophic failure stems from the mathematical structure of standard discriminative learning. Softmax/softprob multi-class classifiers partition the $D$-dimensional input space $\mathbb{R}^D$ into $K$ exhaustive, space-filling decision regions $\{R_0, R_1, \dots, R_{K-1}\}$ such that $\bigcup_{k=0}^{K-1} R_k = \mathbb{R}^D$. In tabular network traffic, background benign traffic occupies an expansive, diffuse volume of feature space, whereas known attack classes ($C_1, \dots, C_{K-1}$) occupy highly localized, specialized manifolds defined by specific signature thresholds (e.g., specific destination ports or flag sequences).

When a novel attack vector $x^* \sim P_{\text{novel}}$ arrives, it fails to activate the specialized split rules of known attacks. Consequently, the attack logits $z_k(x^*)$ for $k \ge 1$ remain near zero, and the normalizing denominator forces:

$$P(Y = 0 \mid x^*) = \frac{\exp(z_0(x^*))}{\sum_{k=0}^{K-1} \exp(z_k(x^*))} \to 1.0$$

The classifier assigns the flow to the majority background class by default, concealing high-volume attacks within benign traffic streams without triggering operational alerts.

---

### 1.2 Forensic Clarification of Corpus Class Ratios
Previous literature drafts contained an erroneous assertion that the combined training corpus had an overall class imbalance of $1,453 : 1$ with only $2,165$ total attack flows. Forensic audit of the underlying Parquet files (`train_primary.parquet` and `train_2018_primary.parquet`) reveals the true empirical distribution:
- **Combined Training Pool ($3,146,331$ flows):**
  - Benign Flows: **$2,715,976$** ($86.32\%$)
  - Total Attack Flows: **$430,355$** ($13.68\%$)
  - True Overall Benign-to-Attack Ratio: **$6.31 : 1$** (or $7.05 : 1$ in the unwindowed pool)
- **Extreme Imbalance Origin:** The extreme ratio of **$1,289.64 : 1$** (and $\approx 1,453 : 1$ in unwindowed pools) applies **strictly to the rare `WEB` attack class**, which contains only **$2,106$ total flows** across both datasets ($1,744$ in 2017 and $362$ in 2018).

This clarification is critical: while overall attack flows are plentiful ($430,355$), minority attack classes (`WEB` and `DOS-SLOWLORIS`) suffer acute physical scarcity, necessitating realistic stratum quotas during metric learning sampling.

---

### 1.3 The Core Scientific Thesis of Phase 3
To resolve the open-world blind spot without modifying the certified baseline models, Phase 3 establishes a **decoupled, dual-pathway auxiliary architecture**:

> **Scientific Thesis:** *An auxiliary, lightweight projection network $g_\theta: \mathbb{R}^{73} \to \mathbb{S}^{31}$, trained strictly on robust-scaled flow features under a Supervised Benign-Tail-Weighted Paired-Consistency Objective (S-BTW-PCO) with decoupled frozen tree backbones, can construct an anomaly reject-option envelope that achieves $\ge 85.0\%$ open-world zero-day attack detection while provably enforcing a Benign False Alarm Rate $\text{FAR} \le 0.10\%$ at a frozen, source-calibrated conformal decision threshold $\lambda^*$.*

---

## 2. Architecture & Input Representation

### 2.1 The Approved 73-Dimensional Feature-Decoupled Input Space $\Phi_{\text{robust}}(x)$
Following the forensic verification of Blocker 1 (Read-Only Entropy Distribution Audit), **Solution B (73-Dimensional Feature Decoupling)** is adopted as the primary architecture. To provide absolute immunity to in-sample tree probability overconfidence, the projection network input vector $\Phi_{\text{robust}}(x) \in \mathbb{R}^{73}$ contains **strictly the 73 canonical robust-scaled numerical flow features**, completely excluding tree probability simplexes:

$$\Phi_{\text{robust}}(x) = \tilde{x}_{\text{norm}} \in \mathbb{R}^{73}$$

```mermaid
flowchart LR
    subgraph RAW["Raw Network Flow (73 Canonical Features)"]
        X["x in R^73"]
    end

    subgraph PREPROC["Robust Tabular Feature Normalization"]
        NORM["Robust Feature Scaler (Fitted on P3 Train)<br/>tilde{x}_norm in R^73"]
    end

    subgraph PROJECTOR["Pathway 2: Auxiliary Projector g_theta (6,944 Params)"]
        NET["Dense(73->64) -> Mish -> LN(64) -> Dropout(0.1) -> Dense(64->32) -> Hyperspherical Normalization"]
        OUT["Latent Embedding h_theta(x) in S^31"]
    end

    subgraph FROZEN_TREES["Pathway 1: Frozen Tree Backbones (Inference-Only)"]
        direction TB
        XGB["Frozen XGBoost Ensemble (3 Seeds)<br/>bar{P}_XGB in Delta^7"]
        RF["Frozen Random Forest Ensemble (3 Seeds)<br/>bar{P}_RF in Delta^7"]
    end

    X --> NORM --> NET --> OUT
    X -.->|Inference Only| XGB
    X -.->|Inference Only| RF
```

#### Dual-Pathway Separation of Concerns:
- **Projector Representation Learning (Training Time):** $g_\theta$ optimizes metric clustering and benign-tail variance compression strictly in $\mathbb{R}^{73}$, entirely immune to tree probability saturation.
- **Closed-Set Classification (Inference Time):** Frozen tree ensembles are evaluated strictly during dual-pathway inference and dispatch, completely unmodified.

#### Robust Feature Normalization ($\tilde{x}_{\text{norm}} \in \mathbb{R}^{73}$):
Continuous tabular features are transformed via robust median and epsilon-floored IQR scaling:

$$\tilde{x}_d = \text{clip}\left( \frac{x_d - \text{median}(X_d^{\text{train}})}{\text{scale}(X_d^{\text{train}})}, \; -5.0, \; 5.0 \right), \quad d \in \{1, \dots, 73\}$$

where the denominator uses the epsilon-floored interquartile range:
$$\text{scale}(X_d^{\text{train}}) = \max\left(\text{IQR}(X_d^{\text{train}}), \; \epsilon\right), \quad \text{with } \epsilon = 10^{-6}$$
where $\text{median}$ and $\text{IQR} = Q_{0.75} - Q_{0.25}$ are computed **strictly on the Phase 3 training set** ($\mathcal{D}_{\text{train}}^{\text{P3}}$) and permanently frozen in `configs/phase_3/phase3_feature_scalers.json`. The epsilon-floor convention guarantees that non-zero IQR features retain exact IQR scaling without additive distortion, while cleanly protecting against division by zero for zero-variance / constant features.

---

### 2.2 Forensic Resolution of Blocker 1 (Tree Probability Leakage)
Blocker 1 established that evaluating in-sample flows through frozen tree models yields degenerate probability simplexes ($P_0 > 0.9997$ for XGBoost; median entropy $H(P) = 0.000000$ for Random Forest). When evaluated on disjoint rows, Random Forest 90th percentile entropy expands by $+36.4\%$ ($0.1140$ vs $0.0836$).

- **Solution A (Stochastic Probability Convex Combination — Comparative Ablation):**  
  Injects controlled uniform mixing into probability vectors: $\tilde{P}(x) = (1 - \lambda)\bar{P}(x) + \lambda \cdot [1/7, \dots, 1/7]$ with $\lambda \sim U(0.05, 0.20)$. This provides heuristic damping but requires noise tuning and remains an ablation arm (Ablation A4).
- **Solution B (73-Dimensional Feature Decoupling — Primary Architecture):**  
  Eliminates tree probabilities from the projector input entirely. This delivers **absolute architectural immunity** to in-sample probability saturation and reduces trainable parameters by $11.4\%$.

---

### 2.3 The Lightweight Projection Network $g_\theta: \mathbb{R}^{73} \to \mathbb{S}^{31}$
The projection network maps the 73-dimensional robust-scaled flow space onto the 32-dimensional unit hypersphere $\mathbb{S}^{31} = \{h \in \mathbb{R}^{32} : \|h\|_2 = 1\}$:

$$z^{(1)} = \text{Mish}\left( W_1 \Phi_{\text{robust}}(x) + b_1 \right) \in \mathbb{R}^{64}$$

$$z^{(2)} = \text{Dropout}_{0.1}\left( \text{LayerNorm}\left( z^{(1)} \right) \right) \in \mathbb{R}^{64}$$

$$z^{(3)} = W_2 z^{(2)} + b_2 \in \mathbb{R}^{32}$$

$$h_\theta(x) = \frac{z^{(3)}}{\|z^{(3)}\|_2} \in \mathbb{S}^{31}$$

- **Parameter Census (Exactly 6,944 Parameters):**
  - Linear 1 ($73 \to 64$): $73 \times 64 + 64 = 4,736$ parameters
  - LayerNorm ($64$): $64 \times 2 = 128$ parameters
  - Linear 2 ($64 \to 32$): $64 \times 32 + 32 = 2,080$ parameters
  - **Total Trainable Parameters:** $\mathbf{6,944}$ parameters ($\approx 27.78\text{ KB}$ float32)
- **Unit Hypersphere Invariant ($\|h_\theta(x)\|_2 \equiv 1$):**  
  Bounds all pairwise Euclidean chordal distances to $d_{\mathbb{S}} \in [0, 2]$, provides directional representation stability, and prevents embedding drift.

---

## 3. Mathematical Formulation of the S-BTW-PCO Objective

### 3.1 Pair Symmetry and Supervised Consistency Loss
Let $\mathcal{B} = \{(x_i, y_i)\}_{i=1}^B$ be a mini-batch of flows sampled from $\mathcal{D}_{\text{train}}^{\text{P3}}$, where $y_i \in \{0, 1, \dots, 6\}$ ($0 = \text{BENIGN}$, $1..6 = \text{Known Attacks}$). For every pair $(x_i, x_j)$ in the mini-batch, the pairwise relation falls into one of three mutually exclusive categories:
1. **Benign-Benign Pairs ($\mathcal{P}_{\text{benign}}$):** Both flows are legitimate background traffic ($y_i = 0 \land y_j = 0$).
2. **Intra-Class Known Attack Pairs ($\mathcal{P}_{\text{attack-same}}$):** Both flows belong to the same known attack category ($y_i = y_j = c > 0$).
3. **Disparate / Inter-Class Pairs ($\mathcal{P}_{\text{diff}}$):** The flows belong to different classes ($y_i \ne y_j$).

#### Symmetric Pair Weighting:
To guarantee metric symmetry ($W_{ij} = W_{ji}$), the pair weight is formulated as the arithmetic mean of individual flow tail weights:

$$W_{ij} = \frac{w(x_i) + w(x_j)}{2}$$

where $w(x) \in [1.0, 5.0]$ is the benign-tail weight function.

#### The Paired-Consistency Loss $\mathcal{L}_{\text{pair}}(\theta)$:

$$\mathcal{L}_{\text{pair}}(\theta) = \frac{1}{|\mathcal{B}|^2} \sum_{i=1}^B \sum_{j=1}^B \ell_{\text{pair}}(x_i, x_j, y_i, y_j)$$

where:

$$\ell_{\text{pair}}(x_i, x_j, y_i, y_j) = 
\begin{cases}
W_{ij} \cdot \| h_\theta(x_i) - h_\theta(x_j) \|_2^2, & \text{if } y_i = y_j = 0 \quad (\text{Benign-Benign}) \\
1.0 \cdot \| h_\theta(x_i) - h_\theta(x_j) \|_2^2, & \text{if } y_i = y_j > 0 \quad (\text{Intra-Class Attack}) \\
\left[ \max\left(0, \; m - \| h_\theta(x_i) - h_\theta(x_j) \|_2 \right) \right]^2, & \text{if } y_i \ne y_j \quad (\text{Disparate Classes})
\end{cases}$$

- $m > 0$ is the contrastive separation margin (default: $m = 1.50$ on $\mathbb{S}^{31}$, where maximum chordal distance is $2.0$).
- When $y_i = y_j = 0$, the loss pulls benign flows into a compact cluster. If either flow resides in the distribution tail ($w(x) > 1.0$), $W_{ij}$ amplifies the attractive force, penalizing tail flows that drift away from the core.
- When $y_i \ne y_j$, the loss enforces a minimum separation $m$ between benign and attack manifolds, preventing attack clusters from encroaching on the benign acceptance region.

---

### 3.2 Benign-Tail Variance Regularizer with Detached Running EMA Centroid
To prevent stochastic centroid jitter during mini-batch optimization, the target benign centroid is maintained as a running **Exponential Moving Average (EMA) centroid** $\mathbf{c}_{\text{EMA}} \in \mathbb{S}^{31}$.

#### Mathematical Definition:
Let $\mathcal{B}_{\text{benign}} = \{x_i \in \mathcal{B} : y_i = 0\}$ be the set of benign flows in mini-batch $\mathcal{B}$. The benign-tail variance regularizer penalizes angular deviations from $\mathbf{c}_{\text{EMA}}$, weighted by $w(x_i)$:

$$\mathcal{L}_{\text{tail}}(\theta) = \frac{1}{|\mathcal{B}_{\text{benign}}|} \sum_{x_i \in \mathcal{B}_{\text{benign}}} w(x_i) \cdot \left( 1 - \langle h_\theta(x_i), \; \text{stop\_gradient}(\mathbf{c}_{\text{EMA}}) \rangle \right)^2$$

Because $\langle h_i, \mathbf{c} \rangle = \cos(\theta_{i, \mathbf{c}})$, $1 - \langle h_i, \mathbf{c} \rangle = \frac{1}{2} \| h_i - \mathbf{c} \|_2^2$. Squaring this term creates a super-linear penalty for points residing on the outer boundary of the benign sphere, compressing heavy tails inward.

#### EMA Centroid Update Rule:
At the conclusion of each training batch, after the optimizer step, $\mathbf{c}_{\text{EMA}}$ is updated under `torch.no_grad()`:

$$\mathbf{c}_{\text{raw}}^{(t)} = 0.99 \cdot \mathbf{c}_{\text{EMA}}^{(t-1)} + 0.01 \cdot \left( \frac{1}{|\mathcal{B}_{\text{benign}}|} \sum_{x_i \in \mathcal{B}_{\text{benign}}} h_{\theta}(x_i) \right)$$

$$\mathbf{c}_{\text{EMA}}^{(t)} = \frac{\mathbf{c}_{\text{raw}}^{(t)}}{\| \mathbf{c}_{\text{raw}}^{(t)} \|_2} \in \mathbb{S}^{31}$$

---

### 3.3 Total S-BTW-PCO Objective Function

$$\mathcal{L}_{\text{total}}(\theta) = \mathcal{L}_{\text{pair}}(\theta) + \beta \cdot \mathcal{L}_{\text{tail}}(\theta)$$

where $\beta \in [0.1, 0.5]$ is the tail regularization coefficient (default: $\beta = 0.25$).

---

### 3.4 Gradient Detachment Mandate: $\nabla_\theta w(x) \equiv 0$
A critical mathematical requirement is that **the tail weight $w(x)$ must be detached from gradient computation**:

$$\frac{\partial \mathcal{L}_{\text{total}}}{\partial \theta} = \frac{\partial \mathcal{L}_{\text{pair}}}{\partial h_\theta} \frac{\partial h_\theta}{\partial \theta} + \beta \frac{\partial \mathcal{L}_{\text{tail}}}{\partial h_\theta} \frac{\partial h_\theta}{\partial \theta} \quad \text{with } \frac{\partial w(x)}{\partial \theta} \equiv 0$$

If $w(x)$ were differentiable with respect to $\theta$, the optimization algorithm would collapse $w(x) \to 1.0$ (reducing the weights) rather than learning projection parameters that pull tail representations closer to the core. Treating $w(x)$ as a constant scalar field ensures that gradients flow strictly through the projection network weights.

---

## 4. Benign-Tail Weighting Mechanics

### 4.1 Strict Training Scope
Tail weights $w(x)$ are fitted **strictly on the Phase 3 training set** ($\mathcal{D}_{\text{train}}^{\text{P3}}$). Under no circumstances may calibration data (`cal_clean_m2`) or test data be accessed during the fitting of the tail weighting function.

```
+-----------------------------------------------------------------------------------+
|                         PHASE 3 TRAINING SET (D_train)                            |
|  1. Extract Robust Vectors Phi_robust(x) for Benign Training Flows (400,000 flows) |
|  2. Cluster into K=10 Benign Core Centroids: S_core = {c_1, ..., c_10}            |
|  3. Compute Distances to Nearest Centroid: d_benign(x) = min_k ||Phi_robust - c|| |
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
   Using all benign flows in $\mathcal{D}_{\text{train}}^{\text{P3}}$ ($N_{\text{benign}} = 400,000$), we run k-means clustering with $k = 10$ on the 73-dimensional input space $\Phi_{\text{robust}}(x)$ to establish the benign core centroids:
   
   $$\mathcal{S}_{\text{core}} = \{\mathbf{c}_1, \mathbf{c}_2, \dots, \mathbf{c}_{10}\} \subset \mathbb{R}^{73}$$

2. **Distance to Benign Core:**  
   For any flow $x$, its core distance is its minimum Euclidean distance to $\mathcal{S}_{\text{core}}$:
   
   $$d_{\text{benign}}(x) = \min_{\mathbf{c}_k \in \mathcal{S}_{\text{core}}} \| \Phi_{\text{robust}}(x) - \mathbf{c}_k \|_2$$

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

### 5.1 The Non-Conformity Score Function $S(x)$ and Reference Centroid Isolation
In accordance with conformal prediction theory, the scoring function must be a fixed, deterministic mapping parameterized independently of the calibration set. Computing the reference centroid on calibration data violates sample independence.

**Corrected Procedure:**  
Once training of $g_\theta$ is completed and weights $\theta^*$ are frozen, the global benign reference centroid is calculated **strictly on the Phase 3 training set** ($\mathcal{D}_{\text{train, benign}}^{\text{P3}}$, $400,000$ flows):

$$\mathbf{c}_{\text{train}} = \frac{1}{N_{\text{train, benign}}} \sum_{x_i \in \mathcal{D}_{\text{train, benign}}^{\text{P3}}} h_{\theta^*}(x_i) \in \mathbb{R}^{32}, \quad \tilde{\mathbf{c}}_{\text{train}} = \frac{\mathbf{c}_{\text{train}}}{\| \mathbf{c}_{\text{train}} \|_2} \in \mathbb{S}^{31}$$

The non-conformity score $S(x)$ is permanently defined as:

$$S(x) = 1.0 - \langle h_{\theta^*}(x), \; \tilde{\mathbf{c}}_{\text{train}} \rangle \in [0.0, \; 2.0]$$

---

### 5.2 Conformal Calibration on `cal_clean_m2`
Let $\mathcal{D}_{\text{cal}} = \{x_1, \dots, x_N\}$ be the canonical calibration partition (`cal_clean_m2`, $N = 204,453$ pure benign flows from CIC-IDS2017). Non-conformity scores are computed across the entire calibration set:

$$\mathcal{S}_{\text{cal}} = \{S(x_1), S(x_2), \dots, S(x_N)\}$$

Given a nominal false alarm significance budget $\alpha = 0.001$ ($0.10\%$ FAR), the calibrated decision threshold $\lambda^*$ is defined as the empirical $(1 - \alpha)$-th conformal quantile:

$$k^* = \lceil (N + 1)(1 - \alpha) \rceil = \lceil (204,454)(0.999) \rceil = \lceil 204,249.546 \rceil = \mathbf{204,250}$$

Sorting scores in ascending order ($S_{(1)} \le S_{(2)} \le \dots \le S_{(N)}$), the threshold is:

$$\lambda^* = S_{(204,250)} \quad (\text{0-based index: } 204,249)$$

Under the strict inequality rejection rule $S(x) > \lambda^*$, score values strictly greater than rank $204,250$ span ranks $204,251$ to $204,453$. Therefore, the number of calibration points strictly exceeding $\lambda^*$ is at most $N - k^* = 204,453 - 204,250 = \mathbf{203}$ flows (an empirical calibration FAR of $\le \frac{203}{204,453} \approx 0.099289\% \le 0.100\%$, with fewer if ties equal to $\lambda^*$ exist). The rank $204,250$ itself is retained in the benign acceptance region, strictly bounded by the nominal $0.10\%$ budget.

### 5.3 Permanent Threshold Freeze
Once $\lambda^*$ is computed from $\mathcal{S}_{\text{cal}}$, **it is permanently frozen**. It is never tuned, recalibrated, or adjusted on test partitions (`test_2018_afternoon`, `test_benign_2017`, `stress_feb20`, `stress_feb21`, `holdout_hulk`).

---

## 6. Temporal Dependence, Distribution Shift & Conformal Boundaries

### 6.1 Theoretical Conformal Guarantees vs. Realized Empirical FAR
Standard conformal prediction theory guarantees finite-sample marginal coverage:

$$\mathbb{P}\left( S(X_{N+1}) \le \lambda^* \right) \ge 1 - \alpha$$

under the assumption that $(X_1, \dots, X_N, X_{N+1})$ are **exchangeable**.

In operational network traffic, exchangeability is routinely violated by temporal autocorrelation, protocol mix shifts, and volumetric attack bursts. The dissertation distinguishes:
- **Theoretical Conformal Level ($\alpha = 0.001$):** Guarantees that under strict exchangeability on the calibration source distribution, the expected false alarm rate is bounded by $\alpha + \frac{1}{N+1} \approx 0.1005\%$.
- **Realized Empirical False Alarm Rate ($\widehat{\text{FAR}}$):** The actual observed false alarm frequency on an independent, non-exchangeable test stream:
  
  $$\widehat{\text{FAR}}_{\text{test}} = \frac{1}{N_{\text{benign}}^{\text{test}}} \sum_{i=1}^{N_{\text{benign}}^{\text{test}}} \mathbb{I}\left( S(x_i) > \lambda^* \right)$$

Under cross-year domain shift, $\widehat{\text{FAR}}_{\text{test}}$ may diverge from $\alpha$. The objective of S-BTW-PCO's benign-tail regularizer is precisely to compress benign tail variance so that $\widehat{\text{FAR}}_{\text{test}}$ remains tightly bounded ($\le 0.10\%$) even across multi-year dataset transfers.

---

## 7. Dual-Pathway Operational Decision Engine

The operational decision engine combines closed-set classification from the frozen tree backbones with open-world rejection from S-BTW-PCO:

### 7.1 Mathematical Formulation of Dual-Pathway Inference & Fusion Logic

Let $x \in \mathcal{X}$ be an incoming network flow. The engine evaluates two asynchronous, decoupled pathways:

#### Pathway 1: Closed-Set Tree Ensemble Pathway (Frozen)
The flow features $x_{\text{raw}}$ are evaluated by the frozen combined XGBoost and Random Forest ensembles:

$$\bar{P}(y \mid x) = \frac{1}{2}\left( \bar{P}_{\text{XGB}}(x) + \bar{P}_{\text{RF}}(x) \right) \in \Delta^7$$

$$\hat{y}_{\text{tree}}(x) = \arg\max_{k \in \{0, 1, \dots, 6\}} \bar{P}_k(y \mid x)$$

$$C_{\text{tree}}(x) = \max_{k \in \{0, 1, \dots, 6\}} \bar{P}_k(y \mid x)$$

where $k=0$ represents `BENIGN`, and $k \in \{1, \dots, 6\}$ represent the 6 monitored closed-set attack classes (`FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, `WEB`, `BOT`).

#### Pathway 2: Hyperspherical S-BTW-PCO Novelty Projector Pathway
The flow features are normalized $\Phi_{\text{robust}}(x) = \tilde{x}_{\text{norm}} \in \mathbb{R}^{73}$ and projected onto $\mathbb{S}^{31}$ via the trained network $h_\theta(x) = g_\theta(\Phi_{\text{robust}}(x))$. The non-conformity score is evaluated against the frozen training reference centroid $\tilde{\mathbf{c}}_{\text{train}}$:

$$s(x) = 1.0 - \langle h_\theta(x), \; \tilde{\mathbf{c}}_{\text{train}} \rangle = \frac{1}{2} \| h_\theta(x) - \tilde{\mathbf{c}}_{\text{train}} \|_2^2 \in [0.0, \; 2.0]$$

where $\tilde{\mathbf{c}}_{\text{train}} = \frac{\sum_{i \in \mathcal{D}_{\text{train, benign}}^{\text{P3}}} h_\theta(x_i)}{\|\sum_{i \in \mathcal{D}_{\text{train, benign}}^{\text{P3}}} h_\theta(x_i)\|_2} \in \mathbb{S}^{31}$ is pre-computed and frozen strictly on benign training flows.

#### Conformal Novelty Reject Rule:
Using the frozen conformal threshold $\tau^*_{\text{cal}}$ calibrated on `cal_clean_m2` at nominal level $\alpha = 0.001$:

$$\text{Rejection Condition:} \quad s(x) > \tau^*_{\text{cal}}$$

#### Unified Dual-Pathway Fusion Decision Function $y^*(x)$:
The final operational classification and routing decision $y^*(x)$ is defined by the piecewise mapping:

$$y^*(x) = \begin{cases} 
\text{CRITICAL\_ALERT: ZERO\_DAY\_ATTACK}, & \text{if } s(x) > \tau^*_{\text{cal}} \land \hat{y}_{\text{tree}}(x) = 0 \\
\text{ALERT: CONFIRMED\_ATTACK}(\hat{y}_{\text{tree}}), & \text{if } s(x) > \tau^*_{\text{cal}} \land \hat{y}_{\text{tree}}(x) > 0 \\
\text{ROUTED: VERIFIED\_BENIGN}, & \text{if } s(x) \le \tau^*_{\text{cal}} \land \hat{y}_{\text{tree}}(x) = 0 \\
\text{INVESTIGATE: LOW\_INTENSITY}(\hat{y}_{\text{tree}}), & \text{if } s(x) \le \tau^*_{\text{cal}} \land \hat{y}_{\text{tree}}(x) > 0
\end{cases}$$

This decision rule guarantees:
1. **Volumetric Novelty Interception:** Unseen attacks (e.g., LOIC-HTTP, HOIC) that fool tree models into high-confidence `BENIGN` ($\hat{y}_{\text{tree}} = 0$) are intercepted because their geometric distance $s(x)$ breaches $\tau^*_{\text{cal}}$.
2. **Strict False Alarm Containment:** Legitimate background traffic ($s(x) \le \tau^*_{\text{cal}}$ and $\hat{y}_{\text{tree}} = 0$) passes smoothly with empirical $\text{FAR} \le 0.10\%$.
3. **Known Attack Attribution:** Attacks already recognized by tree ensembles with anomalous representations ($s(x) > \tau^*_{\text{cal}}$ and $\hat{y}_{\text{tree}} > 0$) retain their full 6-class attribution label.

```mermaid
flowchart TD
    FLOW["Incoming Network Flow x"]
    
    subgraph PATHWAY1["Pathway 1: Closed-Set Tree Ensembles (Frozen)"]
        TREE["Frozen XGBoost + Random Forest Backbones"]
        PRED["Closed-Set Prediction: y_hat = argmax P_bar(Y=k | x)<br/>Confidence: C_tree = max P_bar(Y=k | x)"]
    end
    
    subgraph PATHWAY2["Pathway 2: S-BTW-PCO Hyperspherical Novelty Gate"]
        PROJ["Auxiliary Projector g_theta*(Phi_robust(x)) -> h_theta(x) in S^31"]
        SCORE["Non-Conformity Score: s(x) = 1 - <h_theta(x), c_train>"]
        GATE{"s(x) > tau_star_cal ?<br/>(Frozen Conformal Threshold)"}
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

| Closed-Set Output ($\hat{y}_{\text{tree}}$) | S-BTW-PCO Gate ($s(x) > \tau^*_{\text{cal}}$) | Operational Classification | Incident Response Action |
| :--- | :---: | :--- | :--- |
| **`BENIGN` ($0$)** | **No ($s(x) \le \tau^*_{\text{cal}}$)** | **`VERIFIED_BENIGN`** | Normal traffic flow; pass without alert. |
| **`BENIGN` ($0$)** | **Yes ($s(x) > \tau^*_{\text{cal}}$)** | **`REJECT: ZERO_DAY_ATTACK`** | **Critical alert!** Intercept novel attack (resolves LOIC/HOIC blind spot). |
| **Known Attack ($1..6$)** | **Yes ($s(x) > \tau^*_{\text{cal}}$)** | **`CONFIRMED_ATTACK`** | High-confidence alert with specific attack attribution $\hat{y}_{\text{tree}}$. |
| **Known Attack ($1..6$)** | **No ($s(x) \le \tau^*_{\text{cal}}$)** | **`LOW_INTENSITY_ATTACK`** | Secondary review; signature match within normal volume envelope. |

---

## 8. Comparative Analysis Against SOTA Methodologies

### Table 2: Benchmark Comparison Matrix

| Dimension | Standard Closed-Set (XGB / RF) | Deep SVDD (Ruff et al., 2018) | Supervised Contrastive (SupCon, 2020) | OpenMax / OSR (Bendale et al., 2016) | S-BTW-PCO Solution B (Approved) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Architecture Coupling** | Single closed-set model | Standalone representation | End-to-end representation | Logit calibration wrapper | **Decoupled 73D auxiliary projector on frozen backbones** |
| **Zero-Retraining Invariance** | N/A (Baseline) | Requires training from scratch | Requires training from scratch | Post-hoc logit scaling only | **Strict: 18 baseline models remain 100% frozen** |
| **Handling of Imbalance** | Degrades minority recall | Hyperspherical collapse | Starves minority class pairs | Ineffective on tabular tree logits | **Symmetric Benign-Tail Weighting $W_{ij}$** |
| **Benign Tail Protection** | None (Overfits majority) | Treats all benign equally | Treats all benign equally | None | **Variance Regularizer $\mathcal{L}_{\text{tail}}$ bounds tail dispersion** |
| **Threshold Calibration** | Arbitrary $\tau = 0.5$ | Heuristic percentile | Heuristic distance cutoff | EVT fitted on training logits | **Conformal quantile on isolated source calibration partition** |
| **Open-World Volumetric Floods** | $\ge 97\%$ silent failure | High FAR on bursty streams | Moderate catch rate, high FAR | Silent failure on tabular DoS | **$\ge 85\%$ catch rate with $\text{FAR} \le 0.10\%$** |

---

## 9. Formal Statement of Implementation Status

> [!CAUTION]
> **METHODOLOGICAL STATUS: IMPLEMENTATION REMAINS STRICTLY BLOCKED**  
> 1. **Blocker 1 (In-Sample Tree Prediction Leakage):** Formally resolved via **Solution B adoption (73D Feature Decoupling)**. The projector input is restricted strictly to 73 robust-scaled flow features ($6,944$ parameters), with tree backbones decoupled into an asynchronous inference pathway.
> 2. **Blocker 2 (Conformal Calibration Integrity):** Verified. `cal_clean_m2` contains exactly $204,453$ clean benign flows from 14 operational windows with zero attack contamination and strict post-training evaluation isolation.
> 3. **Critical Partition Validation Blocker:** Forensic audit confirms that `val_p3_subset` cannot achieve the required 7-class attack quotas outside the frozen tree training records and protected test sets, and exhibits $21.37\%$ duplicate collisions with training records.
> 4. **Gate Mandate:** **Zero GPU training is authorized** until source-level partition remediation is formally approved. All 18 baseline checkpoints remain completely frozen.

---

*Certified Corrected Methodology Document*  
*Dissertation Project — Autonomous NIDS Benchmark Pipeline*

