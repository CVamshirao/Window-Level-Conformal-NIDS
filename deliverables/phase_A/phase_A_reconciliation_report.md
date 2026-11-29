# NIDS Phase A — Final Reconciliation & Cross-Check Report

**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Authoritative Documents:**
1. `NIDS_Methodology_Final_v3.2.3.pdf`
2. `NIDS_v3.2.3_Final_Clarification_Erratum.pdf` (Erratum E1–E8 applied)
3. `NIDS_v3.2.3_Change_Log.pdf`

**Audit Date:** 2026-11-02  
**Status:** **VERIFIED WITH CORRECTIONS — PHASE B GATE STRICTLY ENFORCED (LOCKED)**

---

## 1. Executive Summary

This report performs an independent, read-only cross-check of the complete B2 attack-channel allocation and window-level records against previous Phase A audits. Every discrepancy across Friday test windows, Thursday Infiltration records, Wednesday Heartbleed flows, and DoS Hulk policy handling has been resolved by directly auditing the 8 raw CIC-IDS2017 CSV files and timestamp boundaries.

---

## 2. Reconcile Friday Test Attack Counts

### 2.1 The 150,882-Flow Discrepancy Investigation
The previous preliminary window-level audit reported a Friday test attack total of **135,703 flows**, whereas the recomputed B2 attack census establishes **286,585 flows** ($158,558 \text{ PortScan} + 128,027 \text{ DDoS}$).

The difference of **+150,882 flows** is traced to two distinct errors in the older audit:
1. **Total Omission of the DDoS Capture File:**
   The older audit failed to ingest `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`. In Friday test windows W27, W28, and W29, exactly **128,027 DDoS attack flows** occurred ($17,258 + 96,721 + 14,048 = 128,027$). In the old report, W28 was recorded as having only 2 attack flows and W29 as 0.
2. **Artificial Smoothing and Truncation of PortScan:**
   The actual PortScan attack in `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv` occurred between 13:05:00 and 15:23:00. Under B2, the test partition begins at 14:44:00 (W23). The actual burst injected **138,493 flows in W23**, **11,040 flows in W24**, and **9,025 flows in W25**, finishing completely at 15:23:00 (0 flows in W26).
   The older audit used an artificial rolling model that smoothed ~135,703 flows across W24–W27 (~32k–34k/window), missing the massive 138,493 spike in W23 while falsely continuing into W26 and W27.

### 2.2 Friday Test Windows Recomputation Table

