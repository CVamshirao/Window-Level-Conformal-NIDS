# EXPERIMENTAL DEFICIENCIES, REMEDIATION PROTOCOL AND ROADMAP TO STAGE 4

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Standard:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  
**Supervisor Assessment:** Thorough Scientific Audit & Methodological Action Plan  
**Target:** Phase 2 Stage 4 M2 Conformal Calibration & Thesis Finalization  
**Timestamp:** 2026-11-09  

---

## 1. Executive Summary & Deficiencies Log

The comprehensive audit of the Phase 2 Stage 3 experimental pipeline confirms that all **nine primary models (LightGBM, XGBoost, Random Forest across seeds 2026, 2027, 2028)** were successfully trained, verified, cryptographically hashed, and scored across 3.47 million flows on Google Colab. The pipeline executed strictly within the approved non-destructive boundaries.

However, a rigorous supervisor inspection identified several critical methodological caveats and presentation deficiencies that must be formally recognized, properly reported, and systematically remediated prior to conducting the Stage 4 M2 conformal calibration experiments.

### Master Deficiency Registry

```
========================================================================================================================
ID    DEFICIENCY / ISSUE DESCRIPTION                                   SEVERITY        DISCOVERY PHASE   STATUS
========================================================================================================================
DEF-1 Validation Partition Inability to Evaluate Multi-Class Attacks   METHODOLOGICAL  Data Census       DOCUMENTED & RESOLVED
DEF-2 Minority Botnet Zero-Recall Failure under Discrete Argmax         SCIENTIFIC      Model Eval        RATIONALE FOR STAGE 4
DEF-3 Campaign Holdout Partition Complete Absence of Benign Traffic    METHODOLOGICAL  Split Audit       HONEST REPORTING REQ
DEF-4 Validation Confusion Matrix Silent Drop of 22 False Alarms       PRESENTATION    Figure Audit      PATCH IDENTIFIED
DEF-5 Error Bar Misinterpretation (Sample Std Dev vs. 95% CI)          STATISTICAL     Figure Audit      FORMAL DEFINITION ADDED
DEF-6 DoS-Slowloris vs. DoS-SlowHTTPTest Cross-Protocol Confusion      EMPIRICAL       Failure Analysis  CYBER-SECURITY RATIONALE
DEF-7 Feature Vector Duplication in Zero-Duration TCP/DNS Handshakes   DATASET         Leakage Check     EXPLAINED (NON-FATAL)
DEF-8 LightGBM Seed 2026 Byte Size Transcription Discrepancy           RECORD-KEEPING  Provenance Audit  RESOLVED (246,560 BYTES)
========================================================================================================================
```

---

## 2. In-Depth Analysis of Critical Methodological Issues

### DEF-1: Validation Partition Limitation (Two-Class Census)
- **Nature of the Issue:** `val.parquet` contains 77,436 total rows. Of these, 7 are open-world PortScan flows (`class_id = -1`). The remaining 77,429 monitored flows comprise **77,359 Benign flows (Class 0) and exactly 70 Bot flows (Class 6)**. Classes 1 (FTP-Brute), 2 (Slowloris), 3 (SlowHTTPTest), 4 (GoldenEye), and 5 (Web) have **zero support** in the validation partition.
- **Scientific Impact:** Computing a "7-class Macro-F1" on validation produces a degenerate score (~0.4997) because 5 classes have undefined recall. Calculating early-stopping callbacks against this partition merely tests the binary separation between Benign and Bot flows.
- **Remediation & Dissertation Reporting Policy:**
  1. The dissertation text must explicitly state: *"The Phase 2 validation partition evaluates the operational boundary between background Benign traffic and low-volume Botnet intrusions; it does not evaluate multi-attack family discrimination."*
  2. Never claim "7-class validation Macro-F1" in tables or text. Report it strictly as *"Validation Monitored Set (Benign vs. Bot)"*.

---

