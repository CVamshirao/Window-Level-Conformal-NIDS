import pandas as pd

df = pd.read_csv("deliverables/phase_B/PER_ATTACK_CLASS_METRICS.csv")
print("Unique partitions:", df["partition"].unique())
print("Unique decision layers:", df["decision_layer"].unique())

print("\n--- LightGBM seed 2026 recalls across decision layers and partitions ---")
sub = df[(df["architecture"] == "LightGBM") & (df["seed"] == 2026)]
print(sub[["decision_layer", "partition", "attack_class", "recall"]].to_string())
