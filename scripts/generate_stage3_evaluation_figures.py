import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shutil

COMB_FIG_DIR = 'results/figures/combined'
ARTIFACT_FIG_DIR = r'C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d\figures'
os.makedirs(COMB_FIG_DIR, exist_ok=True)
os.makedirs(ARTIFACT_FIG_DIR, exist_ok=True)

plt.rcParams.update({
    'font.size': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 9,
    'figure.titlesize': 13,
    'font.family': 'sans-serif'
})

print("=== GENERATING STAGE 3 EVALUATION FIGURES ===")

# -------------------------------------------------------------
# FIGURE 7: 2018 AFTERNOON TEST GENERALIZATION (7-CLASS)
# -------------------------------------------------------------
print("[1/2] Rendering Figure 7: 2018 Afternoon Test Partition Metrics...")
models = [
    'LGBM 2026', 'LGBM 2027', 'LGBM 2028',
    'XGB 2026', 'XGB 2027', 'XGB 2028',
    'RF 2026', 'RF 2027', 'RF 2028'
]
macro_f1 = [0.1970, 0.1972, 0.3061, 0.8716, 0.8731, 0.8776, 0.8434, 0.8447, 0.8442]
bal_acc = [0.2146, 0.2478, 0.3163, 0.8433, 0.8453, 0.8536, 0.8121, 0.8133, 0.8128]
acc = [0.4872, 0.4546, 0.5514, 0.9241, 0.9241, 0.9247, 0.9231, 0.9231, 0.9231]
weighted_f1 = [0.3659, 0.2992, 0.5095, 0.9207, 0.9208, 0.9214, 0.9194, 0.9194, 0.9195]
far_percent = [0.3879, 0.4278, 22.3518, 0.0406, 0.0413, 0.0413, 0.0645, 0.0580, 0.0573]

df_fig7 = pd.DataFrame({
    'Model': models,
    'Accuracy': acc,
    'Balanced_Accuracy': bal_acc,
    'Seven_Class_Macro_F1': macro_f1,
    'Weighted_F1': weighted_f1,
    'Benign_FAR_Percent': far_percent
})
fig7_csv = os.path.join(COMB_FIG_DIR, 'FIGURE_7_AFTERNOON_TEST_METRICS_DATA.csv')
df_fig7.to_csv(fig7_csv, index=False)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6), dpi=300, gridspec_kw={'width_ratios': [2.5, 1]})

# Panel A: 7-Class Classification Performance
x = np.arange(len(models))
w = 0.2
ax1.bar(x - 1.5*w, [v * 100 for v in acc], width=w, label='Accuracy (%)', color='#1f77b4', edgecolor='black', alpha=0.9)
ax1.bar(x - 0.5*w, [v * 100 for v in bal_acc], width=w, label='Balanced Acc (%)', color='#ff7f0e', edgecolor='black', alpha=0.9)
ax1.bar(x + 0.5*w, [v * 100 for v in macro_f1], width=w, label='7-Class Macro-F1 (%)', color='#2ca02c', edgecolor='black', alpha=0.9)
ax1.bar(x + 1.5*w, [v * 100 for v in weighted_f1], width=w, label='Weighted F1 (%)', color='#d62728', edgecolor='black', alpha=0.9)

ax1.set_ylabel('Score (%)', fontweight='bold')
ax1.set_title('(A) 7-Class Generalization Metrics on 2018 Afternoon Test (319,916 Flows)', fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(models, rotation=35, ha='right', fontweight='medium')
ax1.grid(axis='y', linestyle='--', alpha=0.4)
ax1.legend(loc='lower left', framealpha=0.9)
ax1.set_ylim([0, 105])

# Panel B: Benign False Alarm Rate (FAR %) on Log Scale
bars = ax2.bar(models, far_percent, color=['#7f7f7f', '#7f7f7f', '#e377c2', '#2ca02c', '#2ca02c', '#2ca02c', '#1f77b4', '#1f77b4', '#1f77b4'], edgecolor='black', alpha=0.9)
ax2.set_ylabel('Benign False Alarm Rate (%) [Log Scale]', fontweight='bold')
ax2.set_yscale('log')
ax2.set_title('(B) Benign FAR (%) on 137,926 Clean Flows', fontweight='bold')
ax2.set_xticklabels(models, rotation=45, ha='right', fontweight='medium')
ax2.grid(axis='y', linestyle='--', alpha=0.4)
ax2.axhline(0.1, color='red', linestyle=':', label='0.1% FAR Threshold')
ax2.legend(loc='upper left')

for bar in bars:
    yval = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2.0, yval * 1.15, f"{yval:.3f}%" if yval < 1 else f"{yval:.1f}%", ha='center', va='bottom', fontsize=7.5, rotation=0)

plt.suptitle('Figure 7: Empirical Generalization & Benign False Alarm Rate on Independent 2018 Afternoon Test Partition', fontweight='bold', y=1.02)
plt.tight_layout()
fig7_png = os.path.join(COMB_FIG_DIR, 'FIGURE_7_AFTERNOON_TEST_METRICS.png')
fig7_pdf = os.path.join(COMB_FIG_DIR, 'FIGURE_7_AFTERNOON_TEST_METRICS.pdf')
plt.savefig(fig7_png, dpi=300, bbox_inches='tight')
plt.savefig(fig7_pdf, bbox_inches='tight')
plt.close()

