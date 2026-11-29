import json
data = json.load(open('scratch/entropy_audit_results.json'))
for r in data:
    print(r['identifier'])
    print(f"  Mean: {r['mean_h']:.8f} | Std: {r['std_h']:.8f} | Med: {r['median_h']:.8f}")
    print(f"  P10: {r['p10']:.8f} | P25: {r['p25']:.8f} | P75: {r['p75']:.8f} | P90: {r['p90']:.8f}")
    print(f"  H_norm: {r['mean_hnorm']:.8f} | MeanMaxP: {r['mean_max_p']:.8f} | MeanP0: {r['mean_p0']:.8f}")

