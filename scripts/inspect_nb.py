import json

def inspect():
    with open('Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb', 'r', encoding='utf-8') as f:
        nb = json.load(f)
    print(f'Total cells: {len(nb["cells"])}')
    for i, c in enumerate(nb['cells']):
        src = c.get('source', [])
        first_line = src[0].strip() if src else 'EMPTY'
        print(f'Cell {i:2d} [{c["cell_type"]:8s}]: {first_line[:65]}')

if __name__ == '__main__':
    inspect()

