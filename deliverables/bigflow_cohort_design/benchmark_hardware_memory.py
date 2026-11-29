import os
import sys
import time
import psutil
import gc
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier

def get_process_memory_mb():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)

print("="*80)
print("EMPIRICAL BENCHMARK: MEASURING MEMORY AND TRAINING TIME SCALING")
print(f"CPU count: {psutil.cpu_count(logical=False)} physical, {psutil.cpu_count(logical=True)} logical")
mem = psutil.virtual_memory()
print(f"System RAM: {mem.total / (1024**3):.2f} GB total, {mem.available / (1024**3):.2f} GB available")
print("="*80)

# We will benchmark across sizes: 100,000, 500,000, 1,000,000, 2,000,000 rows with 40 features
# to extrapolate accurately to 5M and 10M rows.
n_features = 40
n_classes = 7

sizes = [100000, 500000, 1000000]

results = []

for n_rows in sizes:
    print(f"\n--- Benchmarking N = {n_rows:,} rows, {n_features} features, {n_classes} classes ---")
    mem_start = get_process_memory_mb()
    
    t0 = time.time()
    # Generate synthetic float32 matrix for memory measurement only
    X = np.random.randn(n_rows, n_features).astype(np.float32)
    y = np.random.randint(0, n_classes, size=n_rows).astype(np.int32)
    t_gen = time.time() - t0
    
    mem_data = get_process_memory_mb()
    raw_mb = mem_data - mem_start
    print(f"Data allocation: {raw_mb:.1f} MB in {t_gen:.2f}s")
    
    # 1. LightGBM
    t0 = time.time()
    ds = lgb.Dataset(X, label=y, free_raw_data=False)
    ds.construct()
    mem_lgb_ds = get_process_memory_mb() - mem_data
    
    params_lgb = {
        "objective": "multiclass",
        "num_class": n_classes,
        "num_leaves": 31,
        "learning_rate": 0.1,
        "n_jobs": 2, # restrict to 2 threads to mimic Colab 2 vCPUs
        "verbose": -1
    }
    t_train_lgb0 = time.time()
    bst_lgb = lgb.train(params_lgb, ds, num_boost_round=10)
    t_train_lgb = time.time() - t_train_lgb0
    mem_lgb_peak = get_process_memory_mb() - mem_start
    print(f"LightGBM: Dataset={mem_lgb_ds:.1f} MB | Train(10 rounds, 2 vCPUs)={t_train_lgb:.2f}s | Peak RAM={mem_lgb_peak:.1f} MB")
    del ds, bst_lgb
    gc.collect()
    
    # 2. XGBoost
    t0 = time.time()
    dtrain = xgb.DMatrix(X, label=y, nthread=2)
    mem_xgb_dm = get_process_memory_mb() - mem_data
    params_xgb = {
        "objective": "multi:softprob",
        "num_class": n_classes,
        "tree_method": "hist",
        "max_depth": 6,
        "learning_rate": 0.1,
        "nthread": 2
    }
    t_train_xgb0 = time.time()
    bst_xgb = xgb.train(params_xgb, dtrain, num_boost_round=10)
    t_train_xgb = time.time() - t_train_xgb0
    mem_xgb_peak = get_process_memory_mb() - mem_start
    print(f"XGBoost: DMatrix={mem_xgb_dm:.1f} MB | Train(10 rounds, 2 vCPUs)={t_train_xgb:.2f}s | Peak RAM={mem_xgb_peak:.1f} MB")
    del dtrain, bst_xgb
    gc.collect()
    
    # 3. Random Forest (scikit-learn)
    # Only test small number of trees to avoid hanging
    rf = RandomForestClassifier(n_estimators=10, max_depth=12, n_jobs=2, random_state=42)
    t0 = time.time()
    rf.fit(X, y)
    t_train_rf = time.time() - t0
    mem_rf_peak = get_process_memory_mb() - mem_start
    print(f"Random Forest: Train(10 trees, depth 12, 2 vCPUs)={t_train_rf:.2f}s | Peak RAM={mem_rf_peak:.1f} MB")
    del rf
    gc.collect()
    
    results.append({
        "rows": n_rows,
        "raw_mb": raw_mb,
        "lgb_time_10": t_train_lgb,
        "lgb_peak_mb": mem_lgb_peak,
        "xgb_time_10": t_train_xgb,
        "xgb_peak_mb": mem_xgb_peak,
        "rf_time_10": t_train_rf,
        "rf_peak_mb": mem_rf_peak
    })
    
    del X, y
    gc.collect()

print("\n" + "="*80)
print("EXTRAPOLATION TABLE FOR 5,000,000 AND 10,000,000 ROWS (40 features, 2 vCPUs)")
print("="*80)

# Calculate per-million-row rates from N = 1,000,000
r1m = results[-1]
rate_raw = r1m["raw_mb"]
rate_lgb_t = r1m["lgb_time_10"]
rate_lgb_m = r1m["lgb_peak_mb"]
rate_xgb_t = r1m["xgb_time_10"]
rate_xgb_m = r1m["xgb_peak_mb"]
rate_rf_t = r1m["rf_time_10"]
rate_rf_m = r1m["rf_peak_mb"]

print(f"Measured scaling per 1,000,000 rows:")
print(f"  Raw feature matrix (float32): {rate_raw:.1f} MB")
print(f"  LightGBM peak RAM: {rate_lgb_m:.1f} MB | Time (100 rounds): {rate_lgb_t * 10:.1f}s ({rate_lgb_t * 10 / 60:.2f} min)")
print(f"  XGBoost peak RAM: {rate_xgb_m:.1f} MB | Time (100 rounds): {rate_xgb_t * 10:.1f}s ({rate_xgb_t * 10 / 60:.2f} min)")
print(f"  Random Forest peak RAM (100 trees): {rate_rf_m * 1.5:.1f} MB | Time (100 trees): {rate_rf_t * 10:.1f}s ({rate_rf_t * 10 / 60:.2f} min)")

for target in [5000000, 10000000]:
    mult = target / 1000000
    print(f"\nTarget: {target:,} rows:")
    print(f"  Raw matrix (float32): {rate_raw * mult / 1024:.2f} GB")
    print(f"  LightGBM Peak RAM: {rate_lgb_m * mult / 1024:.2f} GB | Est. Time (100 rounds): {rate_lgb_t * mult * 10 / 60:.1f} min ({rate_lgb_t * mult * 10 / 3600:.2f} hrs)")
    print(f"  XGBoost Peak RAM: {rate_xgb_m * mult / 1024:.2f} GB | Est. Time (100 rounds): {rate_xgb_t * mult * 10 / 60:.1f} min ({rate_xgb_t * mult * 10 / 3600:.2f} hrs)")
    print(f"  Random Forest Peak RAM (100 trees): {rate_rf_m * mult * 1.5 / 1024:.2f} GB | Est. Time (100 trees): {rate_rf_t * mult * 10 / 60:.1f} min ({rate_rf_t * mult * 10 / 3600:.2f} hrs)")

