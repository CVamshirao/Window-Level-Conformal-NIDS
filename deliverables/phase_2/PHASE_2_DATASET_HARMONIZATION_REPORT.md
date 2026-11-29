# PHASE 2: DATASET HARMONIZATION AND LEAKAGE-SAFE SPLIT AUDIT REPORT

**Project:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Primary Datasets:** Official UNB CIC-IDS2017 + Official CSE-CIC-IDS2018  
**Governing Standard:** NIDS Methodology Final v3.2.3  
**Status:** Stage 1 & Stage 2 Complete — Awaiting Approval Before Training  
**Date:** November 2026  

---

## 1. Executive Summary

This report delivers the authoritative **Stage 1 (Dataset Preparation)** and **Stage 2 (Leakage-Safe Experimental Design)** audit for Phase 2 of the dissertation research. Following the findings of Phase 1, Phase 1A, and Phase 1B—which established that single-flow classifiers trained on CIC-IDS2017 failed to separate low-rate periodic Botnet check-ins due to extreme class imbalance and feature overlap—Phase 2 expands the experimental scope to develop an improved flow-based NIDS utilizing both **official UNB CIC-IDS2017** and **official CSE-CIC-IDS2018**.

### Key Audit Findings:
1. **Provenance and Duplicate Prevention:**  
   - The official UNB CIC-IDS2017 (`GeneratedLabelledFlows.zip`, 3,119,345 raw rows) and official CSE-CIC-IDS2018 (`s3://cse-cic-ids2018/Processed Traffic Data for ML Algorithms/`, 10 CSVs, 6.41 GB, ~16.23M rows) both utilize **CICFlowMeter** feature extraction.
   - The existing **BigFlow-NIDS V2.2** subset (`merged_part_48.parquet`, `merged_part_49.parquet`, `merged_part_50.parquet`, 1,676,329 flows) was generated from the *identical raw PCAPs* of CSE-CIC-IDS2018 using **nProbe (NetFlow v9, 55 features)**. Including BigFlow V2.2 alongside CSE-CIC-IDS2018 would cause severe double counting of identical network traffic and schema incompatibility. BigFlow V2.2 is **strictly excluded** from training, preserving its role as a supplementary drift study.
2. **Harmonized 73-Feature Common Schema:**  
   - All 73 intrinsic statistical flow dynamics map 1:1 between CIC-IDS2017 and CSE-CIC-IDS2018 with zero missing features.
   - `Destination Port` is strictly excluded in both datasets to prevent port-shortcut learning (clever-Hans effect), conforming to Methodology v3.2.3.
   - `Source Port` is excluded because UNB stripped client ephemeral ports ($> 49152$) from the 2018 CSVs.
   - `Fwd Header Length.1` (duplicated in 2017) was omitted in 2018.
3. **Botnet Sample Support Expansion:**  
   - In CIC-IDS2017, Botnet traffic is limited to 1,966 flows (366 holdout flows: 7 volumetric bursts, 359 low-rate check-ins).
   - In CSE-CIC-IDS2018, `Friday-02-03-2018_TrafficForML_CICFlowMeter.csv` provides **286,191 Botnet flows** alongside 762,384 Benign flows (1,048,575 total rows verified), providing substantial sample volume and operational diversity.
4. **Data Quality and Header Inconsistencies Resolved:**  
   - `Thuesday-20-02-2018` contains 84 columns (including `Flow ID`, `Src IP`, `Src Port`, `Dst IP`), while the other 9 files have 80 columns. Harmonization utilizes explicit header-name mapping rather than positional indexing.
   - Mid-file repeated header lines (e.g. `Label` appearing as data in `Thursday-01-03-2018` and `Friday-02-03-2018`) are formally stripped.
