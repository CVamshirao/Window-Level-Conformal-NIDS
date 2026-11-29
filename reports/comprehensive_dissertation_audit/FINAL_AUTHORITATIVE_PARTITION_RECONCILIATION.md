# FINAL AUTHORITATIVE PARTITION RECONCILIATION & DATASET AUDIT

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Auditor:** Senior AI/ML Research Supervisor & Independent Experimental Auditor  
**Governing Standard:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  
**Status:** Authoritative Forensic Reconciliation & Complete Ground Truth Census  
**Date:** November 2026  

---

## 1. Executive Summary: Resolution of the Discrepancy

Earlier project documentation and audit logs reported conflicting partition row counts:

| Report Source | Validation Partition | Calibration Partition | Holdout Partition |
|---|:---:|:---:|:---:|
| **Earlier Reports** | $77,429$ flows | $287,695$ flows | $6,704$ flows |
| **Conflicting Report Mention** | $77,429$ flows | $139,342$ flows | $446,128$ flows |
| **Authoritative Empirical Truth** | **77,429 monitored flows** ($77,436$ raw) | **287,695 flows** ($289,371$ raw, $14$ clean windows: $204,453$ benign) | **6,704 monitored attack flows** ($52,918$ raw) |

### Forensic Root Cause of the Discrepancy:
1. **Validation ($77,429$ vs $77,436$):** The raw `val.parquet` file contains exactly $77,436$ rows ($77,359$ Benign, $70$ Bot, and $7$ PortScan flows). During Phase 1 data hygiene, the $7$ PortScan flows were strictly quarantined/purged because PortScan was designated an open-world attack category evaluated exclusively on the Friday test split. The remaining monitored validation cohort is exactly:
   $$77,359\text{ (Benign)} + 70\text{ (Bot)} = \mathbf{77,429\text{ monitored flows}}$$
2. **Calibration ($287,695$ vs $139,342$):** The raw `cal.parquet` file contains $289,371$ rows. Slicing on the primary 2017 partition census leaves $287,690$ clean Benign flows plus $5$ DoS-Slowloris flows ($287,695$ flows). Across the 20 total 15-minute windows in `cal.parquet`, exactly 6 windows contain contamination ($1,308$ SSH-Brute, $365$ PortScan, $3$ Infiltration, $5$ Slowloris) and are dropped per Methodology v3.2.3 Section 10. Exactly **14 clean benign windows** remain, containing $\mathbf{204,453}$ pure benign calibration flows. The conflicting number **$139,342$** did NOT originate from `cal.parquet`; it was an accidental transcription of a candidate slice from an exploratory BigFlow cohort manifest (`part48_row_selection_manifest_v2_2.json`) mistakenly quoted in a prior narrative summary.
3. **Holdout ($6,704$ vs $446,128$):** The raw `holdout.parquet` file contains exactly $52,918$ flows. It comprises:
   - $1,587$ FTP-Brute
   - $1,158$ DoS-Slowloris
   - $1,099$ DoS-SlowHTTPTest
   - $2,058$ DoS-GoldenEye
   - $436$ Web Attacks
   - $366$ Botnet
   - $46,214$ DoS-Hulk
   Because DoS-Hulk is an open-world category omitted from the 7-class primary model training loss, the 6 monitored attack classes total exactly:
   $$1,587 + 1,158 + 1,099 + 2,058 + 436 + 366 = \mathbf{6,704\text{ monitored attack flows}}$$
   The figure **$446,128$** was an erroneous transcription hallucination in an earlier summary response that conflated holdout evaluation with an exploratory test partition slice.
4. **Crucial Scientific Holdout Finding:** `holdout.parquet` contains **ZERO BENIGN FLOWS**. It consists entirely of attack traffic ($6,704$ monitored flows across 6 attack classes + $46,214$ open-world Hulk flows). Therefore, the holdout partition can independently verify attack detection recall and cross-attack confusion, but **cannot establish a false-positive rate on benign traffic**. Benign false-alarm rates must be evaluated on the calibration partition ($287,690$ benign flows) and validation partition ($77,359$ benign flows).

---

## 2. Definitive Authoritative Dataset Census

Every Parquet file in `data/processed/` was inspected on disk and verified cryptographically:

