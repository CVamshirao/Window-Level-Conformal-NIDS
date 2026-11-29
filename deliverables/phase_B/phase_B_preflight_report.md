# NIDS Phase B Preflight Validation Report

**Dissertation Title:** *Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*  
**Execution Timestamp (UTC):** 2026-11-02T11:15:43.361672+00:00  
**Dataset:** Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)  
**Methodology Version:** `v3.2.3` (Consolidated with Errata E1–E8 and Decisions D12, D14)  
**Overall Validation Verdict:** **VERIFIED & APPROVED FOR PHASE B EXECUTION**  

---

## 1. Executive Summary

Prior to initiating detector training and score generation for Phase B, an exhaustive 12-point preflight audit was executed against the repository, raw data files, partition allocations, and methodological configurations. All twelve preflight conditions have passed verification with zero discrepancies.

The dataset, split boundaries, contamination policies, and fairness contracts are locked. Execution of the 11 registered training runs across LightGBM, XGBoost, and Random Forest may proceed.

---

## 2. Twelve Preflight Verification Gates

| # | Verification Condition | Expected Specification | Measured / Audited Value | Status |
| :-: | :--- | :--- | :--- | :-: |
| **1** | **Raw Non-Null Flow Population** | Exactly 2,830,743 valid flows | 2,830,743 flows | **PASSED** |
| **2** | **B2 Partition Allocations** | Train: 1,300,442; Purge: 149,914; Val: 77,436; Cal: 289,371; Test: 992,327; Incomplete: 21,253 | Matched exactly across all 6 partitions (Total: 2,830,743) | **PASSED** |
| **3** | **Primary Training Population** | Exactly 1,062,665 flows (1,035,835 benign + 26,830 active attack) | 1,062,665 flows (1,035,835 benign + 26,830 attack) | **PASSED** |
| **4** | **DoS Hulk Policy Exclusion** | Excluded from primary 7-class models; reserved for Arm A7-H | 231,073 flows quarantined from primary training set | **PASSED** |
| **5** | **Campaign Holdout Extraction** | Exactly 52,918 flows (46,214 Hulk + 6,704 active attacks) | 52,918 flows extracted from chronological tail of Train bursts | **PASSED** |
| **6** | **M2 Calibration Pool Size** | Exactly $B = 14$ clean 15-min windows ($B \ge 9$ floor satisfied) | $B = 14$ clean windows (20 total Cal - 6 contaminated) | **PASSED** |
| **7** | **Contaminated Cal Window Exclusion** | Exclude 6 windows (Tuesday_W22, Wednesday_W23, Thursday_W22, Friday_W20, Friday_W21, Friday_W22) | Excluded from M2 pool; 1,681 attack flows quarantined | **PASSED** |
| **8** | **Imputation & Preprocessor Fitting** | Fitted strictly on TRAIN partition only | Medians & scalers computed exclusively on TRAIN role | **PASSED** |
| **9** | **Out-of-Sample Partition Integrity** | Val, Cal, Test unpolluted by fit statistics | Transformed out-of-sample; zero test/cal statistic leakage | **PASSED** |
| **10** | **Empirical Data Authenticity** | Zero synthetic records (no SMOTE, ADASYN, or noise) | 100% empirical flows from official UNB CSVs | **PASSED** |
| **11** | **Model Weight Authenticity** | Zero pretrained weights, embeddings, or foundation models | Verified; all models initialized and trained from scratch | **PASSED** |
| **12** | **Model Architectures & Seeds** | LightGBM, XGBoost, Random Forest; Seeds [2026, 2027, 2028] | Hyperparameters pinned to Table 17-1; registered seeds locked | **PASSED** |

---

## 3. Formal Decision Confirmation

- **Decision D12 (T1 Statistical Trigger):** Operative value confirmed as $c_{T1} = 2\delta = 0.20$ ($\delta = 0.10$). Alternative $0.12$ recorded as rejected.
- **Decision D14 (Calibration Contamination Policy):** Operative policy confirmed as `DROP_CONTAMINATED_WINDOWS`. Effective calibration window count $B = 14$. The 6 contaminated windows (`Tuesday_W22`, `Wednesday_W23`, `Thursday_W22`, `Friday_W20`, `Friday_W21`, `Friday_W22`) are strictly quarantined from the M2 joint calibration pool.
- **Primary Attack Channels (7 Class Heads):** `BENIGN`, `FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, `WEB`, `BOT`.
- **Pre-Registered Hyperparameters:** Confirmed verbatim per Table 17-1 of `NIDS_Methodology_Final_v3.2.3.pdf`.
- **Fair-Comparison Contract:** Identical feature store, identical partitions, identical early stopping patience (50 rounds on Validation macro-F1), identical evaluation units across all three detectors.

---

## 4. SHA-256 Checksums of Reference Configuration and Split Artifacts

- `configs/phase_B_decisions.yaml`: `d5723cc426fc78d5d71a9a0bcc13298c016e03b526883757b284b4e8762f31c3`
- `deliverables/phase_B/phase_B_decision_record_v1.0.md`: `db3aad37d96aa437b359f258e605ec253cbdea5416f0bd3c24938d72687e5191`
- `deliverables/phase_A/split_manifest_B2.json`: `1eaaf7ffc51509b932e26ebd8665199ea83ab629c2b79fd17ec6ea343d4b0a38`
- `deliverables/phase_A/final_partition_label_reconciliation.csv`: `213e7abbf1268e6f35590d65d9c235965933d665df8b85e08b27d424f389c5c1`
- `deliverables/phase_A/reconciled_b2_attack_census.json`: `f764352a5adf0a786384c7229bd881da3b3b2929b35c8fb3f96d48e06c85650e`

---
*Report certified by Antigravity Autonomous Research Assistant on 2026-11-02T11:15:43.361672+00:00.*
