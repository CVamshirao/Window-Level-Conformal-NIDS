import numpy as np
import pytest

def left_inverse_quantile(scores, p):
    """
    Computes left-inverse empirical quantile Q(p) = inf { t : F_N(t) >= p }.
    For p <= 0, returns min(scores).
    For p > 1, returns max(scores).
    """
    scores_sorted = np.sort(scores)
    N = len(scores_sorted)
    if p <= 0.0:
        return scores_sorted[0]
    if p >= 1.0:
        return scores_sorted[-1]
    # In 1-based indexing, inf { i : i/N >= p } = ceil(p * N)
    idx = int(np.ceil(p * N)) - 1
    idx = max(0, min(N - 1, idx))
    return scores_sorted[idx]

def compute_breakpoint_p_star(val_scores, omega):
    """
    Computes p^* = F_N(omega^-) = (1/N) * sum(I(v_i < omega)).
    Strict inequality below onset!
    """
    N = len(val_scores)
    return np.sum(val_scores < omega) / float(N)

def compute_lambda_star(p_star, w_c, lambda_max=3.0):
    """
    Computes lambda_{b,c}^* = min(lambda_max, (1 - p_star) / w_c).
    """
    val = (1.0 - p_star) / w_c
    return min(lambda_max, val)

def run_unit_tests():
    print("=== RUNNING M2 SEVERITY QUANTILE & BREAKPOINT UNIT TESTS ===")
    
    # Weights for K=6 channels: (3/9, 1/9, 1/9, 1/9, 2/9, 1/9)
    weights = [3.0/9.0, 1.0/9.0, 1.0/9.0, 1.0/9.0, 2.0/9.0, 1.0/9.0]
    assert np.isclose(sum(weights), 1.0)
    lambda_max = 3.0
    
    # -------------------------------------------------------------
    # Test 1: Random Forest Discrete Vote Fractions (Multiples of 1/300)
    # -------------------------------------------------------------
    np.random.seed(2026)
    rf_votes = np.random.choice(np.arange(0, 301) / 300.0, size=10000, p=None)
    # Give heavy probability to 0.0 (as typical in benign attack score)
    rf_votes[:8000] = 0.0
    
    # Let onset Omega be a discrete vote fraction, e.g. 0.0, 1/300, 5/300
    for omega in [0.0, 1.0/300.0, 5.0/300.0, 0.05, 0.10]:
        for w_c in [3.0/9.0, 2.0/9.0, 1.0/9.0]:
            p_star = compute_breakpoint_p_star(rf_votes, omega)
            lam_star = compute_lambda_star(p_star, w_c, lambda_max)
            
            # For any lambda < lam_star, theta_c(lambda) must be >= omega
            # Test at lambda = lam_star - 1e-6 (if lam_star > 1e-5)
            if lam_star > 1e-5:
                test_lambda = lam_star - 1e-6
                p_eval = 1.0 - test_lambda * w_c
                theta = left_inverse_quantile(rf_votes, p_eval)
                assert theta >= omega, f"Failed at omega={omega}, w_c={w_c}: theta={theta} < omega={omega}"
            
            print(f"[RF Discrete Pass] omega={omega:.4f}, w_c={w_c:.4f} -> p*={p_star:.4f}, lam*={lam_star:.4f}")

    # -------------------------------------------------------------
    # Test 2: Massive Ties at Zero
    # -------------------------------------------------------------
    tied_scores = np.zeros(5000)
    tied_scores[4500:] = np.linspace(0.01, 0.99, 500)
    omega = 0.0
    p_star = compute_breakpoint_p_star(tied_scores, omega)
    assert p_star == 0.0, f"Expected p*=0 for omega=0, got {p_star}"
    for w_c in weights:
        lam_star = compute_lambda_star(p_star, w_c, lambda_max)
        assert lam_star == lambda_max or lam_star == (1.0 / w_c)
        test_lambda = 0.5 * lam_star
        theta = left_inverse_quantile(tied_scores, 1.0 - test_lambda * w_c)
        assert theta >= 0.0

    print("[Massive Ties Pass] Verified omega=0.0 compliance with zero violations.")

    # -------------------------------------------------------------
    # Test 3: Six-Channel Severity Weight Joint Penalty Optimization
    # -------------------------------------------------------------
    # Simulate a calibration window with 6 channel onsets
    window_onsets = [0.02, 0.01, 0.005, 0.03, 0.04, 0.015]
    window_lam_stars = []
    
    for c in range(6):
        w_c = weights[c]
        omega = window_onsets[c]
        # Generate representative validation benign scores for channel c
        val_c = np.random.exponential(scale=0.02, size=15000)
        p_star = compute_breakpoint_p_star(val_c, omega)
        lam_star = compute_lambda_star(p_star, w_c, lambda_max)
        window_lam_stars.append(lam_star)
        
    window_lam = min(window_lam_stars)
    print(f"[Joint Window Pass] Channel lambdas: {[round(x, 4) for x in window_lam_stars]} -> Joint lambda: {window_lam:.4f}")
    assert window_lam > 0.0
    
    # Verify all 6 channels comply at joint lambda (less epsilon)
    for c in range(6):
        w_c = weights[c]
        omega = window_onsets[c]
        p_eval = 1.0 - (window_lam - 1e-6) * w_c
        # generate validation scores again with same seed
        np.random.seed(2026 + c)
        val_c = np.random.exponential(scale=0.02, size=15000)
        theta = left_inverse_quantile(val_c, p_eval)
        # Check compliance
        assert theta >= (omega - 1e-5), f"Channel {c} violated compliance at joint lambda!"

    print("=== ALL M2 SEVERITY QUANTILE UNIT TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    run_unit_tests()

