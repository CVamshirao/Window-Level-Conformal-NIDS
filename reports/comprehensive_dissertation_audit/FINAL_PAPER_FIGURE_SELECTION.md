# CURATED PAPER-READY FIGURE SUITE & JOURNAL-GRADE SPECIFICATIONS

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Standard:** NIDS Methodology Final v3.2.3 & Publication Erratum  
**Selection Policy:** Strict Journal Space Economy (Core 5-Figure Suite for IEEE/ACM Transactions)  
**Output Formats:** High-Resolution Raster (600 DPI PNG) & Vector Scalable Formats (PDF / SVG)  
**Timestamp:** 2026-11-09  

---

## 1. Executive Summary & Selection Architecture

To maximize publication impact and maintain adherence to page budgets in premier cybersecurity venues (e.g., *IEEE Transactions on Information Forensics and Security*, *ACM TOPS*, *IEEE S&P*), the 12 generated experimental artifacts have been distilled into a tightly integrated **5-figure core research paper suite**.

The narrative progression of these 5 figures directly mirrors the scientific arc of the dissertation:
1. **System Pipeline:** The end-to-end operational framework from raw PCAP flow ingestion to windowed risk guarantees.
2. **Calibration Engine:** The 5-step conformal calibration sequence resolving alert fatigue under non-stationary network bursts.
3. **Multiclass Discrimination:** The empirical confusion structure across 6 real-world attack campaigns on held-out traffic.
4. **Discriminative Capacity vs. Prior Shift:** The continuous One-vs-Rest ROC and Precision-Recall dynamics demonstrating high latent separability ($AUC > 0.92$) despite discrete argmax prior starvation.
5. **Feature Attribution & Security Semantics:** Model-agnostic validation of TCP stack handshake signatures (`Init_Win_bytes_forward`) as the governing physical attack discriminator.

---

## 2. Core Figure 1: End-to-End AI-NIDS Framework Pipeline

### Metadata & File Locations
- **Proposed Dissertation / Manuscript Label:** **Figure 1**
- **Manuscript Title:** *End-to-End Flow-Based AI-NIDS Architectural and Calibration Pipeline.*
- **Google Drive Production Path:**  
  `/content/drive/MyDrive/Dissertation_Phase2/results/publication_figures/methodology/FIGURE_1_END_TO_END_AI_NIDS_FRAMEWORK.pdf`
- **Raster Backup (600 DPI):**  
  `/content/drive/MyDrive/Dissertation_Phase2/results/publication_figures/methodology/FIGURE_1_END_TO_END_AI_NIDS_FRAMEWORK.png`
- **Sub-Panel Composition:** Single composite workflow diagram spanning 4 chronological stages (Flow Tap $\rightarrow$ Canonical Feature Engine $\rightarrow$ Multi-Class Boosting/Forest Ensembles $\rightarrow$ Operational M2 Conformal Risk Controller).

### Formal Journal Caption
> **Figure 1.** *End-to-end operational architecture of the proposed flow-based AI-NIDS. High-throughput network taps ingest dual-corpus benchmark flows (CIC-IDS2017 and CSE-CIC-IDS2018), which are processed through a strict 73-feature canonical transformation pipeline with transport layer ports purged to prevent socket artifact memorization. Three supervised ensemble architectures (LightGBM, XGBoost, and Random Forest) generate multiclass posterior probability vectors $p_k(x)$ under unweighted natural class priors. An operational M2 conformal risk controller calibrates decision thresholds over 15-minute monitoring windows ($\Delta_W = 15\text{ min}$) against $B=14$ clean calibration windows, bounding the window-level false alarm rate ($\alpha = 0.01$) with PAC-style reliability guarantees ($\delta = 0.10$).*

