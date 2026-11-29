import urllib.request
import re
import json

url = "https://data.mendeley.com/datasets/nv729tbdgz/2"
req = urllib.request.Request(
    url, 
    headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    }
)

try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode('utf-8')
    print(f"HTML received: {len(html):,} chars")
    
    # Look for JSON-LD
    json_ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL)
    print(f"JSON-LD blocks found: {len(json_ld)}")
    for j in json_ld:
        try:
            parsed = json.loads(j)
            print("JSON-LD @type:", parsed.get("@type"))
            if "distribution" in parsed:
                print(f"Distributions: {len(parsed['distribution'])}")
                for d in parsed['distribution'][:5]:
                    print("  Dist:", d.get("name"), d.get("contentSize"), d.get("encodingFormat"))
        except Exception as e:
            pass
            
    # Look for files or parquet occurrences
    parquet_matches = re.findall(r'merged_part\.\d+\.parquet', html)
    print(f"Parquet filename occurrences in HTML: {len(set(parquet_matches))}")
    if parquet_matches:
        print("Sample parquet files:", sorted(list(set(parquet_matches)))[:5])
        
    with open("scripts/mendeley_html.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Saved HTML to scripts/mendeley_html.html")
except Exception as e:
    print("HTML Error:", e)

