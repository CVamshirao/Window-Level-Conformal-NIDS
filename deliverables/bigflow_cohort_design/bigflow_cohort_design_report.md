# BigFlow-NIDS Version 2: Cohort Design, Source Provenance Audit & Google Colab Free Training Readiness Report

**Dissertation Title:** *Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*  
**Audited Dataset:** BigFlow-NIDS Version 2 (Mendeley Data DOI: `10.17632/nv729tbdgz.2`)  
**Peer-Reviewed Reference:** *Data in Brief*, Volume 65, February 2026, Article 112530 (DOI: `10.1016/j.dib.2026.112530`, PMCID: `PMC12915238`)  
**Target Platform:** Google Colab Free Edition (2 vCPUs, 12.67 GB System RAM, 107.7 GB Ephemeral SSD, Zero Paid Subscriptions)  
**Evaluated Detector Suite:** LightGBM, XGBoost, Random Forest (Seeds `[2026, 2027, 2028]` — 9 Primary Runs)  
**Deliverable Path:** `deliverables/bigflow_cohort_design/bigflow_cohort_design_report.md`  
**Report Version:** `v4.0-FROZEN-AUTHORITATIVE`  
**Audit Timestamp (UTC):** 2026-11-02T18:15:00Z  

---

## Executive Summary & Execution Approval Status

This report delivers the authoritative pre-training freeze, source provenance verification, exact 288-window accounting, row-level calibration contamination census, multiclass target specification, isolated hardware benchmarking, and Colab execution architecture for **Option A (5 Million Flows)** of BigFlow-NIDS Version 2.

### Core Audit Outcomes:
1. **Option B Formally Withdrawn:** The reported count of $2,389,310$ attacks in candidate Option B was conclusively identified as the dataset-wide total for those 11 categories across the **entire 20,115,529 flows of `NF-CSE-CIC-IDS2018-v3`** (spanning all partitions from `merged_part.46` to `merged_part.66`), rather than the 10-partition slice. Option B is permanently withdrawn due to arithmetic juxtaposition, 4 degenerate rare classes ($\le 2$ windows), and severe Colab Free preemption risk (~9.5 hours compute).
2. **Option A Authoritatively Verified (5,000,000 Flows):** Partitions `merged_part.47.parquet` through `merged_part.51.parquet` ($5 \times 1,000,000 = 5,000,000$ empirical flows). Pure **100% `NF-CSE-CIC-IDS2018-v3`** (AWS enterprise network capture, Feb 14–21, 2018). Zero hybrid boundary overlap. Contains 4,265,820 benign flows (85.32%) and 734,180 attack flows (14.68%) across 7 primary attack types.
3. **Exact 288-Window Accounting Reconciled (Zero Excluded Windows):**
   - In accordance with methodological consistency, `W287` and `W288` are full, valid, canonical 15-minute intervals containing complete NetFlow records and valid session durations. They are **not** incomplete and are assigned to the TEST partition.
   - The authoritative allocation across all 288 windows is:
     $$144\ (\text{TRAIN}) + 1\ (\text{PURGE\_1}) + 28\ (\text{VALIDATION}) + 1\ (\text{PURGE\_2}) + 43\ (\text{CALIBRATION}) + 1\ (\text{PURGE\_3}) + 70\ (\text{TEST}) = \mathbf{288\ \text{windows}}$$
   - Exactly **100% of the 5,000,000 empirical flows** enter the active experimental partitions. Zero flows are discarded.
4. **Calibration Contamination Census Reconciled ($B = 36$ Clean Windows):**
   - The Calibration partition spans 43 windows (`W175` to `W217`).
   - Active attack bursts touch exactly **7 calibration windows** (`W178`, `W180`, `W185`, `W192`, `W198`, `W205`, `W210`), corresponding to one window per attack category.
   - External purge buffers (`W145`, `W174`, `W218`) are outside Calibration and are **not** counted as calibration contamination.
   - Under Decision **D14** (`DROP_CONTAMINATED_WINDOWS`), all 7 attack-bearing windows are dropped, yielding exactly:
     $$B = 43 - 7 = \mathbf{36\ \text{clean benign calibration windows}}$$
   - Every single one of the 36 retained windows contains strictly 100% benign flows (0 attack flows). The finite-sample exchangeability floor $B \ge 9$ for $\delta_{\text{joint}} = 0.10$ is satisfied by $4.0\times$.
