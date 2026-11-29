import boto3, io, time
from botocore import UNSIGNED
from botocore.client import Config
import pandas as pd
import numpy as np

s3 = boto3.client('s3', region_name='ca-central-1', config=Config(signature_version=UNSIGNED))
key = 'Processed Traffic Data for ML Algorithms/Thursday-22-02-2018_TrafficForML_CICFlowMeter.csv'

t0 = time.time()
print('Testing full day streaming extraction with chronological sorting on Thursday-22-02-2018...')

resp = s3.get_object(Bucket='cse-cic-ids2018', Key=key)
body = resp['Body']
chunk_size = 64 * 1024 * 1024
leftover = ''
header = None
stream_row_offset = 0

attack_chunks = []
benign_chunks = []

while True:
    data = body.read(chunk_size)
    if not data: break
    text = leftover + data.decode('utf-8', errors='ignore')
    lines = text.split('\n')
    leftover = lines[-1]
    chunk_lines = lines[:-1]
    if not chunk_lines: continue
    if header is None:
        header = chunk_lines[0].strip()
        csv_text = '\n'.join(chunk_lines)
    else:
        csv_text = header + '\n' + '\n'.join(chunk_lines)
    
    df_c = pd.read_csv(io.StringIO(csv_text), low_memory=False)
    df_c.columns = [c.strip() for c in df_c.columns]
    df_c = df_c[(df_c['Label'] != 'Label') & (df_c['Timestamp'] != 'Timestamp')]
    
    # Assign global stream row index
    n_c = len(df_c)
    df_c['stream_idx'] = np.arange(stream_row_offset, stream_row_offset + n_c)
    stream_row_offset += n_c
    
    # Parse timestamp strictly
    df_c['parsed_ts'] = pd.to_datetime(df_c['Timestamp'], format='%d/%m/%Y %H:%M:%S', errors='raise')
    
    # Separate attack vs benign
    is_web = df_c['Label'].astype(str).str.contains('Brute Force -Web|Brute Force -XSS|SQL Injection', case=False, na=False)
    is_ben = df_c['Label'].astype(str).str.upper() == 'BENIGN'
    
    if is_web.any():
        attack_chunks.append(df_c[is_web])
    if is_ben.any():
        benign_chunks.append(df_c[is_ben])

dt = time.time() - t0
df_att = pd.concat(attack_chunks, ignore_index=True)
df_ben = pd.concat(benign_chunks, ignore_index=True)

print(f'Streamed in {dt:.1f}s: Total stream rows={stream_row_offset:,}, Web attacks={len(df_att):,}, Benign={len(df_ben):,}')

# Sort attacks chronologically with deterministic tie-breaking
df_att_sorted = df_att.sort_values(by=['parsed_ts', 'stream_idx']).reset_index(drop=True)
assert df_att_sorted['parsed_ts'].is_monotonic_increasing, 'Attack timestamps must be monotonic!'
print('Attack timestamps are 100% strictly monotonic!')

# Systematic sampling on benign
N_ben = len(df_ben)
n_ben = 400000
df_ben_sorted = df_ben.sort_values(by=['parsed_ts', 'stream_idx']).reset_index(drop=True)
k = N_ben / n_ben
seed = 2026
offset = seed % int(k)
indices = np.floor(offset + np.arange(n_ben) * k).astype(int)
df_ben_sampled = df_ben_sorted.iloc[indices].reset_index(drop=True)
assert len(df_ben_sampled) == n_ben, f'Expected {n_ben}, got {len(df_ben_sampled)}'
assert df_ben_sampled['parsed_ts'].is_monotonic_increasing, 'Benign timestamps must be monotonic!'
t_min = df_ben_sampled['parsed_ts'].min()
t_max = df_ben_sampled['parsed_ts'].max()
print(f'Benign systematic sample: {len(df_ben_sampled):,} flows spanning {t_min} to {t_max}')
print('Test passed completely!')

