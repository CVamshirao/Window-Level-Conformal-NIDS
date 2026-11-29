import os
import shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RECON_DIR = 'results/figures/combined/reconciled'
ARTIFACT_FIG_DIR = r'C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d\figures'

os.makedirs(RECON_DIR, exist_ok=True)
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

print("=== GENERATING RECONCILED PUBLICATION FIGURES ===")

# ==============================================================================
# RECONCILED FIGURE 7: 2018 AFTERNOON TEST GENERALIZATION & CLASS BREAKDOWN
# ==============================================================================
print("[1/2] Rendering Reconciled Figure 7: Afternoon Test Partition Evaluation...")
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
fig7_csv = os.path.join(RECON_DIR, 'FIGURE_7_RECONCILED_AFTERNOON_TEST_METRICS_DATA.csv')
df_fig7.to_csv(fig7_csv, index=False)

fig = plt.figure(figsize=(16, 6), dpi=300)
gs = fig.add_gridspec(1, 3, width_ratios=[2.2, 1.0, 1.0])

# Panel A: 7-Class Classification Performance
ax1 = fig.add_subplot(gs[0, 0])
x = np.arange(len(models))
w = 0.2
ax1.bar(x - 1.5*w, [v * 100 for v in acc], width=w, label='Accuracy (%)', color='#1f77b4', edgecolor='black', alpha=0.9)
ax1.bar(x - 0.5*w, [v * 100 for v in bal_acc], width=w, label='Balanced Acc (%)', color='#ff7f0e', edgecolor='black', alpha=0.9)
ax1.bar(x + 0.5*w, [v * 100 for v in macro_f1], width=w, label='7-Class Macro-F1 (%)', color='#2ca02c', edgecolor='black', alpha=0.9)
ax1.bar(x + 1.5*w, [v * 100 for v in weighted_f1], width=w, label='Weighted F1 (%)', color='#d62728', edgecolor='black', alpha=0.9)

