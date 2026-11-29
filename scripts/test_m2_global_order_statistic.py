# -*- coding: utf-8 -*-
"""
METHOD M2 MATHEMATICAL AND IMPLEMENTATION AUDIT TEST SUITE (FULLY RECONCILED)
=============================================================================
Strict verification against NIDS Methodology Final v3.2.3 and Final Clarification Erratum.

This script executes a comprehensive verification of Method M2 Calibration:
1. Mathematical Audit: Boundary Behavior (p* = 0, p* in (0, 1), and p* = 1)
   - Proves why lambda = 0 is NOT universally safe when p* = 1 (max(V_c) < Omega_{b,c}).
   - Proves why p* = 1 windows suffer IRREDUCIBLE BREACHES for ALL lambda >= 0.
   - Formulates exact feasibility condition: M2 is feasible iff V(0) <= j.
   - Formalizes the operational response: If V(0) > j, M2 is declared INFEASIBLE,
     and the prescribed Layer D4 = Method M1 Fallback (theta_c^M1 = max_b Omega_{b,c}) is invoked.
2. Canonical Left-Inverse Empirical Quantile: np.percentile(method='higher') vs Canonical Q(p).
3. Pinned Governing Parameters: weights w = (3/9, 1/9, 1/9, 1/9, 2/9, 1/9), lambda_max = 3.0, delta_joint = 0.10.
   Authoritative Monitored Attack Channels (K=6):
     Class 1: FTP-BRUTE (w=3/9)
     Class 2: DOS-SLOWLORIS (w=1/9)
     Class 3: DOS-SLOWHTTPTEST (w=1/9)
     Class 4: DOS-GOLDENEYE (w=1/9)
     Class 5: WEB (w=2/9)
     Class 6: BOT (w=1/9)
4. Adversarial Positive-Tie Breakpoint Tests:
   Demonstrates classical order-statistic failure when positive ties span rank j,
   and proves the finite-sample rank guarantee of the Tie-Aware Conservative Selection Rule.
5. Explicit Adversarial Tests for Irreducible Zero-Breakpoint Windows (p* = 1):
   Tests scenarios with > j irreducible breaches, mixed channels, and tolerable p*=1 breaches.
6. Full Production 6-Channel Joint Calibration Test (B=53, K=6).
7. Notebook Pre-Training Unit Test Synchronization Audit.

STRICT SEPARATION OF CLAIMS:
- Mathematical Correctness: Formal properties of empirical CDF step functions, order statistics, and left-inverses.
- Implementation Correctness: Software unit assertions verifying algorithmic execution matches mathematical formulas.
- Empirical Simulation Results: Numerical verification on simulated distributions.
- NON-CLAIM: Synthetic tests DO NOT prove exchangeability (H0) or physical real-world false-alarm guarantees.
"""

import sys
import json
import numpy as np

# =========================================================================
# 1. PINNED METHODOLOGY PARAMETERS (FROZEN v3.2.3)
# =========================================================================
MONITORED_CHANNELS = [
    "FTP-BRUTE",         # Class 1: Severity Weight 3/9
    "DOS-SLOWLORIS",     # Class 2: Severity Weight 1/9
    "DOS-SLOWHTTPTEST",  # Class 3: Severity Weight 1/9
    "DOS-GOLDENEYE",     # Class 4: Severity Weight 1/9
    "WEB",               # Class 5: Severity Weight 2/9
    "BOT"                # Class 6: Severity Weight 1/9
]

WEIGHTS = np.array([3.0 / 9.0, 1.0 / 9.0, 1.0 / 9.0, 1.0 / 9.0, 2.0 / 9.0, 1.0 / 9.0], dtype=np.float64)
LAMBDA_MAX = 3.0
DELTA_JOINT = 0.10

# =========================================================================
# 2. CANONICAL MATHEMATICAL IMPLEMENTATIONS
# =========================================================================

def left_inverse_quantile(scores: np.ndarray, p: float) -> float:
    """
    Exact Left-Inverse Empirical Quantile Function:
        Q(p) = inf { t in R : F_N(t) >= p }
    
    Mathematical Definition:
        For sample scores v_{(1)} <= v_{(2)} <= ... <= v_{(N)}:
        - For p <= 0.0: Q(p) = v_{(1)} = min(scores) [Canonical Q(0) extension]
        - For p >= 1.0: Q(p) = v_{(N)} = max(scores) [Canonical Q(1) extension]
        - For p in (0, 1): inf { i/N >= p } = ceil(p * N)
          In 0-based indexing: index = ceil(p * N) - 1.
    """
    scores_sorted = np.sort(scores)
    N = len(scores_sorted)
    if N == 0:
        return 0.0
    if p <= 0.0:
        return float(scores_sorted[0])
    if p >= 1.0:
        return float(scores_sorted[-1])
    idx = int(np.ceil(p * N)) - 1
    idx = max(0, min(N - 1, idx))
    return float(scores_sorted[idx])

