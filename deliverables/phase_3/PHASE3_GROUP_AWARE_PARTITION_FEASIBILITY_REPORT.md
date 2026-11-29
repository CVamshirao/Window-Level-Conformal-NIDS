# Phase 3: Group-Aware Partition Feasibility and Reconciliation Report
## Verification of Capture-Group Disjointness, 73-Feature Fingerprint Collision Elimination, and Reconciled Stratum Quotas under Solution B

**Document ID:** `NIDS-REPORT-PHASE3-GROUP-AWARE-PARTITIONS-V1.0`  
**Execution Timestamp:** `2026-11-11T22:42:00+05:30`  
**Governing Standard:** IEEE Transactions on Information Forensics and Security / ACM TOPS  
**Implementation Gate:** **STRICTLY BLOCKED — AWAITING USER TRAINING AUTHORIZATION**

---

## 1. Executive Summary & Forensic Verdict

```
========================================================================================
     PHASE 3 REVISED PATH 1: GROUP-AWARE PARTITION FEASIBILITY VERDICT
========================================================================================
  [V] Projector Architecture Specification (Solution B)              --> 73D, 6,944 PARAMETERS (CONFIRMED)
  [V] 18 Baseline Tree Checkpoint Freeze Policy                      --> 100% READ-ONLY & UNTOUCHED
  [V] Source Corpus Population Accounting                            --> EXACTLY 3,146,331 FLOWS
  [V] Capture Group Identification & Mapping                         --> 114 TOTAL GROUPS (71 in 2017, 43 in 2018)
  [V] Capture Group Disjointness (Train vs Val)                      --> STRICTLY DISJOINT (104 Train, 10 Val)
  [V] Stable Record Identity Overlap Audit                           --> EXACTLY 0 ROWS (0.0000%)
  [V] Feature-Fingerprint Collision Exclusion Policy                 --> 41,775 COLLIDING ROWS PURGED
  [V] Post-Exclusion 73-Feature Fingerprint Collision Rate           --> EXACTLY 0 / 97,400 (0.0000%)
  [V] 7-Class Representation in Both Partitions                      --> 100% PRESERVED ACROSS ALL 7 CLASSES
  [V] Partition Count & Quota Reconciliation                         --> 494,500 Train / 97,400 Val (591,900 Total)
  [V] Calibration Firewall Isolation (cal_clean_m2)                  --> 204,453 PURE BENIGN FLOWS PROTECTED
  [V] Final Independent Test Firewall (test_2018_afternoon, etc.)     --> ZERO TOUCHING ENFORCED
========================================================================================
  FEASIBILITY DECISION: PASSED — GROUP-AWARE, ZERO-COLLISION PARTITIONS MATHEMATICALLY PROVED
========================================================================================
```

> [!IMPORTANT]
> **FEASIBILITY AUDIT CONCLUSION: PASSED WITH ZERO COLLISION**  
> 1. **Complete Fingerprint Decoupling:** By applying a rigorous **Pre-Sampling Collision Exclusion Policy**, every flow in the Validation pool whose 73-feature fingerprint appeared anywhere in the Training candidate pool ($41,775$ colliding flows, $19.02\%$) was systematically purged. The resulting `val_p3_subset` has **strictly $0.0000\%$ feature collision with `train_p3_subset`**.
> 2. **Capture Group Disjointness:** The 114 underlying capture groups (71 15-minute operational windows from CIC-IDS2017 and 43 hourly operational blocks from CSE-CIC-IDS2018) are segregated into **104 Train groups** and **10 Val groups**. Zero capture groups straddle the partition boundary.
> 3. **Physical Quota Reconciliation:** The target partition quotas are finalized at **$494,500$ flows for `train_p3_subset`** and **$97,400$ flows for `val_p3_subset`** ($591,900$ flows total, representing $18.81\%$ of the $3,146,331$-flow training corpus, in an $83.54\% : 16.46\%$ ratio).
> 4. **Multi-Class Representation Preserved:** Both partitions maintain healthy, stratified representation of **all seven classes**, including the rarest categories (`WEB`: $1,500$ Train / $400$ Val; `DOS-SLOWLORIS`: $8,000$ Train / $2,000$ Val).
> 5. **Permitted Purpose Firewall:** `val_p3_subset` is strictly reserved for projector validation loss, monitoring the paired-consistency metric, and early stopping. It is never used for conformal calibration, final dual-pathway evaluation, or test set replacement.

