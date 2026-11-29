# Phase 4 Freeze Execution Report
**Dissertation:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Execution Date:** 25 November 2026 (Local: 2026-11-25 00:15:34 IST / 2026-11-24 18:45:34 UTC)  
**Evaluator Authority:** Independent Senior AI/ML Research Supervisor & Experimental Auditor (GLM)  
**Governance Milestone:** **Phase 2 Officially Closed** | **Phase 4 Freeze Formally Approved & Released**  

---

## 1. Executive Summary & Mandatory Corrections Applied

In strict accordance with GLM's formal supervisory decisions dated 24 November 2026, the pre-registration freeze specification for **Phase 4 (Confirmatory Study, Protocol B2-4)** has been finalized, validated against the authoritative governing methodology (v3.2.3, Erratum E1–E8, Addendum v2.1), committed to the repository, and permanently signed with an annotated Git tag.

### Summary of Mandatory Corrections Executed:
1. **Decision D12 Selection Applied:** Selected $c_{T1} = 0.12$ ($\delta_{\text{joint}} + \text{tol} = 0.10 + 0.02$). The alternative $2\delta = 0.20$ is formally rejected.
2. **Table 17-1 Detector Hyperparameters Frozen:** Replaced all Phase 2 executed settings with the exact pre-registered values from §17.2:
   - **XGBoost:** `max_depth = 10`, `tree_method = hist`, `learning_rate = 0.10`, `objective = multi:softprob`, early stopping on validation Macro-F1 with patience 50.
   - **Random Forest:** `n_estimators = 300`, `criterion = gini`, `max_depth = None` (unpruned), `min_samples_leaf = 1`. No early stopping (structural asymmetry disclosed a priori).
   - **LightGBM:** Leaf-wise growth, `num_leaves = 64`, `learning_rate = 0.10`, native categorical handling, `num_class = 7`, early stopping on validation Macro-F1 with patience 50.
   - **Seeds:** `[2026, 2027, 2028]` for all three primary detectors.
3. **$\Delta=5$ Empirical Sensitivity Census Recorded:** Audited directly against all raw capture CSV bytes ($1,203,105,382$ bytes):
   - Nominal calibration windows: **69**
   - Contaminated calibration windows: **19**
   - Clean calibration windows: **$B_{\text{clean}} = 50$**
   - Order statistics: $j = 5$, $k = 4$ ($\lfloor 0.10 \times 51 \rfloor = 5$; $k = j - 1 = 4$).
   - Feasibility: $H4$ equal-delta M1 pooled calibration arm is feasible ($B_{\text{clean}} = 50 \ge 49$).
   - SHA-256 hash of `phase4_confirmatory/deliverables/b2_delta5_cal_window_census.csv`: `5cccb78272dd4c2b92d216f837110846954bd8f159eafd848abf0cda3f2512b7`.
   - The prior theoretical estimate of 57 clean windows is permanently withdrawn.
4. **Decision D14 Calibration Purity Rule Pinned:** Set to `DROP_CONTAMINATED_WINDOWS`. Defines calibration pools strictly via window-level exclusion ($\Delta=15$: 14 clean windows; $\Delta=5$: 50 clean windows). The supplementary flow-level drop in the split module is strictly prohibited from salvaging contaminated calibration windows.
5. **Confirmatory Execution Plan & Statistics Codified:**
   - **11 Model Fits:** Primary detectors C1–C3 $\times$ 3 seeds (9 runs) + C4 (Hulk sensitivity LightGBM, 1 run, seed 2026) + C5 (Destination Port sensitivity LightGBM, 1 run, seed 2026).
   - **17 Score Matrices:** 11 at $\Delta=15$ min + 6 at $\Delta \in \{5, 30\}$ min (3 primary detectors at seed 2026 at $\Delta=5$, and 3 primary detectors at seed 2026 at $\Delta=30$).
   - **Confirmatory Testing Family:** $\mathcal{F}(m) = \{T1, T2, T4\}$ per detector ($3 \times 3 = 9$ tests total).
   - **Multiplicity Control:** Holm step-down procedure per detector family at $\text{FWER} = 0.05$. Sequential testing levels: $1/60$ (rank 1), $1/40$ (rank 2), $1/20$ (rank 3).
   - **Moving-Block Bootstrap:** 1-hour chronological blocks, $R = 10,000$ replicates, bootstrap seeds $[2029, 2030, 2031]$ (LightGBM=2029, XGBoost=2030, Random Forest=2031), paired block bootstrap for cross-layer and cross-model deltas, zero-tail floors $1/(R+1)$ and $2/(R+1)$. Accuracy metrics strictly banned as confirmatory outcomes.
