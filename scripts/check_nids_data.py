import os

with open("frontend/src/data/nidsData.js", "r", encoding="utf-8") as f:
    text = f.read()

print(f"Total characters in nidsData.js: {len(text)}")
lines = text.split("\n")
print(f"Total lines: {len(lines)}")
for i, l in enumerate(lines[:120]):
    print(f"{i+1:3d}: {l}")

