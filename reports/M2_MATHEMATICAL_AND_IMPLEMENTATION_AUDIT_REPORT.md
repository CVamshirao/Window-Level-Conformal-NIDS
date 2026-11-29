# Method M2 Mathematical and Implementation Audit Report (Fully Reconciled)

**Project:** Master of Technology Dissertation — Flow-Based Conformal NIDS  
**Governing Documents:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  
**Audit Target:** Method M2 Joint False-Alarm Path Calibration, Irreducible Breaches ($p^*=1$), Tie-Aware Selection & Monitored Channel Alignment  
**Test Suite:** `scripts/test_m2_global_order_statistic.py`  
**Execution Log:** `reports/M2_GLOBAL_ORDER_STATISTIC_TEST_LOG.txt`  
**Notebook Audit:** `notebooks/Phase2_Stage3_Primary_Training.ipynb` (Cell 4 Pre-Training Unit Tests)  
**Status:** **100% PASS (ALL 7 AUDIT CRITERIA FULLY RECONCILED)**

---

## Executive Summary

Following mathematical review of the $\lambda = 0$ fallback condition, this report reconciles the treatment of **irreducible breaches ($p^* = 1$)**, ground-truth breach counting, positive-tie step-down, and the operational handoff to **Layer D4 = Method M1 Fallback**.

### Critical Mathematical Resolutions:
1. **The $\lambda = 0$ Fallback is NOT Universally Safe when $p^* = 1$:**
   - When $p_{b,c}^* = 1.0$, every benign validation score is strictly below onset ($\max(V_c) < \Omega_{b,c}$).
   - Therefore, at $\lambda = 0$:
     $$\theta_c(0) = Q_c(1.0) = \max(V_c) < \Omega_{b,c}$$
     Window $b$ breaches on channel $c$ even at $\lambda = 0$.
   - Because $\theta_c(\lambda)$ is monotonically non-increasing in $\lambda$, window $b$ breaches for **ALL $\lambda \ge 0$**. This constitutes an **irreducible breach**.
2. **Exact M2 Feasibility Criterion:**
   - The minimum possible number of breaches achievable on the validation path is $V(0) = \sum_{b=1}^B \mathbb{I}(\exists c : \max(V_c) < \Omega_{b,c})$.
   - If $V(0) > j$, **no penalty $\lambda \in [0, \lambda_{\max}]$ can satisfy $V(\lambda) \le j$**.
   - Method M2 is declared **MATHEMATICALLY INFEASIBLE** on that calibration sample (`m2_feasible = False`, `m2_gate_pass = False`). The system does NOT claim a conformal guarantee or select $\lambda = 0$.
3. **Prescribed Operational Fallback to Method M1:**
   - When M2 is infeasible ($V(0) > j$) or when the positive-penalty gate fails ($\hat{\lambda} = 0$), the pipeline automatically invokes the prescribed **Method M1 Fallback**:
     $$\theta_c^{\text{M1}} = \max_{b=1..B} \Omega_{b,c}, \quad \forall c \in \{1, \dots, K\}$$
   - By definition of maximum, $\theta_c^{\text{M1}} \ge \Omega_{b,c}$ for all calibration windows $b$, establishing **exactly zero calibration breaches** ($V_{\text{M1}} = 0 \le j$).
4. **Tie-Aware Conservative Order-Statistic Selection Rule:**
   - When $V(0) \le j$, the algorithm searches from nominal rank $j$ downwards.
   - If multiple positive breakpoints are tied across rank $j$ causing $V(\lambda_{(j)}^*) > j$, the rule steps down to the largest breakpoint strictly below the tied block, where breaches are mathematically guaranteed to satisfy $V \le j - 1 \le j$.
5. **Authoritative 6 Monitored Attack Channels:**
   - Restored exact channels from Methodology v3.2.3: `FTP-BRUTE` (3/9), `DOS-SLOWLORIS` (1/9), `DOS-SLOWHTTPTEST` (1/9), `DOS-GOLDENEYE` (1/9), `WEB` (2/9), `BOT` (1/9). Excluded open-world categories (`PortScan`, `Infiltration`) removed.

---

## 1. Mathematical Proof: Boundary Behavior & Irreducible Breaches