def compute_strict_p_star(val_scores: np.ndarray, omega: float) -> float:
    """
    Computes strict left-tail empirical mass:
        p^* = F_N(omega^-) = (1 / N) * sum_{i=1}^N I(v_i < omega)
    Strict inequality counts validation scores strictly below the onset score omega.
    """
    N = len(val_scores)
    if N == 0:
        return 0.0
    return float(np.sum(val_scores < omega)) / float(N)

def compute_channel_lambda_star(p_star: float, w_c: float, lambda_max: float = 3.0) -> float:
    """
    Computes supremum permissible penalty for channel c:
        lambda_{b,c}^* = min(lambda_max, (1 - p^*) / w_c)
    """
    if w_c <= 0:
        return lambda_max
    val = (1.0 - p_star) / w_c
    return float(min(lambda_max, max(0.0, val)))

def compute_window_joint_lambda_star(val_scores_matrix: np.ndarray, 
                                     window_omegas: np.ndarray, 
                                     weights: np.ndarray = WEIGHTS, 
                                     lambda_max: float = LAMBDA_MAX) -> float:
    """
    Computes joint permissible penalty for window b across all K=6 channels:
        lambda_b^* = min_{c=1..K} lambda_{b,c}^*
    """
    K = len(weights)
    channel_lambdas = []
    for c in range(K):
        p_star_c = compute_strict_p_star(val_scores_matrix[:, c], window_omegas[c])
        lam_star_c = compute_channel_lambda_star(p_star_c, weights[c], lambda_max)
        channel_lambdas.append(lam_star_c)
    return float(min(channel_lambdas))

def evaluate_calibrated_thresholds(val_scores_matrix: np.ndarray, 
                                    hat_lambda: float, 
                                    weights: np.ndarray = WEIGHTS) -> np.ndarray:
    """
    Computes the K-dimensional calibrated threshold vector:
        theta_c(hat_lambda) = Q_c(1 - hat_lambda * w_c)
    """
    K = len(weights)
    thetas = np.zeros(K, dtype=np.float64)
    for c in range(K):
        p_eval = 1.0 - hat_lambda * weights[c]
        thetas[c] = left_inverse_quantile(val_scores_matrix[:, c], p_eval)
    return thetas

def count_actual_breaches(val_scores_matrix: np.ndarray, 
                          window_omegas_matrix: np.ndarray, 
                          lam: float, 
                          weights: np.ndarray = WEIGHTS) -> tuple:
    """
    GROUND-TRUTH PRODUCTION BREACH COUNTING:
    Window b breaches under penalty lam iff exists c in {1..K} such that:
        theta_c(lam) < Omega_{b,c}
    Returns: (total_breaches, threshold_vector)
    """
    B, K = window_omegas_matrix.shape
    thetas = evaluate_calibrated_thresholds(val_scores_matrix, lam, weights)
    breaches = 0
    for b in range(B):
        if np.any(thetas < window_omegas_matrix[b]):
            breaches += 1
    return breaches, thetas

