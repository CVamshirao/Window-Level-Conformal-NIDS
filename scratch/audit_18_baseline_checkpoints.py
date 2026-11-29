import os
import hashlib

def get_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

models = {
    # Phase 2 Combined Checkpoints (authoritative feature extractors)
    "XGB_Combined_Seed_2026": "deliverables/phase_2_combined/models/XGB_Combined_Seed_2026.json",
    "XGB_Combined_Seed_2027": "deliverables/phase_2_combined/models/XGB_Combined_Seed_2027.json",
    "XGB_Combined_Seed_2028": "deliverables/phase_2_combined/models/XGB_Combined_Seed_2028.json",
    "RF_Combined_Seed_2026":  "deliverables/phase_2_combined/models/RF_Combined_Seed_2026.joblib",
    "RF_Combined_Seed_2027":  "deliverables/phase_2_combined/models/RF_Combined_Seed_2027.joblib",
    "RF_Combined_Seed_2028":  "deliverables/phase_2_combined/models/RF_Combined_Seed_2028.joblib",
    "LGBM_Combined_Seed_2026":"deliverables/phase_2_combined/models/LGBM_Combined_Seed_2026.txt",
    "LGBM_Combined_Seed_2027":"deliverables/phase_2_combined/models/LGBM_Combined_Seed_2027.txt",
    "LGBM_Combined_Seed_2028":"deliverables/phase_2_combined/models/LGBM_Combined_Seed_2028.txt",
}

# Check Phase B checkpoints as well
phase_b_dirs = [
    "deliverables/phase_2/models",
    "models"
]
for d in phase_b_dirs:
    if os.path.exists(d):
        for f in os.listdir(d):
            if f.endswith(('.json', '.joblib', '.txt')):
                p = os.path.join(d, f)
                models[f"PhaseB_{f}"] = p

print("=" * 90)
print(f"{'Model Checkpoint Name':<35} | {'Size (MB)':<10} | {'SHA-256 Digest'}")
print("-" * 90)
for name, p in sorted(models.items()):
    if os.path.exists(p):
        sz = os.path.getsize(p) / (1024 * 1024)
        h = get_sha256(p)
        print(f"{name:<35} | {sz:<10.2f} | {h}")
    else:
        print(f"{name:<35} | NOT FOUND: {p}")
print("=" * 90)

