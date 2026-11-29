with open('temp_step379_full.js', 'r', encoding='utf-8') as f_in:
    lines = f_in.readlines()

for i, line in enumerate(lines):
    if 'algorithm == \'Random Forest\'' in line or 'algorithm == "Random Forest"' in line:
        for j in range(max(0, i-2), min(len(lines), i+30)):
            print(f"{j+1}: {lines[j]}", end='')
