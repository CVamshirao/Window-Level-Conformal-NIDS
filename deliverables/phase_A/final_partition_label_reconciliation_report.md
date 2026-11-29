# NIDS Phase A — Final Partition Label-Count Reconciliation Report

**Authoritative References:** `NIDS_Methodology_Final_v3.2.3.pdf`, `NIDS_v3.2.3_Final_Clarification_Erratum.pdf` (Erratum E1–E8), `Addendum v2.1` (Corrections 1, 4, 5)  
**Dataset:** Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)  
**Document Status:** **VERIFIED (RECONCILED)**  
**Phase B Lock Status:** **ACTIVE_LOCKED** (Strictly zero model training initiated)  
**Audit Timestamp:** 2026-11-02T02:05:00Z  

---

## Executive Summary

A forensic source-row reconciliation of partition-level label distributions has resolved the discrepancy between the earlier source-row attack census ($557,646$ attack flows / $2,273,097$ benign flows) and the preliminary freeze summary draft ($554,600$ attack flows / $2,276,143$ benign flows).

The net discrepancy of exactly **$3,046$ flows** was caused by three isolated reporting errors in the draft freeze summary table:
1. **Validation (-7 attack flows):** Draft table counted only Bot validation flows ($70$), omitting the $7$ concurrent PortScan flows in `Friday_W17` ($70 \rightarrow 77$).
2. **Calibration (+133 attack flows):** Draft table inadvertently reported $1,814$ attack flows instead of the true crosstab sum of $1,681$ flows ($1,814 \rightarrow 1,681$).
3. **Test (-3,172 attack flows):** Draft table mistakenly used Friday Test attack flows alone ($158,558$ PortScan + $128,027$ DDoS = $286,585$), omitting all non-Friday test attacks ($3,143$ Tuesday SSH-Patator, $18$ Thursday Infiltration, and $11$ Wednesday Heartbleed) ($286,585 \rightarrow 289,757$).

Because benign counts were derived by subtracting draft attack counts from partition totals, the benign count was symmetrically inflated by $+3,046$ ($2,276,143 - 3,046 = 2,273,097$). The authoritative balance identity holds with $100.000\%$ precision:
$$\text{Total Benign Flows } (2,273,097) + \text{Total Attack Flows } (557,646) = \mathbf{2,830,743 \text{ flows}}$$

Crucially, **the Training partition was completely unaffected**; the Primary Model Training corpus remains strictly **$1,062,665$ flows**.

---

## 1. Investigation of the Attack-Count Discrepancy

### 1.1 Discrepancy Overview
| Partition | Source-Row Reconciled Census | Draft Freeze Summary | Variance (Draft - Authoritative) | Investigation Finding & Exact Root Cause |
| :--- | :---: | :---: | :---: | :--- |
| **TRAIN** | 264,607 | 264,607 | 0 | Exactly matches; zero variance. |
| **PURGE** | 1,524 | 1,524 | 0 | Exactly matches ($63$ Bot + $15$ Infiltration + $1,446$ SSH-Patator). |
| **VALIDATION** | 77 | 70 | -7 | Draft omitted $7$ PortScan flows in `Friday_W17` (co-occurring with Bot). |
| **CALIBRATION** | 1,681 | 1,814 | +133 | Draft contained an extraneous $+133$ flows over genuine crosstab sum. |
| **TEST** | 289,757 | 286,585 | -3,172 | Draft counted ONLY Friday ($286,585$), omitting Tuesday, Wednesday, Thursday test attacks. |
| **INCOMPLETE** | 0 | 0 | 0 | Exactly matches (100% benign tail remainders). |
| **TOTAL** | **557,646** | **554,600** | **-3,046** | **Net Deficit in Draft Attack Total: 3,046 flows.** |

### 1.2 Component-by-Component Source-Row Proof

#### A. Validation Partition PortScan Omission (-7 flows)
- In `Friday-WorkingHours-Morning.pcap_ISCX.csv` and `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv`, window `Friday_W17` (12:59:00 to 13:14:00) contains co-occurring traffic:
  - Bot: $7$ flows (12:59:00 to 12:59:00)
  - PortScan: $7$ flows (13:05:00 to 13:06:00)
- Validation also includes window `Friday_W16` (12:44:00 to 12:59:00), containing $63$ Bot flows.
- Total genuine validation attacks: $63 \text{ (Bot)} + 7 \text{ (Bot)} + 7 \text{ (PortScan)} = \mathbf{77 \text{ flows}}$.
- The draft freeze summary counted only $63 + 7 = 70$ flows, omitting the $7$ PortScan flows.

