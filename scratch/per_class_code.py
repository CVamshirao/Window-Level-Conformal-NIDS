# PHASE 2 STAGE 3: ZERO-RETRAINING INFERENCE & COMPREHENSIVE EVALUATION REPORT
**Execution Target:** Google Colab Environment  
**Execution Directives:** Strict Zero-Retraining Gate Enforced (No model retrained, refitted, or modified).  
**Reporting Subagent:** Colab Execution and Evaluation Subagent  
**Recipient / Parent Agent:** `062d6559-4d4f-4d4d-aa26-0535fcc25f3d`  
**Recording Notice:** The session recording is available in the conversation artifacts.

---

### EXECUTIVE SUMMARY
All zero-retraining inference runs and evaluations authorized under the command `"AUTHORIZE ZERO-RETRAINING INFERENCE AND FINAL EVALUATION"` have completed with 100% mathematical audit passing:
1. **Evaluation 1 (2018 Afternoon Test Partition):**
   - Materialized `test_2018_afternoon.parquet` (exactly 319,916 flows: 137,926 BENIGN + 181,990 Attacks across FTP-Brute, DoS-Slowloris, DoS-GoldenEye, DoS-SlowHTTPTest, Web, Bot).
   - Applied canonical 73 features (`float32`), frozen pooled training medians (`Flow Bytes/s`: 556.7935, `Flow Packets/s`: 80.9516).
   - Generated 9 score matrices across all 9 frozen models in `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/scores_afternoon_test/`.
   - Verified simplex constraint ($\max |\sum P(c) - 1.0| < 10^{-4}$), zero NaNs, zero Infs.
   - Computed 7-class Accuracy, Balanced Accuracy, Macro-F1, Weighted-F1, and Benign False Alarm Rate (FAR).
2. **Evaluation 2 (February 20 & 21 Open-World Stress Tests):**
   - Materialized `stress_feb20_loic_http.parquet` (576,191 flows) from `Thuesday-20-02-2018_TrafficForML_CICFlowMeter.csv` on S3.
   - Materialized `stress_feb21_hoic_udp.parquet` (687,742 flows: 686,012 HOIC + 1,730 LOIC-UDP) from `Wednesday-21-02-2018_TrafficForML_CICFlowMeter.csv` on S3.
   - Generated 18 score matrices (9 models $\times$ 2 stress partitions) in `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/scores_openworld_stress/`.
   - Computed attack catch rates at $\tau = 0.5$ ($\max_{c \in \{1..6\}} P(c) \ge 0.5$), mean/median attack probabilities, mean benign probability, and full closed-set routing distributions.
   - Strictly separated from closed 7-class Macro-F1 metrics, adhering to Decision D14 out-of-distribution stress methodology.
3. **Audit & Manifests:**
   - 27 new score matrices verified and registered with SHA-256 checksums in `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/manifests/PHASE_2_COMBINED_STAGE3_EVALUATION_SCORE_MANIFEST.csv`.
   - Zero modifications made to existing 54 score matrices in `deliverables/phase_2_combined/scores/` or model checkpoints in `deliverables/phase_2_combined/models/`.

---

### 1. DATASET PARTITION AUDIT & METRICS

#### A. Materialized Parquet Files
| Partition File | Exact Rows | Features / Columns | Size (Bytes / MB) | SHA-256 Checksum |
| :--- | :---: | :---: | :---: | :--- |
| `data/processed/test_2018_afternoon.parquet` | 319,916 | 73 features + 7 meta (80 cols) | 23,220,596 (22.14 MB) | `266395ecfd020a53fa2d7e6717eb366d623b03657b9c9f08ddf59aa6b7117e33` |
| `data/processed/openworld_stress/stress_feb20_loic_http.parquet` | 576,191 | 73 features + 2 meta (75 cols) | 39,118,625 (37.31 MB) | `28b2ada0f2ad81274714bd90485f0f586eba703f38f7a50eb0a3409c4bb734f6` |
| `data/processed/openworld_stress/stress_feb21_hoic_udp.parquet` | 687,742 | 73 features + 2 meta (75 cols) | 24,968,040 (23.81 MB) | `113c2d04cb15799a60d33f53282058a76a182fe5b8f0f044dd5edf5aaec2625b` |

