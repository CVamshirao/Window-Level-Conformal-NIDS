with open("frontend/src/components/AuditWarningsScreen.jsx", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")
print(f"Total lines: {len(lines)}")
for i, l in enumerate(lines[:80]):
    print(f"{i+1:3d}: {l}")

