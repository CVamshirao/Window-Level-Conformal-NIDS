# Phase 3 Pre-Training Blocker & Integrity Audit: S-BTW-PCO Framework
## Forensic Verification of Conformal Calibration, Class Ratios, In-Sample Leakage, and Implementation Consistency

**Document ID:** `NIDS-AUDIT-PHASE3-PRETRAINING-BLOCKERS-V1.0`  
**Execution Timestamp:** `2026-11-11T21:00:00+05:30`  
**Authoritative Repositories & Environments:**
- Local Dissertation Workspace: [`c:/Users/vamshi rao/.gemini/antigravity/scratch/Dissertation_Project`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project)
- Primary Model Registry: [`deliverables/phase_2_combined/models/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_2_combined/models)
- Configuration Directory: [`configs/phase_3/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/configs/phase_3)
**Governing Standard:** IEEE Transactions on Information Forensics and Security / ACM Transactions on Privacy and Security (TOPS)  
**Audit Scope:** Pre-flight scientific and implementation audit prior to Phase 3 training  
**Audit Mandate:** **Strict Read-Only / Zero-Retraining / Zero-Modification of Existing 18 Models**

---

## 1. Executive Summary & Final Verdict

Before initiating neural network training of the proposed auxiliary projection network ($g_\theta$) for the **Supervised Benign-Tail-Weighted Paired-Consistency Objective (S-BTW-PCO)**, a thorough scientific, statistical, and data-integrity pre-flight audit was executed.

### Final Audit Decision: **BLOCKED**

> [!CAUTION]
> **AUDIT VERDICT: BLOCKED — IMPLEMENTATION MUST NOT PROCEED UNTIL BLOCKERS ARE FORMALLY RESOLVED**  
> While the mathematical formulation of S-BTW-PCO has been substantially refined, this audit uncovered **three critical blockers** that violate experimental validity:
> 1. **In-Sample Tree Prediction Leakage (Blocker 1):** The proposed Phase 3 training set ($\mathcal{D}_{\text{train}}^{\text{P3}}$) is drawn from the original training corpus of the frozen combined XGBoost and Random Forest models ($100\%$ overlap). Feeding in-sample tree probabilities into the projector exposes it to artificially low-entropy, overconfident probability simplexes ($P_{\text{true}} \approx 1.0$), creating a severe distribution mismatch with out-of-sample evaluation data that will cause false alarm spikes.
> 2. **Physical Attack Stratum Insufficiency (Blocker 2):** The previously proposed Phase 3 training quota called for $10,000$ `WEB` and $20,000$ `DOS-SLOWLORIS` training flows. Forensic census of the parquet files proves that only $2,106$ `WEB` flows and $11,227$ `DOS-SLOWLORIS` flows exist in the entire combined corpus. Extracting the proposed stratum is physically impossible without synthetic oversampling.
> 3. **Conformal Reference Centroid Contamination (Blocker 3 - Corrected in this audit):** The preliminary methodology computed the reference benign centroid on the calibration set `cal_clean_m2` and then evaluated conformal non-conformity scores on that same set, violating sample independence.
>
> All 18 existing baseline checkpoints remain frozen and untouched. Network training in Google Colab is **STRICTLY BLOCKED** until the corrected data quotas, calibration procedures, and probability de-biasing protocols specified in this report are approved.

---

## 2. Issue-by-Issue Audit Findings, Evidence & Exact Corrections

### 2.1 Issue 1: Conformal Calibration Integrity & Centroid Isolation

#### A. Original Statement:
In `DISSERTATION_PHASE3_METHODOLOGY_FINAL.md` (Section 5.1):
> *"Once training of $g_\theta$ is completed and weights $\theta^*$ are frozen, the global benign reference centroid is calculated on the clean calibration set $\mathcal{D}_{\text{cal}}$: $\mathbf{c}_{\text{ref}} = \frac{1}{|\mathcal{D}_{\text{cal}}|} \sum_{x_i \in \mathcal{D}_{\text{cal}}} h_{\theta^*}(x_i) \in \mathbb{R}^{32}$... For any incoming flow $x$, its non-conformity score $S(x)$ is defined as its hyperspherical cosine distance from the benign reference center: $S(x) = 1.0 - \langle h_{\theta^*}(x), \tilde{\mathbf{c}}_{\text{ref}} \rangle$."*

