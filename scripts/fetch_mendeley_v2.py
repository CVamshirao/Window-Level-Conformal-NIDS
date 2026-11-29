import urllib.request
import json
import time

url = "https://data.mendeley.com/api/datasets/nv729tbdgz?version=2"
print("Requesting metadata from Mendeley Data API...")
req = urllib.request.Request(
    url, 
    headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
        'Accept': 'application/json'
    }
)

try:
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
    print(f"Received {len(raw)} bytes.")
    data = json.loads(raw.decode('utf-8'))
    with open("scripts/mendeley_v2_raw.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print("Saved to scripts/mendeley_v2_raw.json")
    
    d = data.get("data", {})
    files = d.get("files", [])
    print(f"Total files listed: {len(files)}")
    parquet_files = [f for f in files if f.get("name", "").endswith(".parquet") or "parquet" in f.get("name", "").lower()]
    csv_files = [f for f in files if f.get("name", "").endswith(".csv") or "csv" in f.get("name", "").lower()]
    zip_files = [f for f in files if f.get("name", "").endswith(".zip") or "zip" in f.get("name", "").lower()]
    print(f"Parquet files: {len(parquet_files)} | CSV files: {len(csv_files)} | Zip files: {len(zip_files)}")
    
    for f in files[:10]:
        print(" ", f.get("name"), "| Size:", f.get("size"), "| SHA-256:", f.get("metrics", {}).get("sha256") or f.get("sha256"))
except Exception as e:
    print("Error:", e)

