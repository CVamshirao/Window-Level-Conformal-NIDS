import pyarrow.parquet as pq
import pandas as pd

p_train = pq.read_table('data/processed/train_primary.parquet', columns=['norm_label', 'dt'])
df_train = p_train.to_pandas()
bot_train = df_train[df_train['norm_label'] == 'BOT']

p_hold = pq.read_table('data/processed/holdout.parquet', columns=['norm_label', 'dt'])
df_hold = p_hold.to_pandas()
bot_hold = df_hold[df_hold['norm_label'] == 'BOT']

p_val = pq.read_table('data/processed/val.parquet', columns=['norm_label', 'dt'])
df_val = p_val.to_pandas()
bot_val = df_val[df_val['norm_label'] == 'BOT']

print(f"2017 BOT Train: count={len(bot_train)}, min={bot_train['dt'].min()}, max={bot_train['dt'].max()}")
print(f"2017 BOT Holdout: count={len(bot_hold)}, min={bot_hold['dt'].min()}, max={bot_hold['dt'].max()}")
print(f"2017 BOT Val: count={len(bot_val)}, min={bot_val['dt'].min()}, max={bot_val['dt'].max()}")

# Boundary between Train and Holdout
print("\nTrain BOT last 5 timestamps:")
print(bot_train['dt'].sort_values().tail(5).tolist())

print("\nHoldout BOT first 5 timestamps:")
print(bot_hold['dt'].sort_values().head(5).tolist())

# Boundary between Holdout and Val
print("\nHoldout BOT last 5 timestamps:")
print(bot_hold['dt'].sort_values().tail(5).tolist())

print("\nVal BOT first 5 timestamps:")
print(bot_val['dt'].sort_values().head(5).tolist())