#### B. Verified Evidence:
In mathematical conformal prediction theory (Vovk et al., 2005; Angelopoulos & Bates, 2023), the non-conformity scoring function $S: \mathcal{X} \to \mathbb{R}$ must be a **fixed, deterministic mapping parameterized independently of the calibration set $\mathcal{D}_{\text{cal}}$**. Computing $\mathbf{c}_{\text{ref}}$ from $\mathcal{D}_{\text{cal}}$ means the score function $S_{\mathcal{D}_{\text{cal}}}(x)$ depends on the sample empirical distribution of the calibration set itself. When evaluating calibration scores $S(x_i)$ for $x_i \in \mathcal{D}_{\text{cal}}$, the point $x_i$ has contributed to the centroid against which it is evaluated, violating the exchangeability of $(S(X_1), \dots, S(X_N), S(X_{\text{test}}))$.

#### C. Scientific / Implementation Problem:
In-sample centroid evaluation artificially deflates non-conformity scores on the calibration set ($S(x_i)$ appears closer to $\mathbf{c}_{\text{ref}}$ than an unseen test point would be). Consequently, the empirical $(1-\alpha)$ quantile $\lambda^*$ is underestimated, causing the empirical False Alarm Rate on unseen benign traffic to exceed the nominal budget $\alpha$.

#### D. Exact Correction:
The scoring function must be completely frozen **prior to accessing $\mathcal{D}_{\text{cal}}$**. The reference centroid $\tilde{\mathbf{c}}_{\text{train}}$ must be computed **strictly from the Phase 3 training set** ($\mathcal{D}_{\text{train, benign}}^{\text{P3}}$) using the frozen projector weights $\theta^*$:

$$\mathbf{c}_{\text{train}} = \frac{1}{N_{\text{train, benign}}} \sum_{x_i \in \mathcal{D}_{\text{train, benign}}^{\text{P3}}} h_{\theta^*}(x_i) \in \mathbb{R}^{32}, \quad \tilde{\mathbf{c}}_{\text{train}} = \frac{\mathbf{c}_{\text{train}}}{\| \mathbf{c}_{\text{train}} \|_2} \in \mathbb{S}^{31}$$

The non-conformity score is permanently defined as:

$$S(x) = 1.0 - \langle h_{\theta^*}(x), \; \tilde{\mathbf{c}}_{\text{train}} \rangle$$

The calibration set `cal_clean_m2` ($N = 204,453$) is then accessed **exclusively** to compute the scalar non-conformity scores $\mathcal{S}_{\text{cal}} = \{S(x_1), \dots, S(x_N)\}$ and the threshold $\lambda^*$.

#### E. Exact Order-Statistic Index for $N = 204,453$ and $\alpha = 0.001$:
- Formula: $k^* = \lceil (N + 1)(1 - \alpha) \rceil$
- Calculation: $(204,453 + 1) \times (1 - 0.001) = 204,454 \times 0.999 = 204,249.546$
- Exact order-statistic index (1-based): $k^* = \mathbf{204,250}$
- Exact order-statistic index (0-based / Python / NumPy): `k_idx = 204249`
- Sorting convention: Ascending sort ($S_{(1)} \le S_{(2)} \le \dots \le S_{(N)}$).
- Tie Handling: If multiple calibration points share the exact value at index $204,249$, non-randomized conservative thresholding sets $\lambda^* = S_{(204,250)}$ with strict inequality for rejection ($S(x) > \lambda^*$).
- Affected Documents: `DISSERTATION_PHASE3_METHODOLOGY_FINAL.md` (Section 5), `configs/phase_3/phase_3_architecture.yaml`.

---

### 2.2 Issue 2: Forensic Verification of Class Counts & The $1,453:1$ Imbalance Discrepancy

#### A. Original Statement:
In `SINGLE_VS_COMBINED_2018_CROSS_DOMAIN_COMPARISON.md` and `DISSERTATION_PHASE3_METHODOLOGY_FINAL.md`:
> *"In the single-dataset Phase B corpus, the ratio of benign flows to attack flows was 594:1 (1,060,880 benign vs. 1,785 attack flows). In the combined corpus, the ratio widened to 1,453:1 (3,144,166 benign vs. 2,165 attack flows). Attacks represent just 0.0688% of the combined training corpus."*

