import json

nb_path = "deliverables/phase_2/Phase2_Stage3_Primary_Training.ipynb"
with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

cell6 = nb['cells'][6]
print("="*80)
print("CELL 6 SOURCE (FIRST 100 LINES):")
print("="*80)
lines = "".join(cell6.get('source', [])).split("\n")
for l in lines[:100]:
    print(l)

