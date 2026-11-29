import os
import pandas as pd

p = "deliverables/phase_2_combined/manifests/PHASE_2_COMBINED_AFTERNOON_TEST_METRICS.csv"
if os.path.exists(p):
    df = pd.read_csv(p)
    print(df.to_string())
else:
    print(f"Missing {p}")

