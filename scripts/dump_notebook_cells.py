import json

with open('notebooks/Phase2_Stage3_Primary_Training.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

for i, cell in enumerate(nb['cells']):
    print(f"\n{'='*70}\nCELL {i} [{cell.get('cell_type')}]\n{'='*70}")
    print(''.join(cell.get('source', [])))

