with open("frontend/src/components/ModelComparisonScreen.jsx", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")
for i, l in enumerate(lines[100:]):
    print(f"{i+101:3d}: {l}")

