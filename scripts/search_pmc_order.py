import re

with open("scripts/pmc_bigflow.xml", "r", encoding="utf-8") as f:
    text = f.read()

# Look for mentions of order or files
matches = re.findall(r'(.{0,100}(?:Files|NF-UNSW|NF-ToN|NF-BoT|NF-CSE|merged_part|order).{0,100})', text)
print(f"Matches found: {len(matches)}")
for m in matches[:15]:
    print("---", m.strip().replace("\n", " "))

