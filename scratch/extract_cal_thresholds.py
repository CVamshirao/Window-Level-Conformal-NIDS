import zipfile, json

zip_path = "C:/Users/vamshi rao/Downloads/PHASE4_GLM_R3_SUBMISSION.zip"

with zipfile.ZipFile(zip_path, 'r') as zf:
    print("Files in zip:", len(zf.namelist()))
    for name in zf.namelist():
        if "calibration" in name.lower() or "threshold" in name.lower() or "manifest" in name.lower():
            print(" ", name, zf.getinfo(name).file_size)
        if name.endswith("calibration_thresholds.json"):
            content = zf.read(name).decode('utf-8')
            print(f"\n=== Found {name} ===")
            print(content[:1500])
            with open("scratch/extracted_calibration_thresholds.json", "w", encoding="utf-8") as out:
                out.write(content)

            data = json.loads(content)
            print("\nKeys:", list(data.keys()) if isinstance(data, dict) else type(data))
            if isinstance(data, dict):
                for k in data:
                    print(f"[{k}]:", type(data[k]))
                    if isinstance(data[k], dict):
                        for subk in list(data[k].keys())[:5]:
                            print(f"  {subk}: {data[k][subk]}")