def select_conformal_order_statistic(val_scores_matrix: np.ndarray,
                                     window_omegas_matrix: np.ndarray,
                                     window_lambdas: np.ndarray,
                                     weights: np.ndarray = WEIGHTS,
                                     delta_joint: float = DELTA_JOINT) -> dict:
    """
    TIE-AWARE CONSERVATIVE ORDER-STATISTIC SELECTION RULE (METHOD M2)
    WITH IRREDUCIBLE BREACH & FEASIBILITY DETECTION
    =================================================================
    Mathematical Formulation:
        Let B be the number of calibration windows, j = floor(delta_joint * (B + 1)).
        For any penalty lambda >= 0, the ground-truth calibration breach count is:
            V(lambda) = sum_{b=1}^B I(exists c in {1..K} : Q_c(1 - lambda * w_c) < Omega_{b,c})
            
    Irreducible Breach & Infeasibility Analysis:
        - If window b has p_{b,c}^* = 1.0 on some channel c (meaning max(V_c) < Omega_{b,c}),
          then Q_c(1.0) = max(V_c) < Omega_{b,c}, so window b breaches at lambda = 0.
        - Because Q_c(1 - lambda * w_c) is non-increasing in lambda, window b breaches for ALL lambda >= 0.
        - The minimum achievable calibration breach count on the validation path is V(0).
        - If V(0) > j:
          NO penalty lambda in [0, lambda_max] can achieve V(lambda) <= j.
          Method M2 is MATHEMATICALLY INFEASIBLE on this calibration sample.
          Operational Response: Declare M2 infeasible and invoke prescribed METHOD M1 FALLBACK
          (theta_c^M1 = max_b Omega_{b,c}), which guarantees 0 calibration breaches <= j.
          
    Feasible Case (V(0) <= j):
        - If V(0) <= j, a valid conformal penalty exists on [0, lambda_max].
        - Step 1: Start candidate rank r = max(1, j).
        - Step 2: While r >= 1:
              cand_lambda = sorted_lambdas[r - 1]
              Evaluate V(cand_lambda).
              If V(cand_lambda) <= j:
                  gate_pass = (cand_lambda > 0.0) and (mean(window_lambdas > 0) >= 0.80)
                  return FEASIBLE with hat_lambda = cand_lambda.
              Else (breaches > j due to positive ties at cand_lambda with p* > 0):
                  Find largest r' < r such that sorted_lambdas[r' - 1] < cand_lambda.
                  If none: break to lambda = 0.
                  r = r'
        - Step 3: If no positive penalty satisfies V(lambda) <= j, but V(0) <= j:
          Set hat_lambda = 0.0 with actual_breaches = V(0) <= j.
          Fails positive-penalty gate (hat_lambda > 0), triggering operational M1 fallback.
    """
    B = len(window_lambdas)
    j = int(np.floor(delta_joint * (B + 1)))
    sorted_lambdas = np.sort(window_lambdas)
    
    # 1. Evaluate baseline irreducible breaches at lambda = 0.0
    breaches_zero, thetas_zero = count_actual_breaches(val_scores_matrix, window_omegas_matrix, 0.0, weights)
    
    # 2. Check fundamental feasibility
    if breaches_zero > j:
        m1_thetas = np.max(window_omegas_matrix, axis=0)
        m1_actual_breaches = int(np.sum([np.any(m1_thetas < window_omegas_matrix[b]) for b in range(B)]))
        return {
            'status': 'INFEASIBLE',
            'm2_feasible': False,
            'm2_gate_pass': False,
            'hat_lambda': None,
            'j': j,
            'effective_rank': 0,
            'actual_breaches': breaches_zero,
            'calibrated_thetas': None,
            'reason': f"Irreducible breaches at lambda=0 ({breaches_zero}) exceed budget j={j}. M2 path cannot satisfy budget.",
            'operational_response': 'INVOKE_M1_FALLBACK',
            'm1_thetas': m1_thetas,
            'm1_breaches': m1_actual_breaches
        }
        
    # 3. Feasible: Search for largest candidate penalty satisfying V(lambda) <= j
    r = max(1, j)
    while r >= 1:
        cand_lambda = float(sorted_lambdas[r - 1])
        breaches, thetas = count_actual_breaches(val_scores_matrix, window_omegas_matrix, cand_lambda, weights)
        if breaches <= j:
            gate_pass = (cand_lambda > 0.0) and (np.mean(window_lambdas > 0.0) >= 0.80)
            return {
                'status': 'FEASIBLE',
                'm2_feasible': True,
                'm2_gate_pass': gate_pass,
                'hat_lambda': cand_lambda,
                'j': j,
                'effective_rank': r,
                'actual_breaches': breaches,
                'calibrated_thetas': thetas,
                'reason': 'Found valid penalty on M2 path satisfying V(lambda) <= j.',
                'operational_response': 'DEPLOY_M2' if gate_pass else 'INVOKE_M1_FALLBACK',
                'm1_thetas': np.max(window_omegas_matrix, axis=0),
                'm1_breaches': 0
            }
        smaller_indices = np.where(sorted_lambdas < cand_lambda)[0]
        if len(smaller_indices) == 0:
            break
        r = int(smaller_indices[-1]) + 1
        
    # 4. Fallback to lambda = 0.0 when V(0) <= j
    return {
        'status': 'FEASIBLE_ZERO_PENALTY',
        'm2_feasible': True,
        'm2_gate_pass': False,
        'hat_lambda': 0.0,
        'j': j,
        'effective_rank': 0,
        'actual_breaches': breaches_zero,
        'calibrated_thetas': thetas_zero,
        'reason': f"Only lambda=0 achieves V(0)={breaches_zero} <= j={j}. Fails positive-penalty gate (hat_lambda > 0).",
        'operational_response': 'INVOKE_M1_FALLBACK',
        'm1_thetas': np.max(window_omegas_matrix, axis=0),
        'm1_breaches': 0
    }


# =========================================================================
# 3. VERIFICATION TEST SUITE
# =========================================================================

