# NIDS Phase A — Final Cross-Table & Source-Code Consistency Audit Report

**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Authoritative Documents:**
1. `NIDS_Methodology_Final_v3.2.3.pdf`
2. `NIDS_v3.2.3_Final_Clarification_Erratum.pdf` (Erratum items E1–E8 strictly applied)
3. `NIDS_v3.2.3_Change_Log.pdf`

**Audit Execution Date:** 2026-11-01  
**Status:** **VERIFIED WITH CORRECTIONS — PHASE B GATE STRICTLY ENFORCED (LOCKED)**

---

## 1. Executive Summary & Purpose

This audit resolves all internal cross-table contradictions identified in previous Phase A working reports. Every metric, window boundary, attack flow, and calibration unit has been recomputed directly from the 8 raw CIC-IDS2017 CSV files, actual row identities, and the B2 split engine. Unsupported assumptions regarding external literature benchmarks have been removed and replaced with verified empirical evidence from the repository.

---

## 2. Reconcile the Exact 72,994-Flow Difference

### 2.1 Cross-Table Reconciliation

The historical Phase A valid-flow counts recorded in `phase_A_summary.md` (lines 76–86) were:
- Monday: 493,595
- Tuesday: 431,691
- Wednesday: 670,411
- Thursday Morning: 170,366
- Thursday Afternoon: 288,574
- Friday Morning: 190,911
- Friday PortScan: 286,456
- Friday DDoS: 225,745

These sum to **2,757,749**. In that earlier table, the column footer displayed **2,830,743** (the raw non-null total) while the individual entries summed to 2,757,749, creating an internal discrepancy of exactly **72,994 flows** ($2,830,743 - 2,757,749 = 72,994$).

| CSV Filename | Raw Lines on Disk | Trailing Null Lines | Raw Non-Null Flows (v3.2.3) | Earlier Phase A Report Count | Exact Difference | Source Rows & Preprocessing Rule Causing Difference | Status Under Frozen Methodology v3.2.3 | Final Authoritative Count |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :---: |
| `Monday-WorkingHours.pcap_ISCX.csv` | 529,918 | 0 | 529,918 | 493,595 | 36,323 | 36,323 rows dropped by legacy feature-level deduplication (6.85% duplicate rate in `phase_A_summary.md`). | **Erroneous in v3.2.3:** Section 3.4 mandates preserving all chronological flows; only exact byte-level duplicates (34 rows) are dropped. | **529,918** (raw) / **529,884** (dedup) |
| `Tuesday-WorkingHours.pcap_ISCX.csv` | 445,909 | 0 | 445,909 | 431,691 | 14,218 | 14,218 rows dropped by legacy feature-level deduplication (3.19% duplicate rate). | **Erroneous in v3.2.3:** Flows must be retained to preserve temporal arrival physics; only exact byte-level duplicates (4 rows) dropped. | **445,909** (raw) / **445,905** (dedup) |
| `Wednesday-workingHours.pcap_ISCX.csv` | 692,703 | 0 | 692,703 | 670,411 | 22,292 | 22,292 rows dropped by legacy feature-level deduplication (3.22% duplicate rate). | **Erroneous in v3.2.3:** Flows must be retained; only exact byte-level duplicates (17 rows) dropped. | **692,703** (raw) / **692,686** (dedup) |
| `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv` | 458,968 | 288,602 | 170,366 | 170,366 | 0 | 288,602 trailing empty comma lines trimmed; 0 feature duplicates removed. | **Required & Correct:** Trimming empty padding is mandatory. | **170,366** (raw) / **170,365** (dedup) |
| `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv` | 288,602 | 0 | 288,602 | 288,574 | 28 | 28 rows dropped by legacy feature-level deduplication (0.01% duplicate rate). | **Erroneous in v3.2.3:** Retained; only exact byte-level duplicates (142 rows) dropped. | **288,602** (raw) / **288,460** (dedup) |
| `Friday-WorkingHours-Morning.pcap_ISCX.csv` | 191,033 | 0 | 191,033 | 190,911 | 122 | 122 rows dropped due to `Flow Packets/s = Infinity` and duplicate filtering. | **Erroneous in v3.2.3:** Infinite values must be imputed with training medians, not dropped; only exact byte-level duplicates (2 rows) dropped. | **191,033** (raw) / **191,031** (dedup) |
| `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv` | 286,467 | 0 | 286,467 | 286,456 | 11 | 11 rows dropped by legacy feature-level deduplication. | **Erroneous in v3.2.3:** Retained; only exact byte-level duplicates (1 row) dropped. | **286,467** (raw) / **286,466** (dedup) |
| `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv` | 225,745 | 0 | 225,745 | 225,745 | 0 | No legacy exclusions; exact match across all reports. | **Required & Correct:** Fully verified. | **225,745** (raw) / **225,743** (dedup) |
| **Total Corpus** | **3,119,345** | **288,602** | **2,830,743** | **2,757,749** | **72,994** | **Sum of exact historical exclusions** | **v3.2.3 Standard Enforced** | **2,830,743** (raw valid) / **2,830,540** (exact dedup) |

