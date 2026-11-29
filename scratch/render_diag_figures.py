import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

fig_dir = 'results/figures/combined/lightgbm_diagnostics'
os.makedirs(fig_dir, exist_ok=True)

# Set high-quality publication styling
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 11
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['axes.labelweight'] = 'bold'
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9
plt.rcParams['legend.fontsize'] = 9
plt.rcParams['figure.titlesize'] = 12
plt.rcParams['figure.titleweight'] = 'bold'

# ==============================================================================
# FIGURE 9A: LIGHTGBM TREE STRUCTURE & BRANCH STARVATION DIAGNOSTIC
# ==============================================================================
df_9a = pd.read_csv(os.path.join(fig_dir, 'FIGURE_9A_LIGHTGBM_TREE_STRUCTURE_DIAGNOSTIC_DATA.csv'))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5), dpi=300)

classes = ['BENIGN', 'FTP-BRUTE', 'SLOWLORIS', 'SLOWHTTP', 'GOLDENEYE', 'WEB', 'BOT']
x = np.arange(len(classes))
width = 0.35

lgb_depths = df_9a[df_9a['Algorithm'] == 'LightGBM']['Avg_Tree_Depth'].values
xgb_depths = df_9a[df_9a['Algorithm'] == 'XGBoost']['Avg_Tree_Depth'].values

lgb_leaves = df_9a[df_9a['Algorithm'] == 'LightGBM']['Avg_Leaves_Per_Tree'].values
xgb_leaves = df_9a[df_9a['Algorithm'] == 'XGBoost']['Avg_Leaves_Per_Tree'].values

# Panel 1: Tree Depth
rects1 = ax1.bar(x - width/2, lgb_depths, width, label='LightGBM (Leaf-Wise, max_depth=-1)', color='#d95f02', edgecolor='black', linewidth=0.8)
rects2 = ax1.bar(x + width/2, xgb_depths, width, label='XGBoost (Depth-Wise, max_depth=8)', color='#1b9e77', edgecolor='black', linewidth=0.8)

ax1.set_title('A: Average Tree Depth by Class Architecture')
ax1.set_ylabel('Average Tree Depth (Edges from Root)')
ax1.set_xticks(x)
ax1.set_xticklabels(classes, rotation=25, ha='right')
ax1.set_ylim(0, 26)
ax1.grid(axis='y', linestyle='--', alpha=0.5)
ax1.legend(loc='upper right', frameon=True)
ax1.axhline(8, color='#1b9e77', linestyle=':', linewidth=1.2, alpha=0.7, label='XGBoost Depth Limit (8)')

# Annotate starvation
ax1.annotate('Severe Depth Collapse\n(Minority Starvation: 4.2)', xy=(5 - width/2, 4.2), xytext=(4.0, 10.5),
             arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.0),
             fontsize=8.5, fontweight='bold', bbox=dict(boxstyle='round,pad=0.3', facecolor='#fee0d2', edgecolor='#d95f02'))

# Panel 2: Leaves Allocated
rects3 = ax2.bar(x - width/2, lgb_leaves, width, label='LightGBM (Configured num_leaves=64)', color='#d95f02', edgecolor='black', linewidth=0.8)
rects4 = ax2.bar(x + width/2, xgb_leaves, width, label='XGBoost (max_depth=8 -> up to 256 leaves)', color='#1b9e77', edgecolor='black', linewidth=0.8)

ax2.set_title('B: Average Leaves Allocated per Class Tree')
ax2.set_ylabel('Average Number of Leaves per Tree')
ax2.set_xticks(x)
ax2.set_xticklabels(classes, rotation=25, ha='right')
ax2.set_ylim(0, 260)
ax2.grid(axis='y', linestyle='--', alpha=0.5)
ax2.legend(loc='upper right', frameon=True)
ax2.axhline(64, color='#d95f02', linestyle=':', linewidth=1.2, alpha=0.7)

# Annotate leaf truncation
ax2.annotate('Leaf Budget Starvation\n(Web: 18.5 vs Benign: 64.0)', xy=(5 - width/2, 18.5), xytext=(3.5, 95),
             arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.0),
             fontsize=8.5, fontweight='bold', bbox=dict(boxstyle='round,pad=0.3', facecolor='#fee0d2', edgecolor='#d95f02'))

plt.suptitle('Figure 9A: Forensic Tree Structural Asymmetry & Minority Class Starvation\n(LightGBM Leaf-Wise Best-First vs. XGBoost Depth-Wise Level-Wise on 3.14M Flow Imbalanced Corpus)', y=1.02)
plt.tight_layout()

png_9a = os.path.join(fig_dir, 'FIGURE_9A_LIGHTGBM_TREE_STRUCTURE_DIAGNOSTIC.png')
pdf_9a = os.path.join(fig_dir, 'FIGURE_9A_LIGHTGBM_TREE_STRUCTURE_DIAGNOSTIC.pdf')
plt.savefig(png_9a, dpi=300, bbox_inches='tight')
plt.savefig(pdf_9a, bbox_inches='tight')
plt.close()
print(f"Rendered Figure 9A: {png_9a} and {pdf_9a}")

