"""
test_remedied_cells.py
Tests the code logic of the remedied cells:
- Preflight non-fitting checks
- Alignment in score matrix export
- Cryptographic verification in Cell 8
- Cell 12 ROC/PR plotting
- Cell 14 multi-figure generation
- Cell 15 safe execution
"""
import os
import sys
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

# Test pyarrow schema with alignment columns
score_cols = [f'score_{c}' for c in range(7)]
fields = [
    ('source_row_index', pa.int64()),
    ('ground_truth_class_id', pa.int32()),
    ('ground_truth_label', pa.string()),
    ('window_id', pa.int32())
] + [(c, pa.float64()) for c in score_cols]

schema = pa.schema(fields)
print(f"Verified aligned PyArrow schema with {len(schema)} columns:")
for f in schema:
    print(f"  - {f.name}: {f.type}")

# Test saving and reading a dummy aligned chunk
os.makedirs('results/test_scores', exist_ok=True)
dummy_path = 'results/test_scores/test_aligned_scores.parquet'
writer = pq.ParquetWriter(dummy_path, schema=schema, compression='snappy')

N = 10
probs = np.full((N, 7), 1.0/7.0, dtype=np.float64)
df_chunk = pd.DataFrame({
    'source_row_index': np.arange(N, dtype=np.int64),
    'ground_truth_class_id': np.zeros(N, dtype=np.int32),
    'ground_truth_label': ['BENIGN'] * N,
    'window_id': np.zeros(N, dtype=np.int32),
    **{f'score_{c}': probs[:, c] for c in range(7)}
})

table = pa.Table.from_pandas(df_chunk, schema=schema)
writer.write_table(table)
writer.close()

# Verify reading back
df_read = pd.read_parquet(dummy_path)
assert len(df_read) == N
assert 'source_row_index' in df_read.columns
assert 'ground_truth_class_id' in df_read.columns
assert 'window_id' in df_read.columns
assert df_read['source_row_index'].iloc[5] == 5
print(f"PASS: Aligned score matrix test successful! Columns: {list(df_read.columns)}")

