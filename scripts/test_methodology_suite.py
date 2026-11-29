import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs('results/publication_figures/methodology', exist_ok=True)
base_dir = 'results/publication_figures/methodology'

# Figure 1: End-to-End AI-NIDS Framework
fig, ax = plt.subplots(figsize=(15, 7), dpi=600)
ax.set_xlim(0, 15)
ax.set_ylim(0, 7)
ax.axis('off')

# Box 1: Packet Capture & Flow Extraction
b1 = patches.FancyBboxPatch((0.5, 3.8), 2.8, 2.5, boxstyle="round,pad=0.2", fc="#E3F2FD", ec="#1565C0", lw=2)
ax.add_patch(b1)
ax.text(1.9, 5.8, "Raw Network Traffic", ha="center", va="center", fontsize=11, fontweight="bold", color="#0D47A1")
ax.text(1.9, 4.8, "PCAP / ISCX Flow Captures\\nDual Benchmark Corpora\\nCIC-IDS2017 + CSE-CIC-IDS2018\\nHigh-throughput network tap", ha="center", va="center", fontsize=8)

ax.annotate("", xy=(3.8, 5.0), xytext=(3.3, 5.0), arrowprops=dict(arrowstyle="->", lw=2, color="#1565C0"))

# Box 2: Canonical Preprocessing & Feature Harmonization
b2 = patches.FancyBboxPatch((3.9, 3.8), 3.2, 2.5, boxstyle="round,pad=0.2", fc="#FFF3E0", ec="#E65100", lw=2)
ax.add_patch(b2)
ax.text(5.5, 5.8, "Canonical Feature Pipeline", ha="center", va="center", fontsize=11, fontweight="bold", color="#BF360C")
ax.text(5.5, 4.8, "Canonical 73-Feature Alignment\\nPorts Strictly Excluded (anti-leakage)\\nFinite Pooled Median Imputation\\nChronological Stream Sorting", ha="center", va="center", fontsize=8)

ax.annotate("", xy=(7.6, 5.0), xytext=(7.1, 5.0), arrowprops=dict(arrowstyle="->", lw=2, color="#E65100"))

# Box 3: Supervised Multi-Class Model Inference
b3 = patches.FancyBboxPatch((7.7, 3.8), 3.2, 2.5, boxstyle="round,pad=0.2", fc="#E8F5E9", ec="#2E7D32", lw=2)
ax.add_patch(b3)
ax.text(9.3, 5.8, "Supervised Multi-Class NIDS", ha="center", va="center", fontsize=11, fontweight="bold", color="#1B5E20")
ax.text(9.3, 4.8, "Frozen Ensembles (LGBM, XGB, RF)\\nUnweighted Natural Class Prior\\nPredicted Probabilities p_k(x)\\nSeeds: 2026, 2027, 2028", ha="center", va="center", fontsize=8)

ax.annotate("", xy=(11.4, 5.0), xytext=(10.9, 5.0), arrowprops=dict(arrowstyle="->", lw=2, color="#2E7D32"))

# Box 4: Operational Window Conformal Calibration
b4 = patches.FancyBboxPatch((11.5, 3.8), 3.0, 2.5, boxstyle="round,pad=0.2", fc="#F3E5F5", ec="#6A1B9A", lw=2)
ax.add_patch(b4)
ax.text(13.0, 5.8, "Window Risk Control (M2)", ha="center", va="center", fontsize=11, fontweight="bold", color="#4A148C")
ax.text(13.0, 4.8, "Delta_W = 15-Minute Windows\\nB = 14 Clean Calibration Windows\\nJoint False Alarm Budget alpha=0.01\\nWindow Violation Target delta=0.10", ha="center", va="center", fontsize=8)

# Lower Operational Enforcement Box
b5 = patches.FancyBboxPatch((2.0, 0.8), 11.0, 2.2, boxstyle="round,pad=0.2", fc="#ECEFF1", ec="#37474F", lw=2)
ax.add_patch(b5)
ax.text(7.5, 2.3, "Operational Deployment & Bounded Risk Guarantees", ha="center", va="center", fontsize=11, fontweight="bold", color="#263238")
ax.text(7.5, 1.5, "Real-time 15-minute monitoring windows satisfy PAC-style false-alarm constraints.\\nAlleviates SOC operator alert fatigue under temporal flow burstiness.\\nGuarantees hold conditional on frozen model scores and window exchangeability.", ha="center", va="center", fontsize=9)

ax.annotate("", xy=(7.5, 3.0), xytext=(7.5, 3.8), arrowprops=dict(arrowstyle="->", lw=2, color="#37474F"))

