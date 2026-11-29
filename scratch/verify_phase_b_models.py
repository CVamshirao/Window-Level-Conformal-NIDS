import os
import hashlib

models = [
    ("lightgbm_c1_seed_2026", "deliverables/phase_B/models/lightgbm_c1_seed_2026/model.txt"),
    ("lightgbm_c1_seed_2027", "deliverables/phase_B/models/lightgbm_c1_seed_2027/model.txt"),
    ("lightgbm_c1_seed_2028", "deliverables/phase_B/models/lightgbm_c1_seed_2028/model.txt"),
    ("xgboost_c2_seed_2026", "deliverables/phase_B/models/xgboost_c2_seed_2026/model.json"),
    ("xgboost_c2_seed_2027", "deliverables/phase_B/models/xgboost_c2_seed_2027/model.json"),
    ("xgboost_c2_seed_2028", "deliverables/phase_B/models/xgboost_c2_seed_2028/model.json"),
    ("random_forest_c3_seed_2026", "deliverables/phase_B/models/random_forest_c3_seed_2026/model.joblib"),
    ("random_forest_c3_seed_2027", "deliverables/phase_B/models/random_forest_c3_seed_2027/model.joblib"),
    ("random_forest_c3_seed_2028", "deliverables/phase_B/models/random_forest_c3_seed_2028/model.joblib")
]

for name, path in models:
    if os.path.exists(path):
        size = os.path.getsize(path)
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
        print(f"{name}: EXISTS, size={size:,} bytes, sha256={sha}")
    else:
        print(f"{name}: MISSING ({path})")