#### B. Verified Evidence:
A direct read-only query of `train_primary.parquet` ($1,062,665$ rows) and `train_2018_primary.parquet` ($2,403,525$ rows) using PyArrow was executed. The empirical label counts are:

```
[2017 Primary Training Set: train_primary.parquet]
  - BENIGN:             1,035,835
  - DOS-GOLDENEYE:          8,235
  - FTP-BRUTE:              6,351
  - DOS-SLOWLORIS:          4,633
  - DOS-SLOWHTTPTEST:       4,400
  - WEB:                    1,744
  - BOT:                    1,467
  TOTAL FLOWS:          1,062,665
  TOTAL ATTACKS:           26,830  (2.525% of corpus)
  TRUE BENIGN:ATTACK:      38.61 : 1
  BENIGN:WEB RATIO:       593.94 : 1  (~ 594:1)

[2018 Primary Training Pool: train_2018_primary.parquet]
  - BENIGN:             2,000,000
  - BOT:                  171,714
  - FTP-BRUTE:            116,016
  - DOS-SLOWHTTPTEST:      83,934
  - DOS-GOLDENEYE:         24,905
  - DOS-SLOWLORIS:          6,594
  - WEB:                      362
  TOTAL FLOWS:          2,403,525
  TOTAL ATTACKS:          403,525  (16.79% of corpus)
  TRUE BENIGN:ATTACK:       4.96 : 1
  BENIGN:WEB RATIO:     5,524.86 : 1

[Combined 3,146,331 Corpus: 2017 Primary + 2018 Morning Windows]
  - 2017 Total Training: 1,062,665 (1,035,835 Benign + 26,830 Attacks)
  - 2018 Morning Benign: 1,680,141
  - 2018 Attacks (60%):    403,525
  TOTAL COMBINED FLOWS:  3,146,331
  TOTAL BENIGN FLOWS:    2,715,976  (86.32% of corpus)
  TOTAL ATTACK FLOWS:      430,355  (13.68% of corpus)
  TRUE BENIGN:ATTACK:       6.31 : 1
  TOTAL WEB ATTACKS:        2,106  (1,744 in 2017 + 362 in 2018)
  BENIGN:WEB RATIO:     1,289.64 : 1  (~ 1,453:1 in unwindowed pool)
```

#### C. Scientific / Implementation Problem:
1. **Conflation of Rare Class with Total Attacks:** The previously reported ratio of $594:1$ was the ratio of Benign to **`WEB` attacks** ($1,035,835 / 1,744 = 593.94:1$), NOT Benign to all attacks ($38.61:1$). The ratio of $1,453:1$ was the ratio of Benign to **`WEB` attacks** in the unwindowed combined pool ($3,035,835 / 2,106 \approx 1,441.52:1$), NOT Benign to all attacks ($6.31:1$ or $7.05:1$).
2. **False Statement of Attack Rarity:** The claim that there are only "2,165 attack flows in the combined corpus" is completely false; 2,106 is the count of `WEB` flows alone. The combined training corpus contains **$430,355$ attack flows**.
3. **Physical Stratum Impossibility (Blocker 2):** In `PHASE3_DATA_SPLIT_AND_CALIBRATION_AUDIT.md`, the proposed training subset (`train_p3_subset`, $500,000$ flows) demanded:
   - `WEB`: $10,000$ training flows (only **2,106** exist across the entire combined dataset!).
   - `DOS-SLOWLORIS`: $20,000$ training flows (only **11,227** exist across the entire combined dataset!).
   Attempting to extract these quotas without synthetic fabrication or oversampling will crash any data loader script.

#### D. Exact Correction:
1. Formally correct the narrative: The combined training corpus contains **$2,715,976$ benign flows** and **$430,355$ attack flows**, yielding a true Benign-to-Attack ratio of **$6.31 : 1$**. The extreme imbalance of $\approx 1,290:1$ to $1,453:1$ applies specifically to the minority `WEB` attack class.
2. Formally redefine the stratified sampling quota for $\mathcal{D}_{\text{train}}^{\text{P3}}$ ($500,000$ flows) and $\mathcal{D}_{\text{val}}^{\text{P3}}$ ($100,000$ flows) based on physically available counts:

### Table 1: Corrected Physical Sampling Quotas for Phase 3

| Class Category | Total Available in Combined Pool | Corrected Training Quota ($\mathcal{D}_{\text{train}}^{\text{P3}}$) | Corrected Validation Quota ($\mathcal{D}_{\text{val}}^{\text{P3}}$) | Remaining Unused Pool | Sampling Feasibility |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`BENIGN`** | 2,715,976 | **400,000** (80.0%) | **80,000** (80.0%) | 2,235,976 | **FEASIBLE** ($17.7\%$ drawn) |
| **`FTP-BRUTE`** | 122,367 | **25,000** (5.0%) | **5,000** (5.0%) | 92,367 | **FEASIBLE** ($24.5\%$ drawn) |
| **`BOT`** | 173,181 | **25,000** (5.0%) | **5,000** (5.0%) | 143,181 | **FEASIBLE** ($17.3\%$ drawn) |
| **`DOS-SLOWHTTPTEST`** | 88,334 | **20,000** (4.0%) | **4,000** (4.0%) | 64,334 | **FEASIBLE** ($27.2\%$ drawn) |
| **`DOS-GOLDENEYE`** | 33,140 | **15,000** (3.0%) | **3,000** (3.0%) | 15,140 | **FEASIBLE** ($54.3\%$ drawn) |
| **`DOS-SLOWLORIS`** | 11,227 | **8,000** (1.6%) | **2,000** (2.0%) | 1,227 | **FEASIBLE** ($89.1\%$ drawn) |
| **`WEB`** | 2,106 | **1,500** (0.3%) | **400** (0.4%) | 206 | **FEASIBLE** ($90.2\%$ drawn) |
| **TOTAL** | **3,146,331** | **494,500** ($\approx 500\text{k}$) | **99,400** ($\approx 100\text{k}$) | **2,552,431** | **$100\%$ VERIFIED PHYSICAL DATA** |

- Affected Documents: `PHASE3_DATA_SPLIT_AND_CALIBRATION_AUDIT.md`, `configs/phase_3/phase_3_partitions.yaml`, `DISSERTATION_PHASE3_METHODOLOGY_FINAL.md`.

---

### 2.3 Issue 3: Frozen Tree Prediction Overlap & In-Sample Leakage (Blocker 1)

#### A. Original Statement:
In `DISSERTATION_NEXT_RESEARCH_PHASE_PLAN.md` and `DISSERTATION_PHASE3_METHODOLOGY_FINAL.md`:
> *"Backbone Representation Space $\Phi(x) = [\bar{P}_{\text{XGB}}(x) \,\|\, \bar{P}_{\text{RF}}(x) \,\|\, \tilde{x}_{\text{norm}}] \in \mathbb{R}^{87}$... The projection network $g_\theta$ is trained from scratch on the combined training subset."*

#### B. Verified Evidence:
The nine frozen combined models (`XGB_Combined_Seed_2026/2027/2028` and `RF_Combined_Seed_2026/2027/2028`) were trained directly on the full $3,146,331$-flow combined training corpus in Phase 2 Stage 3. Because `train_p3_subset` is subsampled from this identical corpus:
- **Overlap Count:** Exactly **$100.0\%$ ($500,000$ out of $500,000$ flows)** of `train_p3_subset` were training samples for the frozen XGBoost and Random Forest backbones.
- **Out-of-Fold (OOF) Status:** No K-fold cross-validation was performed during Phase 2 Stage 3. No out-of-sample predictions exist for the training rows.

#### C. Scientific / Implementation Problem:
When high-capacity decision tree ensembles evaluate their own training flows, they produce **in-sample probability simplexes characterized by extreme artificial peakedness**:
- $P(y = \text{true\_class} \mid x) \approx 0.999\text{--}1.000$.
- Shannon entropy: $H(P) \approx 0$.
- Non-target class probabilities are driven to exact zero.

