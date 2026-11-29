import boto3
from botocore import UNSIGNED
from botocore.client import Config
import pandas as pd
import io

s3 = boto3.client('s3', region_name='ca-central-1', config=Config(signature_version=UNSIGNED))

files = [
    "Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv",
    "Thursday-15-02-2018_TrafficForML_CICFlowMeter.csv",
    "Friday-16-02-2018_TrafficForML_CICFlowMeter.csv",
    "Thuesday-20-02-2018_TrafficForML_CICFlowMeter.csv",
    "Wednesday-21-02-2018_TrafficForML_CICFlowMeter.csv",
    "Thursday-22-02-2018_TrafficForML_CICFlowMeter.csv",
    "Friday-23-02-2018_TrafficForML_CICFlowMeter.csv",
    "Wednesday-28-02-2018_TrafficForML_CICFlowMeter.csv",
    "Thursday-01-03-2018_TrafficForML_CICFlowMeter.csv",
    "Friday-02-03-2018_TrafficForML_CICFlowMeter.csv"
]

print("=== Sampling CSE-CIC-IDS2018 Files on S3 ===")
summary = []

for fn in files:
    key = f"Processed Traffic Data for ML Algorithms/{fn}"
    # Read first 5MB
    resp = s3.get_object(Bucket='cse-cic-ids2018', Key=key, Range='bytes=0-5242880')
    chunk = resp['Body'].read().decode('utf-8', errors='ignore')
    lines = chunk.split('\n')
    valid_csv = '\n'.join(lines[:-1])
    try:
        df = pd.read_csv(io.StringIO(valid_csv), low_memory=False)
        labels = df['Label'].value_counts().to_dict() if 'Label' in df.columns else {}
        summary.append({
            "file": fn,
            "sampled_rows": len(df),
            "columns_count": len(df.columns),
            "labels": labels
        })
        print(f"\n{fn}:")
        print(f"  Sampled rows: {len(df)}, Cols: {len(df.columns)}")
        print(f"  Labels: {labels}")
    except Exception as e:
        print(f"Error reading {fn}: {e}")

print("\nSampling Complete.")

