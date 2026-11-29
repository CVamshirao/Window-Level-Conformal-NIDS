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

print("Name:", data.get("name"))
print("Version:", data.get("version"))
print("Size:", data.get("size"))
print("Links:", data.get("links"))

