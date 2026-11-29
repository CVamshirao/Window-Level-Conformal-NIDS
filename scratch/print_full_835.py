with open("scratch/full_untruncated_835.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, l in enumerate(lines[:100]):
    print(f"{i}: {l.rstrip()}")

