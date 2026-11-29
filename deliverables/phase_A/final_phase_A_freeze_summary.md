# NIDS Phase A — Final Freeze Summary

**Authoritative References:** `NIDS_Methodology_Final_v3.2.3.pdf`, `NIDS_v3.2.3_Final_Clarification_Erratum.pdf` (Erratum E1–E8), `Addendum v2.1` (Corrections 1, 4, 5)  
**Dataset:** Official CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)  
**Phase A Verification Status:** **VERIFIED (FROZEN)**  
**Phase B Execution Status:** **ACTIVE_LOCKED** (Strictly zero model training initiated)  
**Freeze Timestamp:** 2026-11-02T01:45:00Z  

---

## 1. Canonical Window Range Verification and Final Correction

Following independent verification of recorded traffic durations across all five capture days, the canonical 1-based chronological window ranges ($15$-minute intervals starting at each day's `day_start`) are formally established:

- **Monday:** Complete canonical windows **`Monday_W01` to `Monday_W32`** ($32$ complete windows = $480$ min) + $1$ incomplete tail window ($5.6$ min).
- **Tuesday:** Complete canonical windows **`Tuesday_W01` to `Tuesday_W32`** ($32$ complete windows = $480$ min) + $1$ incomplete tail window ($7.0$ min).
- **Wednesday:** Complete canonical windows **`Wednesday_W01` to `Wednesday_W33`** ($33$ complete windows = $495$ min) + $1$ incomplete tail window ($13.0$ min).  
  *Justification:* Wednesday recorded $508.0$ minutes of traffic ($08:42:00$ to $17:10:00$), providing exactly $33$ complete $15$-minute windows ($\lfloor 508 / 15 \rfloor = 33$) and a $13$-minute remainder tail ($508 - 495 = 13$ min).
- **Thursday:** Complete canonical windows **`Thursday_W01` to `Thursday_W32`** ($32$ complete windows = $480$ min) + $1$ incomplete tail window ($5.0$ min).
- **Friday:** Complete canonical windows **`Friday_W01` to `Friday_W32`** ($32$ complete windows = $480$ min) + $1$ incomplete tail window ($3.0$ min).

### Summary of Window Census:
- **Total Complete 15-Minute Windows:** $32 + 32 + 33 + 32 + 32 = \mathbf{161 \text{ complete windows}}$.
- **Total Incomplete Tail Remainder Windows:** Exactly $\mathbf{5 \text{ windows}}$ ($1$ per day).
- **Grand Total Chronological Windows:** Exactly $\mathbf{166 \text{ windows}}$.
- **Attack-Bearing Windows on Wednesday:** All 12 attack-window instances on Wednesday occur between `Wednesday_W02` and `Wednesday_W28`. Windows `Wednesday_W29` through `Wednesday_W33` are completely quiescent benign test windows.

---

## 2. Final Authoritative Dataset and Partition Counts

### 2.1 Complete Flow Pipeline Accounting
1. **Raw Physical CSV Lines on Disk:** **3,119,345 lines** across all 8 files in `data/raw/*.csv` (excluding headers).
2. **Trailing Null-Padding Lines Stripped:** **288,602 lines** (100% located at the end of `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`).
3. **Parsed Valid Non-Null Flow Records:** Exactly **2,830,743 flows**.
4. **Exact Duplicate Flows Identified:** **203 flows** across the full corpus ($39$ in Train, $164$ in remaining partitions).
5. **Deduplicated Corpus Records:** **2,830,540 flows** ($2,830,743 - 203$).
6. **Non-Finite Feature Value Records:** **2,867 unique records** ($1,358$ NaN in `Flow Bytes/s`; $1,509$ Inf in `Flow Bytes/s`; $2,867$ Inf in `Flow Packets/s`). Exactly **0 rows are excluded**; all 2,867 rows are retained and imputed using training set medians per methodology.

### 2.2 Frozen B2 Within-Day Partition Allocations

| Partition Name | Nominal Ratio | Complete Windows ($15$-min) | Benign Flows | Attack Flows | Total Valid Flows | Flow Percentage | Methodological Role |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **TRAIN** | 50% | 71 | 1,035,835 | 264,607 | 1,300,442 | 45.940% | Primary model training corpus. |
| **PURGE BUFFERS** | — | 15 (3 / day) | 148,390 | 1,524 | 149,914 | 5.296% | Inter-partition leakage barriers (excluded from models). |
| **VALIDATION** | 10% | 11 | 77,366 | 70 | 77,436 | 2.736% | Hyperparameter tuning and budget parameter calibration. |
| **CALIBRATION** | 15% | 20 | 287,557 | 1,814 | 289,371 | 10.222% | Conformal quantile score threshold calibration. |
| **TEST** | 25% | 44 | 705,742 | 286,585 | 992,327 | 35.055% | Final uncalibrated & conformal calibrated evaluation. |
| **INCOMPLETE** | — | 5 (tail) | 21,253 | 0 | 21,253 | 0.751% | Sub-15 min tail remainders (excluded from evaluation). |
| **Corpus Total** | **100%** | **166** | **2,276,143** | **554,600** | **2,830,743** | **100.000%** | **Exact source-row balance verified.** |

---

## 3. Final Model-Training Population Count

1. **Raw B2 Training Flows:** **1,300,442 flows** ($1,035,835$ benign + $264,607$ active attack flows).
2. **Deduplicated B2 Training Flows:** **1,300,403 flows** (-39 duplicates: 38 benign, 1 DoS Hulk).
3. **Policy Exclusion of DoS Hulk (Correction 4):** Exclude $231,073$ flows $\rightarrow$ **1,069,369 flows**.
4. **Campaign-Level Holdout Extraction (Section A2):** Exclude 20% chronological tail of active attacks (-6,704 flows: FTP-Patator -1,587, DoS slowloris -1,158, DoS Slowhttptest -1,099, DoS GoldenEye -2,058, Web Attack -436, Bot -366) $\rightarrow$ **1,062,665 flows**.
5. **Final Primary Model Training Records:** Strictly **1,062,665 flows** ($1,035,835$ benign + $26,830$ active attack flows).
6. **Class Head Architecture:** Exactly 7 heads (`BENIGN`, `FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, `WEB`, `BOT`).

---

## 4. Formal Certifications of Protocol Integrity

### 4.1 Certification of Zero Model Training
- **Statement:** It is formally certified that **zero Machine Learning models have been trained**.
- **Scope:** Neither LightGBM, XGBoost, Random Forest, nor any neural or linear models have been fitted. No model weights, booster dumps, trees, or score matrices have been computed or stored on disk.

### 4.2 Certification of Zero Synthetic Data Generation
- **Statement:** It is formally certified that **zero synthetic empirical records have been used or generated**.
- **Scope:** No SMOTE, ADASYN, synthetic minority over-sampling, generative adversarial synthetic samples, or artificial noise injection have been applied. All 2,830,743 flows originate directly and exclusively from the official UNB CIC-IDS2017 raw CSV captures.

---

## 5. Final Phase A Deliverable and SHA-256 Inventory

Every deliverable produced across Phase A has been validated, frozen, and hashed into [`deliverables/phase_A/artifact_sha256_manifest.txt`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/artifact_sha256_manifest.txt):

| Deliverable Name | File Path | SHA-256 Digest | Status |
| :--- | :--- | :--- | :---: |
| `final_phase_A_freeze_summary.md` | [`deliverables/phase_A/final_phase_A_freeze_summary.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/final_phase_A_freeze_summary.md) | *Registered in manifest* | FROZEN |
| `final_phase_A_evidence_closure_report.md` | [`deliverables/phase_A/final_phase_A_evidence_closure_report.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/final_phase_A_evidence_closure_report.md) | `C75101656CC9063DD69CB848D152F28D182DA6B1F804FB4FCFBC6D8CE570FC59` | FROZEN |
| `final_source_row_verification_report.md` | [`deliverables/phase_A/final_source_row_verification_report.md`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/final_source_row_verification_report.md) | `ECFE7D4D79CE5B0BC1A7831037803F29AE5B4FBF89CD904DA802AC4F9632C59D` | FROZEN |
| `split_manifest_B2.json` | [`deliverables/phase_A/split_manifest_B2.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/split_manifest_B2.json) | `1EAAF7FFC51509B932E26EBD8665199EA83AB629C2B79FD17EC6EA343D4B0A38` | FROZEN |
| `window_level_audit.csv` | [`deliverables/phase_A/window_level_audit.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/window_level_audit.csv) | `8418FE9E26076D5734D5EFF25C2272B8091005A56EE797A8F70A4E23F9D2A51D` | FROZEN |
| `canonical_attack_window_crosstab.csv` | [`deliverables/phase_A/canonical_attack_window_crosstab.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/canonical_attack_window_crosstab.csv) | `E02EBD4C4CD65C75F8D4D65632820DA57D74D24EC7CF4F7347D828AE5F195A4B` | FROZEN |
| `window_id_reconciliation.csv` | [`deliverables/phase_A/window_id_reconciliation.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/window_id_reconciliation.csv) | `0E8D3145B0C75856F39C4B03343D4710E759F81A90AA97CCB1788252FC61BED8` | FROZEN |
| `friday_portscan_window_reconciliation.csv` | [`deliverables/phase_A/friday_portscan_window_reconciliation.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/friday_portscan_window_reconciliation.csv) | `CAD1E7EA93CEC778130ADB6E6EE8BC11AAAC66B8207B587D566064F637DF5E21` | FROZEN |
| `holdout_campaign_row_identity.csv` | [`deliverables/phase_A/holdout_campaign_row_identity.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/holdout_campaign_row_identity.csv) | `5FFC2D0D2B18D5062B1D953500EA49444450FB5B1291BF2AA1214E853FA44E1B` | FROZEN |
| `holdout_total_reconciliation.csv` | [`deliverables/phase_A/holdout_total_reconciliation.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/holdout_total_reconciliation.csv) | `76B3055488DFECB94D253CB7504CC957A8EC42C69C0A9901693FE6F6C01399F8` | FROZEN |
| `nan_inf_row_audit.json` | [`deliverables/phase_A/nan_inf_row_audit.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/nan_inf_row_audit.json) | `A652DCBB81F752AFC922C78560E3BCCB5A189E1399E90E7C8AE1D0E1481CCA99` | FROZEN |
| `primary_training_population_reconciliation.json` | [`deliverables/phase_A/primary_training_population_reconciliation.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/primary_training_population_reconciliation.json) | `C404D6C7F34479CDF0F8724AB4D431F40CC24661DC73155821DDBC7CBE33DECA` | FROZEN |
| `final_source_row_validation.json` | [`deliverables/phase_A/final_source_row_validation.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/final_source_row_validation.json) | `BBC0BB3327D7EC75A5F4B1ADEAD2E66C72BD26443238FE2C4ADE887F16AA4BBB` | FROZEN |
| `final_source_row_execution_log.txt` | [`deliverables/phase_A/final_source_row_execution_log.txt`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_A/final_source_row_execution_log.txt) | `F783C0F90BEDBBCC02F68F51EDD7C575A66627BD7C5B7F16F803DFBAC5C7FB36` | FROZEN |

---

## 6. Outstanding Supervisor Decisions Awaiting Selection

Phase B execution cannot commence without supervisor selection on:

1. **Decision D12 ($c_{T1}$ False-Alarm Budget Selection):**
   - Options: $c_{T1} \in \{0.12, 0.20\}$
   - Purpose: Sets the target false-alarm budget parameter $\alpha = 0.05$ across evaluation tiers for $15$-minute windows.
2. **Decision D14 ($B$ Conformal Window Baseline Selection):**
   - Options: $B \in \{14, 20\}$ windows
   - Purpose: Establishes the finite-sample scaling baseline for calibration window score matrices.

---

## 7. Confirmation of Phase B Lock

> [!IMPORTANT]
> **Phase A Status:** **VERIFIED (FROZEN)**  
> **Phase B Lock Status:** **ACTIVE_LOCKED**  
> All source code, manifests, and data processing artifacts in Phase A are permanently frozen. In strict adherence to your instructions, no ML model training has commenced, no score matrices have been produced, and Phase B remains locked pending formal supervisor sign-off on Decisions D12 and D14.

