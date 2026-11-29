import glob
import os

files = glob.glob(r'C:/Users/vamshi rao/.gemini/antigravity/brain/844822c2-6fa7-4afa-a5c3-13c4ea495c8e/.tempmediaStorage/snapshot_full_*.txt')
latest_file = max(files, key=os.path.getmtime)

with open(latest_file, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'Model Training Pipeline Harness' in line:
        for j in range(max(0, i-5), min(len(lines), i+30)):
            print(lines[j], end='')
        break
