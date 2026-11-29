import json

nb_path = "deliverables/phase_2/Phase2_Stage3_Primary_Training.ipynb"
with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

print(f"Total cells: {len(nb['cells'])}")
for i, cell in enumerate(nb['cells']):
    ctype = cell['cell_type']
    source = "".join(cell.get('source', []))
    first_line = source.split("\n")[0] if source else ""
    print(f"Cell {i} ({ctype}): {first_line[:80]}")

