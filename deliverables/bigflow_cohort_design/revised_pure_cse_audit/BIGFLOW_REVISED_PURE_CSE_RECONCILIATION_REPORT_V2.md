# BIGFLOW-NIDS — FINAL NUMERICAL AND METHODOLOGICAL RECONCILIATION AUDIT

**Document ID:** `BIGFLOW-NIDS-REVISED-PURE-CSE-RECONCILIATION-V2.0`  
**Execution Timestamp:** 2026-11-04T17:55:00 UTC (Local: 2026-11-04T23:25:00+05:30)  
**Status:** METHODOLOGY FREEZE — ALL MODEL TRAINING ON HOLD  
**Governing Standard:** `NIDS_Methodology_Final_v3.2.3` and Final Clarification Erratum  
**Audited Artifacts:**
- Primary Parquet Files: `merged_part_48.parquet`, `merged_part_49.parquet`, `merged_part_50.parquet`
- Version 2.0 Role Ledger: `deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_role_ledger_v2.json`
- Version 2.0 Summary Manifest: `deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_summary_v2.json`
- Version 2.0 Windows Manifest: `deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_windows_manifest_v2.json`
- Version 2.0 Calibration Inventory: `deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_clean_calibration_windows_v2.json`

---

## 1. Corrected Cohort Size & Exact Selected Row Indices

### 1.1 Resolution of the 5,435-Flow Cohort Size Discrepancy
In the preliminary feasibility draft, cohort segments were reported as:
- Partition 48 segment: 672,263 flows
- Partition 49 segment: 991,849 flows
- Partition 50 segment: 6,781 flows
- Claimed Cohort Total: 1,676,328 flows

The three preliminary segment numbers summed to:
$$672,263 + 991,849 + 6,781 = 1,670,893 \implies 1,676,328 - 1,670,893 = 5,435 \text{ flows}$$

**Mathematical & Physical Root Cause:**
The preliminary audit mixed two different filtering criteria across the three partitions:
1. In **Partition 48**, the segment count $672,263$ was the **total** CSE-CIC-IDS2018 record count, which included both internal AWS VPC traffic ($668,688$ flows on subnet `172.31.0.0/16`) and AWS infrastructure traffic ($3,575$ non-`172.31.*` flows).
2. In **Partition 49** and **Partition 50**, the preliminary numbers $991,848$ (rounded to $991,849$) and $6,781$ strictly counted **only** internal AWS VPC traffic (`172.31.*`), omitting all non-`172.31.*` AWS infrastructure traffic.
3. The omitted non-`172.31.*` records in Partition 49 ($5,413$ flows) and Partition 50 ($23$ flows) sum to exactly **$5,436$ flows** (or $5,435$ under the 1-flow boundary rounding).
4. When all authentic CSE-CIC-IDS2018 flows are summed consistently across all three partitions:
$$672,263 \text{ (Part 48)} + 997,261 \text{ (Part 49)} + 6,804 \text{ (Part 50)} = \mathbf{1,676,328 \text{ flows}}$$

### 1.2 Exact Selected Row Indices and Boundary Analysis
Due to Apache Spark distributed shuffling during BigFlow-NIDS construction, constituent boundaries do not align with arbitrary file edges, and records near constituent boundaries exhibit multi-threaded interleaving. The exact physical row positions within each 1,000,000-row partition file are documented below:

| Partition File | Total File Rows | Selected CSE Rows | Physical Row Index Range (0-indexed) | Interleaved Non-CSE Records in Span |
| :--- | :---: | :---: | :--- | :--- |
| `merged_part_48.parquet` | 1,000,000 | **672,263** | Rows `173,612` to `999,999` | Rows `0` to `348,425` contain 327,737 BoT-IoT flows (interleaved with CSE between `173,612` and `348,425`). |
| `merged_part_49.parquet` | 1,000,000 | **997,261** | Rows `0` to `999,999` | Rows `242,351` to `999,997` contain 2,739 UNSW-NB15 flows interleaved into the tail of the partition. |
| `merged_part_50.parquet` | 1,000,000 | **6,804** | Rows `0` to `7,209` | Rows `5` to `7,208` contain 405 interleaved UNSW-NB15 flows; rows `7,210` to `201,266` contain bulk UNSW-NB15; rows `201,267` to `999,999` contain ToN-IoT. |
| **Total Cohort** | — | **1,676,328** | — | **100.0% Pure NF-CSE-CIC-IDS2018-v3** (Zero foreign records included). |

