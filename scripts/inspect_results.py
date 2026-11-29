import json

with open("scripts/mendeley_v2_raw.json", "r", encoding="utf-8") as f:
    data = json.load(f)

results = data.get("data", {}).get("results", [])
print(f"Results length: {len(results)}")
for r in results:
    print("ID:", r.get("id"), "| DOI:", r.get("doi"), "| Name:", r.get("name"), "| Version:", r.get("version"))

