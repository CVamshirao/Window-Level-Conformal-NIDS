with open("scratch/full_untruncated_835.py", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")
for i, l in enumerate(lines[85:200]):
    print(f"{i+85}: {l}")