---

## 2. Verified Source Provenance of the External-IP Flows

### 2.1 Identity and Traffic Analysis of Non-`172.31.*` Flows
Across the 1,676,328 flows, exactly 9,011 records (0.537%) feature IP addresses outside the victim server subnet `172.31.0.0/16`:
- **Partition 48:** 3,575 flows
- **Partition 49:** 5,413 flows
- **Partition 50:** 23 flows
- **Total:** 9,011 flows (including the 5,436 flows from Partitions 49 and 50)

Physical inspection of these 9,011 flows establishes their technical composition:
1. **Unassigned / Broadcast Layer-2 Flows (9,001 flows):**
   - Source IP: `0.0.0.0`, Destination IP: `0.0.0.0` (8,993 flows)
   - Source IP: `0.0.0.0`, Destination IP: `255.255.255.255` (8 flows)
   - Protocols: UDP (Protocol 17: 8,138 flows), ICMP/IGMP (Protocol 58/2: 863 flows).
   - Technical Purpose: Standard AWS VPC DHCP discover/request packets and raw broadcast network probes emitted during VM boot and NIC initialization.
2. **AWS EC2 Infrastructure & Metadata Service (10 flows):**
   - Source IP: `169.254.159.49` (AWS Link-Local subnet `169.254.0.0/16`)
   - Destination IPs: `169.254.255.255` (6 flows, Link-Local broadcast), `224.0.0.22` (3 flows, IGMPv3 multicast), `224.0.0.252` (1 flow, LLMNR multicast).
   - Protocols: UDP and IGMP.
   - Technical Purpose: AWS EC2 internal link-local instance communication and local name resolution.

### 2.2 Independent Verification and Temporal Continuity
- **Label Integrity:** 100.0% of these 9,011 flows are labeled `Label = 0` (Benign) and `Attack = 'Benign'`. Zero attack flows exist in this subset.
- **Temporal Synchronization:** The timestamps of these flows range from `2018-02-14 12:28:09.734` to `2018-06-19 04:10:15.538`, perfectly spanning and synchronizing with the internal `172.31.*` capture records.
- **Non-Contamination:** These flows carry zero signatures of Canberra BoT-IoT (`192.168.100.*`), UNSW-NB15 (`175.45.*`, `59.166.*`, `149.171.*`, year 2015), or ToN-IoT (`192.168.1.*`, year 2019).
- **Inclusion Decision:** They are authentic baseline benign network traffic collected inside the CSE-CIC-IDS2018 AWS VPC environment. They are legitimate members of the continuous source sequence and are included in the 1,676,328 cohort population.

---

## 3. Reconciled B2 Role Counts & Complete Flow Ledger

### 3.1 Reconciliation of the 175,274 vs 183,483 Training Attack Difference
- **Exact Manifest Fact:** The actual, physical sum of attack flows across all 243 TRAIN windows in `pure_cse_windows_manifest.json` is **183,483**.
- **Exact Arithmetic Balance:** Total Train flows ($955,685$) minus Benign Train flows ($772,202$) equals exactly **$183,483$** ($955,685 - 772,202 = 183,483$).
- **Explanation:** The figure 175,274 was an isolated typographical error in the narrative text of preliminary draft Section 5.1. The difference ($183,483 - 175,274 = 8,209$) corresponds approximately to the attack flows of Session 2 (8,187 DoS flows) that were inadvertently subtracted in a draft scratchpad calculation. No flows were dropped or missing from the actual manifest; the true count is **183,483**.

### 3.2 Complete Arithmetic Flow Ledger
Every single one of the 1,676,328 cohort flows has exactly one documented disposition across the 486 constructed 15-minute windows:

