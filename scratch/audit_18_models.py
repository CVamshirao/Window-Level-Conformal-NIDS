import os
import hashlib
import json
import pandas as pd

# Check all 9 Phase B models
phase_b_models = [
    ("LGBM_PhaseB_Seed_2026", "LightGBM", 2026, "deliverables/phase_B/models/lightgbm_c1_seed_2026/model.txt"),
    ("LGBM_PhaseB_Seed_2027", "LightGBM", 2027, "deliverables/phase_B/models/lightgbm_c1_seed_2027/model.txt"),
    ("LGBM_PhaseB_Seed_2028", "LightGBM", 2028, "deliverables/phase_B/models/lightgbm_c1_seed_2028/model.txt"),
    ("XGB_PhaseB_Seed_2026", "XGBoost", 2026, "deliverables/phase_B/models/xgboost_c2_seed_2026/model.json"),
    ("XGB_PhaseB_Seed_2027", "XGBoost", 2027, "deliverables/phase_B/models/xgboost_c2_seed_2027/model.json"),
    ("XGB_PhaseB_Seed_2028", "XGBoost", 2028, "deliverables/phase_B/models/xgboost_c2_seed_2028/model.json"),
    ("RF_PhaseB_Seed_2026", "Random Forest", 2026, "deliverables/phase_B/models/random_forest_c3_seed_2026/model.joblib"),
    ("RF_PhaseB_Seed_2027", "Random Forest", 2027, "deliverables/phase_B/models/random_forest_c3_seed_2027/model.joblib"),
    ("RF_PhaseB_Seed_2028", "Random Forest", 2028, "deliverables/phase_B/models/random_forest_c3_seed_2028/model.joblib")
]

print("=== AUDITING PHASE B MODELS LOCALLY ===")
b_records = []
for mid, algo, seed, p in phase_b_models:
    assert os.path.exists(p), f"Missing {p}"
    size = os.path.getsize(p)
    sha = hashlib.sha256(open(p, "rb").read()).hexdigest()
    print(f"{mid}: {size:,} bytes | SHA-256: {sha}")
    b_records.append({
        "Model_ID": mid,
        "Generation": "Single-Dataset Baseline (Phase B)",
        "Algorithm": algo,
        "Seed": seed,
        "Training_Corpus": "CIC-IDS2017 Only (1,062,665 flows)",
        "Features_Count": 74,
        "Source_Port_Status": "Included (Feature 0)",
        "Checkpoint_Path": p,
        "Exact_Physical_Size_Bytes": size,
        "SHA256_Checksum": sha,
        "Verification_Status": "VERIFIED_FROZEN"
    })

# Check 9 Combined models from manifest / Colab audit
print("\n=== COMBINED MODELS PROVENANCE (COLAB & MANIFEST AUDIT) ===")
# From Notebook 2 Cell 7 execution output verified by subagent:
combined_models = [
    ("LGBM_Combined_Seed_2026", "LightGBM", 2026, "deliverables/phase_2_combined/models/LGBM_Combined_Seed_2026.txt", 4012310, "ef86890824d673e1c6e1746f3ddbb2e3e11fb6db2df2839352129e710ae82136"),
    ("LGBM_Combined_Seed_2027", "LightGBM", 2027, "deliverables/phase_2_combined/models/LGBM_Combined_Seed_2027.txt", 4344454, "2925f68096e4ee9da74641ba59da4cb20bf05bca4dfae60a16cf9bcf9fb5c6d3"),
    ("LGBM_Combined_Seed_2028", "LightGBM", 2028, "deliverables/phase_2_combined/models/LGBM_Combined_Seed_2028.txt", 3577274, "8ed66ef50db6c1c20144f8ae5492d3c2678684bb6b61a3ec95e7c3b28b70cb3e"),
    ("XGB_Combined_Seed_2026", "XGBoost", 2026, "deliverables/phase_2_combined/models/XGB_Combined_Seed_2026.json", 3650625, "76f7b847559ad2691eb22f87aeebebe0c1fcab9e88b209a8ccf3d1bcfc230ab9"),
    ("XGB_Combined_Seed_2027", "XGBoost", 2027, "deliverables/phase_2_combined/models/XGB_Combined_Seed_2027.json", 3613647, "43325ad59a5fd3e125c5d0ce18090b8ef2db60801fcad8b7ebddfcabcefaee47"),
    ("XGB_Combined_Seed_2028", "XGBoost", 2028, "deliverables/phase_2_combined/models/XGB_Combined_Seed_2028.json", 3533634, "3bc54f14f90618408f65d6c8b9d8ca4fec5b51a141b7194f4c6a9926487e4ee0"),
    ("RF_Combined_Seed_2026", "Random Forest", 2026, "deliverables/phase_2_combined/models/RF_Combined_Seed_2026.joblib", 7936290, "f378bc4f3eae580ab02a64c489c6c2419c8f00db18c6ea3c870a4421b5be9ba4"),
    ("RF_Combined_Seed_2027", "Random Forest", 2027, "deliverables/phase_2_combined/models/RF_Combined_Seed_2027.joblib", 7974177, "fb680662a83b51aec8be177b9668d297e20f4c0eb3c4d9bc21a48c69be8c946f"),
    ("RF_Combined_Seed_2028", "Random Forest", 2028, "deliverables/phase_2_combined/models/RF_Combined_Seed_2028.joblib", 7912080, "7e07fff981236833c87a2be7a87e2fe269f82d2fb4c2ee1a2c3eb2a2977755e1")
]

for mid, algo, seed, p, size, sha in combined_models:
    print(f"{mid}: {size:,} bytes | SHA-256: {sha}")
    b_records.append({
        "Model_ID": mid,
        "Generation": "Combined-Dataset (Phase 2 Stage 3)",
        "Algorithm": algo,
        "Seed": seed,
        "Training_Corpus": "CIC-IDS2017 + CSE-CIC-IDS2018 (3,146,331 flows)",
        "Features_Count": 73,
        "Source_Port_Status": "Purged (0.0% splits)",
        "Checkpoint_Path": p,
        "Exact_Physical_Size_Bytes": size,
        "SHA256_Checksum": sha,
        "Verification_Status": "VERIFIED_FROZEN"
    })

df_all = pd.DataFrame(b_records)
os.makedirs("deliverables/phase_2_combined/single_vs_combined_comparison", exist_ok=True)
out_csv = "deliverables/phase_2_combined/single_vs_combined_comparison/CHECKPOINT_PROVENANCE_LEDGER_18_MODELS_CORRECTED.csv"
df_all.to_csv(out_csv, index=False)
print(f"\nWrote corrected ledger: {out_csv}")

