import json

nb_path = "deliverables/phase_2/Phase2_Stage3_Primary_Training.ipynb"
with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

cell5 = nb['cells'][5]
print("="*80)
print("CELL 5 SOURCE:")
print("="*80)
print("".join(cell5.get('source', [])))
print("="*80)
print("CELL 5 OUTPUT:")
print("="*80)
for out in cell5.get('outputs', []):
    if 'text' in out:
        print("".join(out['text']))