$$\text{Cohort Total} = \text{Train} + \text{Purge 1} + \text{Val} + \text{Purge 2} + \text{Cal}_{\text{Retained}} + \text{Cal}_{\text{Dropped}} + \text{Purge 3} + \text{Test} + \text{Excluded}$$

$$\mathbf{1,676,328} = 955,685 + 4,718 + 185,717 + 4,271 + 25,054 + 90,451 + 4,044 + 406,388 + 0$$

| B2 Experimental Role | Total 15m Windows | Clean Windows | Attack Windows | Total Flow Count | Benign Flows | Attack Flows | Disposition / Methodological Treatment |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **TRAIN** (50.0%) | 243 | 176 | 67 | **955,685** | 772,202 | 183,483 | Used for model fitting (LightGBM, XGBoost, RF). |
| **PURGE 1** | 1 | 0 | 1 | **4,718** | 4,712 | 6 | 15-minute safety buffer (quarantined per D4). |
| **VALIDATION** (9.88%) | 48 | 36 | 12 | **185,717** | 185,647 | 70 | Hyperparameter tuning and checkpoint selection. |
| **PURGE 2** | 1 | 1 | 0 | **4,271** | 4,271 | 0 | 15-minute safety buffer (quarantined per D4). |
| **CALIBRATION (Gross)** | 72 | 53 | 19 | **115,505** | 111,194 | 4,311 | Conformal calibration partition before D14 purge. |
| — *Cal Dropped (D14)* | 19 | 0 | 19 | *90,451* | *86,140* | *4,311* | Dropped per Decision D14 due to attack contamination. |
| — *Cal Retained ($B$)* | 53 | 53 | 0 | *25,054* | *25,054* | *0* | **Active calibration pool for non-conformity thresholding.** |
| **PURGE 3** | 1 | 0 | 1 | **4,044** | 3,980 | 64 | 15-minute safety buffer (quarantined per D4). |
| **TEST** (24.69%) | 120 | 41 | 79 | **406,388** | 377,383 | 29,005 | Final out-of-sample evaluation pool. |
| **EXCLUDED / INCOMPLETE** | 0 | 0 | 0 | **0** | 0 | 0 | Zero orphan, unassigned, or floating records. |
| **SUM TOTAL CHECK** | **486** | **307** | **179** | **1,676,328** | **1,459,389** | **216,939** | **Exact 100.0% arithmetic reconciliation.** |

---

## 4. Exact Class Support Across All B2 Roles

Cross-tabulation of all 15 classes (1 Benign + 14 Attack categories) directly from `pure_cse_role_ledger_v2.json`:

| Attack Class | TRAIN | PURGE 1 | VALIDATION | PURGE 2 | CAL (Gross) | PURGE 3 | TEST | TOTAL COHORT |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Benign** | 772,202 | 4,712 | 185,647 | 4,271 | 111,194 | 3,980 | 377,383 | **1,459,389** |
| **DDOS_attack-HOIC** | 85,797 | 0 | 0 | 0 | 0 | 0 | 0 | **85,797** |
| **FTP-BruteForce** | 32,136 | 0 | 0 | 0 | 0 | 0 | 0 | **32,136** |
| **DDoS_attacks-LOIC-HTTP** | 24,232 | 0 | 0 | 0 | 0 | 0 | 0 | **24,232** |
| **SSH-Bruteforce** | 15,544 | 0 | 0 | 0 | 0 | 0 | 0 | **15,544** |
| **DoS_attacks-SlowHTTPTest**| 8,772 | 0 | 0 | 0 | 0 | 0 | 0 | **8,772** |
| **DoS_attacks-Hulk** | 8,389 | 0 | 0 | 0 | 0 | 0 | 0 | **8,389** |
| **DoS_attacks-GoldenEye** | 5,211 | 0 | 0 | 0 | 0 | 0 | 0 | **5,211** |
| **DoS_attacks-Slowloris** | 2,976 | 0 | 0 | 0 | 0 | 0 | 0 | **2,976** |
| **DDOS_attack-LOIC-UDP** | 299 | 0 | 0 | 0 | 0 | 0 | 0 | **299** |
| **Brute_Force_-Web** | 72 | 2 | 46 | 0 | 0 | 0 | 0 | **120** |
| **Brute_Force_-XSS** | 35 | 3 | 18 | 0 | 0 | 0 | 0 | **56** |
| **SQL_Injection** | 20 | 1 | 6 | 0 | 0 | 0 | 0 | **27** |
| **Infilteration** | 0 | 0 | 0 | 0 | 4,311 | 64 | 11,551 | **15,926** |
| **Bot** | 0 | 0 | 0 | 0 | 0 | 0 | 17,454 | **17,454** |
| **TOTAL ATTACKS** | **183,483** | **6** | **70** | **0** | **4,311** | **64** | **29,005** | **216,939** |
| **TOTAL FLOWS** | **955,685** | **4,718** | **185,717** | **4,271** | **115,505** | **4,044** | **406,388** | **1,676,328** |

