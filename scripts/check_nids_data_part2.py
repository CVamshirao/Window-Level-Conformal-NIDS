with open("frontend/src/data/nidsData.js", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")
for i, l in enumerate(lines[120:250]):
    print(f"{i+121:3d}: {l}")

