import zipfile

with zipfile.ZipFile("phase4_code_snapshot.zip", 'r') as zf:
    print("Files in phase4_code_snapshot.zip:", len(zf.namelist()))
    for name in zf.namelist():
        if "bootstrap" in name.lower() or "confirmatory" in name.lower() or "t4" in name.lower() or "eval" in name.lower() or "recall" in name.lower():
            print(" ", name)
