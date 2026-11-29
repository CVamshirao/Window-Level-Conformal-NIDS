import urllib.request
import json

# Let's inspect the Mendeley Data API for files of nv729tbdgz
# The URL structure: https://data.mendeley.com/public-api/datasets/nv729tbdgz?version=2
url = "https://data.mendeley.com/public-api/datasets/nv729tbdgz?version=2"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        meta = json.loads(resp.read().decode('utf-8'))
    print("Dataset keys:", list(meta.keys()))
    # In Mendeley Data public API, files are often under 'files' in the version object
    versions = meta.get("versions", [])
    print(f"Versions count: {len(versions)}")
    for v in versions:
        print("Version:", v.get("version"), "ID:", v.get("id"))
except Exception as e:
    print("Error:", e)