6. **Minor Mechanical Corrections Applied:**
   - Raw dataset byte count verified at **$1,203,105,382\text{ bytes}$** across all 8 capture CSVs.
   - Labeled `metadata.random_seed: 42` as the fixture/tooling seed, segregated from detector seeds $[2026, 2027, 2028]$ and bootstrap seeds $[2029, 2030, 2031]$.
   - Blocked-arm window totals verified: $\Delta=30$ min has $W=80$ ($W'=65$), $\Delta=60$ min has $W=40$ ($W'=25$).
   - Added non-blocking T15 loader safeguard recommendation scanning for `joblib.load`, `torch.load`, and `pickle.load` patterns with an explicit allowlist for historical Phase B artifacts (`deliverables/phase_B/models/`).
7. **Phase 2 Documentation Corrections (Committed Separately):**
   - In `PHASE2_CLOSURE_COMPLETION_REPORT.md`, regenerated the model binary SHA-256 section programmatically from the authoritative machine-readable manifest (`model_training_manifest.csv`) with full 64-character hex strings and exact byte counts.
   - Corrected evidence tier hierarchy: Classified the 11 local byte-verified binaries as **Tier 1 local artifacts**, reserving **Tier 3** strictly for external Google Drive manifest records.

---

## 2. Decision D12: Confirmatory T1 Trigger Parameter

