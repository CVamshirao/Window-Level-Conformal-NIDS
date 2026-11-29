# FINAL PRE-TRAINING VALIDATION AUDIT: REVISED COHORT FEASIBILITY REPORT

**Document ID:** `BIGFLOW-NIDS-REVISED-COHORT-EMPIRICAL-AUDIT-V1.0`  
**Execution Timestamp:** 2026-11-04T17:29:13 UTC (Local: 2026-11-04T22:59:13+05:30)  
**Execution Environment:** Local Autonomous Workspace (`.venv`, Python 3.11, PyArrow 19.0.1, Pandas 2.2.3)  
**Official Source:** Mendeley Data DOI: `10.17632/nv729tbdgz.2`, Archive: `BigFlow-NIDS-V2-Merged-Parquet.zip`  
**Old Manifest Preservation:** All original Option A artifacts (`deliverables/bigflow_cohort_design/colab_empirical_audit/`) are preserved unmodified. Revised artifacts are isolated in `deliverables/bigflow_cohort_design/revised_pure_cse_audit/`.

---

## 1. Executive Finding: Structural Architecture of BigFlow-NIDS V2

To answer Tasks 1 and 2 without assumptions, we probed partitions across the entire 67-partition dataset (probed partitions 0, 2, 5, 7, 10, 11–20, 22, 25, 27, 29–35, 37, 40, 42, 45, 46, 47, 48, 49, 50, 51, 52, 53, 55, 56–65, 66).

> [!IMPORTANT]
> **Key Architectural Discovery:**
> When BigFlow-NIDS was constructed using Apache Spark across 12 distributed executor tasks, Spark interleaved the four constituent datasets into **12 repeating cyclic waves**:
> $$\text{Wave } k = [\approx 2.29\text{M ToN-IoT} \;\to\; \approx 1.41\text{M BoT-IoT} \;\to\; \approx 1.67\text{M CSE-CIC-IDS2018} \;\to\; \approx 0.197\text{M UNSW-NB15}]$$
> Each wave totals $\approx 5.57\text{ million flows}$. Across the 12 waves:
> $$12 \times 5.57\text{M} \approx 66.935\text{ million flows (67 partitions)}$$

### Consequence for Consecutive Partitions:
Because each Parquet file was chunked at a fixed 1,000,000 rows (Algorithm 2):
1. In every wave, `NF-CSE-CIC-IDS2018-v3` comprises only **$\approx 1,667,000$ to $1,676,000$ flows** ($\approx 1.67$ partitions).
2. Consequently, CSE-CIC-IDS2018 spans at most **one full partition** (e.g., Part 15, Part 32, Part 49, Part 60) plus the partial tail of the preceding partition and partial head of the succeeding partition.
3. **Five con
<truncated 12371 bytes>
dit_manifests/pure_cse_windows_manifest.json)
- Preserved Historical Option A Directory: [`colab_empirical_audit/`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/deliverables/bigflow_cohort_design/colab_empirical_audit/)

---

## 9. Final Recommendation: PROCEED vs. REVISE

| Dimension | Evaluation on Revised Cohort (1,676,328 Flows) |
| :--- | :--- |
| **Five Consecutive Pure Partitions Available?** | **NO.** Mathematically impossible in BigFlow-NIDS due to 12-cycle Spark interleaving. |
| **Largest Defensible Pure Cohort?** | **1,676,328 flows** (spanning Partitions 48, 49, 50). |
| **Source Provenance Purity?** | **100.0% pure NF-CSE-CIC-IDS2018-v3.** |
| **Calibration Pool Feasibility?** | **PASS.** $B = 53 \ge 9$ clean benign calibration windows. |
| **Evaluation Power?** | **PASS.** 120 test windows (ample power for Moving-Block Bootstrap T1). |

### Definitive Recommendation
**PROCEED WITH MODEL TRAINING ON THIS REVISED 1,676,328-FLOW PURE CSE-CIC-IDS2018 COHORT**, subject to one final experimental scope alignment:

1. **If the task is Binary Intrusion Detection (`Label 0` vs `Label 1`):**  
   **PROCEED IMMEDIATELY.** Both Train (175k attacks) and Test (29k attacks) have massive representation. This rigorously evaluates the dissertation's core hypothesis: whether window-level conformal calibration (Layer D3 / Layer D4) maintains the false-alarm budget on benign windows while detecting novel zero-day attacks in test windows.
2. **If the task strictly requires Multiclass Classification:**  
   The experimental split must be adjusted from a **global calendar split** to an **interleaved within-day chronological split** (taking the first 50% of each capture day for Train, 10% for Val, 15% for Cal, 25% for Test) so that all 14 attack classes have training and test support.

Please confirm whether you approve proceeding under **Binary Conformal Detection** on this verified 1,676,328-flow pure CSE-CIC-IDS2018 cohort, or if you prefer the **Within-Day Stratified Multiclass Split**.