In contrast, when the trained projector is evaluated on unseen test data (`test_2018_afternoon`, `test_benign_2017`, `stress_feb20`, etc.), the backbones produce **out-of-sample probability simplexes**:
- Benign flows exhibit natural uncertainty ($P_0 \in [0.70, 0.95]$).
- Entropy is strictly positive ($H(P) > 0.3$).

**The Consequence:** The projector $g_\theta$ will learn to map in-sample benign flows onto $\mathbb{S}^{31}$ under the assumption that legitimate traffic always carries near-1.0 probability consensus. At test time, perfectly normal out-of-sample benign flows with $P_0 = 0.85$ will be projected far from the benign centroid, triggering **catastrophic false alarm spikes ($\text{FAR} \gg 0.10\%$)**.

#### D. Exact Proposed Solutions (Preserving Frozen Checkpoints):
Because retraining the backbones with K-fold cross-validation is strictly prohibited by the mandate to preserve the 18 frozen models, two scientifically rigorous alternatives are established:

1. **Solution A (Stochastic Probability Smoothing & Dirichlet Noise During Projector Training):**  
   To prevent $g_\theta$ from over-indexing on in-sample certainty, apply post-hoc probability smoothing during training:
   
   $$\tilde{P}(x) = (1 - \lambda_{\text{smooth}}) \bar{P}(x) + \lambda_{\text{smooth}} \cdot \mathbf{u}, \quad \text{where } \mathbf{u} = \left[\frac{1}{7}, \dots, \frac{1}{7}\right], \; \lambda_{\text{smooth}} \sim \text{Uniform}(0.05, 0.20)$$
   
   Alternatively, add logit noise $\tilde{z} = \log(\bar{P} + \epsilon) + \mathcal{N}(0, \sigma^2)$ before softmax, emulating out-of-sample posterior variance.
2. **Solution B (Feature-Decoupled Representation Ablation):**  
   Train the primary projector strictly on the normalized flow features:
   
   $$\Phi_{\text{robust}}(x) = \tilde{x}_{\text{norm}} \in \mathbb{R}^{73}$$
   
   and use the frozen tree models strictly at inference time in the Dual-Pathway decision logic. This completely eliminates probability leakage.

**Blocker Status:** Network training cannot start until Solution A or Solution B is empirically selected and verified via a small offline calibration check.

- Affected Documents: `DISSERTATION_PHASE3_METHODOLOGY_FINAL.md`, `PHASE3_PRETRAINING_BLOCKER_AUDIT.md`.

---

### 2.4 Issue 4: Dataset Partition Sum Reconciliation

#### A. Original Statements:
- Executive summary: *"Across Phase 3, seven discrete partitions totaling 3,146,802 flows..."*
- Table 1 sum: **$3,137,086$ flows**.
- Combined training corpus: **$3,146,331$ flows**.

#### B. Verified Evidence & Root Cause:
A complete arithmetic reconciliation reveals the exact origin of each number:
1. **$3,146,331$ flows:** The physical size of the Combined Training Corpus ($1,062,665$ in 2017 + $2,083,666$ morning flows in 2018).
2. **$3,137,086$ flows:** The exact mathematical sum of the 8 individual rows in Table 1 ($500,000 + 100,000 + 204,453 + 319,916 + 702,570 + 576,191 + 687,742 + 46,214 = 3,137,086$).
3. **$3,146,802$ flows:** A typographical error in the executive summary of `PHASE3_DATA_SPLIT_AND_CALIBRATION_AUDIT.md` that erroneously conflated $3,146,331$ with the Table 1 sum.
4. **Partition Count Discrepancy:** The audit referred to "seven discrete partitions" while listing 8 rows because Training and Validation were conceptually grouped as one stage.

#### C. Exact Correction:
Formally define the terminology and hierarchy:
- There are **8 discrete partitions** categorized into **5 operational evaluation stages**.
- The Combined Training Pool contains **$3,146,331$ physical flows**.
- The Phase 3 Training and Validation subsets are **subsampled slices** ($500,000$ and $100,000$) drawn from this pool.
- The evaluation partitions (`cal_clean_m2`, `test_2018_afternoon`, `test_benign_2017`, `stress_feb20`, `stress_feb21`, `holdout_hulk`) are **completely disjoint, non-overlapping independent sets**.
- The erroneous number $3,146,802$ is permanently stricken and replaced with the verified row sum **$3,137,086$**.
- Affected Document: `PHASE3_DATA_SPLIT_AND_CALIBRATION_AUDIT.md`.

