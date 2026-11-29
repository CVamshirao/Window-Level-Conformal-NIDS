import json

with open('deliverables/phase_2/Phase2_Stage3_Primary_Training.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

cell6 = nb['cells'][6]
print("".join(cell6['source']))

