import boto3
from botocore import UNSIGNED
from botocore.client import Config
import pandas as pd
import io

s3 = boto3.client('s3', region_name='ca-central-1', config=Config(signature_version=UNSIGNED))
key = 'Processed Traffic Data for ML Algorithms/Friday-02-03-2018_TrafficForML_CICFlowMeter.csv'

print("Counting labels in Friday-02-03-2018...")
resp = s3.get_object(Bucket='cse-cic-ids2018', Key=key)
# Stream in chunks
chunk_size = 1024 * 1024 * 16 # 16MB chunks
body = resp['Body']

label_counts = {}
total_rows = 0
leftover = ""

while True:
    data = body.read(chunk_size)
    if not data:
        break
    text = leftover + data.decode('utf-8', errors='ignore')
    lines = text.split('\n')
    leftover = lines[-1]
    chunk_lines = lines[:-1]
    
    for line in chunk_lines:
        if not line.strip():
            continue
        parts = line.split(',')
        lbl = parts[-1].strip()
        label_counts[lbl] = label_counts.get(lbl, 0) + 1
        total_rows += 1

if leftover.strip():
    lbl = leftover.split(',')[-1].strip()
    label_counts[lbl] = label_counts.get(lbl, 0) + 1
    total_rows += 1

print(f"Total rows (including header): {total_rows}")
print("Label counts in Friday-02-03-2018:")
for k, v in label_counts.items():
    print(f"  {k}: {v}")