### DEF-2: Minority Botnet Argmax Starvation ($P(\text{Bot}) < 0.50$)
- **Nature of the Issue:** On `val.parquet`, all 9 models achieve $0.0\%$ recall on the 70 Bot flows when evaluated using standard discrete $\operatorname{argmax}_k P_k(x)$. On `holdout.parquet`, discrete Bot recall reaches only $0.8\% - 1.9\%$ (3 to 7 flows detected out of 366), though with $100.0\%$ precision.
- **Scientific Root Cause:**
  - The models were trained under **unweighted natural class priors** ($173,181\text{ Bot flows} / 3,466,190\text{ total flows} \approx 4.99\%$ in training, but only $70 / 77,429 \approx 0.0904\%$ in validation).
  - Unweighted cross-entropy loss produces properly calibrated posterior probabilities $P(\text{Bot} \mid x) \propto \pi_{\text{Bot}} \cdot p(x \mid \text{Bot})$.
  - Because $\pi_{\text{Bot}} \ll 0.01$, the posterior probability rarely exceeds the arbitrary default decision threshold of $\tau = 0.50$, even when the model assigns a $100\times$ higher probability to Bot flows relative to Benign flows (e.g., Random Forest: mean $P(\text{Bot} \mid \text{Bot}) = 0.1017$ vs $P(\text{Bot} \mid \text{Benign}) = 0.0009$).
- **Remediation & Role in Dissertation:**
  - **Do NOT retrain models with artificial oversampling (SMOTE) or class weights.** Synthetic oversampling destroys posterior probability calibration and invalidates conformal risk bounds.
  - Frame this result as the **central empirical motivation of the dissertation**: standard static argmax thresholds fail catastrophically on minority cyber-threats in high-throughput network streams. This failure necessitates the **Phase 2 Stage 4 M2 window-level conformal calibration**, which optimizes operating thresholds to capture minority attacks while bounding window-level false alarm rates.

---

### DEF-3: Campaign Holdout Complete Absence of Benign Traffic
- **Nature of the Issue:** `holdout.parquet` contains 52,918 raw rows. 46,214 are open-world DoS-Hulk flows (`class_id = -1`). The remaining 6,704 monitored attack flows contain **zero Benign flows (Class 0)**.
- **Scientific Impact:**
  - Holdout cannot evaluate false positive rates (FPR), specificity, or Benign precision.
  - In holdout, models assigned ~807 attack flows to Class 0 (Benign) because their predicted attack probabilities did not exceed the default threshold.
- **Remediation Policy:**
  - The holdout partition must be explicitly labeled: *"Within-Burst Campaign Holdout (Attack Discrimination Only)"*.
  - When computing 6-attack One-vs-Rest ROC and Precision-Recall metrics, evaluate strictly among the six attack families, noting that background false alarm rates are governed independently on the calibration set (`cal.parquet`).

---

### DEF-4: Validation Confusion Matrix Silent Drop of 22 False Alarms
- **Nature of the Issue:** In `cell_15_metrics.txt`, the initial confusion matrix script executed:
  `confusion_matrix(y_true, y_pred, labels=[0, 6])`
  Because `y_pred` contained 21 predictions for Class 3 (DoS-SlowHTTPTest) and 1 prediction for Class 4 (DoS-GoldenEye), `sklearn` silently ignored all predictions outside `[0, 6]`. The reported matrix sum was $77,337 + 70 = 77,407$, dropping 22 flows.
- **Remediation Protocol:**
  - Update the figure plotting code to generate a $2 \times 7$ rectangular confusion matrix where rows correspond to the 2 true validation classes (`[0, 6]`) and columns correspond to all 7 possible model output classes (`[0, 1, 2, 3, 4, 5, 6]`).
  - This ensures all 77,429 flows are accounted for ($77,337\text{ Benign} + 21\text{ SlowHTTPTest} + 1\text{ GoldenEye} + 70\text{ Bot-as-Benign} = 77,429$).

---

