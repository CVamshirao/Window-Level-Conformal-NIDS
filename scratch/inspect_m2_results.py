import json, os

print("=== FINAL_M2_CALIBRATION_RESULTS.json ===")
p = "reports/comprehensive_dissertation_audit/FINAL_M2_CALIBRATION_RESULTS.json"
if os.path.exists(p):
    with open(p) as f:
        data = json.load(f)
        print("Type:", type(data), "Length:", len(data))
        for i, item in enumerate(data[:5]):
            print(f"Item {i}:", item)

print("\n=== FINAL_M2_THRESHOLDS.csv ===")
p2 = "reports/comprehensive_dissertation_audit/FINAL_M2_THRESHOLDS.csv"
if os.path.exists(p2):
    with open(p2) as f:
        for line in f:
            print(line.strip())