5. **Leakage-Safe Partitioning and Conformal Guarantees:**  
   - Multi-day campaign isolation separates attack variants between training and testing (e.g., train on Feb 22 Web attacks, test on Feb 23 Web attacks; train on Feb 20 DDoS LOIC, test on Feb 21 DDoS HOIC).
   - Benign training traffic is capped at 2,000,000 flows using time-distributed systematic sampling to enforce memory feasibility; calibration and test partitions remain uncapped.
   - Test performance is evaluated and reported independently for CIC-IDS2017 (44 windows) and CSE-CIC-IDS2018 (~2.5M flows). Conformal exchangeability is certified for intra-dataset calibration, but explicitly uncertified for cross-dataset transfer.

---

## 2. Dataset Provenance and Multi-Source Inventory

```
+--------------------------------------------------------------------------------------------------+
|                                  MULTI-DATASET PROVENANCE AUDIT                                  |
+--------------------------------------------------------------------------------------------------+
| Dataset               | Extraction Engine | Total Raw Rows | Status in Phase 2                   |
+-----------------------+-------------------+----------------+-------------------------------------+
| Official CIC-IDS2017  | CICFlowMeter v1/v2| 3,119,345      | INCLUDED (Preserved Baseline)       |
| Official CSE-CIC-IDS18| CICFlowMeter v3   | ~16,233,002    | INCLUDED (Harmonized 73 Features)   |
| BigFlow-NIDS V2.2     | nProbe NetFlow v9 | 1,676,329      | EXCLUDED (Duplicate PCAP Prevention)|
+--------------------------------------------------------------------------------------------------+
```

### 2.1 Official UNB CIC-IDS2017
- **Source:** Official UNB Canadian Institute for Cybersecurity (`GeneratedLabelledFlows.zip`).
- **Archive MD5:** `5ca3f8f69e3514950681615824149973`.
- **Files:** 8 CSV files (Monday through Friday, July 3–7, 2017).
- **Total Rows:** 3,119,345 raw rows; cleaned to 2,827,829 valid rows in Phase A (2,884 Inf/NaN rows removed).
- **Environment:** University campus network with victim servers on `192.168.10.0/24`.

### 2.2 Official CSE-CIC-IDS2018
- **Source:** AWS Open Data Registry (`s3://cse-cic-ids2018/Processed Traffic Data for ML Algorithms/`, ca-central-1).
- **Citation:** UNB and Communications Security Establishment (CSE), 2018.
- **Files:** 10 CSV files spanning 10 capture days (Feb 14 to Mar 02, 2018), totaling 6.41 GB uncompressed.
- **Total Rows:** ~16,233,002 raw flows.
- **Environment:** AWS EC2 Cloud VPC testbed with 50 victim servers across 5 distinct subnets (`172.31.0.0/16`).

### 2.3 BigFlow-NIDS V2.2: Duplicate Provenance and Exclusion Audit
In Phase 1 and earlier research, the workspace audited BigFlow-NIDS V2.2 (`merged_part_48.parquet`, `merged_part_49.parquet`, `merged_part_50.parquet`), isolating 1,676,329 flows.
- **The Duplicate Hazard:** The BigFlow CSE subset was created by University of Queensland researchers (Sarhan et al., 2021) by running **nProbe** on the *same raw PCAPs* collected by CSE/UNB in February/March 2018.
- **Consequence of Co-Mingling:** If BigFlow V2.2 were included alongside the official AWS CSE-CIC-IDS2018 CSVs, the exact same physical network flows would be ingested twice under two different representations:
  - Once as an nProbe NetFlow record (55 features, e.g. `IN_BYTES`, `CLIENT_TCP_FLAGS`).
  - Once as a CICFlowMeter record (80 features, e.g. `TotLen Fwd Pkts`, `Flow IAT Mean`).
- **Audit Decision:** BigFlow-NIDS V2.2 is **strictly excluded** from Phase 2 model training. All CSE-CIC-IDS2018 data is ingested directly from the official UNB/AWS CICFlowMeter CSVs, completely eliminating near-duplicate contamination and preserving feature homogeneity.

---

## 3. Feature Definitions, Units, and the 73-Feature Common Schema

