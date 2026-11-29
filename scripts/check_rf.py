with open('scripts/build_release_notebook_definitive.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if "algorithm == 'Random Forest'" in l:
        print("".join(lines[i-2:i+30]))
        break
