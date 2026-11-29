import re

with open('scripts/mendeley_html.html', 'r', encoding='utf-8', errors='ignore') as f:
    html = f.read()

matches = re.findall(r'merged_part\.\d+\.parquet', html)
print(f"Total merged_part mentions: {len(matches)}")
print("Sample matches:", list(set(matches))[:10])

# Look for direct URLs or download endpoints in html
urls = re.findall(r'https://prod-dcd-datasets-cache-zipfiles[^\s\"\'<>]+', html)
print(f"Zipfile URLs: {len(urls)}")
for u in urls[:3]:
    print(" ", u)

file_urls = re.findall(r'https://[^\s\"\'<>]+/files/[^\s\"\'<>]+', html)
print(f"File URLs: {len(file_urls)}")
for u in file_urls[:5]:
    print(" ", u)

