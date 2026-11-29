import os
import sys
import time
import psutil
import gc
import numpy as np
from sklearn.ensemble import RandomForestClassifier

def get_rss_mb():
    return psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024)

print("="*80)
print("ISOLATED RANDOM FOREST MEMORY & RUNTIME BENCHMARK")
print("="*80)

baseline_rss = get_rss_mb()
print(f"1. Baseline Process RSS: {baseline_rss:.2f} MB")

n_features = 40
n_classes = 7

for n_rows in [100000, 500000, 1000000]:
    print(f"\n--- Testing N = {n_rows:,} rows ---")
    rss_before_data = get_rss_mb()
    
    # 2. Allocate data
    t0 = time.time()
    X = np.random.randn(n_rows, n_features).astype(np.float32)
    y = np.random.randint(0, n_classes, size=n_rows).astype(np.int32)
    t_alloc = time.time() - t0
    
    matrix_bytes = X.nbytes + y.nbytes
    matrix_mb = matrix_bytes / (1024 * 1024)
    rss_after_data = get_rss_mb()
    data_rss_inc = rss_after_data - rss_before_data
    
    print(f"  Input Matrix Memory (exact nbytes): {matrix_mb:.2f} MB")
    print(f"  Process RSS after Data Allocation: {rss_after_data:.2f} MB (Delta: +{data_rss_inc:.2f} MB)")
    
    # 3. Fit Random Forest
    n_trees = 10
    max_depth = 12
    rf = RandomForestClassifier(n_estimators=n_trees, max_depth=max_depth, n_jobs=2, random_state=42)
    
    t0 = time.time()
    rf.fit(X, y)
    t_fit = time.time() - t0
    
    peak_rss = get_rss_mb()
    rf_inc_rss = peak_rss - rss_after_data
    total_inc_above_baseline = peak_rss - baseline_rss
    
    # Model size in memory
    import pickle
    model_bytes = len(pickle.dumps(rf))
    model_mb = model_bytes / (1024 * 1024)
    
    print(f"  Random Forest Config: {n_trees} trees, max_depth={max_depth}, 2 threads")
    print(f"  Fit Duration: {t_fit:.2f}s")
    print(f"  Model Size (serialized): {model_mb:.2f} MB")
    print(f"  PEAK Process RSS during fit: {peak_rss:.2f} MB")
    print(f"  Incremental RSS added by RF (Peak - Data): +{rf_inc_rss:.2f} MB")
    print(f"  Total Process RSS above Baseline: +{total_inc_above_baseline:.2f} MB")
    
    del rf, X, y
    gc.collect()