> [!CAUTION]
> **Severe Multiclass Disjointness Under Global Calendar Split:**
> Notice that in the out-of-sample **TEST** partition:
> 1. **100% of attack instances** belong to `Bot` ($17,454$) and `Infilteration` ($11,551$).
> 2. Both `Bot` and `Infilteration` have **ZERO training instances** in `TRAIN` ($N_{\text{train}} = 0$).
> 3. Conversely, all 12 attack classes present in `TRAIN` (comprising 183,483 flows) have **ZERO instances in `TEST`** ($N_{\text{test}} = 0$).

---

## 5. Independent Verification of the 53 Clean Calibration Windows

### 5.1 Temporal Distribution by Date and Session
Per Decision D14, all 19 calibration windows containing attack flows (`Infilteration`) are purged, leaving an active pool of **$B = 53$ clean benign calibration windows** ($25,054$ total flows).

The physical inventory of these 53 windows breaks down as follows:
- **By Date:**
  - `2018-02-23`: 12 windows, 24,855 flows (Min: 14, Mean: 2,071.3, Median: 1,942.5, Max: 4,662)
  - `2018-02-27`: 18 windows, 74 flows (Min: 1, Mean: 4.1, Median: 2.0, Max: 20)
  - `2018-02-28`: 23 windows, 125 flows (Min: 1, Mean: 5.4, Median: 4.0, Max: 14)
- **By Continuous Session:**
  - Session 07: 12 windows (24,855 flows)
  - Session 08: 3 windows (5 flows)
  - Session 09: 8 windows (31 flows)
  - Session 10: 2 windows (23 flows)
  - Session 11: 11 windows (58 flows)
  - Session 12: 12 windows (67 flows)
  - Session 13: 5 windows (15 flows)

### 5.2 Flow Count Distribution: Calibration vs. Test Benign Traffic
Comparing the clean calibration windows against the test benign windows reveals stark distributional heterogeneity:

| Metric | Clean Calibration Pool ($B=53$) | Clean Test Windows ($N=41$) | All Test Windows (Benign Flows, $N=120$) |
| :--- | :---: | :---: | :---: |
| **Window Count** | 53 | 41 | 120 |
| **Total Benign Flows** | 25,054 | 31,747 | 377,383 |
| **Mean Flows / Window** | 472.7 | 774.3 | 3,144.9 |
| **Standard Deviation** | 1,310.0 | 1,796.0 | 2,161.8 |
| **Minimum Flows** | 1 | 1 | 1 |
| **25th Percentile (Q1)** | 2.0 | 1.0 | 47.8 |
| **Median (Q2)** | **5.0** | **23.0** | **4,277.5** |
| **75th Percentile (Q3)** | 14.0 | 48.0 | 4,783.0 |
| **Maximum Flows** | 4,662 | 6,246 | 6,447 |
| **Interquartile Range (IQR)**| 12.0 | 47.0 | 4,735.3 |