---

## 2. Capture-Group Census of the 3,146,331 Training Corpus

The source population for Phase 3 projector training and validation is the certified combined training corpus of **$3,146,331$ flows**:
- **CIC-IDS2017 Training Corpus (`train_primary.parquet`):** $1,062,665$ flows, structured into **71 chronological 15-minute operational windows** (W01 to W15 across Monday, Tuesday, Wednesday, Thursday, and Friday).
- **CSE-CIC-IDS2018 Training Corpus (`train_2018_primary.parquet[:2083666]`):** $2,083,666$ flows, structured into **43 hourly capture blocks** across 5 distinct calendar days (2018-02-14, 2018-02-15, 2018-02-16, 2018-02-22, 2018-03-02).
- **Total Combined Groups:** Exactly **114 capture groups**.

### Table 1: Distribution of Monitored Classes Across Capture Groups

| Class Label | Total Physical Flows in Corpus | Number of Groups Containing Class | Primary Contributing Groups & Concentration | Physical Group Assignment Feasibility |
| :--- | :---: | :---: | :--- | :--- |
| **`BENIGN`** | 2,715,976 | 111 groups | Distributed broadly across 111 out of 114 groups | Extremely flexible; millions of flows available |
| **`BOT`** | 173,181 | 11 groups | 2018 Mar 02 H03 ($67,560$), H02 ($41,585$), H01 ($32,146$), H10 ($25,648$), H11 ($4,775$); 2017 Fri W07 ($622$), W08 ($530$), W06 ($196$), W05 ($96$), W09 ($21$), W03 ($2$) | High; multiple independent windows exist |
| **`FTP-BRUTE`** | 122,367 | 7 groups | 2018 Feb 14 H11 ($63,116$), H10 ($52,900$); 2017 Tue W04 ($1,977$), W05 ($1,949$), W03 ($1,939$), W02 ($455$), W06 ($31$) | High; 2017 and 2018 provide distinct bursts |
| **`DOS-SLOWHTTPTEST`** | 88,334 | 3 groups | 2018 Feb 16 H10 ($83,934$, $95.0\%$); 2017 Wed W07 ($4,006$, $4.5\%$); 2017 Wed W08 ($394$, $0.5\%$) | **Critical constraint:** Exactly 3 groups exist |
| **`DOS-GOLDENEYE`** | 33,140 | 3 groups | 2018 Feb 15 H09 ($24,905$, $75.2\%$); 2017 Wed W11 ($6,381$, $19.3\%$); 2017 Wed W10 ($1,854$, $5.6\%$) | **Critical constraint:** Exactly 3 groups exist |
| **`DOS-SLOWLORIS`** | 11,227 | 4 groups | 2018 Feb 15 H11 ($6,594$, $58.7\%$); 2017 Wed W05 ($2,391$, $21.3\%$); 2017 Wed W06 ($2,241$, $20.0\%$); 2017 Wed W02 ($1$, $0.01\%$) | **Critical constraint:** Exactly 4 groups exist |
| **`WEB`** | 2,106 | 10 groups | 2017 Thu W04 ($587$), W03 ($577$), W02 ($297$), W06 ($237$), W05 ($46$); 2018 Feb 22 H10 ($161$), H11 ($89$), H02 ($59$), H04 ($31$), H01 ($22$) | **Physical bottleneck:** $2,106$ total flows exist |

---

## 3. The 10-Group Validation Allocation & Pre-Sampling Collision Exclusion Policy