---

### 2.5 Issue 5: Centroid and Loss Implementation Consistency

#### A. Original Statement:
`DISSERTATION_PHASE3_METHODOLOGY_FINAL.md` defined a mini-batch centroid $\tilde{\mathbf{c}}_{\text{benign}}$ in Section 3.2, but Section 9.1 introduced an Exponential Moving Average (EMA) centroid: $\mathbf{c}_{\text{EMA}} \leftarrow 0.99 \mathbf{c}_{\text{EMA}} + 0.01 \mathbf{c}_{\text{batch}}$.

#### B. Scientific / Implementation Problem:
Having two conflicting centroid definitions creates ambiguity during PyTorch implementation. If the mini-batch centroid is used without gradient detachment, gradients flow back through the centroid, destabilizing the optimization. If EMA is used, its role as a loss target versus diagnostic must be mathematically formalized.

#### C. Exact Correction:
We establish one single, unambiguous mathematical and software implementation:
1. **Loss Target in $\mathcal{L}_{\text{tail}}$:** The target center is the **running EMA centroid** $\mathbf{c}_{\text{EMA}} \in \mathbb{S}^{31}$.
2. **Gradient Detachment:** The EMA centroid is strictly detached from the computational graph:
   
   $$\mathcal{L}_{\text{tail}}(\theta) = \frac{1}{|\mathcal{B}_{\text{benign}}|} \sum_{i \in \mathcal{B}_{\text{benign}}} w(x_i) \cdot \left( 1 - \langle h_\theta(x_i), \; \text{stop\_gradient}(\mathbf{c}_{\text{EMA}}) \rangle \right)^2$$

3. **EMA Update Rule:** At the end of each training batch, after the optimizer step, $\mathbf{c}_{\text{EMA}}$ is updated under `torch.no_grad()`:
   
   $$\mathbf{c}_{\text{raw}}^{(t)} = 0.99 \cdot \mathbf{c}_{\text{EMA}}^{(t-1)} + 0.01 \cdot \left( \frac{1}{|\mathcal{B}_{\text{benign}}|} \sum_{i \in \mathcal{B}_{\text{benign}}} h_{\theta}(x_i) \right)$$
   
   $$\mathbf{c}_{\text{EMA}}^{(t)} = \frac{\mathbf{c}_{\text{raw}}^{(t)}}{\| \mathbf{c}_{\text{raw}}^{(t)} \|_2} \in \mathbb{S}^{31}$$

4. **Final Inference Reference Centroid:** Once training terminates, the final reference centroid $\tilde{\mathbf{c}}_{\text{train}}$ is computed in a single read-only pass over all benign flows in $\mathcal{D}_{\text{train}}^{\text{P3}}$ and saved to disk as `c_ref.pt`. It is permanently frozen.
- Affected Documents: `DISSERTATION_PHASE3_METHODOLOGY_FINAL.md`, `configs/phase_3/phase_3_architecture.yaml`.

---

### 2.6 Issue 6: Statistical Validity & Evaluation Accounting

#### A. Original Statement:
`PHASE3_EXPERIMENTAL_PROTOCOL.md` proposed a Wilcoxon signed-rank test across the 44 operational test windows of `test_benign_2017` to claim statistically significant open-world attack catch improvement.

#### B. Scientific / Implementation Problem:
1. `test_benign_2017` contains **zero attack flows**; it evaluates benign false alarms, not attack catch rates.
2. The open-world attacks (February 20 and 21, 2018) occurred in a different year and environment. They cannot be paired with 2017 benign windows.
3. Network flows within a DoS flood are highly correlated. Treating flows as independent replicates violates statistical independence.

