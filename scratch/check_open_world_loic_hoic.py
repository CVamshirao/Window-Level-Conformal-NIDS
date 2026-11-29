import pyarrow.parquet as pq
import pandas as pd

# Check where LOIC and HOIC flows exist
print("=== CHECKING LOIC / HOIC IN PROCESSED FILES ===")
# 1. In 2017 holdout.parquet
p_ho = pq.read_table('data/processed/holdout.parquet', columns=['norm_label', 'class_id'])
df_ho = p_ho.to_pandas()
print("\nHoldout 2017 label counts:")
print(df_ho['norm_label'].value_counts())

# 2. In 2017 test.parquet
p_te = pq.read_table('data/processed/test.parquet', columns=['norm_label', 'class_id'])
df_te = p_te.to_pandas()
print("\nTest 2017 label counts:")
print(df_te['norm_label'].value_counts())

# 3. In train_primary.parquet
p_tr = pq.read_table('data/processed/train_primary.parquet', columns=['norm_label', 'class_id'])
df_tr = p_tr.to_pandas()
print("\nTrain 2017 label counts:")
print(df_tr['norm_label'].value_counts())