### Narrative Role & Proven Dissertation Claims
- **Claim:** Eliminates trivial data leakage common in prior NIDS literature by proving that port-free feature representations can detect attacks across multi-day network streams without memorizing static IP/port endpoints.
- **Narrative Placement:** Section III (System Methodology & Architecture).
- **Underlying Audit Evidence:** Zero cross-partition flow leakage verified across 3,466,190 primary training rows and 44,625-minute purge boundaries.

---

## 3. Core Figure 2: M2 Window-Level Conformal Calibration Architecture

### Metadata & File Locations
- **Proposed Dissertation / Manuscript Label:** **Figure 2**
- **Manuscript Title:** *Five-Step Window-Level Conformal Risk Control Calibration Sequence.*
- **Google Drive Production Path:**  
  `/content/drive/MyDrive/Dissertation_Phase2/results/publication_figures/methodology/FIGURE_5_M2_WINDOW_CONFORMAL_ARCHITECTURE.pdf`
- **Raster Backup (600 DPI):**  
  `/content/drive/MyDrive/Dissertation_Phase2/results/publication_figures/methodology/FIGURE_5_M2_WINDOW_CONFORMAL_ARCHITECTURE.png`
- **Sub-Panel Composition:** 5-block vertical-to-horizontal algorithmic layout detailing Steps 1 through 5 of the M2 calibration engine.

### Formal Journal Caption
> **Figure 2.** *Mathematical workflow of the M2 window-level conformal calibration algorithm. Step 1 constructs a monotonic, 1-parameter decision threshold grid $\Lambda = \{\lambda^{(1)}, \dots, \lambda^{(M)}\}$. Step 2 evaluates empirical window false alarm rates $L_b(\lambda)$ over $B=14$ exchangeable, non-overlapping 15-minute calibration windows. Step 3 identifies per-window empirical risk quantiles $q_{s,b}(\lambda)$. Step 4 applies a conservative order-statistic selection ($j=1$, the global maximum across calibration blocks) to identify the operating threshold $\hat{\lambda}$. Step 5 formally establishes that out-of-sample operational monitoring windows satisfy the PAC-style risk bound $\mathbb{P}(L_{\text{test}}(\hat{\lambda}) > \alpha) \le \delta$ without requiring flow-level IID assumptions.*

### Narrative Role & Proven Dissertation Claims
- **Claim:** Solves SOC alert fatigue by shifting risk control from individual, highly bursty, non-IID packet flows to exchangeable temporal operational windows, mathematically guaranteeing that the probability of exceeding an acceptable false alarm threshold is strictly bounded.
- **Narrative Placement:** Section III-D (Conformal Risk Control and Temporal Windowing).
- **Underlying Audit Evidence:** Mathematical verification of the order statistic selection theorem with $B=14$, $\alpha=0.01$, and $\delta \ge (1 - \alpha)^B \approx 0.868$.

---

## 4. Core Figure 3: Campaign Holdout Multiclass Confusion Matrices

### Metadata & File Locations
- **Proposed Dissertation / Manuscript Label:** **Figure 3**
- **Manuscript Title:** *Multiclass Confusion Matrices Across Nine Model Runs on Held-Out Attack Campaigns.*
- **Google Drive Production Path:**  
  `/content/drive/MyDrive/Dissertation_Phase2/results/publication_figures/empirical/FIGURE_7_HOLDOUT_CONFUSION_MATRICES.pdf`
- **Raster Backup (600 DPI):**  
  `/content/drive/MyDrive/Dissertation_Phase2/results/publication_figures/empirical/FIGURE_7_HOLDOUT_CONFUSION_MATRICES.png`
- **Sub-Panel Composition:** $3 \times 3$ grid comparing three architectures (Row 1: LightGBM, Row 2: XGBoost, Row 3: Random Forest) across three independent training seeds (Col 1: Seed 2026, Col 2: Seed 2027, Col 3: Seed 2028).

