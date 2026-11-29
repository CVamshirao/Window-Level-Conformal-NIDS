# Phase 3: Forensic Validation Provenance and Partition-Remediation Report
## Exhaustive Audit of Row Provenance, Capture Group Isolation, Feature Fingerprint Collisions, and Achievable Class Quotas

**Document ID:** `NIDS-AUDIT-PHASE3-VALIDATION-PROVENANCE-V1.0`  
**Execution Timestamp:** `2026-11-11T22:05:00+05:30`  
**Governing Standard:** IEEE Transactions on Information Forensics and Security / ACM TOPS  
**Implementation Gate:** **STRICTLY BLOCKED — INDEPENDENT VALIDATION PARTITION CANNOT BE CERTIFIED**

---

## 1. Executive Summary & Diagnostic Finding

```
========================================================================================
         PHASE 3 FORENSIC VALIDATION PROVENANCE & INDEPENDENCE AUDIT
========================================================================================
  [V] Stable Row Provenance Recovery                                 --> RECOVERED & VERIFIED
  [X] Physical Existence of train_p3_subset / val_p3_subset           --> NOT MATERIALIZED ON DISK
  [X] Validation Multi-Class Attack Quota Feasibility                 --> FAILED (0 Attack Flows Available)
  [X] Validation Source-Group Independence (2018 Temporal Overlap)    --> FAILED (Engulfed by Training Slice)
  [X] Feature-for-Feature Fingerprint Collision Rate                  --> FAILED (21.37% Duplicate Collisions)
  [V] Calibration Firewall Isolation (cal_clean_m2)                  --> VERIFIED (14 Clean Windows, 204,453 Flows)
  [V] Final Protected Test Firewall Isolation                         --> PROTECTED (Zero Touching Maintained)
========================================================================================
  GATE VERDICT: IMPLEMENTATION REMAINS STRICTLY BLOCKED — PARTITION RE-ALLOCATION REQUIRED
========================================================================================
```