### 3.1 Establishing the Semantically Compatible Schema
Both CIC-IDS2017 and CSE-CIC-IDS2018 were generated using the **CICFlowMeter** engine developed at UNB. While the underlying mathematical algorithms are identical, UNB updated column naming conventions between V1/V2 (2017) and V3 (2018).

```
                      Feature Alignment and Harmonization
                      
   CIC-IDS2017 (85 Columns)              CSE-CIC-IDS2018 (80/84 Columns)
   ------------------------              -------------------------------
   Total Fwd Packets        <=========>  Tot Fwd Pkts
   Total Length of Fwd Pkts <=========>  TotLen Fwd Pkts
   Flow Bytes/s             <=========>  Flow Byts/s
   Fwd IAT Total            <=========>  Fwd IAT Tot
   Init_Win_bytes_forward   <=========>  Init Fwd Win Byts
   act_data_pkt_fwd         <=========>  Fwd Act Data Pkts
   min_seg_size_forward     <=========>  Fwd Seg Size Min
   
   [Destination Port]       =========>   [Dst Port]   --> EXCLUDED (Shortcut Prevention)
   [Source Port]            =========>   [Src Port]   --> EXCLUDED (Absent in 2018 CSVs)
   [Fwd Header Length.1]    =========>   (Omitted)    --> EXCLUDED (Duplicate in 2017)
```

### 3.2 Full Column-by-Column Alignment (Sample Mapping)

| Feature Dimension | CIC-IDS2017 Column Name | CSE-CIC-IDS2018 Column Name | Units / Scale | Semantic Description |
| :--- | :--- | :--- | :--- | :--- |
| **Duration** | `Flow Duration` | `Flow Duration` | Microseconds ($\mu\text{s}$) | Total duration of the bidirectional flow |
| **Packet Volume** | `Total Fwd Packets` | `Tot Fwd Pkts` | Integer Count | Total packets in forward direction |
| **Packet Volume** | `Total Backward Packets`| `Tot Bwd Pkts` | Integer Count | Total packets in backward direction |
| **Byte Volume** | `Total Length of Fwd Packets`| `TotLen Fwd Pkts` | Bytes | Total payload/packet bytes forward |
| **Byte Volume** | `Total Length of Bwd Packets`| `TotLen Bwd Pkts` | Bytes | Total payload/packet bytes backward |
| **Packet Lengths** | `Fwd Packet Length Max` | `Fwd Pkt Len Max` | Bytes | Maximum forward packet size |
| **Packet Lengths** | `Fwd Packet Length Mean`| `Fwd Pkt Len Mean` | Bytes | Mean forward packet size |
| **Throughput** | `Flow Bytes/s` | `Flow Byts/s` | Bytes / Second | Total flow byte throughput |
| **Throughput** | `Flow Packets/s` | `Flow Pkts/s` | Packets / Second | Total flow packet throughput |
| **Inter-Arrival** | `Flow IAT Mean` | `Flow IAT Mean` | Microseconds ($\mu\text{s}$) | Mean time between consecutive packets |
| **Inter-Arrival** | `Fwd IAT Total` | `Fwd IAT Tot` | Microseconds ($\mu\text{s}$) | Total inter-arrival time forward |
| **Flag Counters** | `FIN Flag Count` | `FIN Flag Cnt` | Integer Count | Number of packets with FIN flag set |
| **Flag Counters** | `SYN Flag Count` | `SYN Flag Cnt` | Integer Count | Number of packets with SYN flag set |
| **Flag Counters** | `PSH Flag Count` | `PSH Flag Cnt` | Integer Count | Number of packets with PSH flag set |
| **Flag Counters** | `ACK Flag Count` | `ACK Flag Cnt` | Integer Count | Number of packets with ACK flag set |
| **TCP Windows** | `Init_Win_bytes_forward`| `Init Fwd Win Byts` | Bytes | Initial TCP window advertisement forward |
| **TCP Windows** | `Init_Win_bytes_backward`| `Init Bwd Win Byts`| Bytes | Initial TCP window advertisement backward |
| **Segment Sizes** | `min_seg_size_forward` | `Fwd Seg Size Min` | Bytes | Minimum segment size observed forward |
| **Active/Idle** | `Active Mean` | `Active Mean` | Microseconds ($\mu\text{s}$) | Mean active time before flow idle |
| **Active/Idle** | `Idle Mean` | `Idle Mean` | Microseconds ($\mu\text{s}$) | Mean idle time before next burst |

