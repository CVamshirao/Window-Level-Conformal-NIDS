import pyarrow.parquet as pq
import numpy as np

p18 = pq.read_table('data/processed/train_2018_primary.parquet', columns=['Flow Duration', 'Flow IAT Mean', 'Fwd IAT Total'])
fd = p18['Flow Duration'].to_numpy()
iat = p18['Flow IAT Mean'].to_numpy()
fwd_iat = p18['Fwd IAT Total'].to_numpy()

print(f"2018 Flow Duration < 0: {np.sum(fd < 0)} / {len(fd)} ({np.mean(fd < 0)*100:.4f}%)")
print(f"2018 Flow IAT Mean < 0: {np.sum(iat < 0)} / {len(iat)} ({np.mean(iat < 0)*100:.4f}%)")
print(f"2018 Fwd IAT Total < 0: {np.sum(fwd_iat < 0)} / {len(fwd_iat)} ({np.mean(fwd_iat < 0)*100:.4f}%)")