ax1.set_ylabel('Score (%)', fontweight='bold')
ax1.set_title('(A) 7-Class Generalization Metrics (319,916 Flows)', fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(models, rotation=35, ha='right', fontweight='medium')
ax1.grid(axis='y', linestyle='--', alpha=0.4)
ax1.legend(loc='lower left', framealpha=0.9)
ax1.set_ylim([0, 105])

# Panel B: Benign False Alarm Rate (FAR %) on Log Scale
ax2 = fig.add_subplot(gs[0, 1])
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

# Panel C: Reconciled Partition Composition (Resolving 34,552 Flow Transposition)
ax3 = fig.add_subplot(gs[0, 2])
labels_c = ['BENIGN\n(137,926)', 'BOT\n(77,272)', 'FTP-BRUTE\n(52,208)', 'SLOWHTTP\n(37,770)', 'GOLDENEYE\n(11,207)', 'SLOWLORIS\n(2,967)', 'WEB\n(566)']
sizes_c = [137926, 77272, 52208, 37770, 11207, 2967, 566]
colors_c = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2']
wedges, texts, autotexts = ax3.pie(sizes_c, labels=labels_c, autopct='%1.1f%%', startangle=140, colors=colors_c, textprops={'fontsize': 7.5})
for at in autotexts:
    at.set_fontsize(7)
ax3.set_title('(C) Reconciled Partition Composition\nTotal: 319,916 Flows (138k Benign + 182k Attack)', fontweight='bold')

plt.suptitle('Figure 7 (Reconciled): Empirical Generalization, Benign False Alarm Rate & Partition Composition on Independent 2018 Afternoon Test Set', fontweight='bold', y=1.02)
plt.tight_layout()

fig7_png = os.path.join(RECON_DIR, 'FIGURE_7_RECONCILED_AFTERNOON_TEST_METRICS.png')
fig7_pdf = os.path.join(RECON_DIR, 'FIGURE_7_RECONCILED_AFTERNOON_TEST_METRICS.pdf')
plt.savefig(fig7_png, dpi=300, bbox_inches='tight')
plt.savefig(fig7_pdf, bbox_inches='tight')
plt.close()

# Copy to brain artifact directory
shutil.copy2(fig7_png, os.path.join(ARTIFACT_FIG_DIR, 'FIGURE_7_RECONCILED_AFTERNOON_TEST_METRICS.png'))
shutil.copy2(fig7_pdf, os.path.join(ARTIFACT_FIG_DIR, 'FIGURE_7_RECONCILED_AFTERNOON_TEST_METRICS.pdf'))
shutil.copy2(fig7_csv, os.path.join(ARTIFACT_FIG_DIR, 'FIGURE_7_RECONCILED_AFTERNOON_TEST_METRICS_DATA.csv'))
print("Figure 7 rendered and saved.")

# ==============================================================================
# RECONCILED FIGURE 8: OUT-OF-DISTRIBUTION OPEN-WORLD STRESS ROUTING (SEPARATING HOIC & LOIC-UDP)
# ==============================================================================
print("[2/2] Rendering Reconciled Figure 8: Out-of-Distribution Open-World Stress Routing...")
stress_names = [
    'LOIC-HTTP (576,191)\nFeb 20',
    'HOIC (686,012)\nFeb 21',
    'LOIC-UDP (1,730)\nFeb 21',
    'DoS-Hulk (46,214)\n2017 Quarantined'
]

# Catch rates at tau = 0.5 (Mean across seeds)
# LightGBM: Feb20: 22.84%, HOIC: 30.08%, LOIC-UDP: 0.62%, Hulk: 18.05%
# XGBoost: Feb20: 0.08%, HOIC: 0.00%, LOIC-UDP: 0.00%, Hulk: 12.72%
# Random Forest: Feb20: 0.00%, HOIC: 2.36%, LOIC-UDP: 0.00%, Hulk: 0.10%
lgb_catch = [22.84, 30.08, 0.62, 18.05]
xgb_catch = [0.08, 0.00, 0.00, 12.72]
rf_catch = [0.00, 2.36, 0.00, 0.10]

# Routing to BENIGN (Mean across seeds)
lgb_routed_benign = [77.16, 69.92, 99.38, 81.95]
xgb_routed_benign = [99.92, 100.00, 100.00, 87.28]
rf_routed_benign = [100.00, 97.64, 100.00, 99.90]

df_fig8 = pd.DataFrame({
    'Stress_Campaign': ['Feb 20 LOIC-HTTP', 'Feb 21 HOIC', 'Feb 21 LOIC-UDP', '2017 Quarantined DoS-Hulk'],
    'Flow_Count': [576191, 686012, 1730, 46214],
    'LightGBM_Mean_Catch_Rate_Tau_0_5': lgb_catch,
    'XGBoost_Mean_Catch_Rate_Tau_0_5': xgb_catch,
    'Random_Forest_Mean_Catch_Rate_Tau_0_5': rf_catch,
    'LightGBM_Percent_Routed_BENIGN': lgb_routed_benign,
    'XGBoost_Percent_Routed_BENIGN': xgb_routed_benign,
    'Random_Forest_Percent_Routed_BENIGN': rf_routed_benign
})
fig8_csv = os.path.join(RECON_DIR, 'FIGURE_8_RECONCILED_OPENWORLD_STRESS_METRICS_DATA.csv')
df_fig8.to_csv(fig8_csv, index=False)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6), dpi=300)

# Panel A: Open-World Attack Catch Rate at tau = 0.5
x = np.arange(len(stress_names))
w = 0.25
ax1.bar(x - w, lgb_catch, width=w, label='LightGBM (Mean)', color='#ff7f0e', edgecolor='black', alpha=0.9)
ax1.bar(x, xgb_catch, width=w, label='XGBoost (Mean)', color='#2ca02c', edgecolor='black', alpha=0.9)
ax1.bar(x + w, rf_catch, width=w, label='Random Forest (Mean)', color='#1f77b4', edgecolor='black', alpha=0.9)