---

## 3. Authoritative Attack-Channel Allocation Under Protocol B2

### 3.1 B2 Partition Mapping & Treatment

Under Protocol B2, within-burst holdout is **nested inside the training partition** (the last 20% of training flows for each supported channel). Holdout flows are never counted as an extra disjoint partition.

| Attack Label | Raw Total Flows | Train (`TRAIN`) | Effective Train (80%) | Within-Burst Holdout (20%) | Validation (`VAL`) | Calibration (`CAL`) | Test (`TEST`) | Purge (`PURGE`) | Incomplete | Total Reconciled |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Bot** | 1,966 | 1,833 | 1,467 | 366 | 70 | 0 | 0 | 63 | 0 | **1,966** |
| **DDoS** | 128,027 | 0 | 0 | 0 | 0 | 0 | 128,027 | 0 | 0 | **128,027** |
| **DoS GoldenEye** | 10,293 | 10,293 | 8,235 | 2,058 | 0 | 0 | 0 | 0 | 0 | **10,293** |
| **DoS Hulk** | 231,073 | 231,073 | 184,859 | 46,214 | 0 | 0 | 0 | 0 | 0 | **231,073** |
| **DoS Slowhttptest** | 5,499 | 5,499 | 4,400 | 1,099 | 0 | 0 | 0 | 0 | 0 | **5,499** |
| **DoS slowloris** | 5,796 | 5,791 | 4,633 | 1,158 | 0 | 5 | 0 | 0 | 0 | **5,796** |
| **FTP-Patator** | 7,938 | 7,938 | 6,351 | 1,587 | 0 | 0 | 0 | 0 | 0 | **7,938** |
| **Heartbleed** | 11 | 0 | 0 | 0 | 0 | 0 | 11 | 0 | 0 | **11** |
| **Infiltration** | 36 | 0 | 0 | 0 | 0 | 3 | 18 | 15 | 0 | **36** |
| **PortScan** | 158,930 | 0 | 0 | 0 | 7 | 365 | 158,558 | 0 | 0 | **158,930** |
| **SSH-Patator** | 5,897 | 0 | 0 | 0 | 0 | 1,308 | 3,143 | 1,446 | 0 | **5,897** |
| **Web Attack - Brute Force** | 1,507 | 1,507 | 1,206 | 301 | 0 | 0 | 0 | 0 | 0 | **1,507** |
| **Web Attack - Sql Injection** | 21 | 21 | 17 | 4 | 0 | 0 | 0 | 0 | 0 | **21** |
| **Web Attack - XSS** | 652 | 652 | 522 | 130 | 0 | 0 | 0 | 0 | 0 | **652** |
| **Total Attack Flows** | **557,646** | **264,607** | **211,689** | **52,918** | **77** | **1,681** | **289,757** | **1,524** | **0** | **557,646** |

**Corpus Balance:**
- Total Attack Flows: **557,646**
- Total Benign Flows: **2,273,097** (Train: 1,035,835; Val: 77,359; Cal: 287,690; Test: 702,570; Purge: 148,390; Incomplete: 21,253)
- Corpus Total: $557,646 + 2,273,097 = \mathbf{2,830,743 \text{ flows}}$ (100% exact match).

### 3.2 Exact Window IDs Containing Each Attack Label

- **Bot (1,966 flows):**
  - Train: `Friday_W02_TRAIN` (2), `Friday_W04_TRAIN` (96), `Friday_W05_TRAIN` (196), `Friday_W06_TRAIN` (622), `Friday_W07_TRAIN` (530), `Friday_W08_TRAIN` (77), `Friday_W09_TRAIN` (65), `Friday_W10_TRAIN` (61), `Friday_W11_TRAIN` (63), `Friday_W12_TRAIN` (60), `Friday_W13_TRAIN` (61)
  - Purge 1: `Friday_W14_PURGE1` (63)
  - Validation: `Friday_W15_VAL` (63), `Friday_W16_VAL` (7)
