import json
import sys
import traceback

with open("notebooks/Phase2_Stage3_Primary_Training.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

print(f"Total cells to verify: {len(nb['cells'])}")

# Environment namespace for simulated execution
notebook_globals = {}

for i, cell in enumerate(nb['cells']):
    cell_type = cell.get('cell_type')
    if cell_type != 'code':
        continue
    source = "".join(cell.get('source', []))
    print(f"\n{'='*70}\n[EXEC TEST] Cell {i} [code]\n{'='*70}", flush=True)
    
    # Skip pip install in local test to avoid modifying local venv packages
    if "pip" in source and "install" in source:
        print("Skipping pip install cell in local smoke execution...", flush=True)
        continue
        
    try:
        exec(source, notebook_globals)
        print(f"[PASS] Cell {i} executed without error.", flush=True)
    except Exception as e:
        print(f"[FAIL] Cell {i} threw exception: {e}", flush=True)
        traceback.print_exc()
        sys.exit(1)

print("\n" + "=" * 70)
print("=== ALL NOTEBOOK CODE CELLS EXECUTED WITH ZERO ERRORS ===")
print("=" * 70)
