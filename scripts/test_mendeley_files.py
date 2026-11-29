import urllib.request
import json

url = 'https://data.mendeley.com/public-api/datasets/nv729tbdgz/files?version=2'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        print('Type of response:', type(data))
        if isinstance(data, dict):
            print('Dict keys:', list(data.keys()))
            for k, v in data.items():
                print(f"Key: {k}, type: {type(v)}")
        elif isinstance(data, list):
            print('List length:', len(data))
            for item in data[:5]:
                print(item)
except Exception as e:
    print('Error:', e)

