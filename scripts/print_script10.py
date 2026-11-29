import re

with open("scripts/mendeley_html.html", "r", encoding="utf-8") as f:
    html = f.read()

m = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
s10 = m[10]
print(f"Length of script 10: {len(s10)}")
print("First 500 chars:")
print(s10[:500])
print("\nLast 500 chars:")
print(s10[-500:])

with open("scripts/script_10.js", "w", encoding="utf-8") as f:
    f.write(s10)