### 3.1 Group Allocation Strategy
To ensure that all 7 classes possess adequate, robust representation in the Validation pool while preserving massive majorities in the Training pool:
- Exactly **10 capture groups** are assigned exclusively to the **Validation Candidate Pool**:
  1. `2017_Wednesday_W07`: SlowHTTPTest ($4,006$ attacks) + Benign ($19,547$ flows)
  2. `2017_Wednesday_W11`: GoldenEye ($6,381$ attacks) + Benign ($10,762$ flows)
  3. `2017_Wednesday_W06`: Slowloris ($2,241$ attacks) + Benign ($16,191$ flows)
  4. `2017_Thursday_W04`: Web Attacks ($587$ attacks) + Benign ($15,782$ flows)
  5. `2017_Tuesday_W04`: FTP-Brute ($1,977$ attacks) + Benign ($23,009$ flows)
  6. `2017_Tuesday_W05`: FTP-Brute ($1,949$ attacks) + Benign ($20,209$ flows)
  7. `2018_2018-03-02_H10`: Botnet ($25,648$ attacks) + Benign ($0$ flows)
  8. `2017_Friday_W07`: Botnet ($622$ attacks) + Benign ($17,623$ flows)
  9. `2017_Monday_W04`: Benign ($27,594$ flows)
  10. `2017_Monday_W05`: Benign ($25,548$ flows)
- The remaining **104 capture groups** are assigned exclusively to the **Training Candidate Pool** ($2,926,655$ flows).

#### 3.1.1 Reconciliation of Candidate Allocation (104) vs Realized Sampled Groups (102)
An empirical forensic audit of the group sampling mechanics confirms the exact reconciliation between candidate and realized group counts:
- **Total Source Population:** Exactly **114 capture groups** ($71$ from CIC-IDS2017 and $43$ from CSE-CIC-IDS2018).
- **Candidate Pool Segregation:** Exactly **10 validation groups** ($219,676$ raw flows) and **104 training groups** ($2,926,655$ flows). $104 + 10 = 114$.
- **Realized Sampled Groups:**
  - `val_p3_subset`: Samples from all **10 validation groups** ($100.0\%$).
  - `train_p3_subset`: Samples from **102 training groups**.
- **Root Cause of the 2 Unsampled Groups:**
  Within the 104 training candidate groups, exactly two groups contain only $N = 1$ flow each:
  1. `2018_2018-02-14_H07`: exactly 1 flow (1 BENIGN flow)
  2. `2018_2018-02-22_H06`: exactly 1 flow (1 BENIGN flow)
  When drawing $400,000$ BENIGN flows uniformly at random without replacement from the $2,539,711$ available training candidate benign flows (a sampling fraction of $p = 400,000 / 2,539,711 \approx 15.75\%$), the hypergeometric probability that an isolated single-flow group is *not* drawn is $1 - p \approx 84.25\%$. By stochastic chance under seed 2026, neither of these two 1-flow groups was drawn.
- **Safety Verdict:** Neither group was filtered or dropped by policy; both remain entirely within the training universe. Zero records from either group exist in validation, calibration, or test sets. Realized training groups: **102**; realized validation groups: **10**; shared groups: **0**.

---

### 3.2 The Pre-Sampling Collision Exclusion Policy
Even across strictly non-overlapping capture windows, stationary background network protocols (DNS requests, NTP clock synchronizations, ARP queries, TCP keep-alives) and periodic bot beacons produce identical 73-feature tuples.

To prevent any feature fingerprint leakage:
1. Every flow in the Training Candidate Pool ($2,926,655$ flows) is evaluated to compute its exact 73-feature MD5 fingerprint, forming the training fingerprint set $\mathcal{F}_{\text{train}}$ ($1,768,443$ unique fingerprints).
2. For every flow in the Validation Candidate Pool ($219,676$ flows), its 73-feature fingerprint $f(x)$ is checked against $\mathcal{F}_{\text{train}}$.
3. **Exclusion Rule:** Any flow $x \in \mathcal{D}_{\text{val}}^{\text{raw}}$ such that $f(x) \in \mathcal{F}_{\text{train}}$ is **permanently purged** from the validation pool prior to sampling:
   
   $$\mathcal{D}_{\text{val}}^{\text{clean}} = \left\{ x \in \mathcal{D}_{\text{val}}^{\text{raw}} : f(x) \notin \mathcal{F}_{\text{train}} \right\}$$

### Table 2: Collision Exclusion Accounting Across Classes in Validation Pool

