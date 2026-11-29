import urllib.request
import json

urls = [
    "https://api.data.mendeley.com/datasets/nv729tbdgz?version=2",
    "https://api.data.mendeley.com/datasets/nv729tbdgz/2",
    "https://data.mendeley.com/public-api/datasets/nv729tbdgz?version=2"
]

for u in urls:
    print(f"Testing {u}...")
    req = urllib.request.Request(
        u, 
        headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
            'Accept': 'application/json'
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = resp.read()
        print(f"  SUCCESS! Received {len(data)} bytes")
        j = json.loads(data.decode('utf-8'))
        print("  Keys:", list(j.keys()))
        if "files" in j:
            print(f"  Files count: {len(j['files'])}")
            for f in j['files'][:5]:
                print("   ", f.get("filename") or f.get("name"), f.get("size"))
            with open("scripts/mendeley_api_files.json", "w", encoding="utf-8") as out:
                json.dump(j, out, indent=2)
            break
    except Exception as e:
        print("  Error:", e)