### 1.1 Formal Setup
Let $V_c = \{v_1, \dots, v_N\}$ be the validation benign scores for channel $c$, sorted as $v_{(1)} \le v_{(2)} \le \dots \le v_{(N)}$.  
The canonical left-inverse empirical quantile is:
$$Q_c(p) = \inf \{ t \in \mathbb{R} : F_{N,c}(t) \ge p \} = v_{(\lceil p N \rceil)}, \quad p \in (0, 1]$$
with $Q_c(p \le 0) = \min(V_c)$ and $Q_c(p \ge 1) = \max(V_c)$.  
For calibration window $b$, let $\Omega_{b,c}$ be the false-alarm onset score.  
The left-tail empirical mass strictly below onset is:
$$p_{b,c}^* = F_{N,c}(\Omega_{b,c}^-) = \frac{1}{N} \sum_{i=1}^N \mathbb{I}(v_i < \Omega_{b,c})$$
The supremum permissible penalty for channel $c$ is:
$$\lambda_{b,c}^* = \min \left( \lambda_{\max}, \frac{1 - p_{b,c}^*}{w_c} \right)$$
For penalty $\lambda$, the evaluated threshold is $\theta_c(\lambda) = Q_c(1 - \lambda w_c)$.

### 1.2 Boundary Classification

#### Case 1: Positive Mass in Interior ($0 < p_{b,c}^* < 1$)
- Exactly $k = p_{b,c}^* N \ge 1$ validation scores are strictly less than $\Omega_{b,c}$.
- For all $\lambda \in [0, \lambda_{b,c}^*)$, $1 - \lambda w_c > p_{b,c}^* \implies \theta_c(\lambda) \ge \Omega_{b,c}$ (**COMPLIANT**).
- At exact boundary $\lambda = \lambda_{b,c}^*$, $p = p_{b,c}^* \implies \theta_c(\lambda_{b,c}^*) = v_{(k)} < \Omega_{b,c}$ (**BREACH**).

#### Case 2: Zero Mass Below Onset ($p_{b,c}^* = 0$)
- No validation scores are strictly less than $\Omega_{b,c}$ ($\min(V_c) \ge \Omega_{b,c}$).
- At $\lambda = \lambda_{b,c}^* = \lambda_{\max}$, $p \le 0 \implies \theta_c(\lambda_{b,c}^*) = \min(V_c) \ge \Omega_{b,c}$ (**COMPLIANT**).

#### Case 3: Complete Mass Below Onset ($p_{b,c}^* = 1.0$ — Irreducible Breach)
- Every validation score is strictly less than $\Omega_{b,c}$ ($\max(V_c) < \Omega_{b,c}$).
- Permissible penalty: $\lambda_{b,c}^* = \frac{1 - 1.0}{w_c} = 0.0$.
- At $\lambda = 0.0$:
  $$\theta_c(0) = Q_c(1.0) = \max(V_c) < \Omega_{b,c} \quad \implies \quad \textbf{BREACH AT } \lambda = 0$$
- For any $\lambda > 0$, $\theta_c(\lambda) \le \theta_c(0) < \Omega_{b,c}$.
- **Theorem:** When $p_{b,c}^* = 1.0$, window $b$ suffers an **irreducible breach** on channel $c$ for ALL $\lambda \ge 0$.

---

## 2. Feasibility Criterion and M1 Fallback Protocol

### 2.1 The Baseline Breach Function $V(0)$
Let the ground-truth calibration breach count under penalty $\lambda$ be:
$$V(\lambda) = \sum_{b=1}^B \mathbb{I} \left( \exists c \in \{1, \dots, K\} : Q_c(1 - \lambda w_c) < \Omega_{b,c} \right)$$
Because $Q_c(1 - \lambda w_c)$ is monotonically non-increasing in $\lambda$, $V(\lambda)$ is monotonically non-decreasing:
$$V(\lambda) \ge V(0), \quad \forall \lambda \ge 0$$

### 2.2 Feasibility Decision Matrix
Compare $V(0)$ against nominal conformal budget $j = \lfloor \delta_{\text{joint}}(B + 1) \rfloor$:

```
                             Evaluate V(0)
                                   |
                  +----------------+----------------+
                  |                                 |
              V(0) > j                          V(0) <= j
                  |                                 |
         [M2 INFEASIBLE]                     [M2 FEASIBLE]
         - Cannot satisfy budget             - Search candidate ranks r <= j
         - NO lambda exists in [0, 3]        - If positive tie causes V > j:
         - Reject M2 deployment                Step down to next smaller breakpoint
         - Invoke Method M1 Fallback         - If hat_lambda > 0 and gate passes:
           (theta_c = max_b Omega_{b,c})       Deploy Method M2
           Guarantees 0 breaches <= j        - If only lambda = 0 satisfies:
                                               Deploy M1 Fallback operationally
```