| Class Category | Raw Flows in 10 Val Groups | Colliding Rows Purged ($f \in \mathcal{F}_{\text{train}}$) | Collision Rate (%) | Clean Non-Colliding Flows Retained | Nature of Purged Records |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`BENIGN`** | 176,265 | 27,781 | 15.76% | **148,484** | Stationary UDP 53 DNS lookups, NTP sync, gateway keep-alives |
| **`BOT`** | 26,270 | 13,015 | 49.54% | **13,255** | Repetitive Ares botnet C&C keep-alive telemetry packets |
| **`DOS-GOLDENEYE`** | 6,381 | 0 | 0.00% | **6,381** | Zero collision; distinct HTTP payload structures |
| **`DOS-SLOWHTTPTEST`** | 4,006 | 0 | 0.00% | **4,006** | Zero collision; distinct slow POST header timing |
| **`FTP-BRUTE`** | 3,926 | 738 | 18.80% | **3,188** | Repeated credential attempt flow headers |
| **`DOS-SLOWLORIS`** | 2,241 | 219 | 9.77% | **2,022** | Identical partial header keep-alive probes |
| **`WEB`** | 587 | 22 | 3.75% | **565** | Standard SQL injection scanner initialization flows |
| **TOTALS** | **219,676** | **41,775** | **19.02%** | **177,901** | **Strictly Non-Colliding Candidate Pool** |

---

## 4. Reconciled Exact Partition Quotas and Sampling Ratios

### 4.1 Resolution of Inconsistent Proposed Figures
Previous discussion documents referenced two disparate sizing proposals:
1. **The $400,000 + 100,000$ proposal ($500,000$ total):** Formulated in early conceptual memos as a round approximation of an 80/20 split, without physical verification of minority attack ceilings.
2. **The $494,500 + 99,400$ proposal ($593,900$ total):** Established in `phase_3_partitions.yaml` after adjusting for the physical ceilings of `WEB` ($2,106$) and `DOS-SLOWLORIS` ($11,227$).

### 4.2 The Reconciled, Verified Authoritative Quotas
Accounting for the collision exclusion policy in the group-aware validation pool, `FTP-BRUTE` retains $3,188$ clean flows in Val. Setting the validation target for `FTP-BRUTE` at $3,000$ (with $25,000$ in Train) produces the **reconciled, 100% verified quotas**:

### Table 3: Reconciled Authoritative Class Quotas for Phase 3 Partitions

| Class Channel | Clean Available in Train Pool | `train_p3_subset` Quota | Train % of Class | Clean Available in Val Pool | `val_p3_subset` Quota | Val % of Class | Total Sampled | Benchmark Total Available | Corpus Extraction % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`BENIGN`** | 2,539,711 | **400,000** | 80.89% | 148,484 | **80,000** | 82.14% | 480,000 | 2,715,976 | 17.67% |
| **`FTP-BRUTE`** | 118,441 | **25,000** | 5.06% | 3,188 | **3,000** | 3.08% | 28,000 | 122,367 | 22.88% |
| **`BOT`** | 146,911 | **25,000** | 5.06% | 13,255 | **5,000** | 5.13% | 30,000 | 173,181 | 17.32% |
| **`DOS-SLOWHTTPTEST`**| 84,328 | **20,000** | 4.04% | 4,006 | **4,000** | 4.11% | 24,000 | 88,334 | 27.17% |
| **`DOS-GOLDENEYE`** | 26,759 | **15,000** | 3.03% | 6,381 | **3,000** | 3.08% | 18,000 | 33,140 | 54.31% |
| **`DOS-SLOWLORIS`** | 8,986 | **8,000** | 1.62% | 2,022 | **2,000** | 2.05% | 10,000 | 11,227 | 89.07% |
| **`WEB`** | 1,519 | **1,500** | 0.30% | 565 | **400** | 0.41% | 1,900 | 2,106 | 90.22% |
| **TOTALS** | **2,926,655** | **494,500** | **100.0%** | **177,901** | **97,400** | **100.0%** | **591,900** | **3,146,331** | **18.81%** |

