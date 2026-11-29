import json
import ast

with open('notebooks/Phase2_Stage3_Primary_Training.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

for i, c in enumerate(nb['cells']):
    if c.get('cell_type') == 'code':
        src = ''.join(c.get('source', []))
        # Filter out ipython magics like !pip or %matplotlib before AST compile
        clean_lines = []
        for line in src.splitlines():
            if line.strip().startswith('!') or line.strip().startswith('%'):
                clean_lines.append('# ' + line)
            else:
                clean_lines.append(line)
        clean_src = '\n'.join(clean_lines)
        try:
            ast.parse(clean_src)
            print(f"Cell {i} syntax: VALID")
        except SyntaxError as e:
            print(f"Cell {i} SYNTAX ERROR: {e}")

