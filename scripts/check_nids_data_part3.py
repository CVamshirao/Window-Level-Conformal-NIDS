with open("frontend/src/data/nidsData.js", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")
for i, l in enumerate(lines[250:]):
    print(f"{i+251:3d}: {l}")

