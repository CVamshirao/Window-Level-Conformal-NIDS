import json

with open('notebooks/Phase2_Stage3_Primary_Training.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

print(f"Total cells: {len(nb['cells'])}")
for i, c in enumerate(nb['cells']):
    src = ''.join(c.get('source', []))
    fl = src.split('\n')[0] if src else ''
    ct = c.get('cell_type')
    print(f"Index {i:2d} ({ct:4s}): {fl[:70]}")

