import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Define output directory
COMB_FIG_DIR = 'results/figures/combined'
os.makedirs(COMB_FIG_DIR, exist_ok=True)

# Set global matplotlib styles for publication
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

print("=================================================================")
print("=== GENERATING PUBLICATION FIGURES: COMBINED DATASET PIPELINE ===")
print("=================================================================")

# -----------------------------------------------------------------
# FIGURE 1: 6-Monitored-Attack-Class Holdout Generalization (Macro-F1 & Accuracy)
# -----------------------------------------------------------------
print("[1/6] Rendering Figure 1: 6-Monitored-Attack-Class Holdout Performance...")
models = [
    'LGBM 2026', 'LGBM 2027', 'LGBM 2028',
    'XGB 2026', 'XGB 2027', 'XGB 2028',
    'RF 2026', 'RF 2027', 'RF 2028'
]
acc = [0.2390, 0.2135, 0.2394, 0.8656, 0.8710, 0.8747, 0.8461, 0.8477, 0.8456]
bal_acc = [0.1380, 0.1252, 0.2924, 0.7542, 0.7589, 0.7635, 0.7344, 0.7358, 0.7339]
macro_f1 = [0.1720, 0.1519, 0.2787, 0.7615, 0.7728, 0.7763, 0.7573, 0.7603, 0.7572]
weighted_f1 = [0.2893, 0.2576, 0.3196, 0.8733, 0.8822, 0.8877, 0.8680, 0.8710, 0.8679]

df_fig1 = pd.DataFrame({
    'Model': models,
    'Accuracy': acc,
    'Balanced_Accuracy': bal_acc,
    'Six_Class_Attack_Macro_F1': macro_f1,
    'Weighted_F1': weighted_f1
})
df_fig1.to_csv(os.path.join(COMB_FIG_DIR, 'FIGURE_1_HOLDOUT_METRICS_DATA.csv'), index=False)

fig, ax = plt.subplots(figsize=(12, 6), dpi=300)
x = np.arange(len(models))
w = 0.2
ax.bar(x - 1.5*w, [v * 100 for v in acc], width=w, label='Accuracy (%)', color='#1f77b4', edgecolor='black', alpha=0.9)
ax.bar(x - 0.5*w, [v * 100 for v in bal_acc], width=w, label='Balanced Acc (%)', color='#ff7f0e', edgecolor='black', alpha=0.9)
ax.bar(x + 0.5*w, [v * 100 for v in macro_f1], width=w, label='6-Monitored-Attack Macro-F1 (%)', color='#2ca02c', edgecolor='black', alpha=0.9)
ax.bar(x + 1.5*w, [v * 100 for v in weighted_f1], width=w, label='Weighted-F1 (%)', color='#d62728', edgecolor='black', alpha=0.9)

