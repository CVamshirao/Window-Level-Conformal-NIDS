import os
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = "data/processed"
p18 = os.path.join(DATA_DIR, "train_2018_primary.parquet")
df18 = pq.read_table(p18, columns=['day', 'norm_label', 'dt']).to_pandas().iloc[:2083666].copy()

df18['dt'] = pd.to_datetime(df18['dt'])
df18['hour'] = df18['dt'].dt.hour

print("--- 2018 Attacks & Benign by Day and Hour ---")
for day in df18['day'].unique():
    sub = df18[df18['day'] == day]
    print(f"\nDay: {day}")
    pivot = sub.groupby(['hour', 'norm_label']).size().unstack(fill_value=0)
    print(pivot)

