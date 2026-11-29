import json

path = r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\steps\1259\output.txt"

with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# Parse JSON
s = text.split('```json\n')[1].rsplit('```', 1)[0]
data = json.loads(s)

cell12 = data.get('cell12Output', '')
print("CELL 12 OUTPUT:")
for line in cell12.splitlines():
    if "Export Complete" in line or "Processing" in line or "Reading" in line:
        print(line)

print("\n" + "="*60 + "\n")
# Check if cell13 output is also in the text
lines = text.splitlines()
for line in lines:
    if "Score Verified" in line or "Manifest" in line or "STAGE_3" in line:
        print(line)