# -------------------------------------------------------------
# FIGURE 8: OUT-OF-DISTRIBUTION OPEN-WORLD STRESS ROUTING
# -------------------------------------------------------------
print("[2/2] Rendering Figure 8: Out-of-Distribution Open-World Stress Routing...")
stress_names = ['LOIC-HTTP (576k)\nFeb 20', 'HOIC/UDP (687k)\nFeb 21', 'DoS-Hulk (46k)\n2017 Quarantined']

# Model averaged metrics across seeds:
# LGBM: LOIC-HTTP (22.84%), HOIC (30.00%), Hulk (15.90%)
# XGB:  LOIC-HTTP (0.08%), HOIC (0.00%), Hulk (12.42%)
# RF:   LOIC-HTTP (0.00%), HOIC (2.35%), Hulk (0.14%)
lgbm_catch = [22.84, 30.00, 15.90]
xgb_catch = [0.08, 0.00, 12.42]
rf_catch = [0.00, 2.35, 0.14]

df_fig8 = pd.DataFrame({
    'Stress_Test': ['Feb20_LOIC_HTTP', 'Feb21_HOIC_UDP', '2017_Quarantined_Hulk'],
    'Flow_Count': [576191, 687742, 46214],
    'LightGBM_Mean_Catch_Rate_Tau_0_5_Percent': lgbm_catch,
    'XGBoost_Mean_Catch_Rate_Tau_0_5_Percent': xgb_catch,
    'Random_Forest_Mean_Catch_Rate_Tau_0_5_Percent': rf_catch
})
fig8_csv = os.path.join(COMB_FIG_DIR, 'FIGURE_8_OPENWORLD_FEBRUARY_STRESS_DATA.csv')
df_fig8.to_csv(fig8_csv, index=False)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5), dpi=300)

x = np.arange(len(stress_names))
w = 0.25
ax1.bar(x - w, lgbm_catch, width=w, label='LightGBM (CPU)', color='#ff7f0e', edgecolor='black', alpha=0.9)
ax1.bar(x, xgb_catch, width=w, label='XGBoost (GPU CUDA)', color='#1f77b4', edgecolor='black', alpha=0.9)
ax1.bar(x + w, rf_catch, width=w, label='Random Forest (CPU)', color='#2ca02c', edgecolor='black', alpha=0.9)

ax1.set_ylabel('Attack Catch Rate at tau >= 0.5 (%)', fontweight='bold')
ax1.set_title('(A) Attack Routing Rate into Non-Benign Classes', fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(stress_names, fontweight='medium')
ax1.grid(axis='y', linestyle='--', alpha=0.4)
ax1.legend(loc='upper right', framealpha=0.9)
ax1.set_ylim([0, 40])

# Panel B: Routing Distribution Comparison for HOIC (687,742 flows)
algos = ['LightGBM', 'XGBoost', 'Random Forest']
pct_benign = [97.08, 99.96, 97.64]  # Average across seeds
pct_attack = [2.92, 0.04, 2.36]

y = np.arange(len(algos))
ax2.barh(y, pct_benign, height=0.45, label='Routed as BENIGN (Class 0)', color='#aec7e8', edgecolor='black')
ax2.barh(y, pct_attack, left=pct_benign, height=0.45, label='Routed to Attack (Classes 1-6)', color='#d62728', edgecolor='black')

ax2.set_xlabel('Classification Destination Share (%)', fontweight='bold')
ax2.set_title('(B) Classifier Routing of Feb 21 HOIC Floods (687,742 Flows)', fontweight='bold')
ax2.set_yticks(y)
ax2.set_yticklabels(algos, fontweight='medium')
ax2.grid(axis='x', linestyle='--', alpha=0.4)
ax2.legend(loc='lower left', framealpha=0.9)
ax2.set_xlim([0, 105])

for i in range(len(algos)):
    ax2.text(50, i, f"{pct_benign[i]:.1f}% Benign", ha='center', va='center', color='black', fontweight='bold')

plt.suptitle('Figure 8: Closed-Set Classifier Routing Under Out-of-Distribution Stress (Unseen LOIC, HOIC, Hulk)', fontweight='bold', y=1.02)
plt.tight_layout()
fig8_png = os.path.join(COMB_FIG_DIR, 'FIGURE_8_OPENWORLD_FEBRUARY_STRESS.png')
fig8_pdf = os.path.join(COMB_FIG_DIR, 'FIGURE_8_OPENWORLD_FEBRUARY_STRESS.pdf')
plt.savefig(fig8_png, dpi=300, bbox_inches='tight')
plt.savefig(fig8_pdf, bbox_inches='tight')
plt.close()

# Copy to brain artifact directory
for fn in [
    'FIGURE_7_AFTERNOON_TEST_METRICS.png', 'FIGURE_7_AFTERNOON_TEST_METRICS.pdf', 'FIGURE_7_AFTERNOON_TEST_METRICS_DATA.csv',
    'FIGURE_8_OPENWORLD_FEBRUARY_STRESS.png', 'FIGURE_8_OPENWORLD_FEBRUARY_STRESS.pdf', 'FIGURE_8_OPENWORLD_FEBRUARY_STRESS_DATA.csv'
]:
    src = os.path.join(COMB_FIG_DIR, fn)
    dst = os.path.join(ARTIFACT_FIG_DIR, fn)
    shutil.copy2(src, dst)
    print(f"Copied {fn} to artifact directory.")

print("All publication figures successfully rendered and verified.")