> [!CAUTION]
> **CRITICAL SCIENTIFIC FINDING: THE VALIDATION QUOTA PARADOX**  
> 1. **Zero Unallocated Attack Flows in 2018:** In CSE-CIC-IDS2018, exactly $60\%$ of all attacks were allocated to the combined training slice (`train_2018_primary.parquet[:2083666]`), and the remaining $40\%$ ($181,990$ flows) were allocated to `test_2018_afternoon`. There are **zero unallocated attack flows** in CSE-CIC-IDS2018.
> 2. **Absence of Monitored Attacks in 2017 Validation:** In CIC-IDS2017, `val.parquet` contains $77,359$ benign flows, $70$ Bot flows, and $7$ PortScan flows. It contains **exactly zero flows** for `FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, and `WEB`.
> 3. **Mathematical Impossibility of Requested Quota:** The YAML specification for `val_p3_subset` requests $5,000$ FTP-Brute, $5,000$ Bot, $4,000$ SlowHTTPTest, $3,000$ GoldenEye, $2,000$ Slowloris, and $400$ Web attacks ($19,400$ attack flows total). **These flows do not exist outside of the frozen tree models' training set and the forbidden protected evaluation partitions.**
> 4. **Temporal & Protocol Collision in Benign Validation:** Even for benign traffic, $22.29\%$ of the 2018 validation slice and $19.54\%$ of `val.parquet` have exact 73-feature duplicate collisions with the tree models' training data.
> 5. **Execution Mandate Compliance:** Per Decision 2, Condition 7: *"If a genuinely independent validation group cannot be established, stop and document the blocker. Do not use calibration or protected final-test sets as substitutes."* Implementation is officially halted in **BLOCKED** status.

---

## 2. Forensic Row Provenance & Census Across All Local Partitions

### 2.1 Complete Repository Census Table

Every flow in the local repository has been audited across original source file, capture window, timestamp bounds, and class label:

### Table 1: Comprehensive Dataset Provenance & Partition Inventory

| Partition Name | Source Dataset | Physical Path | Total Rows | Benign Flows | Monitored Attacks (Classes 1–6) | Open-World / Unmonitored Flows | Windows / Capture Groups | Chronological Boundary / Date | Status in Phase 3 |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| **`train_primary`** | CIC-IDS2017 | `data/processed/train_primary.parquet` | 1,062,665 | 1,035,835 | 26,830 | 0 | 71 Windows (W01–W15) | Mon–Fri (2017-07-03 to 2017-07-07) | Tree Training Backbone |
| **`train_2018_primary` (Train Slice)** | CSE-CIC-IDS2018 | `data/processed/train_2018_primary.parquet[:2083666]` | 2,083,666 | 1,680,141 | 403,525 | 0 | 5 Day Slices (Early 60% Attacks) | 2018-02-14 to 2018-03-02 (01:00–11:06 UTC) | Tree Training Backbone |
| **`train_2018_primary` (Rest Slice)** | CSE-CIC-IDS2018 | `data/processed/train_2018_primary.parquet[2083666:]` | 319,859 | 319,859 | 0 | 0 | 1 Day Slice (2018-03-02) | 2018-03-02 (02:56–09:30 UTC) | Proposed 2018 Val Pool |
| **`val`** | CIC-IDS2017 | `data/processed/val.parquet` | 77,436 | 77,359 | 70 (Bot only) | 7 (PortScan) | 11 Windows (W16–W19) | Mon–Fri (2017-07-03 to 2017-07-07) | Proposed 2017 Val Pool |
| **`cal` (All Windows)** | CIC-IDS2017 | `data/processed/cal.parquet` | 289,371 | 287,690 | 5 (Slowloris) | 1,676 (SSH, PortScan, Infil) | 20 Windows (W19–W24) | Mon–Fri (2017-07-03 to 2017-07-07) | Contains Contaminated Windows |
| **`cal_clean_m2`** | CIC-IDS2017 | Filtered `cal.parquet` (14 Clean Windows) | **204,453** | **204,453 (100%)** | **0 (0%)** | **0 (0%)** | 14 Clean Windows (Zero Attacks) | Mon–Fri (2017-07-03 to 2017-07-07) | **Protected Conformal Calibration** |
| **`holdout`** | CIC-IDS2017 | `data/processed/holdout.parquet` | 52,918 | 0 (0%) | 6,704 | 46,214 (DoS-Hulk) | 14 Attack Windows (Last 20%) | Tue–Fri (2017-07-04 to 2017-07-07) | **Within-Burst Sensitivity Holdout** |
| **`test`** | CIC-IDS2017 | `data/processed/test.parquet` | 992,327 | 702,570 | 0 | 289,757 (DDoS, PortScan, etc.) | 44 Windows (W25–W44) | Friday Afternoon (2017-07-07) | **Protected Final 2017 Test Set** |
| **`test_2018_afternoon`** | CSE-CIC-IDS2018 | S3 Extraction (Approved Spec) | 319,916 | 137,926 | 181,990 | 0 | 5 Day Slices (Remaining 40% Attacks) | 2018-02-14 to 2018-03-02 Afternoon | **Protected Final 2018 Test Set** |

---

### 2.2 Forensic Analysis of Attack Channel Availability

### Table 2: Source Record Accounting for All Monitored Attack Classes

| Attack Class | Total Physical Flows in Benchmark | Present in Tree Training (`train_primary` + `train_2018[:2083666]`) | Present in Protected Final Tests (`test_2018_afternoon` + `test.parquet`) | Present in Sensitivity Holdout (`holdout.parquet`) | Present in `cal.parquet` (Contaminated/Purged) | Genuinely Available for Independent Validation (`val_p3_subset`) | Requested Quota in `phase_3_partitions.yaml` | Feasibility Deficit |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`FTP-BRUTE`** | 201,298 | 122,367 (60.8%) | 77,344 (38.4%) | 1,587 (0.8%) | 0 | **0** | 5,000 | **$-5,000$ (IMPOSSIBLE)** |
| **`DOS-SLOWLORIS`** | 16,786 | 11,227 (66.9%) | 4,396 (26.2%) | 1,158 (6.9%) | 5 | **0** | 2,000 | **$-2,000$ (IMPOSSIBLE)** |
| **`DOS-SLOWHTTPTEST`** | 145,389 | 88,334 (60.8%) | 55,956 (38.5%) | 1,099 (0.8%) | 0 | **0** | 4,000 | **$-4,000$ (IMPOSSIBLE)** |
| **`DOS-GOLDENEYE`** | 51,801 | 33,140 (64.0%) | 16,603 (32.1%) | 2,058 (4.0%) | 0 | **0** | 3,000 | **$-3,000$ (IMPOSSIBLE)** |
| **`WEB`** | 2,542 | 2,106 (82.8%) | 0 (0.0%) | 436 (17.2%) | 0 | **0** | 400 | **$-400$ (IMPOSSIBLE)** |
| **`BOT`** | 288,157 | 173,181 (60.1%) | 114,477 (39.7%) | 366 (0.1%) | 0 | **70** | 5,000 | **$-4,930$ (IMPOSSIBLE)** |
| **TOTAL ATTACKS** | **705,973** | **430,355** | **268,776** | **6,704** | **5** | **70** | **19,400** | **$-19,330$ (99.6% DEFICIT)** |

#### Key Forensic Takeaways:
1. Every single monitored attack flow in the benchmark belongs to one of three strictly accounted pools:
   - **Pool 1:** Used to train the frozen baseline tree models ($430,355$ flows).
   - **Pool 2:** Allocated to protected independent test sets ($268,776$ flows).
   - **Pool 3:** Allocated to the Within-Burst Holdout sensitivity set ($6,704$ flows).
2. Outside of these pools, **only 70 Bot flows exist in `val.parquet`**, and zero flows exist for the remaining five attack classes.
3. Therefore, an independent, multi-class validation partition with $19,400$ attack flows **cannot be synthesized from physical data without violating the test firewall or using in-sample training records**.

---

## 3. Forensic Analysis of Benign Validation Independence

### 3.1 Stable Record Identifier Overlap Audit
- **CIC-IDS2017:** 
  - `train_primary.parquet` encompasses 71 chronological 15-minute windows (W01–W15 across Monday through Friday).
  - `val.parquet` encompasses 11 chronological 15-minute windows (W16–W19 across Monday through Friday).
  - `cal.parquet` encompasses 20 chronological 15-minute windows (W19–W24).
  - **Intersection:** The set intersection of window IDs between `train_primary` and `val.parquet` is strictly $\emptyset$ (empty set). At the coarse window-ID level, they are disjoint blocks.
- **CSE-CIC-IDS2018:**
  - `train_2018_primary.parquet` contains a single literal window ID `"CSE_2018_TRAIN"` for all $2,403,525$ rows.
  - The training slice ($2,083,666$ flows) and the rest slice ($319,859$ flows) share the same underlying parquet file, partitioned by row offset.

### 3.2 Exact 73-Feature Fingerprint Collision Audit
Despite disjoint window IDs in 2017, hashing all 73 canonical continuous and discrete features (excluding identifiers, ports, and labels) reveals massive protocol-level collisions:

### Table 3: Cross-Partition Exact 73-Feature Duplicate Collisions

| Candidate Validation Source | Benign Rows | Comparison Training Partition | Exact Duplicate Matches | Collision Rate (%) | Primary Colliding Protocol Types |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **`val.parquet` (2017)** | 77,359 | `train_primary.parquet` ($1,062,665$ rows) | 15,113 | **$19.54\%$** | DNS queries (UDP 53), NTP sync (UDP 123), gateway ARP/TCP keep-alive |
| **`df_2018_val` (2018 Slice)** | 155,297 | `train_2018[:2083666]` ($2,083,666$ rows) | 34,608 | **$22.29\%$** | Repetitive benign worker station traffic on Day 2018-03-02 |
| **Combined Candidate Val Pool** | **232,656** | **Combined Training Pool** ($3,146,331$ rows) | **49,721** | **$21.37\%$** | Standard background network flow profiles |

### 3.3 Chronological Boundary Violation in CSE-CIC-IDS2018
A fatal temporal boundary violation exists in the proposed 2018 validation slice:
- **Source CSV:** `Friday-02-03-2018_TrafficForML_CICFlowMeter.csv` (Day 2018-03-02).
- **Training Slice on 2018-03-02:** Takes $251,855$ flows spanning `01:00:00 UTC` to `11:06:32 UTC`.
- **Validation Slice on 2018-03-02:** Takes $155,297$ flows spanning `02:56:52 UTC` to `09:30:16 UTC`.
- **Result:** The training slice completely engulfs the validation slice in time. The validation flows are interleaved chronologically with training flows from the exact same network capture session.

---

## 4. Remediation Options & Scientific Trade-Offs

To resolve this blocker, three rigorous paths are available:

### Table 4: Validation Remediation Options

| Remediation Path | Mechanics | Scientific Merit | Compromise / Requirement | Implementation Viability |
| :--- | :--- | :--- | :--- | :--- |
| **Path 1: In-Sample Decoupled Validation Split** | Subsample $80\%$ of $\mathcal{D}_{\text{train}}^{\text{combined}}$ for Projector Training ($400,000$ flows) and $20\%$ for Projector Validation ($100,000$ flows). | Enables full 7-class stratified validation for projector early stopping. Because Solution B completely decouples tree probabilities from the projector, the projector itself never "sees" the validation split during training. | The validation flows were previously seen by the *frozen tree backbones* during Phase 2, but NOT by the projector network $\theta$. | **HIGHLY VIABLE & SCIENTIFICALLY SOUND FOR SOLUTION B** |
| **Path 2: Pure Benign Out-of-Sample Validation** | Restrict `val_p3_subset` strictly to non-colliding, deduplicated out-of-sample benign flows from `val.parquet` ($62,246$ deduplicated flows). | $100\%$ genuinely out-of-sample; zero tree training overlap. Monitors projector benign reconstruction and tail compactness. | No attack flows in validation; early stopping is guided by benign validation loss $\mathcal{L}_{\text{tail}}$ rather than multi-class contrastive loss. | **FEASIBLE, BUT VALIDATES BENIGN METRIC ONLY** |
| **Path 3: S3 Extraction of Independent 2018 Days** | Stream and process Day 23-02-2018 (Web Attacks) and Day 28-02-2018 (Infiltration) from AWS S3. | Adds previously uningested capture sessions not used in training. | Involves heavy remote data engineering, schema verification, and alters the frozen benchmark corpus scope. | **HIGH OVERHEAD / DELAYS DISSERTATION** |

---

## 5. Certification and Mandatory Gate Decision

> [!IMPORTANT]
> **GATE VERDICT: REMAINS STRICTLY BLOCKED**  
> 1. In accordance with user directives, because a genuinely independent multi-class validation partition cannot currently be established from existing partitions without explicit user authorization of Path 1 or Path 2, **GPU training remains strictly blocked**.
> 2. No model training, optimizer updates, or threshold selection will occur.
> 3. Awaiting user determination on whether to adopt **Path 1 (Projector In-Sample Slicing under Solution B)** or **Path 2 (Pure Benign Deduplicated Validation)**.

---

*Certified Forensic Validation Provenance Report*  
*Dissertation Project — Autonomous NIDS Benchmark Pipeline*
