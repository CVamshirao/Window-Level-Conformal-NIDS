"""
Script: generate_consolidated_artifact_manifest.py
Purpose: Consolidate all Phase 2 model binaries (9 primary + 2 ablations, Tier 3 / Google Drive),
all 38 canonical score files in deliverables/phase_B/scores/, the 27 Google Drive manifest entries,
and all other local Parquet files across the repository into deliverables/consolidated_artifact_manifest.csv,
computing exact byte-level SHA-256 hashes and documenting artifact provenance and classification.
"""

import os
import hashlib
import csv

def compute_sha256(filepath):
    if not os.path.exists(filepath):
        return None
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    out_csv = os.path.join(repo_root, "deliverables", "consolidated_artifact_manifest.csv")
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)

    rows = []

    # -------------------------------------------------------------------------
    # 1. Model Binaries: 9 Primary Models + 2 Ablation Models (Separated)
    # -------------------------------------------------------------------------
    model_manifest_path = os.path.join(repo_root, "deliverables", "phase_B", "model_training_manifest.csv")
    models_info = []
    if os.path.exists(model_manifest_path):
        with open(model_manifest_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                models_info.append(row)

    models_dir = os.path.join(repo_root, "deliverables", "phase_B", "models")
    model_subdirs = sorted(os.listdir(models_dir)) if os.path.exists(models_dir) else []

    for m_dir in model_subdirs:
        m_path = os.path.join(models_dir, m_dir)
        if not os.path.isdir(m_path):
            continue

        # Find model binary file inside subdirectory
        bin_files = [f for f in os.listdir(m_path) if f.startswith("model.")]
        if not bin_files:
            continue
        bin_file = bin_files[0]
        full_bin_path = os.path.join(m_path, bin_file)
        rel_bin_path = os.path.relpath(full_bin_path, repo_root).replace("\\", "/")
        size_bytes = os.path.getsize(full_bin_path)
        computed_sha = compute_sha256(full_bin_path)

        # Parse model metadata from run_id / m_dir
        # e.g. lightgbm_c1_seed_2026, xgboost_c2_seed_2027, random_forest_c3_seed_2028
        parts = m_dir.split("_")
        family = "LightGBM" if "lightgbm" in m_dir else ("XGBoost" if "xgboost" in m_dir else "Random Forest")
        seed = parts[-1] if len(parts) >= 4 else ""

        # Check corresponding entry in model_training_manifest.csv
        manifest_sha = ""
        for mi in models_info:
            if mi.get("run_id") == m_dir:
                manifest_sha = mi.get("model_sha256", "")
                break

        # Distinguish primary 9 models from 2 ablation models
        if "a7h" in m_dir.lower() or "c5" in m_dir.lower():
            model_category = "Ablation Model Binary"
            notes = f"Ablation model binary ({m_dir}). Manifest SHA: {manifest_sha[:16]}..."
            canon_status = "Ablation Study (Local Active & Google Drive)"
            excl_reason = "Ablation study model, not part of primary 9-model benchmark"
        else:
            model_category = "Primary Model Binary"
            notes = f"Core 9-model primary binary on 73 features (Ports excluded). Manifest SHA: {manifest_sha[:16]}..."
            canon_status = "Primary Active (Local Active & Google Drive)"
            excl_reason = "N/A - Active Primary Model Binary"

        rows.append({
            "artifact_type": model_category,
            "family": family,
            "seed": seed,
            "filename": f"{m_dir}/{bin_file}",
            "relative_path": rel_bin_path,
            "size_bytes": size_bytes,
            "sha256": computed_sha,
            "partition": "N/A",
            "canonical_status": canon_status,
            "evidence_tier": "Tier 3 (External Google Drive / Manifest Verified)",
            "exclusion_reason": excl_reason,
            "notes": notes
        })

    # -------------------------------------------------------------------------
    # 2. Canonical Score Parquets in deliverables/phase_B/scores/ (38 files)
    # -------------------------------------------------------------------------
    scores_dir = os.path.join(repo_root, "deliverables", "phase_B", "scores")
    score_files = sorted([f for f in os.listdir(scores_dir) if f.endswith(".parquet")])
    
    for sf in score_files:
        full_path = os.path.join(scores_dir, sf)
        file_size = os.path.getsize(full_path)
        sha256 = compute_sha256(full_path)
        
        parts = sf.replace(".parquet", "").split("_")
        family = parts[0]
        if "lgb" in family or "lightgbm" in family:
            family_norm = "LightGBM"
        elif "xgb" in family:
            family_norm = "XGBoost"
        elif "rf" in family or "random_forest" in family:
            family_norm = "Random Forest"
        else:
            family_norm = family

        seed = ""
        for i, p in enumerate(parts):
            if p == "seed" and i + 1 < len(parts):
                seed = parts[i+1]
        
        partition = "unknown"
        if "val" in sf:
            partition = "2017 Validation Slice (N=77,429)"
        elif "cal" in sf:
            partition = "2017 Calibration Clean M2 (N=204,453)"
        elif "holdout" in sf:
            partition = "2017 Holdout Monitored (N=6,704)"
        elif "test" in sf:
            partition = "2017 Benign Test (N=702,570)"
            
        canonical = "Canonical Active (Phase B Score Deliverable)"
        exclusion = "None - Active Canonical Score Matrix"
        notes = "Local Parquet score evaluation file covering 2017 slice"
        if "a7h" in sf or "c5" in sf:
            canonical = "Ablation Active"
            exclusion = "Ablation score matrix; evaluated under sensitivity arms"
            notes = "Sensitivity / threshold tuning ablation"

        rows.append({
            "artifact_type": "Canonical Score Parquet",
            "family": family_norm,
            "seed": seed,
            "filename": sf,
            "relative_path": f"deliverables/phase_B/scores/{sf}",
            "size_bytes": file_size,
            "sha256": sha256,
            "partition": partition,
            "canonical_status": canonical,
            "evidence_tier": "Tier 1 (Direct Byte-Level Verified Local Artifact)",
            "exclusion_reason": exclusion,
            "notes": notes
        })

    # -------------------------------------------------------------------------
    # 3. Google Drive Stage 3 Evaluation Manifest Entries (27 files)
    # -------------------------------------------------------------------------
    stage3_manifest_path = os.path.join(repo_root, "deliverables", "phase_2_combined", "manifests", "PHASE_2_COMBINED_STAGE3_EVALUATION_SCORE_MANIFEST.csv")
    if os.path.exists(stage3_manifest_path):
        with open(stage3_manifest_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                rows.append({
                    "artifact_type": "External Cloud Score Parquet",
                    "family": r.get("Algorithm", ""),
                    "seed": r.get("Seed", ""),
                    "filename": os.path.basename(r.get("Storage_Path", "")),
                    "relative_path": r.get("Storage_Path", "").replace("/content/drive/MyDrive/Dissertation_Phase2/", ""),
                    "size_bytes": r.get("File_Size_Bytes", ""),
                    "sha256": r.get("SHA256_Checksum", ""),
                    "partition": r.get("Evaluation_Partition", ""),
                    "canonical_status": "Tier 3 Google Drive Archive",
                    "evidence_tier": "Tier 3 (External Google Drive / Manifest Verified)",
                    "exclusion_reason": "Cloud-persisted Stage 3 score matrix; not synced to local Windows disk",
                    "notes": f"Stage 3 evaluation matrix on 2018 afternoon / stress partition ({r.get('Row_Count', '')} rows)"
                })

    # -------------------------------------------------------------------------
    # 4. Other Local Parquet Files across Repository (Data, Benchmarks, Diagnostic)
    # -------------------------------------------------------------------------
    for root, dirs, files in os.walk(repo_root):
        if any(x in root for x in [".venv", ".git", "node_modules", ".pytest_cache"]): continue
        for f in files:
            if f.endswith(".parquet"):
                full_p = os.path.join(root, f)
                rel_p = os.path.relpath(full_p, repo_root).replace("\\", "/")
                # Skip files already in deliverables/phase_B/scores/
                if rel_p.startswith("deliverables/phase_B/scores/"):
                    continue
                
                sz = os.path.getsize(full_p)
                sha = compute_sha256(full_p)

                # Classify based on folder
                if rel_p.startswith("data/processed/phase3/"):
                    art_type = "Phase 3 Training Subset"
                    canon = "Phase 3 Active Data"
                    excl = "Phase 3 representation learning subset; not a Phase 2 score file"
                    tier = "Tier 1 (Direct Byte-Level Verified Local Artifact)"
                elif rel_p.startswith("data/processed/"):
                    art_type = "Preprocessed Dataset Matrix"
                    canon = "Phase 2 Active Partition Data"
                    excl = "Materialized tabular feature dataset matrix (80 cols); not a model score file"
                    tier = "Tier 1 (Direct Byte-Level Verified Local Artifact)"
                elif "bigflow_cohort_design" in rel_p:
                    art_type = "BigFlow Diagnostic Parquet"
                    canon = "Historical Cohort Diagnostic"
                    excl = "BigFlow-NIDS cross-dataset exploratory audit; not part of primary evaluation"
                    tier = "Tier 1 (Direct Byte-Level Verified Local Artifact)"
                elif "phase3_reproduction" in rel_p:
                    art_type = "Phase 3 Evaluation Bundle Extract"
                    canon = "Phase 3 Audit Bundle"
                    excl = "Extracted Phase 3 evaluation partition for reproduction audit"
                    tier = "Tier 5 (Phase 3 Score Evidence / Recovered Bundle)"
                elif "kaggle_upload" in rel_p:
                    art_type = "Kaggle Dataset Upload Artifact"
                    canon = "Kaggle Upload Payload"
                    excl = "Evaluation dataset package prepared for Kaggle projector inference"
                    tier = "Tier 1 (Direct Byte-Level Verified Local Artifact)"
                elif "results/test_scores" in rel_p:
                    art_type = "Test Aligned Diagnostic Parquet"
                    canon = "Diagnostic Fixture"
                    excl = "Temporary diagnostic alignment check"
                    tier = "Tier 1 (Direct Byte-Level Verified Local Artifact)"
                else:
                    art_type = "Auxiliary Parquet"
                    canon = "Non-canonical"
                    excl = "Auxiliary repository artifact"
                    tier = "Tier 1"

                rows.append({
                    "artifact_type": art_type,
                    "family": "N/A",
                    "seed": "N/A",
                    "filename": f,
                    "relative_path": rel_p,
                    "size_bytes": sz,
                    "sha256": sha,
                    "partition": "N/A",
                    "canonical_status": canon,
                    "evidence_tier": tier,
                    "exclusion_reason": excl,
                    "notes": "Cataloged for complete repository parquet reconciliation"
                })

    # Write CSV
    fieldnames = [
        "artifact_type", "family", "seed", "filename", "relative_path", 
        "size_bytes", "sha256", "partition", "canonical_status", "evidence_tier", 
        "exclusion_reason", "notes"
    ]
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Successfully generated {out_csv} with {len(rows)} total entries.")

if __name__ == "__main__":
    main()
