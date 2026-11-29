import urllib.request
import json

urls_to_try = [
    "https://data.mendeley.com/api/datasets/nv729tbdgz?version=2",
    "https://api.mendeley.com/datasets/nv729tbdgz/2",
    "https://data.mendeley.com/public-api/datasets/nv729tbdgz/files?version=2"
]

for url in urls_to_try:
    print(f"Trying {url}...")
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = resp.read()
            print(f"SUCCESS: {len(data)} bytes received")
            try:
                j = json.loads(data.decode('utf-8'))
                if isinstance(j, dict):
                    print("Keys:", list(j.keys()))
                    if "files" in j:
                        print(f"Number of files: {len(j['files'])}")
                        for f in j['files'][:5]:
                            print("  File:", f.get("name"), f.get("size"), f.get("content_type"), f.get("download_url"))
                    if "description" in j:
                        print("Description snippet:", str(j["description"])[:300])
                elif isinstance(j, list):
                    print(f"List with {len(j)} items")
                    for item in j[:5]:
                        print("  Item:", item.get("name") if isinstance(item, dict) else item)
            except Exception as e:
                print("JSON decode error:", e)
    except Exception as e:
        print("HTTP Error:", e)

