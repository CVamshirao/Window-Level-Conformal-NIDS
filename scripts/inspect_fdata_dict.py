import urllib.request
import json

f_url = "https://data.mendeley.com/public-api/datasets/nv729tbdgz/files?version=2"
req2 = urllib.request.Request(f_url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
with urllib.request.urlopen(req2, timeout=15) as resp2:
    fdata = json.loads(resp2.read().decode('utf-8'))

print("fdata keys:", list(fdata.keys()))
for k, v in fdata.items():
    if isinstance(v, list):
        print(f"Key {k}: list of {len(v)} items")
        for item in v[:5]:
            print(" ", item)
    else:
        print(f"Key {k}: {v}")

with open("scripts/mendeley_fdata.json", "w", encoding="utf-8") as f:
    json.dump(fdata, f, indent=2)

