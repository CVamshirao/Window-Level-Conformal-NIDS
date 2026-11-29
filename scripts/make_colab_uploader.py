import json, os, hashlib

paths = {
    "partition_manifest": "data/processed/phase3/phase3_partition_manifest.json",
    "feature_scalers": "configs/phase_3/phase3_feature_scalers.json",
    "tail_weighter": "configs/phase_3/phase3_tail_weighter.json",
    "scaler_manifest": "configs/phase_3/phase3_scaler_manifest.json"
}

data = {}
for k, rel in paths.items():
    with open(rel, "r", encoding="utf-8") as f:
        data[k] = f.read()

colab_code = f"""import os, json, hashlib

CONFIG_DIR = '/content/drive/MyDrive/Dissertation_Phase2/configs/phase_3'
PHASE3_DIR = '/content/drive/MyDrive/Dissertation_Phase2/data/processed/phase3'

os.makedirs(CONFIG_DIR, exist_ok=True)
os.makedirs(PHASE3_DIR, exist_ok=True)

files = {{
    os.path.join(PHASE3_DIR, 'phase3_partition_manifest.json'): {repr(data['partition_manifest'])},
    os.path.join(CONFIG_DIR, 'phase3_feature_scalers.json'): {repr(data['feature_scalers'])},
    os.path.join(CONFIG_DIR, 'phase3_tail_weighter.json'): {repr(data['tail_weighter'])},
    os.path.join(CONFIG_DIR, 'phase3_scaler_manifest.json'): {repr(data['scaler_manifest'])},
}}

def compute_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().lower()

print("Writing 4 JSON files directly to Google Drive...")
for path, content in files.items():
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    actual_hash = compute_sha256(path)
    print(f"[WROTE] {{os.path.basename(path)}} -> SHA256: {{actual_hash}}")

print("Done writing configuration and manifest files to Drive.")
"""

with open("scripts/drive_json_writer.py", "w", encoding="utf-8") as f:
    f.write(colab_code)
print("Generated scripts/drive_json_writer.py successfully!")