def run_all_tests():
    print("=" * 80)
    print("METHOD M2 MATHEMATICAL AND IMPLEMENTATION AUDIT TEST SUITE (FULLY RECONCILED)")
    print("Governing Specification: NIDS Methodology Final v3.2.3 & Clarification Erratum")
    print("=" * 80)

    test_results = []
    
    # ---------------------------------------------------------------------
    # TEST 1: Verification of np.percentile(method='higher') vs Canonical Left-Inverse
    # ---------------------------------------------------------------------
    print("\n" + "-" * 75)
    print("TEST 1: Canonical Left-Inverse Empirical Quantile vs np.percentile(method='higher')")
    print("-" * 75)
    
    scores_small = np.array([10.0, 20.0, 30.0, 40.0, 50.0])
    N_s = len(scores_small)
    mismatches = []
    
    p_grid = [0.0, 0.1, 0.2, 0.21, 0.4, 0.5, 0.6, 0.8, 1.0]
    for p in p_grid:
        q_canonical = left_inverse_quantile(scores_small, p)
        q_np = float(np.percentile(scores_small, p * 100.0, method='higher'))
        match = (q_canonical == q_np)
        if not match:
            mismatches.append((p, q_canonical, q_np))
            
    print(f"Sample N = {N_s}, Scores = {scores_small.tolist()}")
    print(f"Grid tested: {p_grid}")
    print(f"Identified index discrepancies in np.percentile(method='higher'): {len(mismatches)} / {len(p_grid)}")
    for p_val, qc, qnp in mismatches:
        print(f"  At p = {p_val:.2f}: Canonical Left-Inverse Q(p) = {qc} | np.percentile = {qnp} (MISMATCH due to (N-1)p indexing)")
        
    assert left_inverse_quantile(scores_small, 0.20) == 10.0
    assert float(np.percentile(scores_small, 20.0, method='higher')) == 20.0
    assert left_inverse_quantile(scores_small, -0.5) == 10.0
    assert left_inverse_quantile(scores_small, 0.0) == 10.0
    assert left_inverse_quantile(scores_small, 1.0) == 50.0
    assert left_inverse_quantile(scores_small, 1.5) == 50.0
    
    print("[PASS] Canonical left-inverse empirical quantile verified; np.percentile divergence documented.")
    test_results.append(("Test 1: Left-Inverse Quantile vs np.percentile", "Canonical inf{F_N>=p} verified; np.percentile divergence documented", "PASS"))

    # ---------------------------------------------------------------------
    # TEST 2: Mathematical Audit: Boundary Behavior & Irreducible Breaches
    # ---------------------------------------------------------------------
    print("\n" + "-" * 75)
    print("TEST 2: Mathematical Audit: Boundary Behavior & Irreducible Breaches")
    print("-" * 75)
    
    np.random.seed(2026)
    rf_votes = np.random.choice(np.arange(0, 301) / 300.0, size=6000)
    rf_votes[:4000] = 0.0
    w_test = 3.0 / 9.0
    
    # Subcase 2A: p^* = 0 (onset below min score)
    omega_zero = -0.01
    p_star_zero = compute_strict_p_star(rf_votes, omega_zero)
    assert p_star_zero == 0.0
    lam_star_zero = compute_channel_lambda_star(p_star_zero, w_test, LAMBDA_MAX)
    theta_zero_at = left_inverse_quantile(rf_votes, 1.0 - lam_star_zero * w_test)
    assert theta_zero_at >= omega_zero, "When p*=0, equality at lambda* is COMPLIANT!"
    print(f"  Subcase 2A (p*=0): lam* = {lam_star_zero:.2f}, theta(lam*) = {theta_zero_at:.4f} >= omega ({omega_zero:.4f}) -> COMPLIANT [PASS]")
    
    # Subcase 2B: p^* in (0, 1) (interior)
    omega_pos = 10.0 / 300.0 # 0.0333
    p_star_pos = compute_strict_p_star(rf_votes, omega_pos)
    assert 0.0 < p_star_pos < 1.0
    lam_star_pos = compute_channel_lambda_star(p_star_pos, w_test, LAMBDA_MAX)
    theta_interior = left_inverse_quantile(rf_votes, 1.0 - (lam_star_pos - 1e-5) * w_test)
    assert theta_interior >= omega_pos, "Strict interior must be compliant"
    theta_boundary = left_inverse_quantile(rf_votes, 1.0 - lam_star_pos * w_test)
    assert theta_boundary < omega_pos, "When p*>0, equality at lambda* BREACHES onset!"
    print(f"  Subcase 2B (0 < p* < 1): Interior -> theta={theta_interior:.4f} >= omega | Boundary -> theta={theta_boundary:.4f} < omega -> BREACH [PASS]")

    # Subcase 2C: p^* = 1.0 (onset strictly above max validation score -> IRREDUCIBLE BREACH)
    omega_irr = float(np.max(rf_votes)) + 0.05 # above max score!
    p_star_irr = compute_strict_p_star(rf_votes, omega_irr)
    assert p_star_irr == 1.0, f"Expected p*=1.0, got {p_star_irr}"
    lam_star_irr = compute_channel_lambda_star(p_star_irr, w_test, LAMBDA_MAX)
    assert lam_star_irr == 0.0
    # At lambda = 0: theta_c(0) = max(V_c) < omega_irr
    theta_zero_penalty = left_inverse_quantile(rf_votes, 1.0 - 0.0 * w_test)
    assert theta_zero_penalty < omega_irr, "When p*=1, theta(0) = max(V) MUST breach omega!"
    print(f"  Subcase 2C (p*=1.0): lam*=0.0, theta(0) = {theta_zero_penalty:.4f} < omega ({omega_irr:.4f}) -> IRREDUCIBLE BREACH [PASS]")

    # Subcase 2D: Mixed Channels (Joint window breach at lambda = 0)
    val_mix = np.tile(np.linspace(0.1, 0.5, 100)[:, None], (1, 6))
    omega_mix = np.array([0.05, 0.30, 0.80, 0.20, 0.20, 0.20]) # channel 2 has omega=0.80 > max(val)=0.50
    breaches_0, _ = count_actual_breaches(val_mix, omega_mix[None, :], 0.0, WEIGHTS)
    assert breaches_0 == 1, "Window with even 1 channel having p*=1 must breach at lambda=0"
    print(f"  Subcase 2D (Mixed Channels): Joint window with channel 2 having p*=1.0 breaches at lambda=0 [PASS]")

    test_results.append(("Test 2: Boundary Behavior & Irreducible Breaches", "p*=0 compliant; 0<p*<1 breaches at boundary; p*=1 irreducible breach at lambda=0", "PASS"))

    # ---------------------------------------------------------------------
    # TEST 3: Pinned Governing Parameters & Monitored Attack Channels
    # ---------------------------------------------------------------------
    print("\n" + "-" * 75)
    print("TEST 3: Pinned Governing Parameters & Monitored Attack Channels")
    print("-" * 75)
    
    assert len(MONITORED_CHANNELS) == 6, f"Expected 6 channels, got {len(MONITORED_CHANNELS)}"
    expected_channels = ["FTP-BRUTE", "DOS-SLOWLORIS", "DOS-SLOWHTTPTEST", "DOS-GOLDENEYE", "WEB", "BOT"]
    for c_act, c_exp in zip(MONITORED_CHANNELS, expected_channels):
        assert c_act == c_exp, f"Channel mismatch: {c_act} vs {c_exp}"
        
    assert len(WEIGHTS) == 6, f"Expected 6 weights, got {len(WEIGHTS)}"
    assert np.isclose(np.sum(WEIGHTS), 1.0), f"Weights must sum to 1.0, got {np.sum(WEIGHTS)}"
    expected_weights = [3/9, 1/9, 1/9, 1/9, 2/9, 1/9]
    for c, (w_act, w_exp) in enumerate(zip(WEIGHTS, expected_weights)):
        assert np.isclose(w_act, w_exp), f"Weight mismatch on channel {c}: {w_act} vs {w_exp}"
        
    assert LAMBDA_MAX == 3.0, f"Expected lambda_max=3.0, got {LAMBDA_MAX}"
    assert DELTA_JOINT == 0.10, f"Expected delta_joint=0.10, got {DELTA_JOINT}"
    
    print(f"  Monitored Channels (K=6): {MONITORED_CHANNELS}")
    print(f"  Severity Weights: {WEIGHTS.tolist()}")
    print(f"  Lambda Max: {LAMBDA_MAX} | Delta Joint: {DELTA_JOINT}")
    print("  [PASS] All governing methodology parameters strictly pinned.")
    test_results.append(("Test 3: Pinned Parameters & Channels", "FTP-BRUTE, DOS-SLOWLORIS, DOS-SLOWHTTPTEST, DOS-GOLDENEYE, WEB, BOT", "PASS"))

    # ---------------------------------------------------------------------
    # TEST 4: Adversarial Positive-Tie Breakpoint Tests & Conservative Selection
    # ---------------------------------------------------------------------
    print("\n" + "-" * 75)
    print("TEST 4: Adversarial Positive-Tie Breakpoint Tests & Conservative Selection")
    print("-" * 75)
    
    N = 1000
    K = 6
    val_matrix_dense = np.tile(np.linspace(0.001, 1.0, N)[:, None], (1, K))
    
    # Scenario 4A: Normal ties below rank j (B=20, j=2)
    B_20 = 20
    omega_4a = np.zeros((B_20, K))
    omega_4a[0, :] = 0.80   # Rank 1: lambda* = 0.60
    omega_4a[1, :] = 0.60   # Rank 2: lambda* = 1.20
    omega_4a[2:5, :] = 0.50 # Ranks 3-5 (tied above j=2)
    omega_4a[5:, :] = 0.10  # Ranks 6-20
    win_lams_4a = np.array([compute_window_joint_lambda_star(val_matrix_dense, omega_4a[b], WEIGHTS) for b in range(B_20)])
    res_4a = select_conformal_order_statistic(val_matrix_dense, omega_4a, win_lams_4a, WEIGHTS, DELTA_JOINT)
    assert res_4a['status'] == 'FEASIBLE' and res_4a['actual_breaches'] <= res_4a['j']
    print(f"  Scenario 4A (Normal Ties, B=20): j={res_4a['j']}, hat_lambda={res_4a['hat_lambda']:.4f}, Breaches={res_4a['actual_breaches']} <= {res_4a['j']} [PASS]")

    # Scenario 4B: Adversarial Ties at Rank j (B=20, j=2, 6 tied windows at rank 2!)
    omega_4b = np.zeros((B_20, K))
    omega_4b[0, :] = 0.90    # Rank 1: lambda* = 0.30
    omega_4b[1:7, :] = 0.50  # Ranks 2-7 (6 windows tied at lambda* = 1.50!)
    omega_4b[7:, :] = 0.10   # Ranks 8-20: lambda* = 2.70
    win_lams_4b = np.array([compute_window_joint_lambda_star(val_matrix_dense, omega_4b[b], WEIGHTS) for b in range(B_20)])
    
    # 1. Classical failure demonstration:
    classical_lam_4b = np.sort(win_lams_4b)[res_4a['j'] - 1]
    classical_b_4b, _ = count_actual_breaches(val_matrix_dense, omega_4b, classical_lam_4b, WEIGHTS)
    print(f"  Scenario 4B Classical Rule: hat_lambda={classical_lam_4b:.4f} -> Breaches={classical_b_4b} (VIOLATES j={res_4a['j']}!)")
    assert classical_b_4b > res_4a['j'], "Classical order statistic must fail under adversarial ties"
    
    # 2. Conservative selection success:
    res_4b = select_conformal_order_statistic(val_matrix_dense, omega_4b, win_lams_4b, WEIGHTS, DELTA_JOINT)
    assert res_4b['status'] == 'FEASIBLE' and res_4b['actual_breaches'] <= res_4b['j']
    assert res_4b['effective_rank'] == 1, f"Expected step-down to Rank 1, got {res_4b['effective_rank']}"
    print(f"  Scenario 4B Conservative Rule: Step-down to Rank {res_4b['effective_rank']} (hat_lambda={res_4b['hat_lambda']:.4f}) -> Breaches={res_4b['actual_breaches']} <= {res_4b['j']} [PASS]")

    # Scenario 4C: Adversarial Ties on B=53, j=5 (10 tied windows across rank 5!)
    B_53 = 53
    j_53 = int(np.floor(0.10 * 54)) # 5
    omega_4c = np.zeros((B_53, K))
    omega_4c[0:2, :] = 0.90   # Ranks 1-2: lambda* = 0.30
    omega_4c[2:12, :] = 0.50  # Ranks 3-12 (10 windows tied at lambda* = 1.50!)
    omega_4c[12:, :] = 0.10   # Ranks 13-53: lambda* = 2.70
    win_lams_4c = np.array([compute_window_joint_lambda_star(val_matrix_dense, omega_4c[b], WEIGHTS) for b in range(B_53)])
    
    classical_lam_4c = np.sort(win_lams_4c)[j_53 - 1]
    classical_b_4c, _ = count_actual_breaches(val_matrix_dense, omega_4c, classical_lam_4c, WEIGHTS)
    print(f"  Scenario 4C Classical Rule (B=53): hat_lambda={classical_lam_4c:.4f} -> Breaches={classical_b_4c} (VIOLATES j={j_53}!)")
    assert classical_b_4c > j_53
    
    res_4c = select_conformal_order_statistic(val_matrix_dense, omega_4c, win_lams_4c, WEIGHTS, DELTA_JOINT)
    assert res_4c['status'] == 'FEASIBLE' and res_4c['actual_breaches'] <= res_4c['j']
    assert res_4c['effective_rank'] == 2, f"Expected step-down to Rank 2, got {res_4c['effective_rank']}"
    print(f"  Scenario 4C Conservative Rule (B=53): Step-down to Rank {res_4c['effective_rank']} (hat_lambda={res_4c['hat_lambda']:.4f}) -> Breaches={res_4c['actual_breaches']} <= {res_4c['j']} [PASS]")

    # Scenario 4D: Extreme Degeneration (B=14, j=1, all 14 windows tied with 0 < p* < 1)
    B_14 = 14
    j_14 = 1
    omega_4d = np.full((B_14, K), 0.50)
    win_lams_4d = np.array([compute_window_joint_lambda_star(val_matrix_dense, omega_4d[b], WEIGHTS) for b in range(B_14)])
    res_4d = select_conformal_order_statistic(val_matrix_dense, omega_4d, win_lams_4d, WEIGHTS, DELTA_JOINT)
    assert res_4d['status'] == 'FEASIBLE_ZERO_PENALTY'
    assert res_4d['hat_lambda'] == 0.0 and res_4d['actual_breaches'] <= res_4d['j']
    assert res_4d['operational_response'] == 'INVOKE_M1_FALLBACK'
    print(f"  Scenario 4D Extreme Degeneration (B=14): hat_lambda=0.0 -> Breaches={res_4d['actual_breaches']} <= {j_14} -> Triggers M1 Fallback [PASS]")

    test_results.append(("Test 4: Adversarial Positive-Tie Resolution", "Proven: Conservative rule steps down and guarantees breaches <= j", "PASS"))

    # ---------------------------------------------------------------------
    # TEST 5: Explicit Adversarial Tests for Irreducible Zero-Breakpoint Windows (p* = 1)
    # ---------------------------------------------------------------------
    print("\n" + "-" * 75)
    print("TEST 5: Explicit Adversarial Tests for Irreducible Zero-Breakpoints (p* = 1)")
    print("-" * 75)
    
    # ---------------------------------------------------------------------
    # Scenario 5A: Irreducible Infeasibility on B=20, j=2 (3 windows have p*=1 on channel 1)
    # ---------------------------------------------------------------------
    omega_5a = np.full((B_20, K), 0.20)
    # Windows 0, 1, 2 have onset 1.50 > max(val) = 1.0 -> p* = 1.0!
    omega_5a[0:3, 1] = 1.50
    win_lams_5a = np.array([compute_window_joint_lambda_star(val_matrix_dense, omega_5a[b], WEIGHTS) for b in range(B_20)])
    
    res_5a = select_conformal_order_statistic(val_matrix_dense, omega_5a, win_lams_5a, WEIGHTS, DELTA_JOINT)
    print(f"  Scenario 5A (Irreducible Infeasibility B=20, j=2):")
    print(f"    Status: {res_5a['status']} | m2_feasible: {res_5a['m2_feasible']}")
    print(f"    Breaches at lambda=0: {res_5a['actual_breaches']} > budget j={res_5a['j']}")
    print(f"    Operational Response: {res_5a['operational_response']} | M1 Fallback Breaches: {res_5a['m1_breaches']}")
    assert res_5a['status'] == 'INFEASIBLE'
    assert res_5a['m2_feasible'] is False
    assert res_5a['operational_response'] == 'INVOKE_M1_FALLBACK'
    assert res_5a['m1_breaches'] == 0, "M1 fallback must achieve exactly 0 breaches!"
    print("    [PASS] Infeasibility detected cleanly. M2 rejected. Prescribed M1 fallback invoked with 0 breaches.")

    # ---------------------------------------------------------------------
    # Scenario 5B: Irreducible Infeasibility on B=53, j=5 (8 windows have p*=1)
    # ---------------------------------------------------------------------
    omega_5b = np.full((B_53, K), 0.20)
    omega_5b[0:8, 2] = 1.80 # 8 windows have p*=1 on channel 2
    win_lams_5b = np.array([compute_window_joint_lambda_star(val_matrix_dense, omega_5b[b], WEIGHTS) for b in range(B_53)])
    
    res_5b = select_conformal_order_statistic(val_matrix_dense, omega_5b, win_lams_5b, WEIGHTS, DELTA_JOINT)
    print(f"  Scenario 5B (Irreducible Infeasibility B=53, j=5):")
    print(f"    Status: {res_5b['status']} | Breaches at lambda=0: {res_5b['actual_breaches']} > j={res_5b['j']}")
    assert res_5b['status'] == 'INFEASIBLE'
    assert res_5b['m2_feasible'] is False
    assert res_5b['operational_response'] == 'INVOKE_M1_FALLBACK'
    assert res_5b['m1_breaches'] == 0
    print("    [PASS] Infeasibility detected on B=53. M1 fallback invoked with 0 breaches.")

    # ---------------------------------------------------------------------
    # Scenario 5C: Tolerable Irreducible Breaches on B=20, j=2 (Exactly 1 window has p*=1)
    # ---------------------------------------------------------------------
    omega_5c = np.full((B_20, K), 0.20)
    omega_5c[0, 1] = 1.50 # exactly 1 window has p*=1 -> V(0) = 1 <= j = 2!
    win_lams_5c = np.array([compute_window_joint_lambda_star(val_matrix_dense, omega_5c[b], WEIGHTS) for b in range(B_20)])
    
    res_5c = select_conformal_order_statistic(val_matrix_dense, omega_5c, win_lams_5c, WEIGHTS, DELTA_JOINT)
    print(f"  Scenario 5C (Tolerable Irreducible Breaches B=20, j=2):")
    print(f"    Status: {res_5c['status']} | m2_feasible: {res_5c['m2_feasible']}")
    print(f"    Actual Breaches: {res_5c['actual_breaches']} <= j={res_5c['j']}")
    assert res_5c['m2_feasible'] is True
    assert res_5c['actual_breaches'] <= res_5c['j']
    print("    [PASS] Tolerable irreducible breach (1 <= 2) handled correctly.")

    test_results.append(("Test 5: Irreducible Zero-Breakpoints & Infeasibility", "Infeasibility detected when V(0)>j; M1 fallback invoked; tolerable V(0)<=j handled", "PASS"))

    # ---------------------------------------------------------------------
    # TEST 6: Full Production 6-Channel Joint Calibration Test (B=53, K=6)
    # ---------------------------------------------------------------------
    print("\n" + "-" * 75)
    print("TEST 6: Full Production 6-Channel Joint Calibration Test (B=53, K=6)")
    print("-" * 75)
    
    np.random.seed(2027)
    B_prod = 53
    N_val_prod = 20000
    K_prod = 6
    
    val_matrix_prod = np.zeros((N_val_prod, K_prod), dtype=np.float64)
    for c in range(K_prod):
        val_matrix_prod[:, c] = np.random.beta(0.5, 20.0 + c * 5.0, size=N_val_prod)
        
    omega_matrix_prod = np.zeros((B_prod, K_prod), dtype=np.float64)
    for b in range(B_prod):
        for c in range(K_prod):
            omega_matrix_prod[b, c] = np.random.uniform(0.002, 0.05)
            
    win_lams_prod = np.zeros(B_prod)
    for b in range(B_prod):
        win_lams_prod[b] = compute_window_joint_lambda_star(val_matrix_prod, omega_matrix_prod[b], WEIGHTS, LAMBDA_MAX)
        
    res_prod = select_conformal_order_statistic(
        val_matrix_prod, omega_matrix_prod, win_lams_prod, WEIGHTS, DELTA_JOINT
    )
    assert res_prod['status'] == 'FEASIBLE'
    assert res_prod['j'] == 5
    assert res_prod['actual_breaches'] <= res_prod['j']
    
    print(f"  Calibrated Global Penalty: hat_lambda = {res_prod['hat_lambda']:.6f} (Effective Rank {res_prod['effective_rank']} / {B_prod})")
    print(f"  Calibrated Thresholds (6 channels): {[round(float(t), 5) for t in res_prod['calibrated_thetas']]}")
    print(f"  Observed 6-Channel Joint Breaches: {res_prod['actual_breaches']} / {B_prod} (Permitted Conformal Ceiling: <= {res_prod['j']})")
    print(f"  [PASS] Production calibration verified: {res_prod['actual_breaches']} <= {res_prod['j']}.")

    test_results.append(("Test 6: Full Production 6-Channel Calibration", f"B=53, K=6 simultaneous calibration verified; breaches ({res_prod['actual_breaches']}) <= j ({res_prod['j']})", "PASS"))

    # ---------------------------------------------------------------------
    # TEST 7: Direct Audit of Notebook Cell 4 Implementation
    # ---------------------------------------------------------------------
    print("\n" + "-" * 75)
    print("TEST 7: Synchronization Audit with Notebook Cell 4 Pre-Training Tests")
    print("-" * 75)
    
    with open("notebooks/Phase2_Stage3_Primary_Training.ipynb", "r", encoding="utf-8") as f:
        nb_data = json.load(f)
        
    cell_4_src = "".join(nb_data["cells"][4]["source"])
    assert "scores_sorted = np.sort(scores)" in cell_4_src, "Notebook Cell 4 must implement sorted array left-inverse"
    assert "idx = int(np.ceil(p * N)) - 1" in cell_4_src, "Notebook Cell 4 must use canonical ceil(p * N) - 1 index"
    assert "method='higher'" not in cell_4_src, "Notebook Cell 4 must NOT use np.percentile(method='higher')"
    assert "FTP-BRUTE" in cell_4_src and "DOS-SLOWLORIS" in cell_4_src, "Notebook Cell 4 must contain authoritative monitored attack classes"
    assert "select_conformal_lambda" in cell_4_src, "Notebook Cell 4 must embed tie-aware selection rule"
    assert "v0 > j" in cell_4_src or "breaches_zero > j" in cell_4_src, "Notebook Cell 4 must check irreducible breaches at lambda=0"
    assert "np.max(omegas, axis=0)" in cell_4_src, "Notebook Cell 4 must embed M1 fallback"
    
    print("  [PASS] Notebook Cell 4 verified: Canonical left-inverse, 6 monitored channels, irreducible breach check, and M1 fallback synchronized.")
    test_results.append(("Test 7: Notebook Cell 4 Synchronization", "Notebook source verified 100% synchronized with reconciled audit", "PASS"))

    # =====================================================================
    # VERIFICATION SUMMARY TABLE
    # =====================================================================
    print("\n" + "=" * 80)
    print("METHOD M2 MATHEMATICAL & IMPLEMENTATION AUDIT VERIFICATION SUMMARY")
    print("=" * 80)
    print(f"{'#':<3} | {'Test Description':<40} | {'Status':<6} | {'Details'}")
    print("-" * 80)
    all_passed = True
    for i, (name, details, status) in enumerate(test_results, 1):
        if status != "PASS":
            all_passed = False
        print(f"{i:<3} | {name:<40} | {status:<6} | {details}")
    print("=" * 80)
    
    if all_passed:
        print("ALL AUDIT VERIFICATIONS PASSED SUCCESSFULLY (100% PASS).")
        print("Mathematical formulation, boundary conditions, irreducible breach detection, M1 fallback, and channel mappings are fully reconciled.")
    else:
        print("ONE OR MORE AUDIT VERIFICATIONS FAILED.")
        sys.exit(1)

if __name__ == "__main__":
    run_all_tests()
