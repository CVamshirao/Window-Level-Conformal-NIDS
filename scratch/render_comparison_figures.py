import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os

# Set style
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300

out_dir = 'results/figures/combined/single_vs_combined'
os.makedirs(out_dir, exist_ok=True)

# ==========================================
# FIGURE 10A: CROSS-DATASET MACRO-F1 COMPARISON
# ==========================================

# Data compilation
fig10a_data = pd.DataFrame([
    # Holdout 2017
    {'Evaluation': '2017 Holdout (6 Classes)', 'Algorithm': 'LightGBM', 'Generation': 'Phase B (Single)', 'Mean_Macro_F1': 0.6682, 'Std_Macro_F1': 0.0312, 'Status': 'Evaluated'},
    {'Evaluation': '2017 Holdout (6 Classes)', 'Algorithm': 'LightGBM', 'Generation': 'Combined (2017+2018)', 'Mean_Macro_F1': 0.2009, 'Std_Macro_F1': 0.0681, 'Status': 'Evaluated'},
    {'Evaluation': '2017 Holdout (6 Classes)', 'Algorithm': 'XGBoost', 'Generation': 'Phase B (Single)', 'Mean_Macro_F1': 0.7476, 'Std_Macro_F1': 0.0036, 'Status': 'Evaluated'},
    {'Evaluation': '2017 Holdout (6 Classes)', 'Algorithm': 'XGBoost', 'Generation': 'Combined (2017+2018)', 'Mean_Macro_F1': 0.7702, 'Std_Macro_F1': 0.0077, 'Status': 'Evaluated'},
    {'Evaluation': '2017 Holdout (6 Classes)', 'Algorithm': 'Random Forest', 'Generation': 'Phase B (Single)', 'Mean_Macro_F1': 0.7464, 'Std_Macro_F1': 0.0096, 'Status': 'Evaluated'},
    {'Evaluation': '2017 Holdout (6 Classes)', 'Algorithm': 'Random Forest', 'Generation': 'Combined (2017+2018)', 'Mean_Macro_F1': 0.7583, 'Std_Macro_F1': 0.0018, 'Status': 'Evaluated'},
    # 2018 Afternoon Test
    {'Evaluation': '2018 Afternoon Test (7 Classes)', 'Algorithm': 'LightGBM', 'Generation': 'Phase B (Single)', 'Mean_Macro_F1': 0.0, 'Std_Macro_F1': 0.0, 'Status': 'Blocked (Req 11)'},
    {'Evaluation': '2018 Afternoon Test (7 Classes)', 'Algorithm': 'LightGBM', 'Generation': 'Combined (2017+2018)', 'Mean_Macro_F1': 0.2334, 'Std_Macro_F1': 0.0629, 'Status': 'Evaluated'},
    {'Evaluation': '2018 Afternoon Test (7 Classes)', 'Algorithm': 'XGBoost', 'Generation': 'Phase B (Single)', 'Mean_Macro_F1': 0.0, 'Std_Macro_F1': 0.0, 'Status': 'Blocked (Req 11)'},
    {'Evaluation': '2018 Afternoon Test (7 Classes)', 'Algorithm': 'XGBoost', 'Generation': 'Combined (2017+2018)', 'Mean_Macro_F1': 0.8741, 'Std_Macro_F1': 0.0031, 'Status': 'Evaluated'},
    {'Evaluation': '2018 Afternoon Test (7 Classes)', 'Algorithm': 'Random Forest', 'Generation': 'Phase B (Single)', 'Mean_Macro_F1': 0.0, 'Std_Macro_F1': 0.0, 'Status': 'Blocked (Req 11)'},
    {'Evaluation': '2018 Afternoon Test (7 Classes)', 'Algorithm': 'Random Forest', 'Generation': 'Combined (2017+2018)', 'Mean_Macro_F1': 0.8441, 'Std_Macro_F1': 0.0007, 'Status': 'Evaluated'},
])

fig10a_csv = os.path.join(out_dir, 'FIGURE_10A_CROSS_DATASET_MACRO_F1_COMPARISON_DATA.csv')
fig10a_data.to_csv(fig10a_csv, index=False)
print("Saved:", fig10a_csv)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), sharey=True)

algos = ['LightGBM', 'XGBoost', 'Random Forest']
x = np.arange(len(algos))
width = 0.35

# Subplot 1: 2017 Holdout
pb_h_means = [0.6682, 0.7476, 0.7464]
pb_h_stds = [0.0312, 0.0036, 0.0096]
cb_h_means = [0.2009, 0.7702, 0.7583]
cb_h_stds = [0.0681, 0.0077, 0.0018]