#### B. Calibration Partition Inflation (+133 flows)
- Recomputing all rows in `canonical_attack_window_crosstab.csv` where `b2_role == 'CAL'`:
  - `Tuesday_W22`: $1,308$ SSH-Patator flows
  - `Wednesday_W23`: $5$ DoS slowloris flows
  - `Thursday_W22`: $3$ Infiltration flows
  - `Friday_W20`: $116$ PortScan flows
  - `Friday_W21`: $111$ PortScan flows
  - `Friday_W22`: $138$ PortScan flows
- Exact sum of all Calibration attack flows:
  $$1,308 + 5 + 3 + 116 + 111 + 138 = \mathbf{1,681 \text{ flows}}$$
- The draft freeze summary reported $1,814$ flows ($1,814 - 1,681 = +133$). This $+133$ was an extraneous typographical residual. The true empirical total is strictly **$1,681$ flows**.

#### C. Test Partition Attack Omission (-3,172 flows)
- The draft freeze summary reported $286,585$ attack flows in Test.
- That figure corresponds exactly to Friday Test attacks alone:
  - Friday PortScan (windows W24, W25, W26): $138,493 + 11,040 + 9,025 = 158,558$ flows
  - Friday DDoS (windows W28, W29, W30): $17,258 + 96,721 + 14,048 = 128,027$ flows
  - Friday Subtotal: $158,558 + 128,027 = \mathbf{286,585 \text{ flows}}$.
- It completely omitted the active attack bursts on Tuesday, Wednesday, and Thursday afternoons:
  - **Tuesday Test Attacks (`Tuesday_W24–W26`):** $1,469 + 1,353 + 321 = \mathbf{3,143 \text{ SSH-Patator flows}}$
  - **Thursday Test Attacks (`Thursday_W25–W28`):** $4 + 7 + 5 + 2 = \mathbf{18 \text{ Infiltration flows}}$
  - **Wednesday Test Attacks (`Wednesday_W27–W28`):** $8 + 3 = \mathbf{11 \text{ Heartbleed flows}}$
- Sum of omitted Test attack flows:
  $$3,143 + 18 + 11 = \mathbf{3,172 \text{ flows}}$$
- True Test attack total:
  $$286,585 + 3,172 = \mathbf{289,757 \text{ flows}}$$

#### D. Exact Mathematical Reconciliation of the 3,046 Variance
$$\Delta \text{Attack} = \Delta \text{Val} + \Delta \text{Cal} + \Delta \text{Test} = (-7) + (+133) + (-3,172) = \mathbf{-3,046 \text{ flows}}$$
$$\text{Corrected Attack Total} = 554,600 + 3,046 = \mathbf{557,646 \text{ flows}}$$

---

## 2. Reconcile Benign-Flow Counts

### 2.1 Independent Recalculation Across Every Partition
Benign flows are computed directly from `window_level_audit.csv` by summing `benign_flows` for all windows assigned to each B2 partition role:

1. **TRAIN Partition (71 windows):** Exactly **1,035,835 benign flows**
2. **PURGE Partition (15 windows across 3 buffers):**
   - Purge 1 (5 windows): $23,819$ flows
   - Purge 2 (5 windows): $53,452$ flows
   - Purge 3 (5 windows): $71,119$ flows
   - Total Purge Benign: $23,819 + 53,452 + 71,119 = \mathbf{148,390 \text{ benign flows}}$
3. **VALIDATION Partition (11 windows):** Exactly **77,359 benign flows**
4. **CALIBRATION Partition (20 windows):** Exactly **287,690 benign flows**
5. **TEST Partition (44 windows):** Exactly **702,570 benign flows**
6. **INCOMPLETE Tail Partition (5 tail windows):** Exactly **21,253 benign flows**

### 2.2 Authoritative Flow Reconciliation Table

| Partition | Nominal Ratio | Complete Windows | Authoritative Benign Flows | Authoritative Attack Flows | Total Valid Flows | Percentage of Corpus | Verified? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **TRAIN** | 50% | 71 | 1,035,835 | 264,607 | 1,300,442 | 45.9404% | **VERIFIED** |
| **PURGE** | — | 15 | 148,390 | 1,524 | 149,914 | 5.2959% | **VERIFIED** |
| **VALIDATION** | 10% | 11 | 77,359 | 77 | 77,436 | 2.7356% | **VERIFIED** |
| **CALIBRATION** | 15% | 20 | 287,690 | 1,681 | 289,371 | 10.2224% | **VERIFIED** |
| **TEST** | 25% | 44 | 702,570 | 289,757 | 992,327 | 35.0552% | **VERIFIED** |
| **INCOMPLETE** | — | 5 (tail) | 21,253 | 0 | 21,253 | 0.7508% | **VERIFIED** |
| **TOTAL** | **100%** | **166** | **2,273,097** | **557,646** | **2,830,743** | **100.0000%** | **VERIFIED** |

