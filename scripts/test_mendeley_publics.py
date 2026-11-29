import urllib.request
import json

urls = [
    "https://api.data.mendeley.com/datasets/publics/nv729tbdgz/folders?version=2",
    "https://api.data.mendeley.com/datasets/publics/nv729tbdgz/files?version=2",
    "https://data.mendeley.com/public-api/datasets/publics/nv729tbdgz/files?version=2",
    "https://data.mendeley.com/public-api/datasets/publics/nv729tbdgz/folders?version=2"
]

for u in urls:
    print(f"Testing {u}...")
    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = resp.read()
        print(f"  SUCCESS! Received {len(data)} bytes")
        j = json.loads(data.decode('utf-8'))
        if isinstance(j, list):
            print(f"  List of {len(j)} items:")
            for item in j[:5]:
                print("   ", item)
        elif isinstance(j, dict):
            print("  Dict keys:", list(j.keys()))
            for k in list(j.keys())[:5]:
                print(f"    {k}: {str(j[k])[:100]}")
    except Exception as e:
        print("  Error:", e)