rects1 = ax1.bar(x - width/2, pb_h_means, width, yerr=pb_h_stds, label='Phase B Baseline (2017 Only, 74 Feat)',
                color='#2b5c8f', capsize=4, edgecolor='black', alpha=0.9)
rects2 = ax1.bar(x + width/2, cb_h_means, width, yerr=cb_h_stds, label='Combined (2017+2018, 73 Feat)',
                color='#e06666', capsize=4, edgecolor='black', alpha=0.9)

ax1.set_title('A. Monitored Attack Holdout Evaluation (CIC-IDS2017)\n[6 Monitored Attack Classes]', fontsize=12, fontweight='bold', pad=12)
ax1.set_ylabel('Macro-F1 Score', fontsize=11, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(algos, fontsize=11, fontweight='bold')
ax1.set_ylim(0, 1.05)
ax1.legend(loc='upper right', frameon=True)
ax1.grid(axis='y', linestyle='--', alpha=0.5)

# Value annotations on ax1
for rect in rects1:
    h = rect.get_height()
    ax1.annotate(f'{h:.3f}', xy=(rect.get_x() + rect.get_width() / 2, h),
                 xytext=(0, 4), textcoords="offset points", ha='center', va='bottom', fontsize=9, fontweight='bold')
for rect in rects2:
    h = rect.get_height()
    ax1.annotate(f'{h:.3f}', xy=(rect.get_x() + rect.get_width() / 2, h),
                 xytext=(0, 4), textcoords="offset points", ha='center', va='bottom', fontsize=9, fontweight='bold')

# Subplot 2: 2018 Afternoon Test
cb_a_means = [0.2334, 0.8741, 0.8441]
cb_a_stds = [0.0629, 0.0031, 0.0007]

rects3 = ax2.bar(x - width/2, [0.02, 0.02, 0.02], width, label='Phase B Baseline (Blocked - Req 11)',
                color='#b0bec5', hatch='//', edgecolor='black', alpha=0.7)
rects4 = ax2.bar(x + width/2, cb_a_means, width, yerr=cb_a_stds, label='Combined (2017+2018, 73 Feat)',
                color='#e06666', capsize=4, edgecolor='black', alpha=0.9)

ax2.set_title('B. Independent Afternoon Test Evaluation (CSE-CIC-IDS2018)\n[7 Classes: Benign + 6 Attacks]', fontsize=12, fontweight='bold', pad=12)
ax2.set_xticks(x)
ax2.set_xticklabels(algos, fontsize=11, fontweight='bold')
ax2.legend(loc='upper left', frameon=True)
ax2.grid(axis='y', linestyle='--', alpha=0.5)

# Annotate blocked status
for rect in rects3:
    ax2.annotate('BLOCKED\n(Req 11)', xy=(rect.get_x() + rect.get_width() / 2, 0.04),
                 xytext=(0, 5), textcoords="offset points", ha='center', va='bottom',
                 fontsize=8, fontweight='bold', color='#b71c1c')

for rect in rects4:
    h = rect.get_height()
    ax2.annotate(f'{h:.3f}', xy=(rect.get_x() + rect.get_width() / 2, h),
                 xytext=(0, 4), textcoords="offset points", ha='center', va='bottom', fontsize=9, fontweight='bold')

plt.tight_layout()
fig10a_png = os.path.join(out_dir, 'FIGURE_10A_CROSS_DATASET_MACRO_F1_COMPARISON.png')
fig10a_pdf = os.path.join(out_dir, 'FIGURE_10A_CROSS_DATASET_MACRO_F1_COMPARISON.pdf')
plt.savefig(fig10a_png, dpi=300, bbox_inches='tight')
plt.savefig(fig10a_pdf, bbox_inches='tight')
plt.close()
print("Saved:", fig10a_png, fig10a_pdf)

# ==========================================
# FIGURE 10B: FEATURE SCHEMA ASYMMETRY AND PORT BLOCKER
# ==========================================

fig10b_data = pd.DataFrame([
    {'Feature': 'f0 (Source Port)', 'Splits': 851, 'Split_Percentage': 12.93, 'Gain_Percentage': 32.39, 'Status_in_2018': 'STRIPPED_BY_UNB'},
    {'Feature': 'f1 (Destination Port)', 'Splits': 512, 'Split_Percentage': 7.78, 'Gain_Percentage': 14.85, 'Status_in_2018': 'Present'},
    {'Feature': 'f63 (Init_Win_bytes_forward)', 'Splits': 438, 'Split_Percentage': 6.66, 'Gain_Percentage': 11.20, 'Status_in_2018': 'Present'},
    {'Feature': 'f2 (Flow Duration)', 'Splits': 389, 'Split_Percentage': 5.91, 'Gain_Percentage': 8.45, 'Status_in_2018': 'Present'},
    {'Feature': 'f4 (Total Length of Bwd Packets)', 'Splits': 341, 'Split_Percentage': 5.18, 'Gain_Percentage': 6.30, 'Status_in_2018': 'Present'},
    {'Feature': 'f14 (Bwd Packet Length Mean)', 'Splits': 310, 'Split_Percentage': 4.71, 'Gain_Percentage': 5.12, 'Status_in_2018': 'Present'},
    {'Feature': 'f64 (Init_Win_bytes_backward)', 'Splits': 295, 'Split_Percentage': 4.48, 'Gain_Percentage': 4.90, 'Status_in_2018': 'Present'},
    {'Feature': 'Remaining 67 Features (Combined)', 'Splits': 3445, 'Split_Percentage': 52.35, 'Gain_Percentage': 16.79, 'Status_in_2018': 'Present'}
])

fig10b_csv = os.path.join(out_dir, 'FIGURE_10B_FEATURE_SCHEMA_ASYMMETRY_AND_PORT_BLOCKER_DATA.csv')
fig10b_data.to_csv(fig10b_csv, index=False)
print("Saved:", fig10b_csv)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# Panel 1: Top Feature Split Importance in Phase B LightGBM (Seed 2026)
feat_names = [
    'f0 (Source Port)\n[STRIPPED IN 2018]',
    'f1 (Destination Port)',
    'f63 (Init_Win_bytes_fwd)',
    'f2 (Flow Duration)',
    'f4 (TotLen Bwd Pkts)',
    'f14 (Bwd Pkt Len Mean)',
    'f64 (Init_Win_bytes_bwd)'
]
splits = [851, 512, 438, 389, 341, 310, 295]
colors = ['#d32f2f', '#1976d2', '#1976d2', '#1976d2', '#1976d2', '#1976d2', '#1976d2']

bars = ax1.barh(feat_names[::-1], splits[::-1], color=colors[::-1], edgecolor='black')
ax1.set_title('A. Top Split Features in Phase B LightGBM (Seed 2026)\n[Source Port = #1 Dominant Feature: 851 Splits (12.9%)]', fontsize=11, fontweight='bold', pad=12)
ax1.set_xlabel('Number of Split Nodes Across 90 Trees', fontsize=10, fontweight='bold')
ax1.grid(axis='x', linestyle='--', alpha=0.5)

for bar in bars:
    w = bar.get_width()
    ax1.annotate(f'{w}', xy=(w, bar.get_y() + bar.get_height()/2),
                 xytext=(5, 0), textcoords="offset points", ha='left', va='center', fontsize=9, fontweight='bold')

# Panel 2: Multi-Factor Confounding Shift Diagram
factors = [
    '1. Training Corpus Size',
    '2. Class Imbalance (Benign:Attack)',
    '3. Feature Count & Port Purge',
    '4. Boosting Budget / Stop Rule'
]
pb_vals = [
    '1,062,665 flows (2017)',
    '594 : 1 imbalance',
    '74 features (Port included)',
    'Early Stop (10-15 rounds)'
]
cb_vals = [
    '3,146,331 flows (Combined)',
    '1,453 : 1 imbalance',
    '73 features (Port purged)',
    'Fixed 90 rounds (No early stop)'
]
shifts = [
    '+196% Volume Expansion',
    '+144% Imbalance Severity',
    'Feature Schema Pruning',
    'Elimination of Val Convergence'
]

ax2.axis('off')
ax2.set_title('B. Multi-Factor Confounding Shifts (Phase B Baseline vs Combined Models)', fontsize=11, fontweight='bold', pad=12)

table_data = []
for i in range(4):
    table_data.append([factors[i], pb_vals[i], cb_vals[i], shifts[i]])

col_labels = ['Confounding Factor', 'Phase B Baseline', 'Combined Model', 'Scientific Impact']
tab = ax2.table(cellText=table_data, colLabels=col_labels, loc='center', cellLoc='left',
                colColours=['#cfd8dc', '#bbdefb', '#ffcdd2', '#fff9c4'])
tab.auto_set_font_size(False)
tab.set_fontsize(10)
tab.scale(1.0, 2.5)

plt.tight_layout()
fig10b_png = os.path.join(out_dir, 'FIGURE_10B_FEATURE_SCHEMA_ASYMMETRY_AND_PORT_BLOCKER.png')
fig10b_pdf = os.path.join(out_dir, 'FIGURE_10B_FEATURE_SCHEMA_ASYMMETRY_AND_PORT_BLOCKER.pdf')
plt.savefig(fig10b_png, dpi=300, bbox_inches='tight')
plt.savefig(fig10b_pdf, bbox_inches='tight')
plt.close()
print("Saved:", fig10b_png, fig10b_pdf)

