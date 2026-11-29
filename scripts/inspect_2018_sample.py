import boto3
from botocore import UNSIGNED
from botocore.client import Config
import pandas as pd
import io

s3 = boto3.client('s3', region_name='ca-central-1', config=Config(signature_version=UNSIGNED))

print("Fetching sample from Friday-02-03-2018 (Botnet day)...")
# Download first 10MB to inspect structure, types, labels
resp = s3.get_object(Bucket='cse-cic-ids2018', Key='Processed Traffic Data for ML Algorithms/Friday-02-03-2018_TrafficForML_CICFlowMeter.csv', Range='bytes=0-10485760')
chunk = resp['Body'].read().decode('utf-8', errors='ignore')

# Get lines up to last full newline
lines = chunk.split('\n')
valid_csv = '\n'.join(lines[:-1])
df_sample = pd.read_csv(io.StringIO(valid_csv))

print(f"Sample read successfully: {df_sample.shape[0]} rows, {df_sample.shape[1]} columns")
print("Columns in 2018 CSV:")
print(df_sample.columns.tolist()[:20])
print("\nUnique Labels in sample:")
print(df_sample['Label'].value_counts())

