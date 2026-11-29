import json

path = r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\steps\1259\output.txt"

with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

for line in text.splitlines():
    if "[Model Verified]" in line or "[Score Verified]" in line:
        print(line)