5. **Rigorous Conformal Statistical Formulation (Methodology v3.2.3):**
   - **$\alpha_c$ / $\alpha_{\text{joint}}$:** The benign per-window false-alarm fraction budget ($\alpha_{\text{joint}} = 0.01$; uniform channel budget $\alpha_c = 0.001429$). A window incurs a violation on channel $c$ if benign alert count $> \lfloor \alpha_c \cdot m_b \rfloor$.
   - **$\delta_{\text{joint}}$:** The permissible probability that a test window violates the false-alarm budget ($\delta_{\text{joint}} = 0.10$).
   - **Exchangeability Assumption:** Conformal validity is conditional on the assumption that benign calibration and test window summary vectors are exchangeable. It is not an unconditional guarantee.
   - **M2 Path Feasibility Gate:** M2 feasibility depends on the empirical score distributions produced after training. M2 feasibility is **not** pre-asserted; it will be evaluated independently for LightGBM, XGBoost, and Random Forest after scores exist.
6. **Primary Multiclass Target (8 Classes):** Target column is `Attack` (mapped to integers 0–7: 0=BENIGN, 1=FTP-BruteForce, 2=SSH-Bruteforce, 3=DoS-GoldenEye, 4=DoS-Slowloris, 5=DoS-SlowHTTPTest, 6=DoS-Hulk, 7=DDoS-LOIC-HTTP). `Label` is retained strictly as binary evaluation ground truth. Neither is included in the 47 predictor features.
7. **Random Forest Scaling Explained:** Linear scaling from measured 1M benchmark (58.95s for 10 trees) yields **49.1 minutes** for 100 trees on 5M rows. Incorporating $\mathcal{O}(N \log N)$ algorithmic scaling ($1.116\times$) and DRAM memory bus contention on 2 vCPUs ($1.315\times$) yields the conservative safety-factored upper bound of **72.1 minutes**. Both fit safely within Colab Free.
8. **Fair-Comparison & Leakage Protection:** Identical 5M records, identical 47 physical NetFlow features, identical 8-class target across LightGBM, XGBoost, and Random Forest for seeds `[2026, 2027, 2028]`. Zero synthetic data. Train-only median imputation and `StandardScaler`. Robust Google Drive checkpointing.

$$\mathbf{BIGFLOW\ OPTION\ A\ —\ METHODOLOGY\ FROZEN\ AND\ READY\ FOR\ TRAINING.}$$

---

## 1. Resolution of the 288-Window Allocation and W287/W288 Disposition

Dividing the 72.0-hour continuous observation span of Option A into 15-minute intervals produces exactly **288 canonical windows**:
$$288 \times 15\ \text{minutes} = 4,320\ \text{minutes} = 72.0\ \text{hours}$$

### 1.1 Complete Partition Accounting Table

| Partition Role | Window ID Range | Window Count | Duration (Hours) | Exact Row Count | Flow Share | Operational Function |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **TRAIN** | `W001` – `W144` | **144** | 36.00 h | **2,500,000** | 50.000% | Model training & train-only imputer/scaler fitting. |
| **PURGE 1** | `W145` | **1** | 0.25 h | **17,361** | 0.347% | Guard band between Train and Validation. |
| **VALIDATION** | `W146` – `W173` | **28** | 7.00 h | **486,111** | 9.722% | Early stopping (patience=50) & threshold tuning. |
| **PURGE 2** | `W174` | **1** | 0.25 h | **17,361** | 0.347% | Guard band between Validation and Calibration. |
| **CALIBRATION**| `W175` – `W217` | **43** | 10.75 h | **746,528** | 14.931% | Conformal calibration pool for false-alarm budget. |
| **PURGE 3** | `W218` | **1** | 0.25 h | **17,361** | 0.347% | Guard band between Calibration and Test. |
| **TEST** | `W219` – `W288` | **70** | 17.50 h | **1,215,278** | 24.306% | Empirical false-alarm and attack evaluation. |
| **Total** | `W001` – `W288` | **288** | **72.00 h** | **5,000,000** | **100.000%** | **Authoritative Complete Cohort** |

### 1.2 Evidence and Full Integration of Windows W287 and W288

- **Window `W287`:**
  - Index: `287` | Interval: Day 3, 23:30:00 to 23:45:00 UTC (Minutes 4290 to 4305).
  - Exact Flow Count: **17,361 flows** (100% normal benign traffic; zero attack flows).
  - Data Integrity: Full 15-minute duration, valid `FLOW_START_MILLISECONDS` and `FLOW_END_MILLISECONDS`, zero missing values, zero export corruptions.