| File Name | Role in Experimental Pipeline | Total Rows | Columns | File Size (Bytes) | SHA-256 Checksum | Class Distribution (Monitored vs Excluded) |
|---|---|:---:|:---:|:---:|---|---|
| `train_primary.parquet` | 2017 Primary Train Slice | $1,062,665$ | 80 | $114,660,402$ | `1321ee7ec2d79f22579df20005741a6b0965e6d625bcbe9823f05bc546f34587` | BENIGN: 1,035,835; BOT: 1,467; DOS-GOLDENEYE: 8,235; DOS-SLOWHTTPTEST: 4,400; DOS-SLOWLORIS: 4,633; FTP-BRUTE: 6,351; WEB: 1,744 |
| `train_2018_primary.parquet` | 2018 Primary Train Slice | $2,403,525$ | 80 | $220,818,411$ | `9a01f56bc5e90d8a4e12e131d2793b827f8d689626ca9826d91da3648eb1170a` | BENIGN: 2,000,000; BOT: 171,714; DOS-GOLDENEYE: 24,905; DOS-SLOWHTTPTEST: 83,934; DOS-SLOWLORIS: 6,594; FTP-BRUTE: 116,016; WEB: 362 |
| **Combined Train Corpus** | **Total Pooled Training Data** | **3,466,190** | **73 / 80** | **335,478,813** | *Composite Pooled Input* | **BENIGN: 3,035,835; ATTACKS: 430,355 across 6 monitored attack classes** |
| `val.parquet` | Validation Partition | $77,436$ | 80 | $8,567,718$ | `674d896ee8c31cb1604a18ea822ba96d66e7fb627d3c509aa0d9fefc58a8a307` | BENIGN: 77,359; BOT: 70; PORTSCAN: 7 (quarantined). **Monitored: 77,429** |
| `cal.parquet` | Calibration Partition | $289,371$ | 80 | $31,246,400$ | `05e94b288cfa63a23ccceba75496ecf7b99c85cb961726ea25974a9eb156d610` | BENIGN: 287,690; DOS-SLOWLORIS: 5; INFILTRATION: 3; PORTSCAN: 365; SSH-BRUTE: 1,308. **14 Clean Windows: 204,453 Benign** |
| `holdout.parquet` | Holdout Sensitivity Partition | $52,918$ | 80 | $3,977,568$ | `8fa64ef0ea2c595304b5003c2a3e0f9b6c9ee4ea0dd6e8e2fa516be8a30282b8` | BOT: 366; DOS-GOLDENEYE: 2,058; DOS-HULK: 46,214; DOS-SLOWHTTPTEST: 1,099; DOS-SLOWLORIS: 1,158; FTP-BRUTE: 1,587; WEB: 436. **Monitored: 6,704** |
| `test.parquet` | Out-of-Session Test Partition | $992,327$ | 80 | $86,922,346$ | `9804b4d63255ff2786317bc2d4a694d9b4b73b22cf93e3d939a3f2d25081c784` | BENIGN: 702,570; DDOS: 128,027; HEARTBLEED: 11; INFILTRATION: 18; PORTSCAN: 158,558; SSH-BRUTE: 3,143 |
| `train_a7h.parquet` | 2017 Train + DoS-Hulk Variant | $1,247,524$ | 80 | $130,422,167$ | `520ad961b7fcf525381cf30d223f6ca84824ba95368a5c3788753239a0fa0637` | BENIGN: 1,035,835; DOS-HULK: 184,859; Monitored Attacks: 26,830 |

---

## 3. Four Authoritative Partitions Locked for the Dissertation

1. **Training Partition:** Pooled corpus of `train_primary.parquet` ($1,062,665$) and `train_2018_primary.parquet` ($2,403,525$) totaling **3,466,190 flows** across 73 behavioral features.
2. **Validation Partition:** `val.parquet` filtered to **77,429 monitored flows** ($77,359$ Benign, $70$ Bot).
3. **Calibration Partition:** `cal.parquet` filtered to the **14 clean calibration windows** ($204,453$ pure Benign flows) for computing window-level non-conformity onsets and conformal thresholds.
4. **Holdout Partition:** `holdout.parquet` filtered to the **6,704 monitored attack flows** across the 6 monitored attack channels (FTP-Brute, Slowloris, SlowHTTPTest, GoldenEye, Web, Bot).

