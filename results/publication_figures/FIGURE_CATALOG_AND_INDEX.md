# PUBLICATION FIGURES CATALOG & DESCRIPTIVE INDEX

**Project:** M.Tech Dissertation — AI-Based Network Intrusion Detection System  
**Standard:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  
**Image Standards:** High-Resolution (600 DPI PNG) + Vector Formats (PDF, SVG)  

## 1. Methodology & Architecture Suite
- **Figure 1:** `FIGURE_1_END_TO_END_AI_NIDS_FRAMEWORK` — Complete streaming flow ingestion, canonical preprocessing, multi-class model inference, and M2 conformal calibration.
- **Figure 5:** `FIGURE_5_M2_WINDOW_CONFORMAL_ARCHITECTURE` — 5-step conformal calibration sequence over 15-minute operational windows (B=14 clean windows, PAC guarantee).

## 2. Empirical Performance Suite
- **Figure 6:** `FIGURE_6_VALIDATION_CONFUSION_MATRICES` — Validation confusion matrices (2 supported true rows: Benign/Bot x 7 predicted columns).
- **Figure 7:** `FIGURE_7_HOLDOUT_CONFUSION_MATRICES` — Holdout confusion matrices (6 true attack classes x 7 predicted columns).
- **Figure 8:** `FIGURE_8_PER_CLASS_METRICS_ERROR_BARS` — Per-class precision, recall, and F1 across seeds with sample std error bars.
- **Figure 9:** `FIGURE_9_MACRO_VS_WEIGHTED_F1` — Macro-F1 vs Weighted-F1 comparison across architectures.
- **Figure 10:** `FIGURE_10_TRAINING_DURATIONS` — Wall-clock training duration comparison across 3.47M rows.
- **Figure 11 / ROC-PR:** `FIGURE_SIX_ATTACK_CLASS_ROC_PR_CURVES` — Six-attack-class OvR ROC and Precision-Recall curves on campaign holdout.
- **Figure 12 / Feature Importance:** Distinct native importance charts for LightGBM (Gain), XGBoost (Avg Gain), and Random Forest (Gini MDI).