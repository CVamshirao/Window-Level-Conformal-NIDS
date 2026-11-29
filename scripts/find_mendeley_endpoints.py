import re

with open("scripts/mendeley_html.html", "r", encoding="utf-8") as f:
    html = f.read()

# Search for /files or endpoints in the javascript or html
endpoints = re.findall(r'["\'](/[^"\']*files[^"\']*)["\']', html)
print("Endpoints with 'files':", set(endpoints))

api_urls = re.findall(r'https?://[^"\'\s]+', html)
print("All URLs with 'api':", set([u for u in api_urls if 'api' in u]))

