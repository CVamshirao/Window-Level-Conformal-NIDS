import json

fpath = "extracted_colab_outputs/cell_16_cross_seed.txt"
with open(fpath, "r", encoding="utf-8", errors="ignore") as fp:
    raw = fp.read()
print("=== CELL 16 CROSS SEED OUTPUT ===")
# extract text
lines = raw.split(r"\n")
for l in lines[:100]:
    if l.strip():
        print(l.encode().decode('unicode_escape'))

