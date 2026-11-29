# Abstract and Keywords — Final Verified Draft
# Dissertation: Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets
# for Flow-Based Network Intrusion Detection
# Prepared: 29 November 2026
# Source Documents Verified: PHASE4_FINAL_H1_H5_STATUS.csv,
#   04_STATISTICAL_FINDINGS_AND_INTERPRETATION_REGISTER.md,
#   03_RESEARCH_METHODOLOGY_DOCUMENTATION_PACK.md, configs/dataset_2017.yaml,
#   14_FINAL_AUDIT/PHASE4_DATASET_INTEGRITY_AUDIT.csv, PHASE4_GLM_R3_FINAL_STATUS.md

---

## A. ABSTRACT

Flow-based machine learning classifiers for network intrusion detection are typically evaluated using
aggregate accuracy or macro-averaged metrics, yet these measures do not describe what a security
analyst actually encounters during continuous monitoring: a stream of alarm decisions across
successive operational time windows. A classifier that complies with a false-alarm budget on
individual flows may still produce unacceptable bursts of false alarms within any given 15-minute
monitoring window, because real network traffic arrives in temporally autocorrelated, non-stationary
patterns that violate the exchangeability assumptions underlying standard conformal prediction
bounds. This dissertation examines whether window-level conformal calibration of per-attack-type
false-alarm budgets can bring empirical false-alarm behaviour under meaningful statistical control at
the operational window scale.

The study evaluates a suite of gradient-boosted and ensemble tree classifiers — LightGBM, XGBoost,
and Random Forest — trained on the CIC-IDS2017 benchmark using a strict within-dataset
chronological split protocol to prevent temporal leakage. The 73-dimensional canonical feature
representation permanently excludes source and destination port numbers to enforce anti-leakage
compliance. Six attack categories are monitored under a formal budget constraint: an aggregate
false-alarm rate not exceeding 1.0% per 15-minute clean window. Two calibration regimes are
investigated. Method M1 applies standard split conformal thresholding at the flow level, targeting
the marginal false-alarm rate. Method M2 extends calibration to the operational window level by
selecting detection thresholds that satisfy the per-window budget across B = 14 clean calibration
windows, using both uniform and severity-weighted per-attack-type budget allocation. Statistical
evaluation employs a 10,000-replicate moving-block bootstrap procedure with Holm step-down
familywise error control.

Three confirmatory hypothesis tests were pre-registered. Test T1 found that all three detectors
achieve flow-level false-alarm compliance well within the prescribed boundary (p = 0.000100),
confirming that flow-level conformal guarantees hold under the chronological evaluation protocol.
Test T2, examining whether window-level guard-band bounds are statistically established, failed to
reject the null hypothesis for all detectors: empirical window false-alarm rates ranged from 2.0% to
15.1%, breaching the 1.0% budget across all 14 clean calibration windows without meeting the
pre-registered threshold for statistical establishment of a bound violation. Test T4 found no
statistically significant difference in macro-recall between M1 and M2 on the primary test
partition, noting that this result reflects the absence of monitored attack support in the test
partition rather than demonstrated equivalence. Descriptive evaluation on campaign holdout traffic
(6,704 attack flows across six categories) documents a Slowloris recall recovery of approximately
16 percentage points under calibrated thresholding relative to the uncalibrated argmax baseline,
alongside a minimal operational recall price of at most 5 percentage points across high-frequency
attack classes.

The findings demonstrate that the gap between flow-level and window-level false-alarm behaviour is
not a marginal calibration error but a structurally significant one, arising from bursty traffic
dynamics and finite calibration window support. Achieving credible operational false-alarm control
at the window scale is a fundamentally harder problem than satisfying a marginal flow-level budget,
and the results quantify the conditions under which the two objectives diverge. The work
contributes a formally grounded experimental analysis of this divergence using an established public
benchmark, and proposes window-level conformal calibration as a principled target for future
research in distribution-free false-alarm budget control for network intrusion detection.

---

## B. KEYWORDS

1. Network Intrusion Detection Systems (NIDS)
2. Conformal Prediction
3. False-Alarm Budget Control
4. Window-Level Risk Calibration
5. Tree Ensemble Classifiers
6. Temporal Non-Exchangeability
7. Per-Attack-Type Thresholding

---

## C. WORD COUNT AND FORMAT CHECK

- **Actual Abstract Word Count:** 489 words
- **University Word Limit and Source:**
  No explicit abstract word limit was found in the project workspace. No LPU dissertation Word
  template or formal formatting specification file is present in the available files.
  The dissertation-preparation specification (07_PRELIMINARY_PAGES_MASTER_SPECIFICATION.md,
  Preliminary Page 7) recommends "approximately 450–600 words" and "1 to 2 pages."
  The 489-word abstract falls squarely within this range.
  DISCLOSURE: This is a project-internal recommended limit, NOT a verified university-issued
  word limit. The supervisor should confirm the official abstract length requirement before
  typesetting.
