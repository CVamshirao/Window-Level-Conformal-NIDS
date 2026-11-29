import urllib.request
import json

url = "https://data.mendeley.com/api/datasets/nv729tbdgz?version=2"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=45) as resp:
    data = json.loads(resp.read().decode('utf-8'))

d = data.get("data", {})
print("Title:", d.get("name"))
print("Version:", d.get("version"))
print("DOI:", d.get("doi"))
print("Description snippet:")
print(str(d.get("description"))[:1000])

files = d.get("files", [])
print(f"\nTotal files in dataset: {len(files)}")
for i, f in enumerate(files):
    name = f.get("name")
    size = f.get("size")
    sha256 = f.get("metrics", {}).get("sha256") or f.get("sha256")
    content_type = f.get("content_type")
    print(f"[{i+1}] {name} | Size: {size:,} bytes | Type: {content_type} | SHA-256: {sha256}")

# Save full json to scratch for deep inspection
with open("scripts/mendeley_dataset_v2_meta.json", "w", encoding="utf-8") as out:
    json.dump(data, out, indent=2)
print("\nSaved full metadata to scripts/mendeley_dataset_v2_meta.json")
