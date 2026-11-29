import zipfile, json

zip_path = "C:/Users/vamshi rao/Downloads/PHASE4_GLM_R3_SUBMISSION.zip"

with zipfile.ZipFile(zip_path, 'r') as zf:
    manifest_data = json.loads(zf.read("12_REPRODUCIBILITY_PROVENANCE/phase4_provenance_manifest.json").decode('utf-8'))
    print("Total items in provenance manifest:", len(manifest_data))
    
    score_entries = [item for item in manifest_data if "05_SCORE_MATRICES" in item.get("file_path", "") or "scores" in item.get("file_path", "").lower()]
    print(f"Total entries in 05_SCORE_MATRICES: {len(score_entries)}")
    for entry in score_entries:
        print(" ", entry.get("file_path"), entry.get("sha256"), entry.get("file_size_bytes"))