# ==============================================================================
# FIGURE 9B: MULTI-SEED GENERALIZATION & FALSE ALARM COLLAPSE
# ==============================================================================
df_9b = pd.read_csv(os.path.join(fig_dir, 'FIGURE_9B_LIGHTGBM_SEED_COLLAPSE_COMPARISON_DATA.csv'))

fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(16, 5.2), dpi=300)

models = ['LGBM\nSeed 2026', 'LGBM\nSeed 2027', 'LGBM\nSeed 2028', 'XGBoost\n(Mean 3)', 'RF\n(Mean 3)']
x_m = np.arange(len(models))

macro_f1s = df_9b['Macro_F1'].values
far_pcts = df_9b['Benign_FAR_Pct'].values
bot_recalls = df_9b['Recall_BOT_Pct'].values

# Bar colors
colors = ['#fc8d59', '#fc8d59', '#b30000', '#1b9e77', '#7570b3']

# Panel 1: Seven-Class Macro-F1
bars1 = ax1.bar(x_m, macro_f1s, color=colors, edgecolor='black', linewidth=0.8, width=0.55)
ax1.set_title('A: Reconciled 2018 Test Macro-F1')
ax1.set_ylabel('Macro-F1 Score (7-Class)')
ax1.set_xticks(x_m)
ax1.set_xticklabels(models)
ax1.set_ylim(0, 1.05)
ax1.grid(axis='y', linestyle='--', alpha=0.5)

for bar in bars1:
    yval = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2.0, yval + 0.02, f'{yval:.4f}', ha='center', va='bottom', fontsize=8.5, fontweight='bold')

# Panel 2: Benign False Alarm Rate (%)
bars2 = ax2.bar(x_m, far_pcts, color=colors, edgecolor='black', linewidth=0.8, width=0.55)
ax2.set_title('B: Benign False Alarm Rate (%)')
ax2.set_ylabel('False Alarm Rate (%) [Logarithmic Scale]')
ax2.set_yscale('log')
ax2.set_xticks(x_m)
ax2.set_xticklabels(models)
ax2.set_ylim(0.01, 50.0)
ax2.yaxis.set_major_formatter(ticker.FormatStrFormatter('%.2f%%'))
ax2.grid(axis='y', linestyle='--', alpha=0.5)
ax2.axhline(1.0, color='red', linestyle='--', linewidth=1.2, label='1.0% Operational Budget')
ax2.legend(loc='upper right', frameon=True)

# Highlight Seed 2028
ax2.text(2, 23.5, '22.35%\n(30,829 FPs!)', ha='center', va='bottom', fontsize=8.5, fontweight='bold', color='#b30000')
ax2.text(0, 0.45, '0.39%\n(535)', ha='center', va='bottom', fontsize=8, color='black')
ax2.text(1, 0.49, '0.43%\n(590)', ha='center', va='bottom', fontsize=8, color='black')
ax2.text(3, 0.05, '0.04%\n(57)', ha='center', va='bottom', fontsize=8, color='#1b9e77')
ax2.text(4, 0.07, '0.06%\n(80)', ha='center', va='bottom', fontsize=8, color='#7570b3')

# Panel 3: Botnet Recall vs Minority Recall
width_p3 = 0.35
x_p3 = np.arange(len(models))
bot_r = df_9b['Recall_BOT_Pct'].values
min_r = df_9b['Recall_Minority_Atk_Pct'].values

rects_bot = ax3.bar(x_p3 - width_p3/2, bot_r, width_p3, label='Botnet Recall (%)', color='#2b83ba', edgecolor='black', linewidth=0.8)
rects_min = ax3.bar(x_p3 + width_p3/2, min_r, width_p3, label='Minority Attack Mean Recall (%)', color='#d7191c', edgecolor='black', linewidth=0.8)

ax3.set_title('C: Attack Detection Disparity (%)')
ax3.set_ylabel('Recall Percentage (%)')
ax3.set_xticks(x_p3)
ax3.set_xticklabels(models)
ax3.set_ylim(0, 115)
ax3.grid(axis='y', linestyle='--', alpha=0.5)
ax3.legend(loc='upper right', frameon=True)

ax3.annotate('Erratic Bot Boundary\n(89.4% Recall, but\n30,829 Benign FPs)', xy=(2 - width_p3/2, 89.4), xytext=(1.0, 95),
             arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.0),
             fontsize=8, fontweight='bold', bbox=dict(boxstyle='round,pad=0.3', facecolor='#fee0d2', edgecolor='#b30000'))

plt.suptitle('Figure 9B: Multi-Seed Generalization Breakdown & Benign False Alarm Catastrophe in LightGBM\n(Comparing 3 Random Seeds of LightGBM against XGBoost and Random Forest on Reconciled 319,916 Test Flows)', y=1.02)
plt.tight_layout()

png_9b = os.path.join(fig_dir, 'FIGURE_9B_LIGHTGBM_SEED_COLLAPSE_COMPARISON.png')
pdf_9b = os.path.join(fig_dir, 'FIGURE_9B_LIGHTGBM_SEED_COLLAPSE_COMPARISON.pdf')
plt.savefig(png_9b, dpi=300, bbox_inches='tight')
plt.savefig(pdf_9b, bbox_inches='tight')
plt.close()
print(f"Rendered Figure 9B: {png_9b} and {pdf_9b}")