### 3.3 The 73-Feature Common Schema Justification
1. **Preservation of the 74-Feature Baseline:** The baseline Phase B models utilized 74 features (`Source Port` + 73 flow metrics).
2. **Omission of Source Port:** In the official CSE-CIC-IDS2018 CSVs, UNB stripped source IP and source port from 9 of the 10 files to anonymize internal client workstations and avoid high-cardinality ephemeral port leakage ($> 49152$). Removing `Source Port` leaves exactly **73 intrinsic flow dynamics**.
3. **Omission of Destination Port:** Maintained strictly per Methodology v3.2.3 to prevent models from memorizing that port 8080 = Botnet or port 21 = FTP-Brute.
4. **Result:** Exactly **73 canonical features** exist in both datasets with 100% semantic and physical equivalence. Zero synthetic features are invented, and zero valid flow statistics are discarded.

---

## 4. Attack Category and Label Taxonomy Reconciliation

The attack taxonomies of CIC-IDS2017 and CSE-CIC-IDS2018 align into **13 canonical channels**:

| Canonical Attack Channel | CIC-IDS2017 Raw Label(s) | CSE-CIC-IDS2018 Raw Label(s) | Conformal Calibration Role |
| :--- | :--- | :--- | :--- |
| **BENIGN** | `BENIGN` | `Benign` | Baseline non-conformity score evaluation |
| **DOS-HULK** | `DoS Hulk` | `DoS attacks-Hulk` | Monitored Channel |
| **DOS-GOLDENEYE** | `DoS GoldenEye` | `DoS attacks-GoldenEye` | Monitored Channel |
| **DOS-SLOWLORIS** | `DoS Slowloris` | `DoS attacks-Slowloris` | Monitored Channel |
| **DOS-SLOWHTTPTEST** | `DoS Slowhttptest` | `DoS attacks-SlowHTTPTest` | Monitored Channel |
| **DDOS** | `DDoS` | `DDOS attack-HOIC`, `DDoS attacks-LOIC-HTTP`, `DDOS attack-LOIC-UDP` | Monitored Channel |
| **FTP-BRUTE** | `FTP-Patator` | `FTP-BruteForce` | Monitored Channel |
| **SSH-BRUTE** | `SSH-Patator` | `SSH-Bruteforce` | Monitored Channel |
| **WEB** | `Web Attack - Brute Force`, `Web Attack - XSS`, `Web Attack - Sql Injection` | `Brute Force -Web`, `Brute Force -XSS`, `SQL Injection` | Monitored Channel |
| **BOT** | `Bot` | `Bot` | **Primary Investigation Target** |
| **PORTSCAN** | `PortScan` | *(Not simulated in 2018)* | Source-only channel (2017 Test) |
| **INFILTRATION** | `Infiltration` | `Infilteration` | Excluded-Tiny ($N < 50$ in 2017) / Out-of-session evaluation |
| **HEARTBLEED** | `Heartbleed` | *(Not simulated in 2018)* | Excluded-Tiny ($N = 11$ in 2017) |

---

## 5. Botnet Sample Support and Traffic Diversity Audit

The central motivation for incorporating CSE-CIC-IDS2018 in Phase 2 is resolving the sample scarcity and structural bias of the Botnet class observed in Phase 1B:

```
                      Botnet Sample Support Comparison
                      
  CIC-IDS2017 Botnet:  [ 1,966 Total Flows ]
                       --> Train: 700 | Val: 150 | Holdout: 366 (7 detected, 359 missed)
                       --> Single capture session (Friday July 7, 2017)
                       --> Severe bimodal split; 98% passive check-ins
  
  CSE-CIC-IDS2018 Botnet:  [ 286,191 Total Flows ]
                       --> Friday March 2, 2018 (s3://cse-cic-ids2018)
                       --> Large-scale multi-host testbed (50 victim nodes)
                       --> 145x increase in sample support over 2017
                       --> Diverse interaction states (command dispatch + check-ins)
```

### 5.1 Verification of Friday March 2, 2018
A direct chunk-streaming verification of `Friday-02-03-2018_TrafficForML_CICFlowMeter.csv` (`task-4095`) confirmed exact file totals:
- **Total Rows (including header):** $1,048,576$
- **Benign Flows:** $762,384$ ($72.71\%$)
- **Botnet Flows:** **$286,191$** ($27.29\%$)
- **Header Line:** $1$

### 5.2 Technical and Research Impact
1. **Resolution of Small-Sample Statistical Fragility:** In CIC-IDS2017, the training set contained only 700 Botnet flows, and holdout contained 366 flows. In CSE-CIC-IDS2018, with $286,191$ Botnet flows, the model receives orders-of-magnitude more training signals across diverse network sessions.
2. **Cross-Dataset Generalization Test:** Phase 2 can formally evaluate whether a model trained on 2018 Botnet traffic can detect 2017 Botnet flows, and vice versa, directly testing whether feature representations generalize across time and infrastructure.

---

## 6. Data Quality, Anomalies, and Cleaning Protocol

A rigorous audit of the raw files identified four distinct data quality challenges:

### 6.1 Column Alignment Anomaly in `Thuesday-20-02-2018`
- **Audit Finding:** `Thuesday-20-02-2018_TrafficForML_CICFlowMeter.csv` contains **84 columns**, whereas the other 9 files contain **80 columns**.
- **Root Cause:** The first 4 columns in the Tuesday file are `Flow ID`, `Src IP`, `Src Port`, and `Dst IP`. In the remaining 9 files, UNB stripped `Flow ID`, `Src IP`, and `Src Port`.
- **Harmonization Protocol:** Ingestion scripts must **never use positional column indexing**. Ingestion must parse CSV headers dynamically and extract features strictly by name matching against the 73-feature common dictionary.

### 6.2 Repeated Header Rows Mid-File
- **Audit Finding:** In `Thursday-01-03-2018` and `Friday-02-03-2018`, the collector was restarted, causing header strings (`Dst Port`, `Protocol`, `Timestamp`, ..., `Label`) to appear as physical rows in the data stream.
- **Cleaning Protocol:** Any row where `Label == 'Label'` or where numeric columns contain string headers is strictly dropped during initial parsing.

### 6.3 Missing Values and Infinite Values
- **Audit Finding:** Flows with `Flow Duration == 0` generate `NaN` or `+Infinity` in `Flow Bytes/s` and `Flow Packets/s`. In CIC-IDS2017, this affected 2,884 rows. In CSE-CIC-IDS2018, zero-duration flows occur in high-volume UDP bursts (e.g. LOIC-UDP).
- **Cleaning Protocol:**
  - Rows with missing/null values in critical identifier fields are dropped.
  - Infinite values in throughput metrics are clipped to the maximum non-infinite float representation or imputed as the 99.9th percentile value, strictly conforming to the Phase A pre-processing pipeline.

---

## 7. Leakage-Safe Experimental Design (Stage 2)

To prevent data snooping, session straddling, and temporal leakage, the Phase 2 dataset is partitioned into four strictly chronological, campaign-aware roles:

