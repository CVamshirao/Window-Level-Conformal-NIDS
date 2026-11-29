with open('scratch/line_1579_return.txt', encoding='utf-8') as f:
    text = f.read()
import json
for line in text.splitlines():
    if '3: "' in line:
        raw = line[line.index('3: "') + 3:]
        val = json.loads(raw)
        print("LENGTH:", len(val))
        with open('scratch/line_1579_parsed.txt', 'w', encoding='utf-8') as out:
            out.write(val)
        print("Wrote scratch/line_1579_parsed.txt")
