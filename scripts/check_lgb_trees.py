import lightgbm as lgb
import os

for run_id in ["lightgbm_c1_seed_2026", "lightgbm_c1_seed_2027", "lightgbm_c1_seed_2028", "lightgbm_a7h_seed_2026", "lightgbm_c5_seed_2026"]:
    p = os.path.join("deliverables/phase_B/models", run_id, "model.txt")
    model = lgb.Booster(model_file=p)
    print(f"Run: {run_id}")
    print(f"  Best iteration: {model.best_iteration}")
    print(f"  Num trees: {model.num_trees()}")
    print(f"  Num features: {model.num_feature()}")

