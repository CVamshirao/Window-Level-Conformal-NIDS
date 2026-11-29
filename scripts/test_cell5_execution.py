import os
import sys
import json

with open('notebooks/Phase2_Stage3_Primary_Training.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

cell5_src = ''.join(nb['cells'][5]['source'])

# Force local test execution
test_code = cell5_src.replace(
    "IS_COLAB = 'google.colab' in sys.modules or os.path.exists('/content')",
    "IS_COLAB = False"
)

locs = {}
exec(test_code, locs, locs)

print("\n" + "=" * 75)
print("=== CELL 5 INDEPENDENT EXECUTION VERIFICATION: COMPLETE SUCCESS ===")
print(f"X_train shape: {locs['X_train'].shape} (dtype: {locs['X_train'].dtype})")
print(f"y_train shape: {locs['y_train'].shape} (dtype: {locs['y_train'].dtype})")
print(f"X_val shape:   {locs['X_val'].shape} (dtype: {locs['X_val'].dtype})")
print(f"y_val shape:   {locs['y_val'].shape} (dtype: {locs['y_val'].dtype})")
print(f"Training Corpus Digest: {locs['TRAINING_CORPUS_DIGEST']}")
print("=" * 75)
