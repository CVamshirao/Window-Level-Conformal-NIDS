with open("extracted_colab_outputs/cell_15_metrics.txt", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.splitlines()
print(f"Total lines in cell_15_metrics.txt: {len(lines)}")
for i, l in enumerate(lines[:100]):
    print(f"{i:3d}: {l}")