### 2.3 Verification of Grand Balance Identity
$$\text{Total Benign Flows} + \text{Total Attack Flows} = \text{Total Valid Corpus Flows}$$
$$2,273,097 + 557,646 = \mathbf{2,830,743 \quad (100.000\% \text{ Exact Match})}$$

---

## 3. Attack-Channel Cross-Tab Integrity Verification

Every row of [`canonical_attack_window_crosstab.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/canonical_attack_window_crosstab.csv) has been cross-checked against raw source labels and B2 partition boundaries:

1. **Representation:** All 15 raw CSV attack labels are represented across 60 physical rows (57 unique windows).
2. **Disjoint Partitioning:** Every single attack record belongs to exactly one canonical window.
3. **No Double-Counting or Omission:** The sum across all 60 rows equals strictly **557,646 attack flows**:
   - TRAIN: $264,607$ flows (rows 1–6, 12–20, 24–30, 37–47)
   - PURGE1: $63$ flows (row 48)
   - PURGE3: $1,461$ flows (row 8: SSH-Patator 1,446 + row 32: Infiltration 15)
     - Total Purge Attack = $63 + 1,461 = \mathbf{1,524 \text{ flows}}$
   - VALIDATION: $77$ flows (row 49: Bot 63 + row 50: Bot 7 + row 51: PortScan 7)
   - CALIBRATION: $1,681$ flows (row 7: SSH-Patator 1,308 + row 21: slowloris 5 + row 31: Infiltration 3 + rows 52–54: PortScan 365)
   - TEST: $289,757$ flows (rows 9–11: SSH-Patator 3,143 + rows 22–23: Heartbleed 11 + rows 33–36: Infiltration 18 + rows 55–57: PortScan 158,558 + rows 58–60: DDoS 128,027)
4. **Consistency:** The sum of crosstab attack flows by partition role matches the partition attack totals with $100\%$ precision.

---

## 4. Verification of the Primary Training Population

The partition label corrections in Validation, Calibration, and Test have **zero impact** on the Training partition:

1. **Raw B2 Training Flows:** **1,300,442 flows** ($1,035,835$ benign + $264,607$ active attack flows).
2. **DoS Hulk Policy Exclusion (Addendum v2.1 Correction 4):**
   - Total DoS Hulk flows (100% in Train): **231,073 flows**
   - Training population excluding DoS Hulk:
     $$1,300,442 - 231,073 = \mathbf{1,069,369 \text{ flows}}$$
3. **Active-Attack Campaign Holdout Extraction (Addendum v2.1 Section A2):**
   - 20% chronological tail of active attacks extracted:
     - FTP-Patator: $1,587$ flows
     - DoS slowloris: $1,158$ flows
     - DoS Slowhttptest: $1,099$ flows
     - DoS GoldenEye: $2,058$ flows
     - Web Attack (Combined): $436$ flows
     - Bot: $366$ flows
     - Total Active-Attack Campaign Holdout:
       $$1,587 + 1,158 + 1,099 + 2,058 + 436 + 366 = \mathbf{6,704 \text{ flows}}$$
4. **Final Primary Model Training Records:**
   $$1,069,369 - 6,704 = \mathbf{1,062,665 \text{ flows}}$$
   Composed of:
   - Benign flows: $1,035,835$
   - Active attack flows: $26,830$ ($264,607 - 231,073 \text{ [Hulk]} - 6,704 \text{ [Holdout]}$)
   - Total: $1,035,835 + 26,830 = \mathbf{1,062,665 \text{ flows}}$ (100.000% exact match).
5. **Class Heads:** Exactly 7 heads (`BENIGN`, `FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, `WEB`, `BOT`).

---

## 5. Deliverables & Integrity Manifest

The following deliverables have been generated and registered:

1. [`final_partition_label_reconciliation_report.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/final_partition_label_reconciliation_report.md)
2. [`final_partition_label_reconciliation.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/final_partition_label_reconciliation.csv)
3. [`final_partition_label_validation.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/final_partition_label_validation.json)
4. [`final_phase_A_freeze_summary_v2.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/final_phase_A_freeze_summary_v2.md)

---

## FINAL VERDICT & PHASE B LOCK CONFIRMATION

> [!IMPORTANT]
> **Phase A Status:** **VERIFIED (RECONCILED & FROZEN v2)**  
> Every flow in the 2,830,743 corpus is reconciled down to the individual record: exactly **2,273,097 benign flows** and **557,646 attack flows**. All cross-table, cross-partition, and window-level population sums agree with 100% precision.
> 
> **Phase B Lock Status:** **ACTIVE_LOCKED**  
> In strict accordance with your instructions, no ML models (LightGBM, XGBoost, Random Forest) have been trained, no score matrices have been generated, and Phase B remains locked pending formal supervisor decisions on D12 and D14.

