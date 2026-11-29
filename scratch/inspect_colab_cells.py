import json

nb = json.load(open('notebooks/Phase3_Projector_Training_COLAB.ipynb', encoding='utf-8'))
for i, c in enumerate(nb['cells']):
    print(f"=== CELL {i+1} ({c['cell_type']}) ===")
    print(''.join(c['source']))
    print("-" * 60)