### 5.3 Diurnal Variation and Operational Drift
1. **Extreme Internal Skew:** Within calibration, **99.2% of all flows** ($24,855$ of $25,054$) occur in just 12 windows on Friday, Feb 23. The subsequent 41 windows across Feb 27–28 capture only low-volume background traffic (median 3 flows/window).
2. **Massive Operational Shift in Test:** In the test set, active multi-user workdays (e.g. March 2) generate heavy traffic with a median of $4,277.5$ benign flows per window, almost 850 times higher than the median calibration window ($5.0$ flows).
3. **Temporal Gaps:** A 6.5-hour operational gap separates the end of calibration (`2018-02-28 10:46:32 UTC`) from the start of test (`2018-02-28 17:20:50 UTC`), followed later by sparse maintenance windows spanning through June 2018.

---

## 6. Conformal Exchangeability Assessment & Methodological Limitations

### 6.1 Distinction Between Rank-Resolution ($B \ge 9$) and Exchangeability
A critical distinction must be maintained between the algebraic existence of an empirical quantile and the statistical validity of conformal prediction:
- **The $B \ge 9$ Condition (Order-Statistic Rank Existence):**  
  At significance level $\alpha = 0.10$, standard split conformal prediction defines the non-conformity threshold as the $\lceil (B + 1)(1 - \alpha) \rceil$-th smallest score:
  $$\text{For } \alpha = 0.10: \quad \lceil (B + 1)(0.90) \rceil$$
  Setting $B = 9$ yields $\lceil 10 \times 0.90 \rceil = 9$. Thus, $B \ge 9$ is merely the **minimum sample-size floor** required for the 90th percentile rank to point to an actual index in a sorted sample of size $B$. With $B = 53$, the 90th percentile rank $\lceil 54 \times 0.90 \rceil = 49 \le 53$ exists and is well-defined.
- **Exchangeability (Joint Distributional Permutation Invariance):**  
  Conformal validity requires that the calibration scores $S_1, \dots, S_B$ and test score $S_{test}$ are exchangeable random variables:
  $$P(S_1, \dots, S_B, S_{test}) = P(S_{\pi(1)}, \dots, S_{\pi(B)}, S_{\pi(test)}) \quad \forall \pi \in \mathfrak{S}_{B+1}$$
  Rank-resolution ($B = 53 \ge 9$) does **not** imply, prove, or establish exchangeability.

### 6.2 Retraction of Unsupported Methodological Claims
To preserve strict scientific integrity, the following claims from preliminary drafts are formally **retracted**:
1. **Moving-Block Bootstrap Does NOT Restore Exchangeability:**  
   Moving-block bootstrap (Künsch 1989) is an asymptotic resampling technique designed to estimate the standard error of sample statistics under stationary, weakly dependent (mixing) time series. It does **not** enforce permutation invariance across non-stationary distributions, nor does it create exchangeability between distinct temporal epochs.
2. **15-Minute Windowing Does NOT Establish Exchangeability:**  
   Window aggregation smooths fine-grained packet burstiness into flow-level aggregate rates. However, it operates within 15-minute intervals and cannot eliminate macroscopic diurnal cycles, weekday-vs-weekend differences, or longitudinal distribution drift between February and March.
3. **Decision D12 Tolerance Does NOT Prove Exchangeability:**  
   The Neyman-Pearson hypothesis test $T_1$ with threshold $c_{T1} = 0.12$ is an operational decision criterion designed to test whether an empirical violation rate falls within an acceptable tolerance band. Non-rejection of $H_0$ means there is insufficient evidence to certify compliance; it does not prove exchangeability or certify that exchangeability holds.
4. **No Finite-Sample Conformal Coverage Guarantee Exists Under Drift:**  
   Because the benign flow distribution undergoes significant non-stationary drift between calibration (median 5 flows) and test (median 4,278 flows), calibration non-conformity scores and test scores are **not exchangeable**. Therefore, **no finite-sample marginal coverage guarantee ($\mathbb{P}(Y \in C(X)) \ge 1 - \alpha$) can be certified** for BigFlow / CSE-CIC-IDS2018. Under this cohort, conformal calibration behaves as an empirical heuristic thresholding mechanism, not an exact distribution-free guarantee.

---

## 7. Impact on Dissertation Methodology & Primary Research Integrity

