import urllib.request
import json

url = "https://data.mendeley.com/public-api/datasets/nv729tbdgz?version=2"
req = urllib.request.Request(
    url, 
    headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
        'Accept': 'application/json'
    }
)

with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read().decode('utf-8'))

print("Dataset UUID ID:", data.get("id"))
ds_id = data.get("id")

# Try files with UUID
f_url = f"https://data.mendeley.com/public-api/datasets/{ds_id}/files?version=2"
print(f"Testing {f_url}...")
try:
    req2 = urllib.request.Request(f_url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
    with urllib.request.urlopen(req2, timeout=15) as resp2:
        fdata = json.loads(resp2.read().decode('utf-8'))
    print(f"Files returned: {len(fdata)}")
    for f in fdata[:5]:
        print(" ", f.get("filename") or f.get("name"), f.get("size"), f.get("sha256"))
except Exception as e:
    print("Files error:", e)