- **Parameter Name:** $c_{T1}$
- **Selected Value:** **$0.12$**
- **Exact Formula:** $c_{T1} = \delta_{\text{joint}} + \text{tol} = 0.10 + 0.02 = 0.12$
- **Rejected Alternatives:** $2\delta = 0.20$ (formally evaluated and rejected by GLM).
- **Decision Authority:** GLM Supervisor Formal Determination on 2026-11-24 (established pre-data, before any detector scores exist).
- **Hypothesis Formulation:**
  - $H_0: \theta_{D2} \ge c_{T1}$ (Flow-level layer D2 pooled violation rate is at or above the budget tolerance boundary $0.12$).
  - $H_1: \theta_{D2} < c_{T1}$ (Flow-level layer D2 compliance certified below $0.12$).
  - Effective p-value: $p_{T1} = \frac{\#\{V^*(r) \ge c_{T1}\}}{R}$.
- **Decision D7 Title Trigger Interface:** A unanimous rejection of $T1$ across all three primary detectors (LightGBM, XGBoost, Random Forest) under the complete Holm step-down chain fires the $H1$ title trigger (Decision D7).

---

## 3. Table 17-1: Final Pre-Registered Model Hyperparameters

All hyperparameters are fixed a priori per Methodology v3.2.3 Section 17.2:

| Detector | Model Family & Architecture | Key Hyperparameters | Early Stopping | Structural Notes / Disclosures |
|:---|:---|:---|:---|:---|
| **LightGBM** | Gradient-boosted decision trees, leaf-wise growth | `num_leaves: 64`<br>`learning_rate: 0.10`<br>`categorical_handling: native`<br>`num_class: 7`<br>`class_weight: null` | Validation Macro-F1, patience 50 rounds | Exactly the v3.1.1 primary configuration, unchanged. No class weights, no resampling. |
| **XGBoost** | Gradient-boosted decision trees, depth-wise growth | `tree_method: "hist"`<br>`max_depth: 10`<br>`learning_rate: 0.10` ($\eta=0.10$)<br>`objective: "multi:softprob"`<br>`monotone_constraints: null`<br>`sample_weight: null` | Validation Macro-F1, patience 50 rounds | Depth-wise analogue of the LightGBM leaf cap; pre-registered, not tuned. No class weights. |
| **Random Forest** | Bagged decision trees | `n_estimators: 300`<br>`criterion: "gini"`<br>`max_depth: null` (unpruned)<br>`min_samples_leaf: 1`<br>`n_jobs: -1` (pinned/logged)<br>`class_weight: null` | None exists in algorithm | **Structural asymmetry disclosed:** Complexity fixed a priori; reported alongside results. |

- **Registered Random Seeds:** `[2026, 2027, 2028]` (evaluated for all three primary detectors).
- **Feature Space:** Exactly 73 statistical flow features (`FEATURE_COLS_73`). Source Port and Destination Port are strictly excluded from primary detectors.

---

## 4. $\Delta=5$ Empirical Sensitivity Calibration Census

- **Source Authority:** Exhaustive flow-level scan across all $1,203,105,382$ bytes of the 8 canonical CIC-IDS2017 capture CSVs.
- **Census File Path:** [`phase4_confirmatory/deliverables/b2_delta5_cal_window_census.csv`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/phase4_confirmatory/deliverables/b2_delta5_cal_window_census.csv)
- **Census File SHA-256:** `5cccb78272dd4c2b92d216f837110846954bd8f159eafd848abf0cda3f2512b7`
- **Census Results:**
  - Total nominal calibration windows ($B_{\text{nom}}$): **69**
  - Contaminated calibration windows: **19**
    - Tuesday: 9 contaminated windows (SSH-Patator active 14:08–14:53)
    - Wednesday: 1 contaminated window (DoS slowloris active 14:22–14:27)
    - Thursday: 5 contaminated windows (Infiltration active 14:19–14:44)
    - Friday: 4 contaminated windows (PortScan active 13:49–14:19)
  - Pure clean calibration windows ($B_{\text{clean}}$): **50**
- **Order Statistics:**
  $$j = \lfloor \delta_{\text{joint}} \cdot (B_{\text{clean}} + 1) \rfloor = \lfloor 0.10 \times 51 \rfloor = \mathbf{5}$$
  $$k = j - 1 = \mathbf{4} \text{ (tolerated violations)}$$
- **H4 Feasibility:** Equal-delta M1 pooled calibration arm is **FEASIBLE** ($B_{\text{clean}} = 50 \ge 49$).
- **Status of Prior Estimate:** The legacy estimate of 57 clean windows (derived from an unverified 0.826 uniform scalar) is formally withdrawn and prohibited.

---

## 5. Decision D14: Calibration Purity Implementation

- **Governing Decision:** `DROP_CONTAMINATED_WINDOWS`
- **Window-Level Exclusion Protocol:**
  - $\Delta = 15$ min: Exactly 14 clean calibration windows ($B_{\text{clean}} = 14$; 6 contaminated windows dropped).
  - $\Delta = 5$ min: Exactly 50 clean calibration windows ($B_{\text{clean}} = 50$; 19 contaminated windows dropped).
- **Binding Safeguard:** The supplementary flow-level drop in the within-day split module is strictly restricted to secondary diagnostics and **must never be used to rescue or salvage a contaminated calibration window**. Any window containing non-zero attack flows is dropped in its entirety.

---

## 6. Confirmatory Statistics Configuration

- **Hypothesis Testing Family:** $\mathcal{F}(m) = \{T1, T2, T4\}$ defined per detector $m \in \{\text{LightGBM}, \text{XGBoost}, \text{Random Forest}\}$ (9 tests total).
  - **T1:** Flow-level layer D2 compliance against $c_{T1} = 0.12$; $p_{T1} = \#\{V^*(r) \ge 0.12\} / R$.
  - **T2:** Window-level layer pooled violation against $2\delta = 0.20$ guard band; $p_{T2} = \#\{V^*(r) \le 0.20\} / R$.
  - **T4:** Paired M2 vs equal-delta M1 macro-recall delta on pooled calibration set; two-sided test against 0.
- **Multiplicity Control:** Holm step-down procedure controlling Family-Wise Error Rate ($\text{FWER} = 0.05$) per detector family.
  - Rank 1 (smallest p-value): compared against $\alpha_1 = 0.05 / 3 = 1/60 \approx 0.016667$.
  - Rank 2 (middle p-value): compared against $\alpha_2 = 0.05 / 2 = 1/40 = 0.025000$.
  - Rank 3 (largest p-value): compared against $\alpha_3 = 0.05 / 1 = 1/20 = 0.050000$.
  - Stopping Rule: Stop at first non-rejection; only Holm-adjusted rejections certify confirmatory claims. Ties receive fixed reporting order $(T1, T2, T4)$ for determinism (rejected set is invariant).
- **Moving-Block Bootstrap Machinery:**
  - Block length: 1-hour chronological blocks.
  - Number of replicates: $R = 10,000$.
  - Resampling seeds: LightGBM = `2029`, XGBoost = `2030`, Random Forest = `2031`.
  - Paired block bootstrap for all cross-layer and cross-model contrasts.
  - Zero-tail floors: $1/(R+1) \approx 0.00009999$ and $2/(R+1) \approx 0.00019998$.
  - Accuracy metrics are strictly banned as confirmatory outcomes.

---

## 7. Cryptographic Artifact Provenance & Git Tracking Records

### A. Phase 4 Freeze Specification File
- **Target File:** [`phase4_confirmatory/freeze_file_template.yaml`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/phase4_confirmatory/freeze_file_template.yaml)
- **File Size:** **19,252 bytes**
- **SHA-256 Hash:** `7e1567bfb57d433db79a7a125b366bc3e7fc19dd6e989c19523019a9a41e62bd`
- **Hash Record File:** [`phase4_confirmatory/freeze_file_hash.txt`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/phase4_confirmatory/freeze_file_hash.txt)
  ```text
  7e1567bfb57d433db79a7a125b366bc3e7fc19dd6e989c19523019a9a41e62bd  phase4_confirmatory/freeze_file_template.yaml
  ```

### B. Git Commit & Annotated Tag Sequence
The exact commit sequence directed by GLM has been executed:

1. **Commit 1 (Phase 2 Documentation Corrections):**
   - **Commit Hash:** `51b3c9dcdeaa87aaea35faccd480c71e0868cd53` (Short: `51b3c9d`)
   - **Message:** `Phase 2 documentation corrections: programmatically regenerated binary SHA-256 manifest and corrected evidence tier classifications`
   - **Scope:** Contained strictly `PHASE2_CLOSURE_COMPLETION_REPORT.md` (221 insertions, 0 deletions).

2. **Commit 2 (Dedicated Phase 4 Freeze Commit):**
   - **Commit Hash:** `505467d3e7e5e73be484d3fb886498a466251b9d` (Short: `505467d`)
   - **Message:** `Phase 4 freeze file v1.0: GLM-approved 2026-11-24; D12 cT1=0.12; frozen Table 17-1; delta5 B_clean=50`
   - **Scope:** Contained strictly the 2 freeze files:
     - `phase4_confirmatory/freeze_file_hash.txt`
     - `phase4_confirmatory/freeze_file_template.yaml`
     *(Diffstat: 2 files changed, 555 insertions, 0 deletions)*

3. **Annotated Tag Object:**
   - **Tag Name:** `phase4-freeze-v1.0`
   - **Tag Object Hash:** `19515d1b03fb6afcfb5f16ac32c8de2f9130dfc8`
   - **Tagged Commit:** `505467d3e7e5e73be484d3fb886498a466251b9d`
   - **Tag Message:**
     ```text
     Freeze signature: GLM R1 approval 2026-11-24; package SHA-256 9cb1ec4b3eebba503d6a1daa7b7ac0169f2cc530a80715252b0f3d4345d22708; census hash 5cccb78272dd4c2b92d216f837110846954bd8f159eafd848abf0cda3f2512b7
     ```

4. **Remote Push Status:**
   - **Inspected Configuration:** `git remote -v` returned empty output (no remote repository is currently configured for this local workspace).
   - **Push Condition:** `PUSH_NOT_ATTEMPTED_NO_REMOTE_CONFIGURED`. All commits and the annotated tag exist securely in the local `.git` database.

---

## 8. Explicit Training Release Status & Blockers

- **Phase 4 Training Authorization:** **OFFICIALLY RELEASED**
  - All pre-registration conditions have been satisfied.
  - The annotated tag `phase4-freeze-v1.0` is permanently anchored to freeze commit `505467d`.
  - Zero models were trained prior to tag creation.
- **Authorized Next Step:** Execution of the **11 fresh model fits from scratch** on CIC-IDS2017 B2-4 training roles using the frozen Table 17-1 configurations:
  - C1–C3: 3 seeds each (`[2026, 2027, 2028]`) for LightGBM, XGBoost, and Random Forest (9 runs).
  - C4: Single seed (`2026`) for DoS-Hulk sensitivity LightGBM (1 run).
  - C5: Single seed (`2026`) for Destination Port sensitivity LightGBM (1 run).
  - Generation of the 17 score matrices across $\Delta \in \{15, 5, 30\}$ min.
- **Prohibitions Maintained:**
  - Zero Phase 2 checkpoints may be reused for Phase 4.
  - Zero hyperparameter search or tuning.
  - Zero class weighting or resampling.
  - Zero ensemble, stacking, or voting classifiers.
- **Genuine Blockers:** **NONE**. All automated tests pass (48 passed, 1 warning in 7.87s), data integrity is verified at 100% byte fidelity, and the freeze protocol is fully locked.