ax1.set_ylabel('Attack Catch Rate at tau >= 0.5 (%)', fontweight='bold')
ax1.set_title('(A) Open-World Attack Catch Rate at Standard Threshold (tau = 0.5)\n[Strictly Zero Seen During Training]', fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(stress_names, fontweight='medium')
ax1.grid(axis='y', linestyle='--', alpha=0.4)
ax1.legend(loc='upper right', framealpha=0.9)
ax1.set_ylim([0, 40])

for i in range(len(stress_names)):
    ax1.text(x[i] - w, lgb_catch[i] + 0.5, f"{lgb_catch[i]:.1f}%", ha='center', va='bottom', fontsize=8)
    ax1.text(x[i], xgb_catch[i] + 0.5, f"{xgb_catch[i]:.2f}%", ha='center', va='bottom', fontsize=8)
    ax1.text(x[i] + w, rf_catch[i] + 0.5, f"{rf_catch[i]:.2f}%", ha='center', va='bottom', fontsize=8)

# Panel B: Attack Traffic Misrouted as BENIGN (Class 0)
ax2.bar(x - w, lgb_routed_benign, width=w, label='LightGBM (Mean)', color='#ff7f0e', edgecolor='black', alpha=0.9)
ax2.bar(x, xgb_routed_benign, width=w, label='XGBoost (Mean)', color='#2ca02c', edgecolor='black', alpha=0.9)
ax2.bar(x + w, rf_routed_benign, width=w, label='Random Forest (Mean)', color='#1f77b4', edgecolor='black', alpha=0.9)

ax2.set_ylabel('Percent Routed to BENIGN (Class 0) [%]', fontweight='bold')
ax2.set_title('(B) Silent Failure Mode: Novel Attack Flows Misclassified as BENIGN\n[Closed-Set Classifier Blind Spot]', fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(stress_names, fontweight='medium')
ax2.grid(axis='y', linestyle='--', alpha=0.4)
ax2.axhline(95.0, color='red', linestyle=':', label='95% Silent Failure Ceiling')
ax2.legend(loc='lower right', framealpha=0.9)
ax2.set_ylim([0, 110])

for i in range(len(stress_names)):
    ax2.text(x[i] - w, lgb_routed_benign[i] + 1.0, f"{lgb_routed_benign[i]:.1f}%", ha='center', va='bottom', fontsize=8)
    ax2.text(x[i], xgb_routed_benign[i] + 1.0, f"{xgb_routed_benign[i]:.1f}%", ha='center', va='bottom', fontsize=8)
    ax2.text(x[i] + w, rf_routed_benign[i] + 1.0, f"{rf_routed_benign[i]:.1f}%", ha='center', va='bottom', fontsize=8)

plt.suptitle('Figure 8 (Reconciled): Open-World Attack Catch Rates & Closed-Set Silent Routing Failure Modes Across Zero-Day Campaigns', fontweight='bold', y=1.02)
plt.tight_layout()

fig8_png = os.path.join(RECON_DIR, 'FIGURE_8_RECONCILED_OPENWORLD_STRESS_METRICS.png')
fig8_pdf = os.path.join(RECON_DIR, 'FIGURE_8_RECONCILED_OPENWORLD_STRESS_METRICS.pdf')
plt.savefig(fig8_png, dpi=300, bbox_inches='tight')
plt.savefig(fig8_pdf, bbox_inches='tight')
plt.close()

# Copy to brain artifact directory
shutil.copy2(fig8_png, os.path.join(ARTIFACT_FIG_DIR, 'FIGURE_8_RECONCILED_OPENWORLD_STRESS_METRICS.png'))
shutil.copy2(fig8_pdf, os.path.join(ARTIFACT_FIG_DIR, 'FIGURE_8_RECONCILED_OPENWORLD_STRESS_METRICS.pdf'))
shutil.copy2(fig8_csv, os.path.join(ARTIFACT_FIG_DIR, 'FIGURE_8_RECONCILED_OPENWORLD_STRESS_METRICS_DATA.csv'))
print("Figure 8 rendered and saved.")
print("=== ALL RECONCILED FIGURES AND CSV TABLES COMMITTED SUCCESSFULLY ===")

