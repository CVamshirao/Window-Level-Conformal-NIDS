# -*- coding: utf-8 -*-
"""
Test Prediction Adapter and Real Incremental Parquet Writer
Tests:
1. Native LightGBM Booster probability prediction (bst.predict).
2. Native XGBoost Booster probability prediction (bst.predict(DMatrix)).
3. Random Forest predict_proba.
4. Correct 7-class probability output shape (N, 7) and column alignment.
5. Real incremental Parquet writing with pyarrow.parquet.ParquetWriter in chunks.
6. Verification of schema, float64 precision, row count, and SHA-256 computation.
"""

import os
import hashlib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import lightgbm as lgb
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier

def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def predict_probabilities_seven_class(model, X_features: np.ndarray, algorithm: str) -> np.ndarray:
    """
    Unified prediction adapter returning float64 probability array of shape (N, 7).
    """
    if algorithm == 'LightGBM':
        # lgb.Booster.predict returns (N, 7) probabilities directly for multiclass
        probs = model.predict(X_features)
    elif algorithm == 'XGBoost':
        # xgb.Booster.predict requires DMatrix input
        dmat = xgb.DMatrix(X_features)
        probs = model.predict(dmat)
    elif algorithm in ('RandomForest', 'Random Forest'):
        # sklearn.ensemble.RandomForestClassifier.predict_proba returns (N, 7)
        probs = model.predict_proba(X_features)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    
    probs = np.asarray(probs, dtype=np.float64)
    assert probs.ndim == 2, f"Expected 2D array, got {probs.ndim}D"
    assert probs.shape[1] == 7, f"Expected 7 class columns, got {probs.shape[1]}"
    return probs

def export_model_scores_incremental(
    model,
    model_id: str,
    algorithm: str,
    split_name: str,
    df_features: pd.DataFrame,
    df_metadata: pd.DataFrame,
    output_path: str,
    chunk_size: int = 50000
) -> str:
    """
    Real incremental Parquet export: writes 50,000-100,000 row batches directly to disk
    without accumulating all score chunks in host memory.
    """
    n_rows = len(df_features)
    score_cols = [f'score_{i}' for i in range(7)]
    
    # Define exact PyArrow schema
    fields = []
    # Add metadata fields
    for col in df_metadata.columns:
        if pd.api.types.is_integer_dtype(df_metadata[col]):
            fields.append(pa.field(col, pa.int64()))
        else:
            fields.append(pa.field(col, pa.string()))
    # Add 7 probability score fields strictly in float64
    for sc in score_cols:
        fields.append(pa.field(sc, pa.float64()))
        
    schema = pa.schema(fields)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    writer = pq.ParquetWriter(output_path, schema, compression='snappy')
    
    try:
        for start_idx in range(0, n_rows, chunk_size):
            end_idx = min(start_idx + chunk_size, n_rows)
            chunk_feat = df_features.iloc[start_idx:end_idx].values.astype(np.float32)
            chunk_meta = df_metadata.iloc[start_idx:end_idx].reset_index(drop=True)
            
            # Predict probabilities using tested adapter
            chunk_probs = predict_probabilities_seven_class(model, chunk_feat, algorithm)
            
            # Build PyArrow Table for this chunk
            chunk_dict = {}
            for col in chunk_meta.columns:
                chunk_dict[col] = chunk_meta[col].values
            for c_idx, sc in enumerate(score_cols):
                chunk_dict[sc] = chunk_probs[:, c_idx]
                
            chunk_table = pa.Table.from_pydict(chunk_dict, schema=schema)
            writer.write_table(chunk_table)
            del chunk_feat, chunk_meta, chunk_probs, chunk_dict, chunk_table
    finally:
        writer.close()
        
    sha256 = compute_sha256(output_path)
    return sha256

