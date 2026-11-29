import urllib.request
import json

url = "https://data.mendeley.com/public-api/datasets/nv729tbdgz/files?version=2"
req = urllib.request.Request(
    url, 
    headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
        'Accept': 'application/json'
    }
)

try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode('utf-8'))
    print(f"Data type: {type(data)}")
    if isinstance(data, list):
        print(f"Total files: {len(data)}")
        for f in data[:10]:
            print(f"  Name: {f.get('filename')} | Size: {f.get('size')} | SHA-256: {f.get('sha256')}")
        with open("scripts/mendeley_files_v2.json", "w", encoding="utf-8") as out:
            json.dump(data, out, indent=2)
        print("Saved to scripts/mendeley_files_v2.json")
    elif isinstance(data, dict):
        print("Dict keys:", list(data.keys()))
        print(str(data)[:500])
except Exception as e:
    print("Error:", e)