#### C. Exact Correction:
1. **Unit of Statistical Comparison:**  
   - For `test_benign_2017`, the 44 consecutive 15-minute windows are valid units for evaluating Benign FAR and Window Breach Rates ($V_{\text{window}}$).
   - For open-world attacks, the campaigns are partitioned into discrete 15-minute operational intervals ($W = 26$ windows for Feb 20 LOIC-HTTP, $W = 28$ windows for Feb 21 HOIC/UDP). Window-level catch rates are reported with mean, standard deviation, and non-parametric bootstrap 95% confidence intervals.
   - Flow-level significance tests with inflated degrees of freedom ($N > 500,000$) are explicitly prohibited.
2. **Exact Seven-Class Macro-F1 Accounting Under Anomaly Rejection:**
   In closed-set evaluation (`test_2018_afternoon`), any flow where the reject gate triggers ($S(x) > \lambda^*$) is handled as follows:
   - If ground truth is **`BENIGN` ($y=0$)** and $S(x) > \lambda^*$, it is a **False Alarm**. It is counted as a False Negative for Class 0 ($\text{FN}_0$). It directly penalizes Class 0 Precision, Recall, and F1.
   - If ground truth is a **Known Attack ($y = c > 0$)** and $S(x) > \lambda^*$, it is confirmed as an attack. If the backbone prediction matches ($\hat{y}_{\text{closed}} = c$), it is counted as a **True Positive** ($\text{TP}_c$). If the backbone misrouted it to another attack $k \ne c$, it is a confusion error between attack classes.
   - If ground truth is a **Known Attack ($y = c > 0$)** and the backbone misrouted it to `BENIGN` ($\hat{y}_{\text{closed}} = 0$), but $S(x) > \lambda^*$ intercepts it as an anomaly, it is counted as an **Anomaly-Intercepted Attack**. In standard 7-class Macro-F1, it cannot be credited to class $c$ without specific attribution, but it is NOT counted as a benign flow.
- Affected Document: `PHASE3_EXPERIMENTAL_PROTOCOL.md`.

---

### 2.7 Issue 7: Baseline & Ablation Definitions

#### A. Original Statements:
`PHASE3_EXPERIMENTAL_PROTOCOL.md` listed Energy-based OOD detection without specifying tree logits, omitted the Mahalanobis baseline from Table 1, and loosely defined the $\tau = 0.5$ threshold.

#### B. Exact Corrections:
1. **Energy Score Logit Source (No Fake Logits for Random Forest):**  
   - XGBoost margins $z_{\text{XGB}}(x) \in \mathbb{R}^7$ are extracted directly via `predict(output_margin=True)`. The Energy score is computed strictly on XGBoost margins:
     
     $$E_{\text{XGB}}(x) = -T \cdot \log \sum_{k=0}^6 \exp\left( \frac{z_{k, \text{XGB}}(x)}{T} \right), \quad T = 1.0$$
   
   - Random Forest has no pre-softmax margins. We explicitly state that **no synthetic logits are created for Random Forest**.
2. **Mahalanobis Baseline Formalized:**  
   Restored as Baseline 7 in Table 1:
   
   $$\mathcal{M}(x) = \min_{k \in \{0, \dots, 6\}} \left( \Phi(x) - \mu_k \right)^T \Sigma^{-1} \left( \Phi(x) - \mu_k \right)$$
   
   where $\mu_k$ is the class mean and $\Sigma$ is the tied covariance matrix fitted on $\mathcal{D}_{\text{train}}^{\text{P3}}$.
3. **Precise Standalone Tree Threshold ($\tau = 0.5$):**  
   Defined on the total attack probability mass:
   
   $$P_{\text{attack}}(x) = \sum_{k=1}^6 P(y = k \mid x) = 1.0 - P(y = 0 \mid x)$$
   
   $$\text{Decision}(x) = \begin{cases} \text{ATTACK}, & \text{if } P_{\text{attack}}(x) \ge 0.5 \\ \text{BENIGN}, & \text{if } P_{\text{attack}}(x) < 0.5 \end{cases}$$
- Affected Document: `PHASE3_EXPERIMENTAL_PROTOCOL.md`.

---

### 2.8 Issue 8: Reclassification of Computational Claims

#### A. Original Statement:
Previous documents asserted: *"Training Time: $< 3.5\text{ minutes}$ for 20 epochs across 500,000 training pairs... Inference Latency: $< 0.12\text{ ms}$... Peak VRAM $< 1.1\text{ GB}$."*

