import re
import json

with open("scripts/mendeley_html.html", "r", encoding="utf-8") as f:
    html = f.read()

# Search for window.__PRELOADED_STATE__ or similar
m = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
print(f"Total script tags: {len(m)}")
for i, s in enumerate(m):
    if "merged_part" in s or "files" in s or "parquet" in s or "66,935,021" in s or "nv729tbdgz" in s:
        print(f"Script {i} matches! Length: {len(s)}")
        # Look for json inside
        matches = re.findall(r'(\{[^{}]*merged_part[^{}]*\})', s)
        print(f"  Inner matches: {len(matches)}")
        if "window." in s:
            print("  Contains window object assignment!")
            # print first 300 chars
            print("  Snippet:", s[:400])

# Also check for any file URLs
file_urls = re.findall(r'https?://[^\s"\'<>]+', html)
print(f"Total URLs found: {len(file_urls)}")
mendeley_urls = [u for u in file_urls if "data.mendeley.com" in u]
print(f"Mendeley URLs ({len(mendeley_urls)}):")
for u in set(mendeley_urls)[:10]:
    print(" ", u)