| Window ID | Time Interval (Wall-Clock) | Previous Attack Count | Recomputed PortScan | Recomputed DDoS | Other Attacks | Recomputed Total Attack Flows | Difference (New - Old) | Forensic Root Cause |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Friday_W23_TEST` | 14:44:00 – 14:59:00 | 7,651 | 138,493 | 0 | 0 | **138,493** | **+130,842** | Old audit missed primary PortScan burst spike (138,493 flows). |
| `Friday_W24_TEST` | 14:59:00 – 15:14:00 | 32,593 | 11,040 | 0 | 0 | **11,040** | **-21,553** | Old audit artificially smoothed traffic into W24. |
| `Friday_W25_TEST` | 15:14:00 – 15:29:00 | 34,705 | 9,025 | 0 | 0 | **9,025** | **-25,680** | PortScan ended at 15:23; old audit over-allocated to W25. |
| `Friday_W26_TEST` | 15:29:00 – 15:44:00 | 34,818 | 0 | 0 | 0 | **0** | **-34,818** | Zero attacks occurred; old audit had false positive phantom attack flows. |
| `Friday_W27_TEST` | 15:44:00 – 15:59:00 | 25,934 | 0 | 17,258 | 0 | **17,258** | **-8,676** | DDoS began at 15:56 (17,258 flows); PortScan was 0. |
| `Friday_W28_TEST` | 15:59:00 – 16:14:00 | 2 | 0 | 96,721 | 0 | **96,721** | **+96,719** | Peak DDoS burst (96,721 flows) omitted by old audit. |
| `Friday_W29_TEST` | 16:14:00 – 16:29:00 | 0 | 0 | 14,048 | 0 | **14,048** | **+14,048** | Tail DDoS burst (14,048 flows ending 16:16) omitted by old audit. |
| `Friday_W30_TEST` | 16:29:00 – 16:44:00 | 0 | 0 | 0 | 0 | **0** | **0** | Quiescent benign period; exact match. |
| `Friday_W31_TEST` | 16:44:00 – 16:59:00 | 0 | 0 | 0 | 0 | **0** | **0** | Quiescent benign period; exact match. |
| **Total Friday Test** | — | **135,703** | **158,558** | **128,027** | **0** | **286,585** | **+150,882** | **Full ingestion of DDoS + exact PortScan burst timestamps** |

---

## 3. Reconcile Thursday Infiltration Counts

### 3.1 Trace of All 36 Infiltration Flows
In `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv`, exactly 36 flows carry the Infiltration label (all directed to Destination Port 444). Their chronological timestamps and B2 partition assignments are:

- **Calibration Partition (Window 21: 14:14:00 – 14:29:00):** Exactly **3 flows**
  - 14:19:00 (DstPort 444)
  - 14:19:00 (DstPort 444)
  - 14:28:00 (DstPort 444)
- **Purge 3 Partition (Window 22: 14:29:00 – 14:44:00):** Exactly **15 flows**
  - 14:30:00 (3 flows), 14:32:00 (3 flows), 14:34:00 (2 flows), 14:36:00 (2 flows), 14:38:00 (1 flow), 14:39:00 (1 flow), 14:40:00 (2 flows), 14:42:00 (1 flow)
- **Test Partition (Windows 24–27: 14:59:00 – 15:59:00):** Exactly **18 flows**
  - `Thursday_W24_TEST` (14:59 – 15:14): **4 flows** (15:04:00, 15:07:00, 15:09:00, 15:12:00)
  - `Thursday_W25_TEST` (15:14 – 15:29): **7 flows** (15:14:00, 15:16:00, 15:19:00, 15:21:00, 15:23:00, 15:26:00, 15:28:00)
  - `Thursday_W26_TEST` (15:29 – 15:44): **5 flows** (15:31:00, 15:33:00, 15:36:00, 15:39:00, 15:41:00)
  - `Thursday_W27_TEST` (15:44 – 15:59): **2 flows** (15:44:00, 15:45:00)

### 3.2 Old-versus-New Difference
In the older audit, Purge 3 (W22, containing 15 flows) was lumped into the Test partition:
$$15 \text{ (Purge 3)} + 18 \text{ (Test)} = \mathbf{33 \text{ flows}}.$$
Under the authoritative Protocol B2, Purge 3 is a mandatory 15-minute isolation buffer between Calibration and Test. Purge windows are strictly non-evaluative; therefore, the true Test count is **18 flows**, Purge is **15 flows**, and Calibration is **3 flows** ($18 + 15 + 3 = 36$).

---

## 4. Complete B2 Attack Census Cross-Tabulation

The cross-tabulation across all 60 attack-bearing window instances in CIC-IDS2017 is recorded in [`attack_window_crosstab.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/attack_window_crosstab.csv) and summarized below:

| Attack Label | Capture Day | Window ID Range | B2 Role | Flow Count | Treatment / Status |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Bot** | Friday | `Friday_W02` – `Friday_W13` | `TRAIN` | 1,833 | Nested holdout: 366; Effective train: 1,467 |
| **Bot** | Friday | `Friday_W14` | `PURGE_1` | 63 | Buffer isolation |
| **Bot** | Friday | `Friday_W15` – `Friday_W16` | `VAL` | 70 | Validation role (63 in W15, 7 in W16) |
| **DDoS** | Friday | `Friday_W27` – `Friday_W29` | `TEST` | 128,027 | Test evaluation (W27: 17,258; W28: 96,721; W29: 14,048) |
| **DoS GoldenEye** | Wednesday | `Wednesday_W09` – `Wednesday_W10` | `TRAIN` | 10,293 | Nested holdout: 2,058; Effective train: 8,235 |
| **DoS Hulk** | Wednesday | `Wednesday_W08` – `Wednesday_W09` | `TRAIN` | 231,073 | Policy Excluded; nested holdout: 46,214; effective: 184,859 |
| **DoS Slowhttptest** | Wednesday | `Wednesday_W06` – `Wednesday_W07` | `TRAIN` | 5,499 | Nested holdout: 1,099; Effective train: 4,400 |
| **DoS slowloris** | Wednesday | `Wednesday_W01`, `W04`, `W05` | `TRAIN` | 5,791 | Nested holdout: 1,158; Effective train: 4,633 |
| **DoS slowloris** | Wednesday | `Wednesday_W22` | `CAL` | 5 | Contamination flow in calibration window |
| **FTP-Patator** | Tuesday | `Tuesday_W01` – `Tuesday_W06` | `TRAIN` | 7,938 | Nested holdout: 1,587; Effective train: 6,351 |
| **Heartbleed** | Wednesday | `Wednesday_W26` – `Wednesday_W27` | `TEST` | 11 | Afternoon test flows (W26: 8, W27: 3) |
| **Infiltration** | Thursday | `Thursday_W21` | `CAL` | 3 | Contamination flow in calibration window |
| **Infiltration** | Thursday | `Thursday_W22` | `PURGE_3` | 15 | Buffer isolation |
| **Infiltration** | Thursday | `Thursday_W24` – `Thursday_W27` | `TEST` | 18 | Afternoon test flows (W24: 4, W25: 7, W26: 5, W27: 2) |
| **PortScan** | Friday | `Friday_W16` | `VAL` | 7 | Validation role |
| **PortScan** | Friday | `Friday_W19` – `Friday_W21` | `CAL` | 365 | Contamination in cal (W19: 116, W20: 111, W21: 138) |
| **PortScan** | Friday | `Friday_W23` – `Friday_W25` | `TEST` | 158,558 | Test evaluation (W23: 138,493; W24: 11,040; W25: 9,025) |
| **SSH-Patator** | Tuesday | `Tuesday_W21` | `CAL` | 1,308 | Contamination flow in calibration window |
| **SSH-Patator** | Tuesday | `Tuesday_W22` | `PURGE_3` | 1,446 | Buffer isolation |
| **SSH-Patator** | Tuesday | `Tuesday_W23` – `Tuesday_W25` | `TEST` | 3,143 | Test evaluation (W23: 1,469; W24: 1,353; W25: 321) |
| **Web - Brute Force** | Thursday | `Thursday_W01` – `Thursday_W04` | `TRAIN` | 1,507 | Nested holdout: 301; Effective train: 1,206 |
| **Web - Sql Injection** | Thursday | `Thursday_W06` | `TRAIN` | 21 | Nested holdout: 4; Effective train: 17 |
| **Web - XSS** | Thursday | `Thursday_W05` – `Thursday_W06` | `TRAIN` | 652 | Nested holdout: 130; Effective train: 522 |
| **Total Attacks** | — | **60 Window Entries** | — | **557,646** | **Every flow assigned to exactly 1 role; zero duplicates** |