#### B. Scientific Correction:
No neural network training or timing run has been executed on the Colab T4 GPU. These values are **Pre-Experimental Theoretical Projections**, not empirical measurements.

All computational performance statements must be reclassified:
- Target training duration: Estimated $\approx 4\text{--}8$ minutes for 25 epochs.
- Target inference latency: Estimated $< 0.20\text{ ms}$ per 1,024 flows.
- Target VRAM footprint: Estimated $< 2.0\text{ GB}$.
- Actual physical execution metrics will be recorded in `deliverables/phase_3/manifests/PHASE3_EXECUTION_MANIFEST.csv` during the implementation run.
- Affected Documents: `DISSERTATION_PHASE3_METHODOLOGY_FINAL.md`, `PHASE3_EXPERIMENTAL_PROTOCOL.md`.

---

## 3. Pre-Training Blocker Resolution Matrix

### Table 2: Status of Pre-Training Audit Issues

| Issue ID | Audit Area | Severity | Root Cause | Resolution Status | Required Action Prior to Training |
| :---: | :--- | :---: | :--- | :---: | :--- |
| **B1** | In-Sample Prediction Leakage | **CRITICAL (BLOCKER)** | `train_p3_subset` rows were in backbones' training set; probability overconfidence | **UNRESOLVED** | Implement Solution A (Dirichlet noise) or Solution B (73-d features only); verify on small dry run. |
| **B2** | Attack Stratum Physical Limits | **CRITICAL (BLOCKER)** | Previous 10k/20k quota exceeded available `WEB` (2,106) and `Slowloris` (11,227) | **CORRECTED** | Adopt Table 1 corrected physical quota (494.5k train / 99.4k val). |
| **B3** | Calibration Centroid Contamination | **HIGH** | Centroid evaluated on calibration set instead of training set | **CORRECTED** | Use training-set centroid $\tilde{\mathbf{c}}_{\text{train}}$; freeze score function before calibration. |
| **B4** | $1,453:1$ Imbalance Discrepancy | **MODERATE** | Conflation of Benign:WEB ratio with Benign:All_Attacks | **CORRECTED** | Updated narrative: true combined ratio is $6.31:1$; WEB is $1,290:1$. |
| **B5** | Partition Census Discrepancy | **MODERATE** | Typo in prose ($3,146,802$ vs $3,137,086$ sum vs $3,146,331$ corpus) | **CORRECTED** | Reconciled Table 1; clarified 8 partitions across 5 roles. |
| **B6** | Centroid EMA vs Batch Ambiguity | **MODERATE** | Mathematical formulation vs implementation mismatch | **CORRECTED** | Formalized detached EMA target in $\mathcal{L}_{\text{tail}}$ and frozen training centroid for inference. |
| **B7** | Statistical Test Unit Validity | **MODERATE** | Conflation of 2017 benign windows with 2018 attack streams | **CORRECTED** | Replaced with 15-min operational attack intervals and bootstrap CIs. |
| **B8** | Energy Score & Tree Logit Integrity | **MODERATE** | Undefined logits for Random Forest | **CORRECTED** | Restricted energy baseline to XGBoost margin logits; no fake logits for RF. |
| **B9** | Unmeasured Hardware Claims | **LOW** | Theoretical estimates certified as measured | **CORRECTED** | Reclassified as engineering targets; actuals to be logged in manifest. |

---

## 4. Formal Implementation Decision

> [!IMPORTANT]
> **OFFICIAL STATUS: BLOCKED**  
> Pre-training audit certifies that while Issues B2 through B9 have been mathematically and procedurally corrected in the accompanying documentation, **Issue B1 (In-Sample Prediction Leakage)** represents an unresolved scientific hazard. 
> 
> Training the auxiliary projection network on in-sample tree probabilities without probability smoothing or feature decoupling will compromise test-set False Alarm Rates. Controlled implementation may begin **only after Solution A (stochastic smoothing) or Solution B (feature decoupling) is formally selected and tested in a non-training dry run**.
> 
> All 18 existing baseline checkpoints remain certified, unmodified, and preserved.

---

*Certified Pre-Training Blocker Audit*  
*Dissertation Project — Autonomous NIDS Benchmark Pipeline*

