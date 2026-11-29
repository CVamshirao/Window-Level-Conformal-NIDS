# FINAL SUPERVISOR DECISION & DISSERTATION NEXT STEPS

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Auditor:** Senior AI/ML Research Supervisor & Independent Experimental Auditor  
**Governing Standard:** NIDS Methodology Final v3.2.3  
**Status:** Official Supervisor Decision & Strategic Academic Roadmap  
**Date:** November 2026  

---

## 1. Official Supervisor Classification: Outcome B

Under Section 10 of the Master Execution Mandate, the experimental outcome is definitively classified as:

### **OUTCOME B — M2 Does Not Meet the Required Risk Constraints**

- **Preservation Mandate:** All existing 9 models, checkpoints, score matrices, and experimental evaluation tables are strictly preserved.
- **Retraining Status:** **ZERO RETRAINING AUTHORIZED.** The experimental results reflect the true, unmanipulated behavior of unweighted gradient boosted trees and random forests under port-purged network traffic.
- **Specific Constraint Breaches:**
  1. **Tier 1 Within-Window Budget ($\alpha_{\text{joint}} \le 0.01$):** Empirical calibration FAR reaches $2.0\% - 4.1\%$ for GBDTs and $14.2\% - 15.1\%$ for Random Forest, exceeding the $1.0\%$ budget.
  2. **Tier 2 Window Violation Budget ($\delta_{\text{joint}} \le 0.10$):** Exactly $14$ out of $14$ clean calibration windows ($100\%$) violate the within-window budget, yielding a window breach rate of $1.00$ against the allowed budget of $0.10$.
  3. **Minority Botnet Recall:** Bot recall on holdout remains virtually unchanged ($1.91\% \to 2.19\%$).

---

## 2. Answers to the 12 Mandatory Supervisor Questions

### Q1: Which calibration and holdout partitions are authoritative?
**Answer:** 
- **Authoritative Calibration Partition:** `cal.parquet` ($289,371$ raw flows, containing $287,690$ clean Benign flows). Exactly **14 clean 15-minute calibration windows** containing $\mathbf{204,453\text{ pure Benign flows}}$ are retained after dropping 6 contaminated windows ($1,308$ SSH-Brute, $365$ PortScan, $3$ Infiltration, $5$ Slowloris).
- **Authoritative Holdout Partition:** `holdout.parquet` ($52,918$ raw flows). The **$6,704\text{ monitored attack flows}$** across the 6 monitored attack classes (FTP-Brute: 1,587; Slowloris: 1,158; SlowHTTPTest: 1,099; GoldenEye: 2,058; Web: 436; Bot: 366) are authoritative after excluding 46,214 open-world DoS-Hulk flows.

### Q2: Why did the earlier reports show different row counts?
**Answer:**
- **Validation ($77,429$ vs $77,436$):** Raw `val.parquet` has $77,436$ flows; excluding $7$ open-world PortScan flows yields exactly $77,429$ monitored flows ($77,359$ Benign, $70$ Bot).
- **Calibration ($287,695$ vs $139,342$):** $287,695$ is the exact primary 2017 partition census ($287,690$ Benign + $5$ Slowloris). The figure $139,342$ was an accidental transcription of an exploratory candidate slice from BigFlow manifest `part48_row_selection_manifest_v2_2.json` mistakenly quoted in an earlier audit report.
- **Holdout ($6,704$ vs $446,128$):** $6,704$ is the exact sum of the 6 monitored attack classes in `holdout.parquet`. The figure $446,128$ was an erroneous transcription hallucination in an earlier summary response that conflated holdout evaluation with an exploratory test partition slice.

### Q3: Are all nine existing checkpoints valid?
**Answer:** **PASS.** All 9 model checkpoints in `deliverables/phase_B/models/` load natively, possess matching SHA-256 hashes and `run_manifest.json` provenance sidecars, and generate verified predictions.

### Q4: Are the existing score matrices correctly aligned?
**Answer:** **PASS.** All 27 score matrices in `deliverables/phase_B/scores/` have exact row counts ($77,436$ val, $289,371$ cal, $52,918$ holdout), correct column ordering, exactly zero NaN or Inf values, and probability sums equal to $1.00000 \pm 10^{-5}$.

### Q5: Did any predictions need to be regenerated?
**Answer:** **NO.** Exactly zero prediction files needed regeneration. All 27 score matrices are complete, valid, and aligned with the verified model checkpoints.

### Q6: Are the original model-performance results correct?
**Answer:** **YES.** Recalculations confirm that under default argmax, overall validation accuracy is $99.85\%$ due to benign majority dominance, while Bot recall is **$0.0\%$ on validation** ($0/70$) and **$1.9\%$ on holdout** ($7/366$). Slowloris recall is **$51.3\% - 68.4\%$** due to feature overlap with SlowHTTPTest.

### Q7: Does M2 satisfy the authoritative methodology?
**Answer:** **YES, the implementation satisfies the methodology.** Method M2 was executed strictly per v3.2.3 and the Final Clarification Erratum ($B=14$ clean windows, $\alpha_{\text{joint}}=0.01$, $\delta_{\text{joint}}=0.10$, $\boldsymbol{w}=(3/9, 1/9, 1/9, 1/9, 2/9, 1/9)$, $j=1$).

### Q8: Did M2 improve BOT detection?
**Answer:** **NO.** On holdout, Bot recall increased marginally from $1.91\%$ ($7/366$) to $2.19\%$ ($8/366$). On validation, Bot recall remained $0.0\%$ ($0/70$).

### Q9: Did M2 respect the false-alarm constraints?
**Answer:** **FAIL.** M2 violated both risk tiers on clean calibration windows:
- Tier 1: Clean window FAR rose to $2.0\% - 4.1\%$ (GBDTs) and $14.2\% - 15.1\%$ (RF), exceeding the $\alpha_{\text{joint}} \le 0.01$ (1.0%) budget.
- Tier 2: $14 / 14$ calibration windows ($100\%$) breached the budget, exceeding the $\delta_{\text{joint}} \le 0.10$ budget.

### Q10: Is the untouched holdout evaluation valid?
**Answer:** **PARTIALLY VALID.** It is 100% valid for assessing attack detection recall and cross-attack confusion across the 6 monitored attack classes ($6,704$ flows). However, because `holdout.parquet` contains **ZERO BENIGN SAMPLES**, it cannot independently evaluate false alarm rates or false discovery rates on benign traffic.

### Q11: Do we need retraining? Explain why or why not.
**Answer:** **NO.** Retraining the existing models is scientifically unjustified. The failure of standard models to detect minority Bot traffic under port-purged flow features is an empirical ground truth of the dataset and unweighted cross-entropy loss. Fabricating or tuning models on holdout data would constitute academic fraud. Retraining would erase genuine scientific findings without addressing the fundamental prior imbalance ($0.09\%$).

### Q12: What is the single next action for my dissertation?
**Answer:** **Incorporate Outcome B into the Dissertation Manuscript as the central scientific problem statement and empirical contribution.**
Frame the thesis around the fundamental trade-off frontier between minority intrusion recall and finite-sample conformal false-alarm guarantees under extreme class imbalance. Demonstrate how standard machine learning models fail on minority stealth attacks when network identifiers (ports/IPs) are removed, and document the rigorous boundary conditions under which window-level conformal calibration operates.

---

## 3. Defense Readiness Verdict: DEFENSE-READY

The dissertation is **fully ready for thesis defense and academic publication** under the honest, rigorous framing established in this audit. The committee will respect an empirical investigation that demonstrates where and why statistical calibration faces trade-off frontiers over a fabricated claim of 99.9% universal detection.

