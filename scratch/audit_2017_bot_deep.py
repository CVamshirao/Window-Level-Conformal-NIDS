import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Inspect train_primary.parquet and holdout.parquet for 2017 BOT
p_tr17 = pq.read_table('data/processed/train_primary.parquet', columns=['norm_label', 'dt'])
df_tr17 = p_tr17.to_pandas()
bot_tr17 = df_tr17[df_tr17['norm_label'] == 'BOT']

p_ho17 = pq.read_table('data/processed/holdout.parquet', columns=['norm_label', 'dt'])
df_ho17 = p_ho17.to_pandas()
bot_ho17 = df_ho17[df_ho17['norm_label'] == 'BOT']

p_va17 = pq.read_table('data/processed/val.parquet', columns=['norm_label', 'dt'])
df_va17 = p_va17.to_pandas()
bot_va17 = df_va17[df_va17['norm_label'] == 'BOT']

print("=== 2017 BOT INVESTIGATION ===")
print(f"Train BOT: {len(bot_tr17)} flows | {bot_tr17['dt'].min()} to {bot_tr17['dt'].max()}")
print(f"Holdout BOT: {len(bot_ho17)} flows | {bot_ho17['dt'].min()} to {bot_ho17['dt'].max()}")
print(f"Val BOT: {len(bot_va17)} flows | {bot_va17['dt'].min()} to {bot_va17['dt'].max()}")

# Check how many flows are at 11:01:00 in Train and Holdout
tr_1101 = bot_tr17[bot_tr17['dt'] == pd.Timestamp('2017-07-07 11:01:00')]
ho_1101 = bot_ho17[bot_ho17['dt'] == pd.Timestamp('2017-07-07 11:01:00')]
print(f"\nFlows at 11:01:00 in Train: {len(tr_1101)}")
print(f"Flows at 11:01:00 in Holdout: {len(ho_1101)}")

# Check time distribution of Train BOT
print("\nTrain BOT minute distribution around cutoff:")
print(bot_tr17['dt'].value_counts().sort_index().tail(10))

print("\nHoldout BOT minute distribution around start:")
print(bot_ho17['dt'].value_counts().sort_index().head(10))