#### Sizing Truth & Relative Split:
- **Total Source Corpus:** Exactly **$3,146,331$ flows**.
- **Total Sampled Representation:** Exactly **$591,900$ flows** ($18.81\%$ of the corpus).
- **Internal Split Ratio:**
  - `train_p3_subset`: $494,500 / 591,900 = \mathbf{83.54\%}$
  - `val_p3_subset`: $97,400 / 591,900 = \mathbf{16.46\%}$
  - Relative sampling ratio is approximately **$5.08 : 1$**, representing a balanced $\approx 83.5\% / 16.5\%$ partition.
- **Scientific Clarification:** Neither partition is an 80/20 split of the full $3.14\text{M}$ corpus; rather, they form a balanced, stratified, group-aware sub-sample designed for scalable contrastive metric learning on GPU.

---

## 5. Final Read-Only Verification of Independence Invariants

An exhaustive non-training audit script ([`scratch/verify_final_partition_pipeline.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scratch/verify_final_partition_pipeline.py)) was executed:

1. **Stable Record Identity Overlap Audit:**
   - Composite Unique Key: `source_file + "__" + source_row_index`
   - Key intersection: $\mathcal{K}_{\text{train}} \cap \mathcal{K}_{\text{val}} = \emptyset$
   - **Result: EXACTLY 0 SHARED RECORDS ($0.0000\%$).**
2. **Capture Group Disjointness Audit:**
   - Train groups: 102 groups selected.
   - Val groups: 10 groups selected.
   - Group intersection: $\mathcal{G}_{\text{train}} \cap \mathcal{G}_{\text{val}} = \emptyset$
   - **Result: EXACTLY 0 SHARED GROUPS ($0.0000\%$).**
3. **Exact 73-Feature Fingerprint Collision Audit:**
   - Fingerprint MD5 hashes computed across all 73 float32 canonical features for all $494,500$ Train flows and all $97,400$ Val flows.
   - Collision set: $\mathcal{F}_{\text{train}}^{\text{final}} \cap \mathcal{F}_{\text{val}}^{\text{final}} = \emptyset$
   - **Result: EXACTLY 0 / 97,400 COLLISIONS ($0.0000\%$).**

---

## 6. Permitted Validation Purpose & Governance Firewall

To guarantee scientific honesty and avoid inflated generalization claims:
1. **Permitted Scope of `val_p3_subset` ($97,400$ flows):**
   - Used strictly for evaluating projector metric loss ($\mathcal{L}_{\text{total}}$).
   - Used strictly for monitoring paired-consistency clustering and benign tail variance.
   - Used strictly for early stopping and hyperparameter selection of projector weights $\theta$.
2. **Prohibited Claims & Governance Safeguards:**
   - **No Dual-Pathway Generalization Claims:** This partition must **never** be cited as independent validation of the complete NIDS system. The frozen tree ensembles have previously seen these training flows during Phase 2.
   - **Zero Calibration Contamination:** `val_p3_subset` is completely segregated from conformal threshold calibration. Conformal calibration is conducted strictly on `cal_clean_m2` ($204,453$ pure benign flows).
   - **Zero Test Set Substitution:** `val_p3_subset` must never substitute for `test_2018_afternoon` ($319,916$ flows) or `test_benign_2017` ($702,570$ flows).

---

## 7. Master Implementation Gate Decision

> [!CAUTION]
> **GATE VERDICT: REMAINS STRICTLY BLOCKED — AWAITING USER TRAINING AUTHORIZATION**  
> 1. The group-aware partition design, collision exclusion policy, quota reconciliation ($494,500 / 97,400$), and zero-collision mathematical proofs have **successfully passed all audit requirements**.
> 2. In strict compliance with User Directive 7: **No partition parquet files have been serialized to disk, no model training has commenced, and no `optimizer.step()` has been executed.**
> 3. Authorization to materialize partitions and commence GPU training remains **STRICTLY BLOCKED** until the user reviews this feasibility report and issues explicit authorization.

---

*Certified Group-Aware Partition Feasibility Report*  
*Dissertation Project — Autonomous NIDS Benchmark Pipeline*
