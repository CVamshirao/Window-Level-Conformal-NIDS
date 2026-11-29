with open("frontend/src/components/OverviewScreen.jsx", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")
for i, l in enumerate(lines[:100]):
    print(f"{i+1:3d}: {l}")

