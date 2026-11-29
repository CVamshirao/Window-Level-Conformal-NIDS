import os

for root, dirs, files in os.walk('.'):
    for f in files:
        if 'afternoon.parquet' in f:
            p = os.path.join(root, f)
            print(p, os.path.getsize(p))

