import boto3
from botocore import UNSIGNED
from botocore.client import Config
import json

s3 = boto3.client('s3', region_name='ca-central-1', config=Config(signature_version=UNSIGNED))
resp = s3.list_objects_v2(Bucket='cse-cic-ids2018', Prefix='Processed Traffic Data for ML Algorithms/')

print("=== CSE-CIC-IDS2018 S3 Object Listing ===")
total_bytes = 0
file_count = 0
for obj in resp.get('Contents', []):
    key = obj['Key']
    if key.endswith('.csv'):
        fn = key.split('/')[-1]
        sz = obj['Size']
        sz_mb = sz / (1024 * 1024)
        total_bytes += sz
        file_count += 1
        print(f"{fn:<60} {sz:>12} bytes ({sz_mb:>8.2f} MB)")

print(f"\nTotal CSV Files: {file_count}")
print(f"Total Size: {total_bytes} bytes ({total_bytes / (1024*1024*1024):.2f} GB)")

