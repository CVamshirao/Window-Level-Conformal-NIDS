import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Let's inspect the exact attack timeline in 2018
# Where is the raw 2018 attack data stored?
# Let's check data/ or where the source files are located
import os

print("Searching for 2018 files...")
for root, dirs, files in os.walk('.'):
    for f in files:
        if '2018' in f and (f.endswith('.parquet') or f.endswith('.csv')):
            p = os.path.join(root, f)
            sz = os.path.getsize(p) / (1024*1024)
            print(f"Found: {p} ({sz:.2f} MB)")