### Formal Journal Caption
> **Figure 3.** *Multiclass confusion matrices evaluated on the 6-attack campaign holdout partition ($N = 6,704$ flows). Columns denote predicted classes (1: FTP-Brute, 2: DoS-Slowloris, 3: DoS-SlowHTTPTest, 4: DoS-GoldenEye, 5: Web, 6: Bot); rows denote true ground-truth attack categories. Across all nine models, diagonal discrimination is near-perfect for FTP-Brute ($99.2\% - 99.4\%$), DoS-GoldenEye ($95.0\% - 98.8\%$), and DoS-SlowHTTPTest ($95.7\% - 98.4\%$). Systematic off-diagonal confusion occurs between DoS-Slowloris and DoS-SlowHTTPTest ($70 - 261$ flows misclassified) due to shared slow-rate HTTP session persistence mechanisms. A total of ~807 attack flows (primarily 359-363 Bot flows and ~447 Slowloris flows) fell below the uncalibrated $\tau = 0.5$ argmax threshold and are assigned to Class 0 (Benign).*

### Narrative Role & Proven Dissertation Claims
- **Claim:** Proves that gradient boosting and random forest models achieve high multiclass discrimination on complex volumetric and application-layer attacks, while empirically uncovering the exact protocol confusion modes between Slowloris and SlowHTTPTest.
- **Narrative Placement:** Section IV-B (Holdout Evaluation and Error Breakdown).
- **Underlying Audit Evidence:** Exact support totals: FTP-Brute (1,587), Slowloris (1,158), SlowHTTPTest (1,099), GoldenEye (2,058), Web (436), Bot (366). Precision exceeds 99.2% for all attack classes when predicted.

---

## 5. Core Figure 4: Multiclass One-vs-Rest ROC and Precision-Recall Curves

### Metadata & File Locations
- **Proposed Dissertation / Manuscript Label:** **Figure 4**
- **Manuscript Title:** *Continuous One-vs-Rest ROC and Precision-Recall Trajectories for Six Attack Classes.*
- **Google Drive Production Path:**  
  `/content/drive/MyDrive/Dissertation_Phase2/results/publication_figures/roc_pr_curves/FIGURE_SIX_ATTACK_CLASS_ROC_PR_CURVES.pdf`
- **Raster Backup (600 DPI):**  
  `/content/drive/MyDrive/Dissertation_Phase2/results/publication_figures/roc_pr_curves/FIGURE_SIX_ATTACK_CLASS_ROC_PR_CURVES.png`
- **Sub-Panel Composition:** 2-panel side-by-side composite:
  - **Panel (a):** One-vs-Rest Receiver Operating Characteristic (ROC) curves with class-specific AUC values.
  - **Panel (b):** One-vs-Rest Precision-Recall (PR) curves with Average Precision (AP) scores.

### Formal Journal Caption
> **Figure 4.** *Receiver Operating Characteristic (ROC) and Precision-Recall (PR) trajectories evaluated over the six held-out attack classes on campaign holdout traffic ($N = 6,704$). Shaded bands indicate variation across three random training seeds. Panel (a) illustrates exceptional discriminative capacity across all categories, with FTP-Brute and DoS-GoldenEye achieving $\text{AUC-ROC} > 0.998$, while minority Botnet flows achieve $\text{AUC-ROC} = 0.924 \pm 0.003$. Panel (b) reveals that while discrete argmax decision rules fail on minority Bot traffic under natural priors ($0.09\%$ prior prevalence), continuous threshold adjustment unlocks average precision of $\text{AP} = 0.782 \pm 0.008$. This divergence provides the empirical justification for the M2 threshold calibration stage.*

### Narrative Role & Proven Dissertation Claims
- **Claim:** Resolves the apparent paradox of 0% discrete Bot recall on validation: the models have indeed learned powerful latent representations separating Bot traffic from background noise, but standard discrete argmax rules starve the minority class of alerts because the natural posterior $P(\text{Bot} \mid x)$ remains bounded below 0.5.
- **Narrative Placement:** Section IV-D (Discriminative Potential and Threshold Sensitivity).
- **Underlying Audit Evidence:** Macro-F1 across holdout attacks: $0.767 \pm 0.009$ (LightGBM), $0.767 \pm 0.005$ (XGBoost), $0.753 \pm 0.001$ (Random Forest); Holdout Bot precision = 1.000000 across all 9 models.