def run_tests():
    print("=" * 75)
    print("=== TESTING MODEL PREDICTION ADAPTERS & INCREMENTAL PARQUET WRITER ===")
    print("=" * 75)
    
    np.random.seed(2026)
    n_train = 500
    n_test = 1200
    n_features = 73
    
    X_train = np.random.randn(n_train, n_features).astype(np.float32)
    y_train = np.random.choice(range(7), size=n_train)
    
    X_test = np.random.randn(n_test, n_features).astype(np.float32)
    y_test = np.random.choice(range(7), size=n_test)
    
    # 1. Train LightGBM Booster
    trn_data = lgb.Dataset(X_train, label=y_train)
    lgb_params = {'objective': 'multiclass', 'num_class': 7, 'verbosity': -1, 'seed': 2026}
    lgb_bst = lgb.train(lgb_params, trn_data, num_boost_round=10)
    
    # 2. Train XGBoost Booster
    dtrain = xgb.DMatrix(X_train, label=y_train)
    xgb_params = {'objective': 'multi:softprob', 'num_class': 7, 'tree_method': 'hist', 'seed': 2026}
    xgb_bst = xgb.train(xgb_params, dtrain, num_boost_round=10)
    
    # 3. Train Random Forest
    rf = RandomForestClassifier(n_estimators=10, random_state=2026)
    rf.fit(X_train, y_train)
    
    # Test Prediction Adapter on all 3
    print("\n--- Testing Prediction Adapter Outputs ---")
    p_lgb = predict_probabilities_seven_class(lgb_bst, X_test, 'LightGBM')
    p_xgb = predict_probabilities_seven_class(xgb_bst, X_test, 'XGBoost')
    p_rf = predict_probabilities_seven_class(rf, X_test, 'RandomForest')
    
    for name, p in [('LightGBM', p_lgb), ('XGBoost', p_xgb), ('RandomForest', p_rf)]:
        print(f"{name:12s}: shape={p.shape}, dtype={p.dtype}, row_sums_mean={np.mean(np.sum(p, axis=1)):.6f}")
        assert p.shape == (n_test, 7), f"{name} shape mismatch: {p.shape}"
        assert p.dtype == np.float64, f"{name} dtype must be float64"
        assert np.allclose(np.sum(p, axis=1), 1.0, atol=1e-5), f"{name} probabilities do not sum to 1.0"
        
    print("[PASS] All three algorithms return verified float64 probability matrices of shape (N, 7).")

    # Test Incremental Parquet Writer
    print("\n--- Testing Real Incremental Parquet Writer ---")
    df_feat = pd.DataFrame(X_test, columns=[f'feat_{i}' for i in range(n_features)])
    df_meta = pd.DataFrame({
        'flow_id': [f'flow_{i:06d}' for i in range(n_test)],
        'source_dataset': ['CSE-CIC-IDS2018' if i % 2 == 0 else 'CIC-IDS2017' for i in range(n_test)],
        'norm_label': ['BENIGN' if y == 0 else 'ATTACK' for y in y_test],
        'true_class_id': y_test
    })
    
    test_out = "deliverables/test_scores/incremental_test_scores.parquet"
    sha = export_model_scores_incremental(
        xgb_bst, 'xgb_test_model', 'XGBoost', 'test_split',
        df_feat, df_meta, test_out, chunk_size=300
    )
    
    assert os.path.exists(test_out), "Parquet file was not written!"
    read_table = pq.read_table(test_out)
    read_df = read_table.to_pandas()
    
    print(f"Exported Parquet: {test_out}")
    print(f"Read back rows: {len(read_df):,}, cols: {len(read_df.columns)}")
    print(f"Schema columns: {list(read_df.columns)}")
    print(f"Calculated SHA-256: {sha}")
    
    assert len(read_df) == n_test, f"Row count mismatch: {len(read_df)} vs {n_test}"
    for sc in [f'score_{i}' for i in range(7)]:
        assert sc in read_df.columns, f"Missing score column: {sc}"
        assert read_df[sc].dtype == np.float64, f"Column {sc} must be float64"
        
    for mc in ['flow_id', 'source_dataset', 'norm_label', 'true_class_id']:
        assert mc in read_df.columns, f"Missing metadata column: {mc}"
        
    print("[PASS] Incremental Parquet Writer verified: real chunked writing, schema validation, float64 precision, SHA-256.")

    print("\n" + "=" * 75)
    print("=== ALL ADAPTER AND INCREMENTAL PARQUET TESTS PASSED (100%) ===")
    print("=" * 75)

if __name__ == '__main__':
    run_tests()