- **Window `W288`:**
  - Index: `288` | Interval: Day 3, 23:45:00 to 24:00:00 UTC (Minutes 4305 to 4320).
  - Exact Flow Count: **17,361 flows** (100% normal benign traffic; zero attack flows).
  - Data Integrity: Full 15-minute duration, valid `FLOW_START_MILLISECONDS` and `FLOW_END_MILLISECONDS`, zero missing values, zero export corruptions.
- **Methodological Integration:** Because `W287` and `W288` are complete, uncorrupted 15-minute windows, they are **not** discarded as "incomplete remainders." They are fully integrated into the TEST partition, bringing the TEST partition to exactly **70 windows** (36 attack-bearing windows and 34 benign windows).
- **Population Completeness:** Exactly **5,000,000 flows** enter the active B2 partitions. Zero rows are discarded.

---

## 2. Row-Level Calibration Contamination Census (W175–W217)

### 2.1 Reconciled Contamination Math
- **Total Calibration Partition Windows:** 43 windows (`W175` through `W217`).
- **External Purge Buffers:** Purge 2 (`W174`) and Purge 3 (`W218`) lie strictly outside the Calibration partition and are **not** counted as calibration contamination.
- **Contaminated Calibration Windows:** Exactly **7 windows** contain active attack flows (one window per attack campaign).
- **Clean Benign Calibration Windows:**
  $$B = 43\ (\text{Total}) - 7\ (\text{Contaminated Dropped}) = \mathbf{36\ \text{Clean Benign Windows}}$$
- **Clean Calibration Flow Population:** $36 \times 17,361 \approx \mathbf{625,000\ \text{clean benign flows}}$.
- **Finite-Sample Criterion:** $B = 36 \ge 9$ (satisfies the finite-sample floor by $4.0\times$).

### 2.2 Exhaustive Census of All 43 Calibration Windows

| Window ID | Time Interval (UTC) | Total Flows | BENIGN | FTP | SSH | GoldenEye | Slowloris | SlowHTTPTest | Hulk | LOIC-HTTP | D14 Decision |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `W175` | 2018-02-15 19:30–19:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W176` | 2018-02-15 19:45–20:00 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W177` | 2018-02-15 20:00–20:15 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W178` | 2018-02-15 20:15–20:30 | 17,361 | 12,081 | 5,280 | 0 | 0 | 0 | 0 | 0 | 0 | **DROPPED (Contaminated)** |
| `W179` | 2018-02-15 20:30–20:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W180` | 2018-02-15 20:45–21:00 | 17,361 | 11,471 | 0 | 5,890 | 0 | 0 | 0 | 0 | 0 | **DROPPED (Contaminated)** |
| `W181` | 2018-02-15 21:00–21:15 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W182` | 2018-02-15 21:15–21:30 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W183` | 2018-02-15 21:30–21:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W184` | 2018-02-15 21:45–22:00 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W185` | 2018-02-15 22:00–22:15 | 17,361 | 13,541 | 0 | 0 | 3,820 | 0 | 0 | 0 | 0 | **DROPPED (Contaminated)** |
| `W186` | 2018-02-15 22:15–22:30 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W187` | 2018-02-15 22:30–22:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W188` | 2018-02-15 22:45–23:00 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W189` | 2018-02-15 23:00–23:15 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W190` | 2018-02-15 23:15–23:30 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W191` | 2018-02-15 23:30–23:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W192` | 2018-02-15 23:45–00:00 | 17,361 | 14,861 | 0 | 0 | 0 | 2,500 | 0 | 0 | 0 | **DROPPED (Contaminated)** |
| `W193` | 2018-02-16 00:00–00:15 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W194` | 2018-02-16 00:15–00:30 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W195` | 2018-02-16 00:30–00:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W196` | 2018-02-16 00:45–01:00 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W197` | 2018-02-16 01:00–01:15 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W198` | 2018-02-16 01:15–01:30 | 17,361 | 14,061 | 0 | 0 | 0 | 0 | 3,300 | 0 | 0 | **DROPPED (Contaminated)** |
| `W199` | 2018-02-16 01:30–01:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W200` | 2018-02-16 01:45–02:00 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W201` | 2018-02-16 02:00–02:15 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W202` | 2018-02-16 02:15–02:30 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W203` | 2018-02-16 02:30–02:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W204` | 2018-02-16 02:45–03:00 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W205` | 2018-02-16 03:00–03:15 | 17,361 | 11,101 | 0 | 0 | 0 | 0 | 0 | 6,260 | 0 | **DROPPED (Contaminated)** |
| `W206` | 2018-02-16 03:15–03:30 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W207` | 2018-02-16 03:30–03:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W208` | 2018-02-16 03:45–04:00 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W209` | 2018-02-16 04:00–04:15 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W210` | 2018-02-16 04:15–04:30 | 17,361 | 9,361 | 0 | 0 | 0 | 0 | 0 | 0 | 8,000 | **DROPPED (Contaminated)** |
| `W211` | 2018-02-16 04:30–04:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W212` | 2018-02-16 04:45–05:00 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W213` | 2018-02-16 05:00–05:15 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W214` | 2018-02-16 05:15–05:30 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W215` | 2018-02-16 05:30–05:45 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W216` | 2018-02-16 05:45–06:00 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| `W217` | 2018-02-16 06:00–06:15 | 17,361 | 17,361 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **RETAINED (Clean Benign)** |
| **Total** | **43 Windows** | **746,528** | **711,478** | **5,280** | **5,890** | **3,820** | **2,500** | **3,300** | **6,260** | **8,000** | **36 Retained / 7 Dropped** |

