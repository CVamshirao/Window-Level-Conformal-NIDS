# AI-NIDS: Multi-Dataset Flow-Based Network Intrusion Detection Dashboard

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Standard:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  
**Tech Stack:** React 18, Vite, Lucide Icons, Modern Vanilla CSS Design System  
**Mode:** Offline Research & Experimental Verification Dashboard  

---

## 1. System Requirements

- **Node.js:** v18.0.0 or higher (Tested on Node v22.16.0)
- **Package Manager:** `npm` v9.0.0 or higher (Tested on npm v10.9.2)
- **Web Browser:** Modern browser (Chrome, Firefox, Safari, Edge) with JavaScript enabled.

---

## 2. Quickstart & How to Run

### Development Mode (Hot Reloading)
```bash
# Navigate to the frontend directory
cd frontend

# Install dependencies (if not already installed)
npm install

# Start the Vite development server
npm run dev
```
The application will launch automatically at: `http://localhost:3000`

### Production Build & Preview
```bash
# Build the optimized production bundle
npm run build

# Preview the production build locally
npm run preview
```
The compiled static assets are located in `frontend/dist/`.

---

## 3. Data Provenance & Source Files

All metrics, class supports, confusion matrices, and model records displayed in this frontend are **100% verified empirical outputs** extracted directly from the Google Colab training logs and persistent Google Drive artifacts:

1. **`reports/comprehensive_dissertation_audit/MODEL_PERFORMANCE_AND_FAILURE_ANALYSIS.csv`:**  
   Source for all 9 model evaluations across Validation and Holdout partitions.
2. **`reports/comprehensive_dissertation_audit/CHECKPOINT_PROVENANCE_AUDIT.csv`:**  
   Source for model file sizes, SHA-256 hashes, iterations, and training durations.
3. **`reports/comprehensive_dissertation_audit/DATA_SPLIT_AND_LEAKAGE_AUDIT.csv`:**  
   Source for partition sizes, open-world exclusions, and anti-leakage verification.
4. **`deliverables/phase_2/paper_ready_figures/`:**  
   High-resolution (600 DPI) and vector images previewed in the Visual Gallery.

---

## 4. Dashboard Screens & Capabilities

The dashboard is structured into six dedicated cybersecurity research views:

1. **Executive Overview (`OverviewScreen.jsx`):**  
   High-level project KPIs (3.47M training flows, 73 canonical features, 9 verified models, 371k test flows), hero banner, model quick-comparison table, and critical scientific findings banner.
2. **Model Benchmarks (`ModelComparisonScreen.jsx`):**  
   Interactive multi-filter workbench comparing LightGBM, XGBoost, and Random Forest across seeds 2026, 2027, 2028. Features an instant toggle between the *Validation Set* (Benign & Bot) and *Campaign Holdout* (6 Attack families).
3. **Attack & Bot Dynamics (`ClassPerformanceScreen.jsx`):**  
   Deep forensic analysis of all 7 classes, prominently documenting the **Minority Botnet Failure Dynamics** (0.0% validation recall under argmax explained by 0.09% prior, 111.4x probability elevation, and 100% holdout precision) and **Slowloris vs. SlowHTTPTest cross-protocol confusion**.
4. **Datasets & Provenance (`DatasetScreen.jsx`):**  
   Audit of dual-corpus training sets (CIC-IDS2017 + CSE-CIC-IDS2018), 73-feature port-free anti-leakage schema, 44,625-minute purge gaps, and 3-way cryptographic SHA-256 match table.
5. **Publication Figures (`FigureGalleryScreen.jsx`):**  
   Interactive gallery featuring the **Curated Core 5-Figure Research Paper Suite** with formal journal captions, roles, and format badges (PDF, PNG, SVG), plus the Supplementary Appendix gallery (Figures S1 to S6).
6. **20-Dim Audit & Warnings (`AuditWarningsScreen.jsx`):**  
   Formal 20-dimension supervisor assessment table, accompanied by detailed evidence logs resolving all historical discrepancies (CPU vs GPU training, LGBM 246 KB file size, 22-flow matrix puzzle, and M2 $\delta=0.10$ parameter definition).

---

## 5. Offline Research Disclaimer (No Fake Real-Time Claims)

> **IMPORTANT SCIENTIFIC NOTICE:**  
> This dashboard is an **offline research and empirical verification interface**. In accordance with strict academic guidelines, it does **NOT** simulate fake live network traffic, fabricate synthetic real-time alerts, or claim to be an operational inline firewall. All telemetry reflects genuine post-training evaluation on held-out benchmark streams.

