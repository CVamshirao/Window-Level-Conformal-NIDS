import json
import os

transcript_path = r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\logs\transcript_full.jsonl"

extracted_artifacts = {}

if os.path.exists(transcript_path):
    print("Reading full transcript from previous session...")
    with open(transcript_path, 'r', encoding='utf-8') as f:
        for line in f:
            d = json.loads(line)
            c = str(d.get('content', ''))
            
            # Check for JSON manifests or output reports
            if 'PHASE_2_STAGE3_FINAL_EXECUTION_MANIFEST' in c:
                extracted_artifacts['final_manifest_snippet'] = c[:1000]
            if 'PHASE_2_STAGE3_MODEL_MANIFEST' in c:
                extracted_artifacts['model_manifest_snippet'] = c[:1000]
            if 'PHASE_2_STAGE3_SCORE_MANIFEST' in c:
                extracted_artifacts['score_manifest_snippet'] = c[:1000]
            if 'FIGURE_CATALOG_AND_INDEX' in c:
                extracted_artifacts['figure_catalog_snippet'] = c[:1000]

print("Found snippets for:", list(extracted_artifacts.keys()))
with open("extracted_colab_run_data.json", "w", encoding="utf-8") as out:
    json.dump(extracted_artifacts, out, indent=2)
print("Saved extracted_colab_run_data.json")

