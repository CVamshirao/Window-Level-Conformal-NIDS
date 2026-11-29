with open('scratch/generate_reconciled_csvs.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("Total lines:", len(lines))
print("".join(lines[100:250]))