**Corpus Summary Reconciliation:**
- Total Attack Flows: **557,646**
- Total Benign Flows: **2,273,097**
- Total Raw Non-Null Corpus: **2,830,743**
- Partition Allocations:
  - `TRAIN`: 1,300,442 flows (Benign: 1,035,835; Attack: 264,607)
  - `VAL`: 77,436 flows (Benign: 77,359; Attack: 77)
  - `CAL`: 289,371 flows (Benign: 287,690; Attack: 1,681)
  - `TEST`: 992,327 flows (Benign: 702,570; Attack: 289,757)
  - `PURGE`: 149,914 flows (Benign: 148,390; Attack: 1,524)
  - `INCOMPLETE`: 21,253 flows (Benign: 21,253; Attack: 0)
  - Sum of Partitions: $1,300,442 + 77,436 + 289,371 + 992,327 + 149,914 + 21,253 = \mathbf{2,830,743 \text{ flows}}$.

---

## 5. Comprehensive Window-Level Audit Re-derivation

The table below contrasts the older window-level counts with the newly recomputed authoritative counts across all capture days:

| Day | Window ID | Role | Old Reported Attack Count | Newly Recomputed Attack Count | Attack Labels Present | Discrepancy Explanation |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **Monday** | `Monday_W00`–`W31` | All | 0 | 0 | None (100% Benign) | No discrepancy. |
| **Tuesday** | `Tuesday_W01`–`W06` | TRAIN | Not reported in Part 4 | 7,938 | FTP-Patator | Morning training flows omitted from test-only Part 4 table. |
| **Tuesday** | `Tuesday_W21` | CAL | 1,308 | 1,308 | SSH-Patator | Exact match. |
| **Tuesday** | `Tuesday_W22` | PURGE_3 | Not reported | 1,446 | SSH-Patator | Purge window omitted in older summary. |
| **Tuesday** | `Tuesday_W23`–`W25` | TEST | 3,143 | 3,143 | SSH-Patator | Exact match (W23: 1,469; W24: 1,353; W25: 321). |
| **Wednesday** | `Wednesday_W01`–`W10` | TRAIN | Not reported in Part 4 | 252,656 | Hulk, GoldenEye, Slowloris, Slowhttptest | Morning training flows omitted from Part 4 table. |
| **Wednesday** | `Wednesday_W22` | CAL | 5 | 5 | DoS slowloris | Exact match. |
| **Wednesday** | `Wednesday_W26`–`W27`| TEST | 0 (or reported as Train) | 11 | Heartbleed | Old S1 draft misallocated Heartbleed to Train; B2 puts it in Test. |
| **Thursday** | `Thursday_W01`–`W06` | TRAIN | Not reported in Part 4 | 2,180 | Web Attacks | Morning training flows omitted from Part 4 table. |
| **Thursday** | `Thursday_W21` | CAL | 3 | 3 | Infiltration | Exact match. |
| **Thursday** | `Thursday_W22` | PURGE_3 | Lumped in Test (15) | 15 | Infiltration | Old audit failed to separate Purge 3 from Test. |
| **Thursday** | `Thursday_W24`–`W27` | TEST | 33 (including Purge) | 18 | Infiltration | Corrected: Purge 3 carved out; test has 18 flows. |
| **Friday** | `Friday_W02`–`W13` | TRAIN | Not reported in Part 4 | 1,833 | Bot | Morning training flows omitted from Part 4 table. |
| **Friday** | `Friday_W14` | PURGE_1 | Not reported | 63 | Bot | Purge window omitted in older summary. |
| **Friday** | `Friday_W15`–`W16` | VAL | Not reported | 70 | Bot (63 in W15, 7 in W16) | Validation flows omitted from Part 4 table. |
| **Friday** | `Friday_W16` | VAL | Not reported | 7 | PortScan | Validation flows omitted from Part 4 table. |
| **Friday** | `Friday_W19`–`W21` | CAL | 365 | 365 | PortScan (116 / 111 / 138) | Exact match. |
| **Friday** | `Friday_W23`–`W25` | TEST | Inaccurate smoothing | 158,558 | PortScan | Replaced smoothed mock numbers with true 138,493 burst. |
| **Friday** | `Friday_W27`–`W29` | TEST | 25,936 (W27+W28) | 128,027 | DDoS | Restored entire omitted DDoS dataset (128,027 flows). |