ax.set_ylabel('Score (%)', fontweight='bold')
ax.set_title('Figure 1: Six-Monitored-Attack-Class Holdout Performance Across 9 Combined Models (6,704 Flows, No Benign)', fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(models, rotation=30, ha='right', fontweight='bold')
ax.set_ylim(0, 105)
ax.grid(axis='y', linestyle='--', alpha=0.4)
ax.legend(loc='upper left', framealpha=0.95)

# Add algorithm group annotations
ax.axvline(2.5, color='gray', linestyle=':', linewidth=1.5)
ax.axvline(5.5, color='gray', linestyle=':', linewidth=1.5)
ax.text(1.0, 97, 'LightGBM (CPU)', ha='center', fontsize=11, fontweight='bold', bbox=dict(boxstyle='round,pad=0.3', facecolor='#f0f0f0', edgecolor='gray'))
ax.text(4.0, 97, 'XGBoost (GPU CUDA)', ha='center', fontsize=11, fontweight='bold', bbox=dict(boxstyle='round,pad=0.3', facecolor='#e6f2ff', edgecolor='#1f77b4'))
ax.text(7.0, 97, 'Random Forest (CPU)', ha='center', fontsize=11, fontweight='bold', bbox=dict(boxstyle='round,pad=0.3', facecolor='#eafaf1', edgecolor='#2ca02c'))

plt.tight_layout()
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_1_HOLDOUT_METRICS.png'), dpi=300)
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_1_HOLDOUT_METRICS.pdf'))
plt.close(fig)

# -----------------------------------------------------------------
# FIGURE 2: Training Duration Comparison (CPU vs GPU CUDA)
# -----------------------------------------------------------------
print("[2/6] Rendering Figure 2: Training Duration Comparison...")
durations = [313.9, 346.1, 307.3, 42.2, 41.6, 40.0, 1383.8, 1816.3, 1812.5]
devices = ['CPU (2 threads)', 'CPU (2 threads)', 'CPU (2 threads)', 'NVIDIA T4 GPU', 'NVIDIA T4 GPU', 'NVIDIA T4 GPU', 'CPU (2 threads)', 'CPU (2 threads)', 'CPU (2 threads)']
colors = ['#1f77b4', '#1f77b4', '#1f77b4', '#2ca02c', '#2ca02c', '#2ca02c', '#ff7f0e', '#ff7f0e', '#ff7f0e']

df_fig2 = pd.DataFrame({
    'Model': models,
    'Duration_Seconds': durations,
    'Duration_Minutes': [round(d/60, 2) for d in durations],
    'Hardware_Device': devices
})
df_fig2.to_csv(os.path.join(COMB_FIG_DIR, 'FIGURE_2_TRAINING_DURATION_DATA.csv'), index=False)

fig, ax = plt.subplots(figsize=(11, 5.5), dpi=300)
bars = ax.bar(models, [d/60 for d in durations], color=colors, edgecolor='black', alpha=0.88, width=0.55)
ax.set_ylabel('Training Time (Minutes)', fontweight='bold')
ax.set_title('Figure 2: Sequential Training Wall-Clock Time on Combined Corpus (3.15M Flows)', fontweight='bold')
ax.set_xticks(range(len(models)))
ax.set_xticklabels(models, rotation=30, ha='right', fontweight='bold')
ax.grid(axis='y', linestyle='--', alpha=0.4)

for bar, d in zip(bars, durations):
    yval = bar.get_height()
    if yval < 1.5:
        ax.text(bar.get_x() + bar.get_width()/2.0, yval + 0.5, f"{d:.1f}s\n({d/60:.2f}m)", ha='center', va='bottom', fontsize=8.5, fontweight='bold', color='#1b5e20')
    else:
        ax.text(bar.get_x() + bar.get_width()/2.0, yval + 0.5, f"{d/60:.1f}m\n({d:.0f}s)", ha='center', va='bottom', fontsize=8.5, fontweight='bold')

ax.set_ylim(0, 36)
plt.tight_layout()
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_2_TRAINING_DURATION.png'), dpi=300)
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_2_TRAINING_DURATION.pdf'))
plt.close(fig)

# -----------------------------------------------------------------
# FIGURE 3: Memory Safeguard & Host RAM Peak Utilization
# -----------------------------------------------------------------
print("[3/6] Rendering Figure 3: Memory Safety Margin Analysis...")
peak_ram = [6.80, 6.85, 6.82, 6.35, 6.33, 6.37, 6.76, 5.12, 4.97]
ceiling = [9.50] * len(models)
total_ram = [12.67] * len(models)

df_fig3 = pd.DataFrame({
    'Model': models,
    'Peak_RAM_GB': peak_ram,
    'Emergency_Ceiling_GB': ceiling,
    'Total_System_RAM_GB': total_ram,
    'Safety_Margin_Below_Ceiling_GB': [round(9.50 - p, 2) for p in peak_ram]
})
df_fig3.to_csv(os.path.join(COMB_FIG_DIR, 'FIGURE_3_MEMORY_GUARD_DATA.csv'), index=False)

fig, ax = plt.subplots(figsize=(11, 5.5), dpi=300)
x = np.arange(len(models))
ax.bar(x, peak_ram, width=0.5, label='Measured Peak Host RAM (GB)', color='#3498db', edgecolor='black', alpha=0.85)
ax.axhline(9.50, color='#e74c3c', linestyle='--', linewidth=2.0, label='MainProcessMemoryGuard Emergency Ceiling (9.50 GB)')
ax.axhline(12.67, color='#7f8c8d', linestyle=':', linewidth=1.5, label='Physical System RAM (12.67 GB)')

ax.set_ylabel('Host System Memory (GB)', fontweight='bold')
ax.set_title('Figure 3: Host RAM Headroom & Memory Safeguard Compliance Across All 9 Models', fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(models, rotation=30, ha='right', fontweight='bold')
ax.set_ylim(0, 14.5)
ax.grid(axis='y', linestyle='--', alpha=0.4)
ax.legend(loc='upper right', framealpha=0.95)

for i, p in enumerate(peak_ram):
    margin = 9.50 - p
    ax.text(i, p + 0.3, f"{p:.2f}G\n(+{margin:.1f}G)", ha='center', va='bottom', fontsize=8, fontweight='bold', color='#1a5276')

plt.tight_layout()
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_3_MEMORY_GUARD.png'), dpi=300)
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_3_MEMORY_GUARD.pdf'))
plt.close(fig)

# -----------------------------------------------------------------
# FIGURE 4: Model Checkpoint Serialization Sizes & SHA-256 Digest Registry
# -----------------------------------------------------------------
print("[4/6] Rendering Figure 4: Model Checkpoint File Sizes...")
file_sizes_mb = [4012310 / 1e6, 4344454 / 1e6, 3577274 / 1e6, 3650625 / 1e6, 3613647 / 1e6, 3533634 / 1e6, 7936290 / 1e6, 7974177 / 1e6, 7912080 / 1e6]
formats = ['LightGBM (.txt)', 'LightGBM (.txt)', 'LightGBM (.txt)', 'XGBoost (.json)', 'XGBoost (.json)', 'XGBoost (.json)', 'Random Forest (.joblib)', 'Random Forest (.joblib)', 'Random Forest (.joblib)']

df_fig4 = pd.DataFrame({
    'Model': models,
    'Format': formats,
    'File_Size_Bytes': [4012310, 4344454, 3577274, 3650625, 3613647, 3533634, 7936290, 7974177, 7912080],
    'File_Size_MB': [round(s, 2) for s in file_sizes_mb]
})
df_fig4.to_csv(os.path.join(COMB_FIG_DIR, 'FIGURE_4_CHECKPOINT_SIZES_DATA.csv'), index=False)

fig, ax = plt.subplots(figsize=(11, 5.5), dpi=300)
bars = ax.bar(models, file_sizes_mb, color=['#9b59b6']*3 + ['#e67e22']*3 + ['#1abc9c']*3, edgecolor='black', alpha=0.88, width=0.55)
ax.set_ylabel('Checkpoint File Size (MB)', fontweight='bold')
ax.set_title('Figure 4: Checkpoint Artifact Sizes Across 9 Multi-Class Models', fontweight='bold')
ax.set_xticks(range(len(models)))
ax.set_xticklabels(models, rotation=30, ha='right', fontweight='bold')
ax.grid(axis='y', linestyle='--', alpha=0.4)

for bar, s in zip(bars, file_sizes_mb):
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2.0, yval + 0.15, f"{s:.2f} MB", ha='center', va='bottom', fontsize=9, fontweight='bold')

ax.set_ylim(0, 10.0)
plt.tight_layout()
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_4_CHECKPOINT_SIZES.png'), dpi=300)
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_4_CHECKPOINT_SIZES.pdf'))
plt.close(fig)

# -----------------------------------------------------------------
# FIGURE 5: Open-World Stress Testing Behavior (DoS-Hulk Quarantined Flows)
# -----------------------------------------------------------------
print("[5/6] Rendering Figure 5: Open-World Stress Test Routing...")
mean_p_attack = [0.0025, 0.4714, 0.0031, 0.0894, 0.0982, 0.1098, 0.0961, 0.1223, 0.1054]
catch_rate_tau50 = [0.25, 47.14, 0.31, 11.23, 12.45, 13.57, 0.01, 0.27, 0.15]

df_fig5 = pd.DataFrame({
    'Model': models,
    'Mean_P_Attack': mean_p_attack,
    'Detection_Rate_Tau_0_5_Percent': catch_rate_tau50
})
df_fig5.to_csv(os.path.join(COMB_FIG_DIR, 'FIGURE_5_OPENWORLD_STRESS_DATA.csv'), index=False)

fig, ax1 = plt.subplots(figsize=(11, 5.5), dpi=300)
x = np.arange(len(models))
w = 0.35

ax1.bar(x - w/2, [p * 100 for p in mean_p_attack], width=w, label='Mean Attack Probability (%)', color='#e74c3c', edgecolor='black', alpha=0.85)
ax1.set_ylabel('Mean Attack Probability (%)', color='#c0392b', fontweight='bold')
ax1.tick_params(axis='y', labelcolor='#c0392b')
ax1.set_ylim(0, 60)

ax2 = ax1.twinx()
ax2.bar(x + w/2, catch_rate_tau50, width=w, label='Attack Detection Rate at tau=0.5 (%)', color='#8e44ad', edgecolor='black', alpha=0.85)
ax2.set_ylabel('Detection Rate at tau=0.5 (%)', color='#6c3483', fontweight='bold')
ax2.tick_params(axis='y', labelcolor='#6c3483')
ax2.set_ylim(0, 60)

ax1.set_title('Figure 5: Closed-Set Routing of Unseen DoS-Hulk Saturation Artifact Flows (46,214 Flows)', fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(models, rotation=30, ha='right', fontweight='bold')
ax1.grid(axis='y', linestyle='--', alpha=0.3)

# Combine legends
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', framealpha=0.95)

plt.tight_layout()
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_5_OPENWORLD_STRESS.png'), dpi=300)
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_5_OPENWORLD_STRESS.pdf'))
plt.close(fig)

# -----------------------------------------------------------------
# FIGURE 6: Algorithm Architecture Macro-F1 Comparison (Holdout vs Validation)
# -----------------------------------------------------------------
print("[6/6] Rendering Figure 6: Architecture Macro-F1 Summary...")
algos = ['LightGBM (CPU)', 'XGBoost (GPU CUDA)', 'Random Forest (CPU)']
holdout_f1_mean = [np.mean([0.1720, 0.1519, 0.2787]), np.mean([0.7615, 0.7728, 0.7763]), np.mean([0.7573, 0.7603, 0.7572])]
holdout_f1_std = [np.std([0.1720, 0.1519, 0.2787]), np.std([0.7615, 0.7728, 0.7763]), np.std([0.7573, 0.7603, 0.7572])]

val_acc_mean = [np.mean([0.9924, 0.9935, 0.9948]), np.mean([0.9994, 0.9994, 0.9994]), np.mean([0.9994, 0.9994, 0.9994])]
val_acc_std = [np.std([0.9924, 0.9935, 0.9948]), np.std([0.9994, 0.9994, 0.9994]), np.std([0.9994, 0.9994, 0.9994])]

df_fig6 = pd.DataFrame({
    'Algorithm': algos,
    'Six_Class_Attack_Holdout_Macro_F1_Mean': [round(m, 4) for m in holdout_f1_mean],
    'Six_Class_Attack_Holdout_Macro_F1_Std': [round(s, 4) for s in holdout_f1_std],
    'Validation_Accuracy_Mean': [round(m, 4) for m in val_acc_mean],
    'Validation_Accuracy_Std': [round(s, 4) for s in val_acc_std]
})
df_fig6.to_csv(os.path.join(COMB_FIG_DIR, 'FIGURE_6_ARCHITECTURE_COMPARISON_DATA.csv'), index=False)

fig, ax = plt.subplots(figsize=(9.5, 5), dpi=300)
x = np.arange(len(algos))
w = 0.35

ax.bar(x - w/2, [m * 100 for m in holdout_f1_mean], yerr=[s * 100 for s in holdout_f1_std], capsize=5, width=w, label='6-Monitored-Attack Holdout Macro-F1 (%)', color='#2ecc71', edgecolor='black', alpha=0.9)
ax.bar(x + w/2, [m * 100 for m in val_acc_mean], yerr=[s * 100 for s in val_acc_std], capsize=5, width=w, label='Combined Validation Accuracy (%)', color='#3498db', edgecolor='black', alpha=0.9)

ax.set_ylabel('Score (%)', fontweight='bold')
ax.set_title('Figure 6: Multi-Algorithm Generalization Summary (Mean ± Seed Std Dev)', fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(algos, fontweight='bold', fontsize=10)
ax.set_ylim(0, 115)
ax.grid(axis='y', linestyle='--', alpha=0.4)
ax.legend(loc='upper left', framealpha=0.95)

for i in range(len(algos)):
    ax.text(i - w/2, holdout_f1_mean[i]*100 + 3, f"{holdout_f1_mean[i]*100:.2f}%\n(±{holdout_f1_std[i]*100:.2f}%)", ha='center', va='bottom', fontsize=8.5, fontweight='bold', color='#1e8449')
    ax.text(i + w/2, val_acc_mean[i]*100 + 3, f"{val_acc_mean[i]*100:.2f}%\n(±{val_acc_std[i]*100:.2f}%)", ha='center', va='bottom', fontsize=8.5, fontweight='bold', color='#21618c')

plt.tight_layout()
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_6_ARCHITECTURE_COMPARISON.png'), dpi=300)
fig.savefig(os.path.join(COMB_FIG_DIR, 'FIGURE_6_ARCHITECTURE_COMPARISON.pdf'))
plt.close(fig)

print("All 6 figures and CSV raw data tables generated successfully in:", COMB_FIG_DIR)