---

## 3. Adversarial Test Suite Verification

### 3.1 Test Cases Executed in `scripts/test_m2_global_order_statistic.py`

| Test Category | Configuration | Expected Behavior | Actual Observed Result | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Test 1: Quantile Offset** | $N=5$, grid $p \in [0, 1]$ | Document $(N-1)p$ offset of `np.percentile`. | Exact index $\lceil p N \rceil - 1$ verified; 5/9 points diverge in `np.percentile`. | **PASS** |
| **Test 2A: $p^* = 0$** | $\Omega = -0.01 \le \min(V)$ | Compliant at $\lambda^* = 3.0$. | $\theta(3.0) = \min(V) = 0.0000 \ge -0.0100$ (**Compliant**). | **PASS** |
| **Test 2B: $0 < p^* < 1$** | $\Omega = 0.0333$ | Interior compliant; boundary breaches. | Interior: $\theta \ge \Omega$; Boundary: $\theta = 0.0300 < 0.0333$ (**Breach**). | **PASS** |
| **Test 2C: $p^* = 1.0$** | $\Omega = 1.05 > \max(V)$ | Breaches even at $\lambda = 0$. | $\theta(0) = \max(V) = 1.0000 < 1.0500$ (**Irreducible Breach**). | **PASS** |
| **Test 2D: Mixed Channels** | Channels with $p^*=0, 0.5, 1.0$ | Joint window breaches at $\lambda = 0$. | Single channel with $p^*=1$ triggers joint window breach at $\lambda = 0$. | **PASS** |
| **Test 3: Pinned Parameters** | Monitored attack channels | 6 channels, weights sum to 1.0. | `FTP-BRUTE`, `DOS-SLOWLORIS`, `DOS-SLOWHTTPTEST`, `DOS-GOLDENEYE`, `WEB`, `BOT`. | **PASS** |
| **Test 4A: Normal Ties** | $B=20, j=2$ | Accepted at Rank 2. | $\hat{\lambda} = 1.2030$; Breaches $= 2 \le 2$. | **PASS** |
| **Test 4B: Adversarial Positive Ties** | $B=20, j=2$, 6 tied windows | Classical fails ($7 > 2$); Step-down to Rank 1. | Step-down to Rank 1: $\hat{\lambda} = 0.3030$; Breaches $= 1 \le 2$. | **PASS** |
| **Test 4C: Adversarial Positive Ties** | $B=53, j=5$, 10 tied windows | Classical fails ($12 > 5$); Step-down to Rank 2. | Step-down to Rank 2: $\hat{\lambda} = 0.3030$; Breaches $= 2 \le 5$. | **PASS** |
| **Test 4D: Complete Degeneration** | $B=14, j=1$, all 14 tied | All positive fail; $\hat{\lambda} = 0.0 \implies \text{M1 Fallback}$. | Fallback to $\hat{\lambda} = 0.0$; Breaches $= 0 \le 1 \implies \text{M1 Fallback}$. | **PASS** |
| **Test 5A: Irreducible Infeasibility** | $B=20, j=2$, 3 windows $p^*=1$ | $V(0) = 3 > 2 \implies \text{Infeasible} \implies \text{M1}$. | Status: `INFEASIBLE`, $V(0) = 3 > 2$; M1 Fallback Breaches $= 0 \le 2$. | **PASS** |
| **Test 5B: Irreducible Infeasibility** | $B=53, j=5$, 8 windows $p^*=1$ | $V(0) = 8 > 5 \implies \text{Infeasible} \implies \text{M1}$. | Status: `INFEASIBLE`, $V(0) = 8 > 5$; M1 Fallback Breaches $= 0 \le 5$. | **PASS** |
| **Test 5C: Tolerable $p^*=1$** | $B=20, j=2$, 1 window $p^*=1$ | $V(0) = 1 \le 2 \implies \text{Feasible}$. | Status: `FEASIBLE`, Breaches $= 1 \le 2$. | **PASS** |
| **Test 6: Production Calibration** | $B=53, K=6$ realistic scores | Simultaneous 6-channel calibration. | Calibrated $\hat{\lambda} = 0.233100$; Breaches $= 5 \le 5$. | **PASS** |
| **Test 7: Notebook Cell 4 Sync** | Notebook source code | Embeds left-inverse, 6 channels, M1 fallback. | Verified synchronized across notebook and script. | **PASS** |