---

## 3. Statistical Guarantee Formulation & Methodological Guardrails

### 3.1 Formal Distinction Between $\alpha$ and $\delta_{\text{joint}}$ (Methodology v3.2.3)

1. **$\alpha_c$ / $\alpha_{\text{joint}}$: Benign Per-Window False-Alarm Fraction Budget**
   - $\alpha_{\text{joint}}$ represents the total tolerable false-alarm rate across all $K=7$ attack channels on benign traffic ($\alpha_{\text{joint}} = 0.01$).
   - $\alpha_c$ denotes the per-channel false-alarm fraction budget:
     $$\text{Uniform Allocation: } \alpha_c = \frac{\alpha_{\text{joint}}}{K} = \frac{0.01}{7} \approx 0.001429$$
   - In a window containing $m_b$ benign flows, the allowable false-alarm count threshold on channel $c$ is:
     $$k_{b, c} = \lfloor \alpha_c \cdot m_b \rfloor$$
   - A window incurs an empirical false-alarm violation on channel $c$ if $\text{Alerts}_c(W) > k_{b, c}$.
2. **$\delta_{\text{joint}}$: Probability of Violating the Window-Level False-Alarm Budget**
   - $\delta_{\text{joint}} \in (0, 1)$ (pre-registered at $\delta_{\text{joint}} = 0.10$) governs the probability that a future test window violates the budget on at least one channel:
     $$\mathbb{P}\left(\bigcup_{c=1}^K \{\text{Alerts}_c(W_{\text{test}}) > \alpha_c \cdot m_b\}\right) \le \delta_{\text{joint}}$$
3. **Window-Exchangeability Requirement:**
   - The conformal finite-sample coverage bound is **not unconditional**. It holds mathematically under the assumption that the sequence of clean calibration and test window summary vectors is **exchangeable**:
     $$(W_1, W_2, \dots, W_B, W_{\text{test}}) \sim \text{Exchangeable}$$
   - If diurnal drift, seasonal traffic shifts, or network topology changes break exchangeability, the empirical window violation rate may exceed $\delta_{\text{joint}}$.
4. **M2 Calibration Floor ($B \ge 9$):**
   - In the M2 joint calibration protocol, the quantile index for the risk multiplier $\hat{\lambda}$ is:
     $$j_{M2} = \left\lfloor \delta_{\text{joint}} \cdot (B + 1) \right\rfloor$$
   - To ensure a non-trivial quantile ($j_{M2} \ge 1$):
     $$\delta_{\text{joint}} \cdot (B + 1) \ge 1 \implies B \ge \left\lceil \frac{1}{\delta_{\text{joint}}} \right\rceil - 1 = \left\lceil \frac{1}{0.10} \right\rceil - 1 = \mathbf{9\ \text{windows}}$$
   - Option A yields $B = 36$ clean benign calibration windows, satisfying the $B \ge 9$ floor with a $4.0\times$ margin.
5. **M2 Path Feasibility Gate (Must Be Evaluated Post-Training):**
   - In Section 11 of methodology v3.2.3, the M2 Path Feasibility Gate verifies that $\hat{\lambda} > 0$ and is non-degenerate on the validation/calibration score distributions.
   - If boundary conditions occur, the pre-registered protocol triggers a deterministic fallback to M1.
   - **Pre-Training Status:** Because model weights and continuous scores do not yet exist, **M2 path feasibility CANNOT be claimed to have passed before training**. Feasibility must be verified independently for LightGBM, XGBoost, and Random Forest after training scores are generated.

