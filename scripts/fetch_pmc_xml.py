import urllib.request
import xml.etree.ElementTree as ET

url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=12915238&retmode=xml"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        xml_data = resp.read()
    print(f"Fetched {len(xml_data)} bytes of PMC XML")
    with open("scripts/pmc_bigflow.xml", "wb") as f:
        f.write(xml_data)
    print("Saved to scripts/pmc_bigflow.xml")
except Exception as e:
    print("Fetch error:", e)

