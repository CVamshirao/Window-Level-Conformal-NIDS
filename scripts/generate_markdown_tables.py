import json

with open('deliverables/phase_A/reconciled_cal_test_windows.json', 'r') as f:
    cal_test_wins = json.load(f)

with open('deliverables/phase_A/reconciled_benign_feasibility.json', 'r') as f:
    feas_list = json.load(f)

# Write table for Part 4
with open('deliverables/phase_A/table_part4.md', 'w') as f:
    f.write("| Window ID | Day | Start | End | Role | Complete? | Purged? | Benign flow count | Attack flow count | Eligible? | Exclusion reason |\n")
    f.write("| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |\n")
    for w in cal_test_wins:
        elig_str = "**YES**" if w['eligible'] else "NO"
        excl = w['exclusion_reason']
        f.write(f"| `{w['window_id']}` | {w['day']} | {w['start']} | {w['end']} | {w['role']} | Yes | No | {w['benign_flows']:,} | {w['attack_flows']:,} | {elig_str} | {excl} |\n")

# Write table for Part 5
with open('deliverables/phase_A/table_part5.md', 'w') as f:
    f.write("| Window ID | Day | Benign flows ($m_b$) | $\\alpha_c$ (Uniform) | Calculated Value ($\\alpha_c \\times m_b$) | Pass / Fail | $\\alpha$ (Global) | Calculated Value ($\\alpha \\times m_b$) | Pass / Fail |\n")
    f.write("| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n")
    for r in feas_list:
        pass_u = "**PASS**" if r['pass_uniform'] else "**FAIL**"
        pass_g = "**PASS**" if r['pass_global'] else "**FAIL**"
        f.write(f"| `{r['window_id']}` | {r['day']} | {r['benign_flows']:,} | {r['alpha_c_uniform']:.6f} | {r['val_uniform']:.2f} | {pass_u} | {r['alpha_c_global']:.4f} | {r['val_global']:.2f} | {pass_g} |\n")

print("Generated table_part4.md and table_part5.md")

