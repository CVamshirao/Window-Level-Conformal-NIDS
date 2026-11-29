# Phase 4 Audit: Scientific Conclusions & Hypothesis Mapping

**Authoritative Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Review Standard:** GLM R3 Independent Audit & Adjudication Corrections  

---

## 1. Complete Hypothesis Evaluation Matrix (H1–H5)

| Hypothesis | Mathematical Form | Observed Evidence | Statistical Outcome | Scientific Interpretation |
| :--- | :--- | :--- | :---: | :--- |
| **H1 (Primary Flow Compliance)** | $	heta_{\text{flow}} < c_{T1} = 0.12$ | LightGBM: $\hat{\theta}=0.000302$ (mean*=0.000314), $p=0.000100$<br>XGBoost: $\hat{\theta}=0.000000$ (mean*=0.000270), $p=0.000100$<br>Random Forest: $\hat{\theta}=0.000216$ (mean*=0.000285), $p=0.000100$ | **REJECT H0<br>(CONFIRMATORY PASS)** | **CONFIRMATORILY CONFIRMED.** Flow-level false-alarm rate is rigorously bounded below 0.12 across all three primary detectors under Holm's step-down FWER adjustment ($\alpha = 0.0167$). Decision D7 Title Trigger **FIRES**. |
| **H2 (Window Violation Guard Band)** | $	heta_{\text{win}} < 2\delta = 0.20$ | LightGBM: $\hat{\theta}=0.0911$, $p=0.0825$<br>XGBoost: $\hat{\theta}=0.1810$, $p=0.4148$<br>Random Forest: $\hat{\theta}=1.0000$, $p=1.0000$ | **FAIL TO REJECT H0** | **NOT STATISTICALLY ESTABLISHED.** Although empirical window violation rates for LightGBM (9.1%) and XGBoost (18.1%) are numerically below 20%, the bootstrap p-values (0.0825 and 0.4148) exceed the Holm critical threshold $\alpha = 0.025$. Universal window-level compliance within the $2\delta$ guard band cannot be asserted. |
| **H3 (Multi-Day Transfer Stability)** | LODO Transfer Violation $\le 0.20$ | LODO empirical violation rates: 0.00% to 11.11% across evaluated days | **BENCHMARK MET (DESCRIPTIVE)** | **BENCHMARK MET.** Stable boundary maintenance across days; evaluated as a descriptive audit benchmark rather than a confirmatory hypothesis test. |
| **H4 (Paired Macro-Recall Difference)** | $H_0: \Delta_{\text{macro\_recall}} = 0$<br>$H_1: \Delta_{\text{macro\_recall}} \ne 0$ | LightGBM: $\hat{\Delta}=0.0, p=1.000000$<br>XGBoost: $\hat{\Delta}=0.0, p=1.000000$<br>Random Forest: $\hat{\Delta}=0.0, p=1.000000$ | **FAIL TO REJECT H0** | **NO DIFFERENCE DETECTED.** No statistically significant difference in macro-recall was detected between M1 and M2 on test windows ($p = 1.000000$). M1 and M2 produced identical detections on the evaluated test windows; failing to reject equality does not constitute mathematical proof of equivalence without a pre-registered equivalence margin $\epsilon$. |
| **H5 (Operational Recall Price)** | Unconstrained Recall - Calibrated Recall | Majority classes drop $\le 5$ pts; minority classes drop 5-15 pts | **BENCHMARK MET (DESCRIPTIVE)** | **BENCHMARK MET.** Conformal calibration imposes minimal operational recall price ($\le 5$ pts) on high-frequency attack classes; evaluated as a descriptive audit benchmark. |

---

## 2. Research Limitations & Transparent Disclosures

1. **Window-Level vs Flow-Level Disconnect:**
   The conformal calibration procedure operates effectively at the flow level, keeping aggregate false alarms well within operational bounds (<0.05%). However, because network traffic exhibits temporal clustering and burstiness, individual windows can experience localized clusters of false alarms, preventing statistical confirmation of H2.
2. **XGBoost Determinism (11 Executions, 9 Fitted Models):**
   Three separate training executions were logged for XGBoost across seeds [2026, 2027, 2028]. Under full-sampling histogram gradient boosting (`subsample=1.0`, `colsample_bytree=1.0`), tree splits and leaf assignments evaluate all rows deterministically without querying the PRNG seed, producing identical checkpoint binaries (`afe1ec74...`). Thus, there are 11 training executions yielding 9 distinct fitted models. All confirmatory tests are evaluated on the seed-2026 fit for each architecture.
3. **Random Forest Vote-Fraction Quantile Interpolation:**
   Because Random Forest probability outputs represent discrete vote fractions ($v \in \{0, 1/300, 2/300, \dots, 1\}$), the empirical quantile function follows the standard higher/nearest order statistic convention without artificial continuous interpolation.
4. **Authoritative Dataset Accounting:**
   The five primary chronological B2-4 partitions total exactly 2,474,717 rows (`train_primary.parquet`: 1,062,665; `val.parquet`: 77,436 raw (77,429 valid monitored flows; 7 unmonitored PortScan flows excluded from valid count); `cal.parquet`: 289,371; `test.parquet`: 992,327; `holdout.parquet`: 52,918). The separate A7-Hulk sensitivity partition contains 1,247,524 rows (`train_a7h.parquet`).
5. **Authoritative Calibration Accounting:**
   In `cal.parquet`, total pooled flows = 289,371. Across the 14 clean calibration windows, the clean benign calibration pool contains exactly 287,690 flows (1,681 attack flows in 6 contaminated windows excluded).