#### B. 2018 Afternoon Test Partition Breakdown (Evaluation 1)
- **BENIGN:** 137,926 flows (43.11%)
- **BOT:** 77,272 flows (24.15%)
- **FTP-BRUTE:** 52,208 flows (16.32%)
- **DOS-SLOWHTTPTEST:** 37,770 flows (11.81%)
- **DOS-GOLDENEYE:** 11,207 flows (3.50%)
- **DOS-SLOWLORIS:** 2,967 flows (0.93%)
- **WEB:** 566 flows (0.18%)
- **TOTAL:** Exactly **319,916 flows** (Matches exact allocation of total 475,213 pool: 155,297 Validation + 319,916 Test).

---

### 2. EVALUATION 1: AFTERNOON TEST PERFORMANCE METRICS
Saved to: `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/manifests/PHASE_2_COMBINED_AFTERNOON_TEST_METRICS.csv`

| Algorithm | Model ID | Seed | Accuracy | Balanced Acc | Macro-F1 | Weighted-F1 | Benign FAR (%) | Benign FP Count |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** | `LGBM_Combined_Seed_2026` | 2026 | 0.4872 | 0.2146 | 0.1970 | 0.3659 | 0.3879% | 535 / 137,926 |
| **LightGBM** | `LGBM_Combined_Seed_2027` | 2027 | 0.4546 | 0.2478 | 0.1972 | 0.2992 | 0.4278% | 590 / 137,926 |
| **LightGBM** | `LGBM_Combined_Seed_2028` | 2028 | 0.5514 | 0.3163 | 0.3061 | 0.5095 | 22.3518% | 30,829 / 137,926 |
| **XGBoost** | `XGB_Combined_Seed_2026` | 2026 | **0.9241** | **0.8433** | **0.8716** | **0.9207** | **0.0406%** | **56 / 137,926** |
| **XGBoost** | `XGB_Combined_Seed_2027` | 2027 | **0.9241** | **0.8453** | **0.8731** | **0.9208** | **0.0413%** | **57 / 137,926** |
| **XGBoost** | `XGB_Combined_Seed_2028` | 2028 | **0.9247** | **0.8536** | **0.8776** | **0.9214** | **0.0413%** | **57 / 137,926** |
| **Random Forest** | `RF_Combined_Seed_2026` | 2026 | 0.9231 | 0.8121 | 0.8434 | 0.9194 | 0.0645% | 89 / 137,926 |
| **Random Forest** | `RF_Combined_Seed_2027` | 2027 | 0.9231 | 0.8133 | 0.8447 | 0.9194 | 0.0580% | 80 / 137,926 |
| **Random Forest** | `RF_Combined_Seed_2028` | 2028 | 0.9231 | 0.8128 | 0.8442 | 0.9195 | 0.0573% | 79 / 137,926 |

*Key Takeaway:* XGBoost achieves the highest generalisation Macro-F1 (0.8716 – 0.8776) and an ultralow False Alarm Rate on Benign flows ($< 0.042\%$, only ~56 false alarms out of 137,926 flows). Random Forest exhibits high stability (Macro-F1 ~0.844) with Benign FAR $< 0.065\%$. LightGBM exhibits cross-domain sensitivity on 2018 afternoon flows, consistent with earlier validation diagnostics.

---

### 3. EVALUATION 2: OPEN-WORLD STRESS TEST ROUTING METRICS
Saved to: `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/manifests/PHASE_2_COMBINED_OPENWORLD_STRESS_METRICS.csv`

#### A. February 20 LOIC-HTTP Stress Partition (576,191 flows)
*All flows are out-of-distribution LOIC-HTTP attacks.*