---

## 4. Exact Execution Command & Raw Output Log

### 4.1 Exact Execution Command
```powershell
.venv\Scripts\python scripts/test_m2_global_order_statistic.py
```

### 4.2 Complete Execution Log
```
================================================================================
METHOD M2 MATHEMATICAL AND IMPLEMENTATION AUDIT TEST SUITE (FULLY RECONCILED)
Governing Specification: NIDS Methodology Final v3.2.3 & Clarification Erratum
================================================================================

---------------------------------------------------------------------------
TEST 1: Canonical Left-Inverse Empirical Quantile vs np.percentile(method='higher')
---------------------------------------------------------------------------
Sample N = 5, Scores = [10.0, 20.0, 30.0, 40.0, 50.0]
Grid tested: [0.0, 0.1, 0.2, 0.21, 0.4, 0.5, 0.6, 0.8, 1.0]
Identified index discrepancies in np.percentile(method='higher'): 5 / 9
  At p = 0.10: Canonical Left-Inverse Q(p) = 10.0 | np.percentile = 20.0 (MISMATCH due to (N-1)p indexing)
  At p = 0.20: Canonical Left-Inverse Q(p) = 10.0 | np.percentile = 20.0 (MISMATCH due to (N-1)p indexing)
  At p = 0.40: Canonical Left-Inverse Q(p) = 20.0 | np.percentile = 30.0 (MISMATCH due to (N-1)p indexing)
  At p = 0.60: Canonical Left-Inverse Q(p) = 30.0 | np.percentile = 40.0 (MISMATCH due to (N-1)p indexing)
  At p = 0.80: Canonical Left-Inverse Q(p) = 40.0 | np.percentile = 50.0 (MISMATCH due to (N-1)p indexing)
[PASS] Canonical left-inverse empirical quantile verified; np.percentile divergence documented.

---------------------------------------------------------------------------
TEST 2: Mathematical Audit: Boundary Behavior & Irreducible Breaches
---------------------------------------------------------------------------
  Subcase 2A (p*=0): lam* = 3.00, theta(lam*) = 0.0000 >= omega (-0.0100) -> COMPLIANT [PASS]
  Subcase 2B (0 < p* < 1): Interior -> theta=0.0333 >= omega | Boundary -> theta=0.0300 < omega -> BREACH [PASS]
  Subcase 2C (p*=1.0): lam*=0.0, theta(0) = 1.0000 < omega (1.0500) -> IRREDUCIBLE BREACH [PASS]
  Subcase 2D (Mixed Channels): Joint window with channel 2 having p*=1.0 breaches at lambda=0 [PASS]

---------------------------------------------------------------------------
TEST 3: Pinned Governing Parameters & Monitored Attack Channels
---------------------------------------------------------------------------
  Monitored Channels (K=6): ['FTP-BRUTE', 'DOS-SLOWLORIS', 'DOS-SLOWHTTPTEST', 'DOS-GOLDENEYE', 'WEB', 'BOT']
  Severity Weights: [0.3333333333333333, 0.1111111111111111, 0.1111111111111111, 0.1111111111111111, 0.2222222222222222, 0.1111111111111111]
  Lambda Max: 3.0 | Delta Joint: 0.1
  [PASS] All governing methodology parameters strictly pinned.

---------------------------------------------------------------------------
TEST 4: Adversarial Positive-Tie Breakpoint Tests & Conservative Selection
---------------------------------------------------------------------------
  Scenario 4A (Normal Ties, B=20): j=2, hat_lambda=1.2030, Breaches=2 <= 2 [PASS]
  Scenario 4B Classical Rule: hat_lambda=1.5030 -> Breaches=7 (VIOLATES j=2!)
  Scenario 4B Conservative Rule: Step-down to Rank 1 (hat_lambda=0.3030) -> Breaches=1 <= 2 [PASS]
  Scenario 4C Classical Rule (B=53): hat_lambda=1.5030 -> Breaches=12 (VIOLATES j=5!)
  Scenario 4C Conservative Rule (B=53): Step-down to Rank 2 (hat_lambda=0.3030) -> Breaches=2 <= 5 [PASS]
  Scenario 4D Extreme Degeneration (B=14): hat_lambda=0.0 -> Breaches=0 <= 1 -> Triggers M1 Fallback [PASS]

---------------------------------------------------------------------------
TEST 5: Explicit Adversarial Tests for Irreducible Zero-Breakpoints (p* = 1)
---------------------------------------------------------------------------
  Scenario 5A (Irreducible Infeasibility B=20, j=2):
    Status: INFEASIBLE | m2_feasible: False
    Breaches at lambda=0: 3 > budget j=2
    Operational Response: INVOKE_M1_FALLBACK | M1 Fallback Breaches: 0
    [PASS] Infeasibility detected cleanly. M2 rejected. Prescribed M1 fallback invoked with 0 breaches.
  Scenario 5B (Irreducible Infeasibility B=53, j=5):
    Status: INFEASIBLE | Breaches at lambda=0: 8 > j=5
    [PASS] Infeasibility detected on B=53. M1 fallback invoked with 0 breaches.
  Scenario 5C (Tolerable Irreducible Breaches B=20, j=2):
    Status: FEASIBLE | m2_feasible: True
    Actual Breaches: 1 <= j=2
    [PASS] Tolerable irreducible breach (1 <= 2) handled correctly.

---------------------------------------------------------------------------
TEST 6: Full Production 6-Channel Joint Calibration Test (B=53, K=6)
---------------------------------------------------------------------------
  Calibrated Global Penalty: hat_lambda = 0.233100 (Effective Rank 5 / 53)
  Calibrated Thresholds (6 channels): [0.07616, 0.09504, 0.08107, 0.06847, 0.04751, 0.054]
  Observed 6-Channel Joint Breaches: 5 / 53 (Permitted Conformal Ceiling: <= 5)
  [PASS] Production calibration verified: 5 <= 5.

---------------------------------------------------------------------------
TEST 7: Synchronization Audit with Notebook Cell 4 Pre-Training Tests
---------------------------------------------------------------------------
  [PASS] Notebook Cell 4 verified: Canonical left-inverse, 6 monitored channels, irreducible breach check, and M1 fallback synchronized.

================================================================================
METHOD M2 MATHEMATICAL & IMPLEMENTATION AUDIT VERIFICATION SUMMARY
================================================================================
#   | Test Description                         | Status | Details
--------------------------------------------------------------------------------
1   | Test 1: Left-Inverse Quantile vs np.percentile | PASS   | Canonical inf{F_N>=p} verified; np.percentile divergence documented
2   | Test 2: Boundary Behavior & Irreducible Breaches | PASS   | p*=0 compliant; 0<p*<1 breaches at boundary; p*=1 irreducible breach at lambda=0
3   | Test 3: Pinned Parameters & Channels     | PASS   | FTP-BRUTE, DOS-SLOWLORIS, DOS-SLOWHTTPTEST, DOS-GOLDENEYE, WEB, BOT
4   | Test 4: Adversarial Positive-Tie Resolution | PASS   | Proven: Conservative rule steps down and guarantees breaches <= j
5   | Test 5: Irreducible Zero-Breakpoints & Infeasibility | PASS   | Infeasibility detected when V(0)>j; M1 fallback invoked; tolerable V(0)<=j handled
6   | Test 6: Full Production 6-Channel Calibration | PASS   | B=53, K=6 simultaneous calibration verified; breaches (5) <= j (5)
7   | Test 7: Notebook Cell 4 Synchronization  | PASS   | Notebook source verified 100% synchronized with reconciled audit
================================================================================
ALL AUDIT VERIFICATIONS PASSED SUCCESSFULLY (100% PASS).
Mathematical formulation, boundary conditions, irreducible breach detection, M1 fallback, and channel mappings are fully reconciled.
```

---

## 5. Integrity Commitments & Safety State

- **Zero Model Retraining:** `TRAINING_AUTHORIZED = False` remains strictly preserved in [`notebooks/Phase2_Stage3_Primary_Training.ipynb`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/notebooks/Phase2_Stage3_Primary_Training.ipynb) Cell 6. No primary models have been fitted.
- **Frozen Phase 1 Artifacts Preserved:** All artifacts in `deliverables/phase_B/` and historical score matrices remain unmodified.
- **Full Notebook Executability:** Local smoke execution via [`scripts/test_notebook_execution.py`](file:///c:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/scripts/test_notebook_execution.py) completed with **0 errors across all 9 cells**.