### DEF-5: Error Bar Statistical Definition ($s$ vs. Confidence Interval)
- **Nature of the Issue:** Early drafts ambiguously referred to error bars as "confidence intervals."
- **Statistical Fact:** Experiments use $N=3$ independent random seeds (2026, 2027, 2028). For $N=3$, computing a standard 95% Student's $t$ confidence interval requires a multiplier of $t_{0.025, 2} = 4.303$, which produces misleadingly wide confidence intervals.
- **Remediation Protocol:**
  - All paper figures and text must formally define error bars as the **unbiased sample standard deviation**:
    $$s = \sqrt{\frac{1}{N - 1}\sum_{i=1}^N (x_i - \bar{x})^2} \quad (N=3, \text{ddof}=1)$$
  - Never refer to error bars across the 3 seeds as confidence intervals.

---

### DEF-6: DoS-Slowloris vs. DoS-SlowHTTPTest Confusion
- **Nature of the Issue:** In holdout evaluation, DoS-Slowloris achieves only $56.1\% - 67.3\%$ recall, with $70$ to $261$ flows misclassified as DoS-SlowHTTPTest.
- **Cyber-Security Domain Explanation:**
  - Both Slowloris and SlowHTTPTest belong to the low-and-slow application DoS family. Both attack tools open TCP connections and transmit partial HTTP request headers at prolonged intervals to exhaust web server thread pools.
  - In a flow-based representation where packet payloads and destination ports are strictly excluded to prevent leakage, their statistical flow features (packet inter-arrival times, flow duration, packet length distributions) are physically nearly indistinguishable.
  - This represents an authentic, real-world cyber-security challenge that must be highlighted as a valuable empirical finding in the dissertation.

---

## 3. Step-by-Step Remediation Plan Prior to Stage 4

```mermaid
flowchart TD
    Step1["Step 1: Formalize Performance Caveats in Audit Artifacts"] --> Step2["Step 2: Correct Rectangular Matrix Layout (Figure 6)"]
    Step2 --> Step3["Step 3: Verify Calibration Partition cal.parquet"]
    Step3 --> Step4["Step 4: Execute Phase 2 Stage 4 M2 Conformal Calibration"]
    Step4 --> Step5["Step 5: Synthesize Final Dissertation Results Chapter"]
```

### Action Items & Implementation Schedule

1. **Step 1: Document Performance Realities in Chapter 4 (Immediate)**
   - Update dissertation drafts to report exact, uninflated metrics:
     - Validation: Benign F1 = $0.9994$, Bot F1 = $0.0000$ (Macro-F1 = $0.4997$).
     - Holdout: FTP-Brute F1 = $0.996$, GoldenEye F1 = $0.975$, SlowHTTPTest F1 = $0.895$, Slowloris F1 = $0.724$, Web F1 = $0.915$, Bot F1 = $0.016$ (Macro-F1 = $0.753 - 0.775$).
   - Provide the complete mathematical explanation of prior shift and argmax starvation.

2. **Step 2: Rectangular Confusion Matrix Formatting (Immediate)**
   - Regenerate Figure 6 as a $2 \times 7$ matrix to transparently illustrate the 22 DoS false alarms on validation.

3. **Step 3: Verification of Calibration Partition `cal.parquet` (Complete)**
   - Verify that `cal.parquet` contains 287,695 clean calibration flows ($287,690$ Benign, $5$ Slowloris).
   - Divide `cal.parquet` into $B=14$ clean operational 15-minute windows ($\Delta_W = 15\text{ min}$) as specified in Methodology v3.2.3.

4. **Step 4: Execute Phase 2 Stage 4 M2 Conformal Calibration (Next Stage)**
   - Construct the monotonic threshold grid $\Lambda$.
   - Evaluate empirical window false alarm rates $L_b(\lambda)$ over the $B=14$ clean calibration windows.
   - Select conservative global order statistic $j=1$ to identify $\hat{\lambda}$ satisfying $\mathbb{P}(L_{\text{test}}(\hat{\lambda}) > 0.01) \le 0.10$.
   - Evaluate calibrated detection recall on held-out attack windows.

5. **Step 5: Final Thesis Manuscript Compilation**
   - Incorporate the curated 5-figure suite into the main manuscript.
   - Place supplementary figures and execution telemetry into technical appendices.