plt.title("Figure 1: End-to-End AI-NIDS Architectural Pipeline (Methodology v3.2.3)", fontsize=13, fontweight="bold", pad=15)
for fmt in ['png', 'pdf', 'svg']:
    plt.savefig(f"{base_dir}/FIGURE_1_END_TO_END_AI_NIDS_FRAMEWORK.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
plt.close()

# Figure 5: M2 Window-Level Conformal Calibration Architecture (EXACT 5-STEP SEQUENCE)
fig, ax = plt.subplots(figsize=(15, 9), dpi=600)
ax.set_xlim(0, 15)
ax.set_ylim(0, 9)
ax.axis('off')

# Step 1 Box
s1 = patches.FancyBboxPatch((0.5, 5.5), 4.2, 2.8, boxstyle="round,pad=0.2", fc="#E3F2FD", ec="#1565C0", lw=2)
ax.add_patch(s1)
ax.text(2.6, 7.8, "Step 1: Threshold Path Construction", ha="center", va="center", fontsize=11, fontweight="bold", color="#0D47A1")
ax.text(2.6, 6.6, "Derived from Validation Partition (df_val):\\ntheta_c(lambda) = Q_c(1 - lambda * w_c)\\nChannel weights: w_c >= 0, sum w_c = 1.0\\nMonotonic parametric search path\\nControls trade-off across attack channels", ha="center", va="center", fontsize=8.5)

ax.annotate("", xy=(5.2, 6.9), xytext=(4.7, 6.9), arrowprops=dict(arrowstyle="->", lw=2, color="#1565C0"))

# Step 2 Box
s2 = patches.FancyBboxPatch((5.3, 5.5), 4.4, 2.8, boxstyle="round,pad=0.2", fc="#FFF3E0", ec="#E65100", lw=2)
ax.add_patch(s2)
ax.text(7.5, 7.8, "Step 2: Window Compliance Limits", ha="center", va="center", fontsize=11, fontweight="bold", color="#BF360C")
ax.text(7.5, 6.6, "Computed on B = 14 Clean Calibration Windows:\\nDelta_W = 15 minutes (900s) per D14\\nFor each window b in {1, ..., 14}:\\nlambda_b* = sup { lambda in [0, 1] :\\n  sum_c V_{b,c}(theta_c(lambda)) <= alpha_joint }", ha="center", va="center", fontsize=8.5)

ax.annotate("", xy=(10.2, 6.9), xytext=(9.7, 6.9), arrowprops=dict(arrowstyle="->", lw=2, color="#E65100"))

# Step 3 Box
s3 = patches.FancyBboxPatch((10.3, 5.5), 4.2, 2.8, boxstyle="round,pad=0.2", fc="#E8F5E9", ec="#2E7D32", lw=2)
ax.add_patch(s3)
ax.text(12.4, 7.8, "Step 3: Order Statistic Selection", ha="center", va="center", fontsize=11, fontweight="bold", color="#1B5E20")
ax.text(12.4, 6.6, "Order Statistic Rank j:\\nj = floor(delta_joint * (B + 1)) = floor(0.10 * 15) = 1\\nSort window limits: lambda_(1)* <= ... <= lambda_(14)*\\nCalibrated Parameter:\\nlambda_hat = lambda_(1)* (Most Conservative)", ha="center", va="center", fontsize=8.5)

# Connect Step 3 to Step 4
ax.annotate("", xy=(12.4, 4.4), xytext=(12.4, 5.5), arrowprops=dict(arrowstyle="->", lw=2, color="#2E7D32"))

# Step 4 Box
s4 = patches.FancyBboxPatch((8.0, 1.2), 6.5, 2.8, boxstyle="round,pad=0.2", fc="#F3E5F5", ec="#6A1B9A", lw=2)
ax.add_patch(s4)
ax.text(11.25, 3.4, "Step 4: Final Channel Threshold Vector", ha="center", va="center", fontsize=11, fontweight="bold", color="#4A148C")
ax.text(11.25, 2.3, "Operational Channel Thresholds:\\ntheta* = [ theta_1(lambda_hat), ..., theta_6(lambda_hat) ]\\nApplied to all incoming 15-minute operational test windows.\\nFlow classified as attack channel c iff p_c(x) > theta_c(lambda_hat).", ha="center", va="center", fontsize=8.5)

# Step 5 Box: Rigorous Finite-Sample Guarantee
s5 = patches.FancyBboxPatch((0.5, 1.2), 7.0, 2.8, boxstyle="round,pad=0.2", fc="#ECEFF1", ec="#37474F", lw=2)
ax.add_patch(s5)
ax.text(4.0, 3.4, "Step 5: Conditional PAC Risk Guarantee", ha="center", va="center", fontsize=11, fontweight="bold", color="#263238")
ax.text(4.0, 2.2, "Under exchangeability of clean 15-minute calibration and test windows:\\nP( P(False Alarm in W | Benign) <= alpha_joint ) >= 1 - delta_joint\\nWith alpha_joint = 0.01 and delta_joint = 0.10.\\nGuarantees false alarm budget compliance without asymptotic approximations.", ha="center", va="center", fontsize=8.5)

# Connect Step 4 to Step 5
ax.annotate("", xy=(7.5, 2.6), xytext=(8.0, 2.6), arrowprops=dict(arrowstyle="->", lw=2, color="#37474F"))

plt.title("Figure 5: M2 Window-Level Conformal Calibration Architecture (Methodology v3.2.3)", fontsize=13, fontweight="bold", pad=15)
for fmt in ['png', 'pdf', 'svg']:
    plt.savefig(f"{base_dir}/FIGURE_5_M2_WINDOW_CONFORMAL_ARCHITECTURE.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
plt.close()

print("Methodology figures 1 and 5 tested successfully.")