- **DDoS (128,027 flows):**
  - Test: `Friday_W27_TEST` (17,258), `Friday_W28_TEST` (96,721), `Friday_W29_TEST` (14,048)
- **DoS GoldenEye (10,293 flows):**
  - Train: `Wednesday_W09_TRAIN` (1,854), `Wednesday_W10_TRAIN` (8,439)
- **DoS Hulk (231,073 flows):**
  - Train: `Wednesday_W08_TRAIN` (183,317), `Wednesday_W09_TRAIN` (47,756)
- **DoS Slowhttptest (5,499 flows):**
  - Train: `Wednesday_W06_TRAIN` (4,006), `Wednesday_W07_TRAIN` (1,493)
- **DoS slowloris (5,796 flows):**
  - Train: `Wednesday_W01_TRAIN` (1), `Wednesday_W04_TRAIN` (2,391), `Wednesday_W05_TRAIN` (3,399)
  - Calibration: `Wednesday_W22_CAL` (5)
- **FTP-Patator (7,938 flows):**
  - Train: `Tuesday_W01_TRAIN` (455), `Tuesday_W02_TRAIN` (1,939), `Tuesday_W03_TRAIN` (1,977), `Tuesday_W04_TRAIN` (1,949), `Tuesday_W05_TRAIN` (1,617), `Tuesday_W06_TRAIN` (1)
- **Heartbleed (11 flows):**
  - Test: `Wednesday_W26_TEST` (8), `Wednesday_W27_TEST` (3)
- **Infiltration (36 flows):**
  - Calibration: `Thursday_W21_CAL` (3)
  - Purge 3: `Thursday_W22_PURGE3` (15)
  - Test: `Thursday_W24_TEST` (4), `Thursday_W25_TEST` (7), `Thursday_W26_TEST` (5), `Thursday_W27_TEST` (2)
- **PortScan (158,930 flows):**
  - Validation: `Friday_W16_VAL` (7)
  - Calibration: `Friday_W19_CAL` (116), `Friday_W20_CAL` (111), `Friday_W21_CAL` (138)
  - Test: `Friday_W23_TEST` (138,493), `Friday_W24_TEST` (11,040), `Friday_W25_TEST` (9,025)
- **SSH-Patator (5,897 flows):**
  - Calibration: `Tuesday_W21_CAL` (1,308)
  - Purge 3: `Tuesday_W22_PURGE3` (1,446)
  - Test: `Tuesday_W23_TEST` (1,469), `Tuesday_W24_TEST` (1,353), `Tuesday_W25_TEST` (321)
- **Web Attacks (2,180 flows):**
  - `Web Attack - Brute Force` (1,507): `Thursday_W01_TRAIN` (297), `Thursday_W02_TRAIN` (577), `Thursday_W03_TRAIN` (587), `Thursday_W04_TRAIN` (46)
  - `Web Attack - Sql Injection` (21): `Thursday_W06_TRAIN` (21)
  - `Web Attack - XSS` (652): `Thursday_W05_TRAIN` (434), `Thursday_W06_TRAIN` (218)

---

## 4. Reconcile the B2 Split Summary

### 4.1 Resolution of Contradictory Window Counts

The contradictory summary stating "144 total windows, Train 39, Validation 15, Calibration 20, Test 44" was a stale drafting error from an early S1 merge. The authoritative, validated B2 window census from `split_manifest_B2.json` is:

| Day | Capture Duration (min) | Complete Windows ($W$) | Post-Purge Windows ($W'$) | Train Windows ($W_{\text{train}}$) | Validation Windows ($W_{\text{val}}$) | Calibration Windows ($W_{\text{cal}}$) | Test Windows ($W_{\text{test}}$) | Purge Windows | Incomplete Windows |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Monday** | 485.60 | 32 | 29 | 14 | 2 | 4 | 9 | 3 | 1 (4,324 flows) |
| **Tuesday** | 487.00 | 32 | 29 | 14 | 2 | 4 | 9 | 3 | 1 (6,430 flows) |
| **Wednesday** | 508.00 | 33 | 30 | 15 | 3 | 4 | 8 | 3 | 1 (5,403 flows) |
| **Thursday** | 485.00 | 32 | 29 | 14 | 2 | 4 | 9 | 3 | 1 (2,854 flows) |
| **Friday** | 483.00 | 32 | 29 | 14 | 2 | 4 | 9 | 3 | 1 (2,101 flows) |
| **Total Corpus** | **2,448.60** | **161** | **146** | **71** | **11** | **20** | **44** | **15** | **5 (21,112 flows)** |

**Key Reconciliations:**
1. **Total Window Slots:** Exactly **166 slots** (161 complete 15-minute windows + 5 trailing incomplete windows).
2. **Active Windows:** Exactly **146 windows** ($71 + 11 + 20 + 44 = 146$).
3. **Purge Buffer Structure:**
   - Within each day, exactly three 15-minute purge windows are carved ($3 \times 15 = 45$ minutes/day).
   - The earlier narrative claim of "60-minute buffers" was an accidental holdover from Protocol A (S1). Under B2, within-day purges are 15 minutes each ($W' = W - 3$), while inter-day isolation is guaranteed by the natural overnight gap (955 minutes from Thursday 17:04 to Friday 08:59).

---

## 5. Correct the W7 Moving-Block Bootstrap Description

### 5.1 Afternoon Test Block Topology

Test evaluation is conducted across 5 separate afternoon regimes ($n = 44$ windows total). Moving blocks **never cross overnight boundaries**.

| Capture Day | Test Windows | Window Span | Candidate Overlapping 4-Window Blocks ($L - b + 1$) | Complete Non-Overlapping 4-Window Blocks ($\lfloor L / b \rfloor$) | Leftover Windows ($L \pmod b$) | Leftover Window ID |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Monday** | 9 | `W23` to `W31` | $9 - 4 + 1 = \mathbf{6}$ | $\mathbf{2}$ (8 windows) | **1** | `Monday_W31_TEST` |
| **Tuesday** | 9 | `W23` to `W31` | $9 - 4 + 1 = \mathbf{6}$ | $\mathbf{2}$ (8 windows) | **1** | `Tuesday_W31_TEST` |
| **Wednesday** | 8 | `W25` to `W32` | $8 - 4 + 1 = \mathbf{5}$ | $\mathbf{2}$ (8 windows) | **0** | None |
| **Thursday** | 9 | `W23` to `W31` | $9 - 4 + 1 = \mathbf{6}$ | $\mathbf{2}$ (8 windows) | **1** | `Thursday_W31_TEST` |
| **Friday** | 9 | `W23` to `W31` | $9 - 4 + 1 = \mathbf{6}$ | $\mathbf{2}$ (8 windows) | **1** | `Friday_W31_TEST` |
| **Total Test Regimes** | **44** | — | **29 Candidate Blocks** | **10 Non-Overlapping Blocks** | **4 Leftover Windows** | — |

### 5.2 Resampling Algorithm & Parameter Freeze

1. **Nominal Ratio vs Available Blocks:**
   The nominal ratio $44 / 4 = 11$ assumes an unbroken continuous time series. When partitioned across 5 real days, there are **29 candidate moving blocks** for overlapping resampling and **10 complete non-overlapping blocks** with 4 leftover windows.
2. **Replication Count:**
   The authoritative bootstrap replication count is frozen at **$R = 10,000$ repetitions**, as confirmed in `NIDS_v3.2.3_Final_Clarification_Erratum.pdf` Section 4 and Section 7 Item 2(b). The value 1,000 in preliminary drafts was a pilot speed shortcut and is formally superseded.
3. **Effective Sample Size ($n_{\text{eff}}$):**
   Effective sample size depends on empirical score autocorrelation $\rho_k$ of binary exceedances and cannot be measured prior to Phase B model scoring. No unverified power claims ($>90\%$) are made.

---

## 6. Correct Calibration Resolution & Decision D14

### 6.1 Conformal Resolution Feasibility Rule

The registered feasibility condition is:
$$B + 1 \ge \frac{1}{\delta} = \frac{1}{0.10} = 10$$

- **Option A ($B = 20$, Attack-Excision Calibration):**
  $$B + 1 = 21 \ge 10 \quad (\text{Feasible, margin } +11)$$
- **Option B ($B = 14$, Strict Calendar Window Rejection):**
  $$B + 1 = 15 \ge 10 \quad (\text{Feasible, margin } +5)$$

Both options strictly satisfy the mathematical resolution floor.

### 6.2 Unit of Analysis: M1 vs M2

- **Under M1 (Flow-Level Split Conformal):** Calibration units are individual benign flows. Option A excises attack flows and preserves all genuine benign flows, maintaining exact flow-level exchangeability.
- **Under M2 (Window-Level Conformal Calibration):** Calibration units are aggregate window false alarm rates $V_w$. While Option A preserves the benign false alarm rate calculation $V_w(c) = \frac{1}{m_{b, w}} \sum_{i \in \text{Benign}_w} \mathbf{1}\{S_{i, c} > \tau_c\}$, Option B guarantees that background traffic was completely unadulterated by concurrent attack load.
- **Decision Status:** D14 remains pending formal supervisor selection. D12 is reserved strictly for the T1 trigger threshold ($c_{T1} = 0.12$ vs $0.20$).

---

## 7. Verification of Erratum E8 Document Changes

### 7.1 Text Comparison

- **Original v3.2.1 / S1 Informal Conception:**
  Preliminary notes described the zero-tail convention $1/(R+1)$ alongside claims of exact finite-sample validity for hypothesis test p-values.
- **Authoritative Erratum E8 Wording (`NIDS_v3.2.3_Final_Clarification_Erratum.pdf`, Page 6–7):**
  > *"Zero-tail floors confirmed as conservative reporting floors; no exact-validity claim exists or is added... The validity-qualification paragraph states affirmatively that the confirmatory p-values are bootstrap fractions with first-order validity, that no exact finite-sample error control is claimed for T1, T2 or T4 anywhere in the dissertation... The two error hierarchies remain distinct: the conformal layer's budget statements are exact finite-sample rank arguments under exchangeability; the hypothesis tests on top of them are asymptotic."*

### 7.2 Document Update & Versioning Ledger

| Document Filename | Version | Section | Change Applied | Status |
| :--- | :---: | :---: | :--- | :---: |
| `deliverables/phase_A/phase_A_summary.md` | v3.2.3-rev2 | Section 8 | Corrected W7 replication to $R=10,000$; clarified bootstrap asymptotic coverage vs permutation exact rank. | **Updated** |
| `deliverables/phase_A/split_manifest_B2.json` | v3.2.3 | Metadata | Verified 166 window slots, 15 purges, 146 active windows (71/11/20/44). | **Verified** |
| `deliverables/phase_A/reconciled_b2_attack_census.json` | v1.0 | Root | Authoritative 14-label B2 flow allocation with exact window IDs. | **Generated** |
| `deliverables/phase_A/final_consistency_audit/final_consistency_audit_report.md` | v1.0 | Full | Final cross-table consistency audit reconciling all 7 items. | **Generated** |

---

## 8. Final Phase A Status

$$\mathbf{STATUS: \; VERIFIED \; WITH \; CORRECTIONS}$$

### Summary of Authoritative Corrections:
1. **72,994 Flow Discrepancy:** Fully resolved as legacy feature-level deduplication (2,757,749) vs complete chronological flow preservation in v3.2.3 (2,830,743 raw / 2,830,540 exact dedup).
2. **Attack Support Rebuilt:** Authoritative 14-label B2 census completed with 557,646 attack flows, zero double counting, nested within-burst holdout (52,918 flows), and exact window IDs.
3. **B2 Split Reconciled:** Authoritative counts verified as 166 total slots, 15 purges (15-min each), 146 active windows (71 Train, 11 Val, 20 Cal, 44 Test), and 5 incomplete windows.
4. **W7 Moving Blocks:** Corrected topology of 29 candidate moving blocks across 5 afternoon regimes, 10 non-overlapping blocks, 4 leftovers, and $R=10,000$ replications.
5. **Decisions D12 & D14:** D12 restored to T1 trigger ($c_{T1}=0.12$ vs $0.20$); D14 established for calibration contamination ($B=20$ vs $B=14$); feasibility rule verified as $B+1 \ge 1/\delta = 10$.
6. **Erratum E8:** Strict mathematical distinction preserved between conformal finite-sample exchangeability and bootstrap asymptotic coverage.

**Phase B Gate Lock Confirmation:**
- **No model training has been conducted.**
- **No model scores or probabilities have been generated.**
- **Phase B remains strictly locked pending supervisor review and decision sign-off on D12 and D14.**