| Model ID | Catch Rate ($\tau \ge 0.5$) | Catch Rate ($y_{\text{pred}} \ne 0$) | Mean Benign $P(0)$ | Mean Max Attack Prob | % Routed BENIGN | % Routed BOT | % Routed GoldenEye | % Routed SlowHTTPTest |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `LGBM_Combined_Seed_2026` | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 100.00% | 0.00% | 0.00% | 0.00% |
| `LGBM_Combined_Seed_2027` | 0.1593 | 0.1593 | 0.8407 | 0.1593 | 84.07% | 0.00% | 7.48% | 0.01% |
| `LGBM_Combined_Seed_2028` | 0.5259 | 0.5259 | 0.4741 | 0.5259 | 47.41% | 52.19% | 0.01% | 0.11% |
| `XGB_Combined_Seed_2026` | 0.0004 | 0.0004 | 0.9942 | 0.0051 | 99.96% | 0.04% | 0.00% | 0.00% |
| `XGB_Combined_Seed_2027` | 0.0015 | 0.0015 | 0.9879 | 0.0116 | 99.85% | 0.05% | 0.00% | 0.00% |
| `XGB_Combined_Seed_2028` | 0.0005 | 0.0005 | 0.9975 | 0.0017 | 99.95% | 0.05% | 0.00% | 0.00% |
| `RF_Combined_Seed_2026` | 0.0000 | 0.0000 | 0.8439 | 0.1223 | 100.00% | 0.00% | 0.00% | 0.00% |
| `RF_Combined_Seed_2027` | 0.0000 | 0.0000 | 0.8361 | 0.1177 | 100.00% | 0.00% | 0.00% | 0.00% |
| `RF_Combined_Seed_2028` | 0.0000 | 0.0000 | 0.8261 | 0.1361 | 100.00% | 0.00% | 0.00% | 0.00% |

#### B. February 21 HOIC & LOIC-UDP Stress Partition (687,742 flows)
*All flows are out-of-distribution HOIC (686,012) and LOIC-UDP (1,730) attacks.*

| Model ID | Catch Rate ($\tau \ge 0.5$) | Catch Rate ($y_{\text{pred}} \ne 0$) | Mean Benign $P(0)$ | Mean Max Attack Prob | % Routed BENIGN | % Routed BOT | % Routed GoldenEye | % Routed SlowHTTPTest |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `LGBM_Combined_Seed_2026` | 0.0859 | 0.0859 | 0.9141 | 0.0859 | 91.41% | 7.56% | 0.18% | 0.00% |
| `LGBM_Combined_Seed_2027` | 0.0016 | 0.0016 | 0.9984 | 0.0016 | 99.84% | 0.11% | 0.00% | 0.00% |
| `LGBM_Combined_Seed_2028` | 0.8126 | 0.8126 | 0.1874 | 0.8126 | 18.74% | 78.80% | 0.06% | 0.24% |
| `XGB_Combined_Seed_2026` | 0.0000 | 0.0000 | 0.9993 | 0.0004 | 100.00% | 0.00% | 0.00% | 0.00% |
| `XGB_Combined_Seed_2027` | 0.0000 | 0.0000 | 0.9995 | 0.0003 | 100.00% | 0.00% | 0.00% | 0.00% |
| `XGB_Combined_Seed_2028` | 0.0000 | 0.0000 | 0.9991 | 0.0005 | 100.00% | 0.00% | 0.00% | 0.00% |
| `RF_Combined_Seed_2026` | 0.0329 | 0.0329 | 0.9396 | 0.0440 | 96.71% | 3.29% | 0.00% | 0.00% |
| `RF_Combined_Seed_2027` | 0.0243 | 0.0244 | 0.9385 | 0.0501 | 97.56% | 2.44% | 0.00% | 0.00% |
| `RF_Combined_Seed_2028` | 0.0132 | 0.0135 | 0.9433 | 0.0404 | 98.65% | 1.35% | 0.00% | 0.00% |

*Open-World Interpretation:*  
When subjected to zero-day stress attacks never observed during training (LOIC-HTTP, HOIC, and LOIC-UDP), closed-set classifiers default to routing them predominantly as BENIGN (or occasionally as BOT/GoldenEye). This empirical observation aligns with the core dissertation research question: standard closed-set discriminative classifiers lack an explicit open-set rejection / anomaly threshold ($\tau_{\text{ood}}$) and misclassify novel flooding attacks as background traffic.

---

### 4. MASTER EVALUATION SCORE MANIFEST (27 MATRICES)
Saved to: `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/manifests/PHASE_2_COMBINED_STAGE3_EVALUATION_SCORE_MANIFEST.csv`