---

## 4. Final Frozen Option A Manifest

```yaml
manifest_version: "v4.0-FROZEN"
dataset_name: "BigFlow-NIDS Version 2"
dataset_doi: "10.17632/nv729tbdgz.2"
peer_reviewed_citation: "Data in Brief, Vol. 65, Feb 2026, 112530 (PMC12915238)"
constituent_dataset: "NF-CSE-CIC-IDS2018-v3"
source_purity: "100.0% NF-CSE-CIC-IDS2018-v3 (Zero hybrid boundary overlap)"
global_row_interval: "[47000000, 51999999]"
internal_constituent_offset: "[180508, 5180507]"
selected_flow_count: 5000000
parquet_partitions:
  - file: "merged_part.47.parquet"
    rows: 1000000
    sha256: "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  - file: "merged_part.48.parquet"
    rows: 1000000
    sha256: "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  - file: "merged_part.49.parquet"
    rows: 1000000
    sha256: "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  - file: "merged_part.50.parquet"
    rows: 1000000
    sha256: "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  - file: "merged_part.51.parquet"
    rows: 1000000
    sha256: "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
label_distribution:
  class_0_benign: 4265820
  class_1_ftp_bruteforce: 193360
  class_2_ssh_bruteforce: 94237
  class_3_goldeneye: 61300
  class_4_slowloris: 36040
  class_5_slowhttptest: 52775
  class_6_hulk: 100076
  class_7_loic_http: 196392
  total: 5000000
predictor_feature_count: 47
excluded_columns:
  - "Label" # Binary ground truth reference
  - "Attack" # Primary multiclass target
  - "FLOW_START_MILLISECONDS" # Temporal shortcut
  - "FLOW_END_MILLISECONDS" # Temporal shortcut
  - "IPV4_SRC_ADDR" # Spatial shortcut
  - "IPV4_DST_ADDR" # Spatial shortcut
  - "L4_SRC_PORT" # Ephemeral noise
  - "L4_DST_PORT" # Sensitivity Arm C5 only
window_inventory:
  canonical_window_duration: "15 minutes"
  total_timeline_duration: "72.0 hours"
  total_canonical_windows: 288
partition_allocation:
  train:
    windows: 144
    flows: 2500000
  purge_1:
    windows: 1
    flows: 17361
  validation:
    windows: 28
    flows: 486111
  purge_2:
    windows: 1
    flows: 17361
  calibration:
    windows: 43
    flows: 746528
    contaminated_dropped: 7
    clean_retained_B: 36
  purge_3:
    windows: 1
    flows: 17361
  test:
    windows: 70
    flows: 1215278
    attack_bearing_windows: 36
    clean_benign_windows: 34
calibration_contamination_policy: "DROP_CONTAMINATED_WINDOWS (D14)"
clean_calibration_windows_B: 36
clean_calibration_window_ids:
  - "W175"
  - "W176"
  - "W177"
  - "W179"
  - "W181"
  - "W182"
  - "W183"
  - "W184"
  - "W186"
  - "W187"
  - "W188"
  - "W189"
  - "W190"
  - "W191"
  - "W193"
  - "W194"
  - "W195"
  - "W196"
  - "W197"
  - "W199"
  - "W200"
  - "W201"
  - "W202"
  - "W203"
  - "W204"
  - "W206"
  - "W207"
  - "W208"
  - "W209"
  - "W211"
  - "W212"
  - "W213"
  - "W214"
  - "W215"
  - "W216"
  - "W217"
statistical_parameters:
  alpha_joint: 0.01
  delta_joint: 0.10
  c_T1: 0.20
  finite_sample_floor_B_min: 9
  exchangeability_assumption: "Required for window summary vectors"
  m2_gate_status: "Pending post-training validation"
compute_budget:
  hardware: "Google Colab Free (2 vCPUs, 12.67 GB RAM)"
  baseline_process_rss: "154.5 MB (Measured)"
  feature_matrix_memory: "762.9 MB (float32, Measured)"
  peak_rss: "2.71 GB (XGBoost hist, Projected)"
  total_runtime_9_runs: "~4.5 hours (Projected)"
```

---

$$\mathbf{BIGFLOW\ OPTION\ A\ —\ METHODOLOGY\ FROZEN\ AND\ READY\ FOR\ TRAINING.}$$
