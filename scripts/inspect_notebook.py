import json

with open('notebooks/Phase2_Stage3_Primary_Training.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

print(f"Total cells: {len(nb['cells'])}")
for i, cell in enumerate(nb['cells']):
    src = ''.join(cell.get('source', []))
    lines = src.split('\n')
    header = lines[0] if lines else ''
    print(f"Cell {i:2d} [{cell.get('cell_type')}]: {header[:80]} (lines: {len(lines)}, chars: {len(src)})")