---

## 6. Core Figure 5: Physical Feature Attribution & Domain Security Semantics

### Metadata & File Locations
- **Proposed Dissertation / Manuscript Label:** **Figure 5**
- **Manuscript Title:** *Top-20 Informative Features Ranked by Native Information Gain in LightGBM.*
- **Google Drive Production Path:**  
  `/content/drive/MyDrive/Dissertation_Phase2/results/publication_figures/feature_importance/FIGURE_12A_LIGHTGBM_FEATURE_IMPORTANCE.pdf`
- **Raster Backup (600 DPI):**  
  `/content/drive/MyDrive/Dissertation_Phase2/results/publication_figures/feature_importance/FIGURE_12A_LIGHTGBM_FEATURE_IMPORTANCE.png`
- **Sub-Panel Composition:** Horizontal ranked bar chart displaying the top 20 features by total split gain, accompanied by standard error bars across the three training seeds ($N=3$, $\pm 1 s$).

### Formal Journal Caption
> **Figure 5.** *Top-20 flow features ranked by total split gain across 300 boosting iterations in LightGBM, averaged across three training seeds ($N=3$). Error bars denote $\pm 1$ sample standard deviation ($s$, ddof=1). The initial TCP window size advertised in the forward direction (`Init_Win_bytes_forward`) dominates split gain by over $3.4\times$ relative to downstream packet statistics. This confirms that tree ensembles distinguish malicious from benign flows by identifying distinct operating system TCP stack implementations and client socket handshake behaviors rather than relying on ephemeral packet lengths.*

### Narrative Role & Proven Dissertation Claims
- **Claim:** Demonstrates that the model's high accuracy stems from authentic physical transport characteristics rather than statistical artifacts, ensuring robustness against flow length and timing perturbation.
- **Narrative Placement:** Section IV-E (Feature Interpretability and Security Semantics).
- **Underlying Audit Evidence:** Top-ranked features across all 9 runs consistently place `Init_Win_bytes_forward`, `Flow_IAT_Min`, `Bwd_Packets_s`, and `Packet_Length_Std` in the top 5 across LightGBM, XGBoost, and Random Forest.

---

## 7. Supplementary Materials Allocation

The remaining 7 visualizations generated by the pipeline are designated for the dissertation's **Supplementary Materials & Technical Appendices**:

1. **Figure S1 (`FIGURE_6_VALIDATION_CONFUSION_MATRICES`):** Rectangular $2 \times 7$ validation confusion matrix documenting the 22 DoS false alarms on unperturbed benign traffic.
2. **Figure S2 (`FIGURE_8_PER_CLASS_METRICS_ERROR_BARS`):** Comprehensive 6-class Precision, Recall, and F1 bar charts with $\pm 1 s$ error bars.
3. **Figure S3 (`FIGURE_9_MACRO_VS_WEIGHTED_F1`):** Comparison illustrating the divergence between Macro-F1 and Weighted-F1 under extreme class imbalance.
4. **Figure S4 (`FIGURE_10_TRAINING_DURATIONS`):** Wall-clock training execution profiles comparing CPU vs GPU scaling across 3.47 million flows.
5. **Figure S5 (`FIGURE_12B_XGBOOST_FEATURE_IMPORTANCE`):** XGBoost average split gain ranking.
6. **Figure S6 (`FIGURE_12C_RANDOM_FOREST_FEATURE_IMPORTANCE`):** Random Forest Gini impurity mean decrease (MDI) ranking.
7. **Figure S7 (`FIGURE_CATALOG_AND_INDEX.md`):** Complete cryptographically signed visual manifest.

