import os
import matplotlib
import matplotlib.pyplot as plt

os.makedirs('results/publication_figures/methodology', exist_ok=True)

# Test Figure 1
fig1, ax1 = plt.subplots(figsize=(10, 5), dpi=300)
ax1.axis('off')
ax1.set_xlim(0, 10)
ax1.set_ylim(0, 5)

p_box = dict(boxstyle='round,pad=0.5', facecolor='#E3F2FD', edgecolor='#1565C0', lw=1.5)
m_box = dict(boxstyle='round,pad=0.5', facecolor='#E8F5E9', edgecolor='#2E7D32', lw=1.5)
c_box = dict(boxstyle='round,pad=0.5', facecolor='#FFF3E0', edgecolor='#E65100', lw=1.5)
o_box = dict(boxstyle='round,pad=0.5', facecolor='#EDE7F6', edgecolor='#4527A0', lw=1.5)

ax1.text(1.2, 3.5, "Raw Network Traffic\n(CIC-IDS2017 + CSE-2018)\n3.47M Model Flows", ha='center', va='center', bbox=p_box, fontsize=8)
ax1.text(3.8, 3.5, "Preprocessing & Schema\n73 Canonical Features\nPooled Imputation", ha='center', va='center', bbox=p_box, fontsize=8)
ax1.text(6.4, 3.5, "Multi-Algorithm Training\nLightGBM / XGBoost / RF\n3 Seeds (2026, 2027, 2028)", ha='center', va='center', bbox=m_box, fontsize=8)
ax1.text(8.8, 3.5, "Unified Probability\n(N, 7) float64 Scores\nStreaming Parquet", ha='center', va='center', bbox=m_box, fontsize=8)

ax1.text(3.8, 1.5, "Calibration Partition\n14 Windows (289k Flows)\nTemporal Baseline", ha='center', va='center', bbox=c_box, fontsize=8)
ax1.text(6.4, 1.5, "Window-Level Conformal\nCalibration (Method M2)\nalpha_joint=0.01, delta=0.10", ha='center', va='center', bbox=c_box, fontsize=8)
ax1.text(8.8, 1.5, "Calibrated Alarm Stream\nGuaranteed False-Alarm Budget\nStrict Per-Channel Compliance", ha='center', va='center', bbox=o_box, fontsize=8)

arrow = dict(arrowstyle='->', lw=1.5, color='#37474F')
ax1.annotate('', xy=(2.4, 3.5), xytext=(2.0, 3.5), arrowprops=arrow)
ax1.annotate('', xy=(5.0, 3.5), xytext=(4.8, 3.5), arrowprops=arrow)
ax1.annotate('', xy=(7.6, 3.5), xytext=(7.4, 3.5), arrowprops=arrow)
ax1.annotate('', xy=(8.8, 2.2), xytext=(8.8, 2.8), arrowprops=arrow)
ax1.annotate('', xy=(5.0, 1.5), xytext=(4.7, 1.5), arrowprops=arrow)
ax1.annotate('', xy=(7.6, 1.5), xytext=(7.4, 1.5), arrowprops=arrow)

ax1.set_title("Figure 1: End-to-End Proposed AI-NIDS Architecture with Two-Tier Conformal Calibration", fontsize=11, fontweight='bold', pad=15)
fig1.savefig('results/publication_figures/methodology/fig1_test.png', dpi=300, bbox_inches='tight')
plt.close(fig1)
print("Successfully generated test Figure 1!")

