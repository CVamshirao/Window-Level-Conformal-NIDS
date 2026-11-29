with open("scratch/line_835_code.py", "r", encoding="utf-8") as f:
    text = f.read()

# Replace escaped newlines
text = text.replace("\\n", "\n")
with open("scratch/clean_line_835.py", "w", encoding="utf-8") as f:
    f.write(text)

lines = text.split("\n")
for i, l in enumerate(lines[:120]):
    print(f"{i}: {l}")

