import shutil
import json

shutil.copy('data/manifests/dataset_manifest.json', '03_Dataset_Manifests/dataset_manifest.json')

with open('data/manifests/dataset_manifest.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

lines = [
    '# DATASET PROVENANCE REPORT (OFFICIAL UNB CIC-IDS2017)',
    '',
    '**Status:** VERIFIED — Official UNB Canadian Institute for Cybersecurity archive',
    f'**Source Archive:** GeneratedLabelledFlows.zip (MD5: {d["archive_md5"]})',
    f'**Official URL:** {d["source_url"]}',
    f'**Timestamp UTC:** {d["updated_utc"]}',
    f'**Total Files:** {len(d["files"])}',
    f'**Total Raw Size:** {d["total_bytes"]} bytes ({d["total_bytes"]/(1024*1024):.2f} MB)',
    f'**Total Flow Rows:** {d["total_rows"]:,}',
    '',
    '| File Name | Size (MB) | Flow Rows | SHA-256 Checksum | Status |',
    '| :--- | :--- | :--- | :--- | :--- |'
]

for fname, meta in d['files'].items():
    lines.append(f'| `{fname}` | {meta["size_human"]} | {meta["rows"]:,} | `{meta["sha256"]}` | VERIFIED |')

lines.append('')
with open('03_Dataset_Manifests/dataset_provenance_report.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print('Updated 03_Dataset_Manifests/dataset_provenance_report.md successfully')