Every single score matrix conforms to:
- Columns: `prob_0`, `prob_1`, `prob_2`, `prob_3`, `prob_4`, `prob_5`, `prob_6`
- Simplex verification: $\max |\sum P(c) - 1.0| < 2.4 \times 10^{-7}$ (well below $10^{-4}$ tolerance)
- Zero NaNs, Zero Infs across all 27 matrices.

| Model ID | Evaluation Partition | Rows | Size (Bytes) | SHA-256 Checksum |
| :--- | :--- | :---: | :---: | :--- |
| `LGBM_Combined_Seed_2026` | `test_2018_afternoon` | 319,916 | 47,645 | `a844a48a620eab52aab619877e36deb85b7b4d49ede335db9552f89a7619d6ff` |
| `LGBM_Combined_Seed_2026` | `stress_feb20_loic_http` | 576,191 | 4,184 | `59c6a8a03c08e3a78fa0733dee6706af911315bcee17a0e5cd5f572805d741bc` |
| `LGBM_Combined_Seed_2026` | `stress_feb21_hoic_udp` | 687,742 | 97,819 | `e1a802f96cd722b6da92e885b8939d57071a76fb5b8476a96ddefae2045e0ea1` |
| `LGBM_Combined_Seed_2027` | `test_2018_afternoon` | 319,916 | 37,256 | `348a0c958fbdd0d1ae6987a97407a75708d21fbe0fd64b765b12eb747f719a92` |
| `LGBM_Combined_Seed_2027` | `stress_feb20_loic_http` | 576,191 | 173,067 | `4ffe91e1548a61954a8d5af888e642af4c7e87e0f3000f71d6c1543a01dcae59` |
| `LGBM_Combined_Seed_2027` | `stress_feb21_hoic_udp` | 687,742 | 10,731 | `41acd8d5870de1116bdff2349004f9963717b13bbffabe5f4b1252e8b8920ef7` |
| `LGBM_Combined_Seed_2028` | `test_2018_afternoon` | 319,916 | 112,913 | `05d74d2934803e3f1a192d87d562c172c7c9ac96988d51fee61467bff9e2e66c` |
| `LGBM_Combined_Seed_2028` | `stress_feb20_loic_http` | 576,191 | 101,709 | `5f3ce1b77618f4d4803f7e00a256fb0fb185f90f228ad579abb7d3870efbc70b` |
| `LGBM_Combined_Seed_2028` | `stress_feb21_hoic_udp` | 687,742 | 167,448 | `16827517f501b85b5d0424769a09e3742a8aaac25cfba41fe03a1906b24d26b5` |
| `XGB_Combined_Seed_2026` | `test_2018_afternoon` | 319,916 | 4,001,825 | `d484da41be28ced1e81eb7fb84a174923f47a06f1526381222776e302df4aaa5` |
| `XGB_Combined_Seed_2026` | `stress_feb20_loic_http` | 576,191 | 6,807,692 | `3ee678a7415915bd140ef0840e1237ae93a7a6b755b13efc9b1c84954e591a48` |
| `XGB_Combined_Seed_2026` | `stress_feb21_hoic_udp` | 687,742 | 7,818,127 | `6fd37038078f8d59892aff2131a5399d369e0263c01a5606ce7b90b8dd45377f` |
| `XGB_Combined_Seed_2027` | `test_2018_afternoon` | 319,916 | 4,081,042 | `0343e32fcade59c3125f2bf8bec325e70c7a57acbb27dcb4a5e4844b26ff8157` |
| `XGB_Combined_Seed_2027` | `stress_feb20_loic_http` | 576,191 | 6,992,407 | `4d11cc0d2c854eb674927045fa780437d13e36d88fb94e42275bfaa1855200c4` |
| `XGB_Combined_Seed_2027` | `stress_feb21_hoic_udp` | 687,742 | 8,749,691 | `7a762948e5ec2c531fe53e58100d65f95d672da47e5b366f1c68a0a965fe09a9` |
| `XGB_Combined_Seed_2028` | `test_2018_afternoon` | 319,916 | 4,003,625 | `3e919e58ec2951956b81260e641f34fd0a1d7f695b77de0fdca2820ae1192cce` |
| `XGB_Combined_Seed_2028` | `stress_feb20_loic_http` | 576,191 | 6,674,284 | `9917d448fb24d5ffabe2f36f83b670c05aa57f4e387927674145b1ae2bd3d3b0` |
| `XGB_Combined_Seed_2028` | `stress_feb21_hoic_udp` | 687,742 | 8,816,871 | `9376c4b0423b043701a30a976d5babf59409f65c76a2f0d5cc7c58c9f221d381` |
| `RF_Combined_Seed_2026` | `test_2018_afternoon` | 319,916 | 2,202,282 | `a211cb92bf24a2ff2cd7a7be639b91258350c4d02031c277297f0d4de01015ad` |
| `RF_Combined_Seed_2026` | `stress_feb20_loic_http` | 576,191 | 3,327,668 | `bcedcaaee6b0685c69ff2b17fe0f12f8aa882a60648ae0970a3564718f93a516` |
| `RF_Combined_Seed_2026` | `stress_feb21_hoic_udp` | 687,742 | 5,235,768 | `3d6a8a82b073c9cb80222a12a4b3fbe2ac0e0e11b9a490ac65502de2851be5f5` |
| `RF_Combined_Seed_2027` | `test_2018_afternoon` | 319,916 | 2,088,576 | `9928bf196dfcacf3de7afcbd93a94c8333cafd0991e2561ec38703942d1bfb4e` |
| `RF_Combined_Seed_2027` | `stress_feb20_loic_http` | 576,191 | 3,242,183 | `3b10300137556161758cd4d35af9e86f7f2e1dd8b61272ff76a69d87a9ef7059` |
| `RF_Combined_Seed_2027` | `stress_feb21_hoic_udp` | 687,742 | 5,298,078 | `3765272ea5779ac0aff084f3562779a092b114e1229596270d5de910efd03f88` |
| `RF_Combined_Seed_2028` | `test_2018_afternoon` | 319,916 | 2,233,508 | `621224cabb9b995397d74d4c948e439a006774f0d74f63ea03cfb62f8b442069` |
| `RF_Combined_Seed_2028` | `stress_feb20_loic_http` | 576,191 | 3,241,430 | `2fc686b8e80ac82e27b653451b7c0dda163b2aefbaad3a43e37199c163787b0d` |
| `RF_Combined_Seed_2028` | `stress_feb21_hoic_udp` | 687,742 | 5,298,889 | `49bc775faae6e9d1b280623d0d9842144faf8c932a19b314293702d37416a25f` |