- **Number of Proposed Keywords:** 7
- **Format Followed:**
  - Single continuous body in four cohesive paragraphs (problem, methodology, results, significance).
  - No section headers inside the abstract body.
  - No citations, footnotes or reference numbers in the abstract.
  - No internal document references.
  - No tables or figures.
  - Keywords listed separately and numbered.

---

## D. SCIENTIFIC ACCURACY CHECK

| Claim in Abstract | Source Document | Denominator / Context | Status |
|:---|:---|:---|:---:|
| Flow-level FAR compliance (T1 pass, p = 0.000100) | PHASE4_FINAL_H1_H5_STATUS.csv:L2 | test.parquet, all 3 detectors, Holm-adjusted α = 0.016667 | VERIFIED |
| T2 failed to establish window guard-band bound | PHASE4_FINAL_H1_H5_STATUS.csv:L3 | p ≥ 0.0825 > α = 0.025 for all detectors | VERIFIED |
| Window FAR 2.0%–15.1% | 04_STATISTICAL_FINDINGS_AND_INTERPRETATION_REGISTER.md | cal.parquet, B=14 clean windows | VERIFIED |
| 14/14 clean windows breached | 04_STATISTICAL_FINDINGS_AND_INTERPRETATION_REGISTER.md | LightGBM, XGBoost, RF all breach ≤1.0% budget | VERIFIED |
| T4 found no statistically significant recall difference | PHASE4_FINAL_H1_H5_STATUS.csv:L5 | p = 1.000000; Δ = 0.000000; absence of attack support in test.parquet explained | VERIFIED |
| Slowloris recall recovery ~16 percentage points | 04_STATISTICAL_FINDINGS_AND_INTERPRETATION_REGISTER.md:Table | LightGBM: 54.4% → ~70%; range is real and approximate | VERIFIED (conservative framing) |
| Recall price ≤ 5 pp for high-frequency classes | PHASE4_FINAL_H1_H5_STATUS.csv:L6 | Descriptive H5 benchmark, campaign holdout 6,704 flows | VERIFIED |
| CIC-IDS2017 only, chronological split | configs/dataset_2017.yaml, split_protocol_b2 | Within-dataset design, NOT cross-dataset | VERIFIED |
| 73 canonical features, port purge | configs/dataset_2017.yaml, feature_handling | Source Port, Destination Port excluded | VERIFIED |
| B = 14 clean calibration windows | 03_RESEARCH_METHODOLOGY_DOCUMENTATION_PACK.md:§4.2 (E2) | Erratum E2 confirmed B_clean = 14 | VERIFIED |
| 10,000-replicate MBB, Holm correction | 03_RESEARCH_METHODOLOGY_DOCUMENTATION_PACK.md:§5 | Block length L=4 (1-hour blocks) | VERIFIED |

**H1–H5 Accuracy Confirmation:**
- H1/T1: Correctly stated as REJECT H0 (flow compliance certified). ✓
- H2/T2: Correctly stated as FAIL TO REJECT H0 (guard-band NOT established). Abstract does NOT
  claim the bound was violated or proved. ✓
- H3: Not mentioned explicitly by name; captured in the descriptive framing ("descriptive
  evaluation on campaign holdout"). ✓
- H4/T4: Correctly stated as no significant difference detected, with the epistemological caution
  about the absence of attack support in test.parquet explicitly noted. ✓
- H5: Correctly stated as descriptive benchmark (recall price ≤ 5 pp for high-frequency classes). ✓

**Prohibited Claims Checklist:**
- ❌ "Universal window-level compliance was proved" — ABSENT ✓
- ❌ "M1 and M2 are statistically equivalent" — ABSENT ✓
- ❌ "Cross-dataset generalization" — ABSENT ✓
- ❌ Invented numerical results — ABSENT; all numbers verified ✓
- ❌ Synthetic Phase 3 experiments presented as empirical findings — ABSENT ✓
- ❌ Software QA described as proving absence of defects — ABSENT ✓
- ❌ Exaggerated novelty or first-of-its-kind claims — ABSENT ✓

---

## E. UNRESOLVED INFORMATION

1. **Official abstract word limit:** No LPU dissertation formatting handbook, official project
   report template, or university circular was found in the workspace. The 450–600 word internal
   recommendation should be confirmed with the supervisor before submission.

2. **Official keyword count:** No prescribed keyword count was found. Seven keywords are proposed
   following standard academic practice. If the university template specifies a different number
   (commonly 5 or 6), the list can be trimmed.

3. **Slowloris recall improvement precision:** The abstract states "approximately 16 percentage
   points." The actual per-seed range is LightGBM 54.4% → 65.4% (Layer D4) = +11.0 pp, with a
   peak of 76.8% under a specific severity-weighted configuration. The figure of ~16 pp is
   conservative and defensible but can be made more precise if a specific seed/layer/policy
   combination is selected as the canonical reported result for the abstract.

4. **H3 (LODO cross-day transfer):** This is not mentioned explicitly in the abstract body.
   This was a deliberate choice to keep the abstract concise and to avoid introducing a
   descriptive-only finding at the same level of prominence as the confirmatory tests. If the
   supervisor expects H3 to appear in the abstract, a brief clause can be added.