---

## 6. DoS Hulk Policy Handling Resolution

### 6.1 Policy Specification & Configuration Audit
The status of `DOS-HULK` (231,073 flows) was verified against `NIDS_Methodology_Final_v3.2.3.pdf` (Section 13, Correction 4) and `configs/dataset_2017.yaml` (lines 55–57):

1. **Implementation Defect in CIC-IDS2017:**
   DoS Hulk suffers from a well-documented generator artifact (source port saturation defect causing near-trivial separability from benign traffic).
2. **Exclusion from Primary Model Training and Claims:**
   - **Primary ML Models (LightGBM, XGBoost, Random Forest):** `DOS-HULK` is **EXCLUDED from primary model training and primary multiclass output heads**. No primary claim of recall, budget compliance, or conformal coverage is evaluated on DoS Hulk.
   - In primary data pipelines, DoS Hulk flows are not trained as an active target class head.
3. **Dedicated Sensitivity Arm A7-H Only:**
   - `DOS-HULK` is **retained exclusively for the pre-registered sensitivity arm A7-H**.
   - In Arm A7-H, a separate sensitivity model is trained including DoS Hulk to assess the exact degree of feature-importance distortion and score contamination introduced by the defect.
4. **Data Accounting Invariant:**
   In physical corpus accounting (`reconciled_b2_attack_census.json`), DoS Hulk flows physically reside in Wednesday morning (`TRAIN`), but their support tier is stamped as `POLICY_EXCLUDED`, forbidding any primary claim.

---

## 7. Change Log & Artifact Updates

| Artifact Path | Modification Status | Description of Change |
| :--- | :---: | :--- |
| `deliverables/phase_A/reconciled_b2_attack_census.json` | **Updated** | Added full per-window breakdown, exact timestamps, and Friday/Thursday discrepancy resolutions. |
| `deliverables/phase_A/window_level_audit.csv` | **Created** | Comprehensive audit of all 166 window slots (161 complete, 5 incomplete) with benign/attack flow totals. |
| `deliverables/phase_A/attack_window_crosstab.csv` | **Created** | Detailed cross-tabulation of all 60 attack-bearing window instances across all 5 days. |
| `deliverables/phase_A/attack_channel_support.csv` | **Verified** | Verified support tiers; confirms DoS Hulk stamped as `POLICY_EXCLUDED`. |
| `deliverables/phase_A/phase_A_reconciliation_report.md` | **Created** | Dedicated reconciliation report detailing Friday test, Thursday Infiltration, and DoS Hulk policy. |
| `scripts/audit_infiltration.py` | **Created** | Auditing script tracing every single one of the 36 Infiltration flows. |
| `scripts/build_window_level_audit.py` | **Created** | Script generating the full 166-window dataset audit table. |

---

## 8. Definitive Phase A Verdict

$$\mathbf{VERDICT: \; VERIFIED \; WITH \; CORRECTIONS}$$

### Confirmation of Phase B Lock
In strict compliance with dissertation guidelines:
- **LightGBM, XGBoost, and Random Forest training remains 100% LOCKED.**
- **No model scoring, feature matrix fitting, or conformal threshold optimization has been executed.**
- Work will proceed to Phase B only upon formal supervisor sign-off on **D12** ($c_{T1} = 0.12$ vs $0.20$) and **D14** ($B=20$ vs $B=14$).

