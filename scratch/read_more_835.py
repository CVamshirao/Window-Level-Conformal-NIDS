with open("scratch/clean_line_835.py", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")
for i in range(40, min(140, len(lines))):
    print(f"{i}: {lines[i]}")

