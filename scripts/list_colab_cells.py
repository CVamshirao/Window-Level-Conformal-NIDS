import json

with open('C:/Users/vamshi rao/.gemini/antigravity/brain/844822c2-6fa7-4afa-a5c3-13c4ea495c8e/.system_generated/logs/transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        c = d.get('content', '')
        if 'cellInfos' in c:
            idx1 = c.find('{')
            idx2 = c.rfind('}')
            res = json.loads(c[idx1:idx2+1])
            for item in res['cellInfos']:
                print(f"Cell {item['index']:2d} | isCode={item['isCode']} | firstLine={item['firstLine'][:60]}")
            break
