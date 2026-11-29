import json

with open("scripts/mendeley_v2_raw.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Top keys:", list(data.keys()))
d = data.get("data", {})
print("Data keys:", list(d.keys()))
for k in ["name", "version", "doi", "id", "categories", "institutions", "contributors", "visibility"]:
    print(f"{k}: {d.get(k)}")

if "files" in data:
    print("Files in root:", len(data["files"]))
if "links" in data:
    print("Links in root:", data["links"])
if "files" in d:
    print("Files in d:", len(d["files"]))

