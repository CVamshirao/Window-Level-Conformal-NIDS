with open("deliverables/phase_B/models/lightgbm_c1_seed_2026/model.txt", "r") as f:
    lines = f.readlines()

split_features = []
thresholds = []
for l in lines:
    if l.startswith("split_feature="):
        split_features.extend([int(x) for x in l.strip().split("=")[1].split()])
    if l.startswith("threshold="):
        thresholds.extend([float(x) for x in l.strip().split("=")[1].split()])

print(f"Total split nodes: {len(split_features)}")
f0_splits = [th for feat, th in zip(split_features, thresholds) if feat == 0]
print(f"Splits on feature 0 (Source Port): {len(f0_splits)} ({len(f0_splits)/len(split_features)*100:.2f}%)")
print(f"Sample thresholds for Source Port: {f0_splits[:15]}")
print(f"Min threshold: {min(f0_splits)}, Max threshold: {max(f0_splits)}")