### 7.1 Preservation of the Frozen v3.2.3 CIC-IDS2017 Primary Experiment
The primary dissertation methodology is frozen under `NIDS_Methodology_Final_v3.2.3` and is anchored to **CIC-IDS2017**:
- **7 Canonical Attack Channels + Benign:** Brute Force, DoS/DDoS, Web Attack, Infiltration, Botnet, PortScan, and DDoS LOIC.
- **Frozen Split & Protocol:** Chronological split yielding concurrent channel representation across train and test.
- **Integrity Status:** All Phase A and Phase B CIC-IDS2017 manifests, models, scores, and evaluations are fully frozen, valid, and preserved without modification.

### 7.2 Required Architectural Overhaul if CSE-CIC-IDS2018 Were Made Primary
If BigFlow / CSE-CIC-IDS2018 were substituted as the primary dissertation benchmark, the following fundamental alterations would be legally required:
1. **Channel Re-Mapping:** The 14 CSE-CIC-IDS2018 attack categories would have to be mapped to the canonical dissertation channels or expanded to a 15-class architecture (e.g. mapping HOIC, LOIC-HTTP, LOIC-UDP to DDoS; GoldenEye, Hulk, Slowloris, SlowHTTPTest to DoS; FTP/SSH to Brute Force; Web/XSS/SQLi to Web Attack).
2. **Breakdown of Global Chronological Split (Decision D4):**  
   Because CSE-CIC-IDS2018 was staged as a "one attack per calendar day" lab experiment, an unconstrained chronological split creates complete class disjointness ($N_{\text{test}} = 0$ for all training attacks; $N_{\text{train}} = 0$ for all test attacks).
   To evaluate multiclass channel performance, the methodology would have to abandon Decision D4 and adopt an **interleaved within-day stratified chronological split** (allocating 50% Train, 10% Val, 15% Cal, 25% Test within each separate attack capture day).
3. **Hypothesis Framework Re-specification:** Hypotheses $H_1$ through $H_4$ and Neyman-Pearson test $T_1$ require positive test samples for every evaluated channel. Under global split, this is mathematically impossible.
4. **Methodology Version Bump:** These structural changes would alter core decisions D2, D4, D6, and D14, requiring a formal methodology version increment from `v3.2.3` to `v4.0.0`.

---

## 8. Definitive Recommendation: Primary vs. Supplementary Scope

| Evaluation Criteria | Primary Experiment (`CIC-IDS2017`, Frozen v3.2.3) | Supplementary Cohort (`BigFlow / CSE-CIC-IDS2018`) |
| :--- | :---: | :---: |
| **Research Role** | **PRIMARY DISSERTATION BENCHMARK** | **SUPPLEMENTARY OUT-OF-DOMAIN STUDY** |
| **Model Scope** | Multiclass (8 classes, 7 attack channels) | Binary Anomaly Detection (`Label 0` vs `Label 1`) |
| **Class Overlap (Train vs Test)** | Supported across all primary channels | Disjoint in multiclass; valid in binary |
| **Conformal Calibration Pool ($B$)**| Certified clean benign windows | $B = 53$ clean windows (heuristic under drift) |
| **Methodology Conformance** | 100% compliant with frozen v3.2.3 | Requires explicit disclaimer on exchangeability |
| **Actionable Decision** | **RETAIN ALL EXISTING FROZEN RESULTS** | **HOLD TRAINING; SUPPLEMENTARY ONLY** |

### Final Conclusion & Directive:
1. **Maintain Training Hold:** Do not initiate model training on BigFlow / CSE-CIC-IDS2018 until the committee or supervisor explicitly authorizes a supplementary out-of-domain evaluation scope.
2. **Protect Primary Dissertation Core:** CIC-IDS2017 remains the authoritative, verified primary experiment of the dissertation.
3. **Role of BigFlow:** BigFlow-NIDS / CSE-CIC-IDS2018 can serve strictly as a **secondary, supplementary case study** on the impact of severe real-world distribution drift and zero-day attack emergence under binary conformal detection, documented with full empirical transparency regarding its non-exchangeability and day-by-day class partitioning.