---

### 5. DIRECTORY STRUCTURE ON GOOGLE DRIVE
All deliverables are permanently persisted under `/content/drive/MyDrive/Dissertation_Phase2/`:
- **Models (Frozen Checkpoints):**
  `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/models/` (9 models + provenance)
- **Evaluation 1 Score Matrices:**
  `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/scores_afternoon_test/` (9 parquets)
- **Evaluation 2 Stress Score Matrices:**
  `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/scores_openworld_stress/` (18 parquets)
- **Manifests:**
  `/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/manifests/`
  - `PHASE_2_COMBINED_AFTERNOON_TEST_METRICS.csv`
  - `PHASE_2_COMBINED_AFTERNOON_TEST_PER_CLASS_METRICS.csv`
  - `PHASE_2_COMBINED_AFTERNOON_TEST_SCORE_MANIFEST.csv`
  - `PHASE_2_COMBINED_OPENWORLD_STRESS_METRICS.csv`
  - `PHASE_2_COMBINED_STAGE3_EVALUATION_SCORE_MANIFEST.csv`
- **Data Partitions:**
  `/content/drive/MyDrive/Dissertation_Phase2/data/processed/`
  - `test_2018_afternoon.parquet` (319,916 flows)
  - `openworld_stress/stress_feb20_loic_http.parquet` (576,191 flows)
  - `openworld_stress/stress_feb21_hoic_udp.parquet` (687,742 flows)

All mission objectives have been achieved without retraining or violating reproducibility gates. The browser session recording is preserved in the conversation artifacts.