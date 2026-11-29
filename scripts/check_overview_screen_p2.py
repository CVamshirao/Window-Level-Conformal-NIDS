with open("frontend/src/components/OverviewScreen.jsx", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")
for i, l in enumerate(lines[99:]):
    print(f"{i+100:3d}: {l}")

