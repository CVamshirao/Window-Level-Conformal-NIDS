import json

with open('deliverables/phase_2/Phase2_Stage3_Primary_Training.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

print("Notebook format:", nb.get('nbformat'))
print("Total cells:", len(nb.get('cells', [])))

for i, cell in enumerate(nb.get('cells', [])):
    cell_type = cell.get('cell_type')
    source = "".join(cell.get('source', []))
    first_line = source.split('\n')[0] if source else ''
    print(f"Cell {i} [{cell_type}]: {first_line[:80]}")