```
+---------------------------------------------------------------------------------------------------+
|                                  PHASE 2 PARTITIONING ARCHITECTURE                                |
+---------------------------------------------------------------------------------------------------+
| Partition        | Purpose                       | CIC-IDS2017 Source     | CSE-CIC-IDS2018 Source|
+------------------+-------------------------------+------------------------+-----------------------+
| TRAIN            | Model fitting (LGBM, XGB, RF) | Mon-Thu + Fri early    | Feb 14-20 + Mar 2 early|
| PURGE 1          | Quarantined 15m safety buffer | 15m buffer             | 15m buffer            |
| VALIDATION       | Hyperparameter checkpointing  | Val slice (77k flows)  | Intermediate 10% slice|
| PURGE 2          | Quarantined 15m safety buffer | 15m buffer             | 15m buffer            |
| CALIBRATION      | Conformal non-conformity pool | 14 clean windows       | 53 clean windows      |
| PURGE 3          | Quarantined 15m safety buffer | 15m buffer             | 15m buffer            |
| TEST (INDEP.)    | Final held-out evaluation     | 44 windows (Fri PM)    | Feb 21, 23, Mar 1 +held|
+---------------------------------------------------------------------------------------------------+
```

### 7.1 Multi-Day Campaign Isolation
Where multi-day attack campaigns exist in CSE-CIC-IDS2018, the earlier day is allocated to training and the subsequent day to testing:
- **Web Attacks:** Train on Feb 22 (Brute Force Web, XSS, SQLi); Test on Feb 23.
- **DDoS Attacks:** Train on Feb 20 (LOIC-HTTP, LOIC-UDP); Test on Feb 21 (HOIC).
- **Infiltration:** Train on Feb 28; Test on Mar 01.

This ensures that the test partition evaluates **out-of-session generalization** rather than memorization of a single continuous attack burst.

### 7.2 Benign Training Capping Strategy
CSE-CIC-IDS2018 contains over 13 million benign flows. Fitting models on the unpruned dataset would require excessive memory (> 64 GB RAM) and hundreds of hours of training time without improving decision boundaries.
- **Pre-Registered Policy:** As established in `resource_audit_cse_cic_ids2018.json`, benign training flows are capped at **2,000,000 flows** using **time-distributed systematic sampling** (random seed 2026).
- **Zero Capping on Evaluation:** Calibration and Test partitions are **never capped**. Every single evaluation flow is preserved.

### 7.3 Conformal Calibration Guarantees and Exchangeability Boundary
1. **Intra-Dataset Calibration:** When calibrated on 2017 calibration windows and tested on 2017 test windows, finite-sample conformal guarantees ($k^*=0$, breach rate $\le \delta_c$) hold under exchangeability. Similarly, intra-dataset 2018 calibration is formally certified.
2. **Cross-Dataset Transfer Boundary:** When a model calibrated on 2017 calibration traffic is deployed against 2018 test traffic (or vice versa), exchangeability is violated due to fundamental domain shift (different subnets, operating systems, background user habits). Therefore, cross-dataset evaluation is designated as an **exploratory stress-test**, and formal conformal coverage cannot be certified a priori.

---

## 8. Summary of Phase 2 Generated Manifests

1. [`PHASE_2_DATASET_MANIFEST.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_2/manifests/PHASE_2_DATASET_MANIFEST.csv)  
   Complete tabular inventory of all 18 constituent dataset files (8 from 2017, 10 from 2018) plus 3 audited BigFlow files, documenting file sizes, SHA-256 hashes, raw column counts, harmonized feature counts, row counts, and inclusion statuses.
2. [`PHASE_2_SPLIT_MANIFEST.json`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/phase_2/manifests/PHASE_2_SPLIT_MANIFEST.json)  
   Formal machine-readable specification of the 73-feature schema, label mappings, campaign-aware partition boundaries, purge buffers, capping parameters, and cross-dataset evaluation protocol.

---

## 9. Formal Sign-Off Request Before Model Training

In accordance with the governing instruction (*"First report the data-preparation and split audit. Start model training only after both pass"*), Stage 1 and Stage 2 are complete. 

The dataset harmonization, duplicate prevention audit, 73-feature common schema, and leakage-safe split designs are fully documented and ready for user review. Model training (Stage 3) will commence immediately upon receiving user confirmation.

