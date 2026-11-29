# Preliminary Pages Master Specification

**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Document Type:** Pre-Writing Preparation Deliverable G  
**Faculty Standard:** All Eleven (11) Prescribed Preliminary Pages Specification  
**Classification:** Academic Manuscript Formatting and Structural Specification  

---

## 1. Overview and Page Numbering Scheme

In accordance with institutional M.Tech dissertation regulations, the preliminary section comprises exactly eleven (11) formal pages preceding Chapter 1. 

### Page Numbering Protocol:
- **Pages 1–2 (Outer Cover & Inner Title):** Unnumbered (implied pages i and ii).
- **Pages 3–11 (Certificates through Abbreviations):** Numbered consecutively in lowercase Roman numerals centered at the bottom margin: `iii`, `iv`, `v`, `vi`, `vii`, `viii`, `ix`, `x`, `xi`.
- **Arabic Numerals (`1, 2, 3, ...`):** Begin on the first page of Chapter 1 (Introduction) and run consecutively through the end of the Appendix.

---

## 2. Specification of the Eleven Prescribed Preliminary Pages

### Preliminary Page 1: Outer Cover Page (Hardbound / Front Cover)
- **Top Header:** Institutional Header (University Name, Faculty of Computer Science & Engineering).
- **Dissertation Title (Bold, Uppercase, 16–18pt):**  
  `WINDOW-LEVEL CONFORMAL CALIBRATION OF PER-ATTACK-TYPE FALSE-ALARM BUDGETS FOR FLOW-BASED NETWORK INTRUSION DETECTION`
- **Submission Statement:**  
  *A Dissertation Submitted in Partial Fulfillment of the Requirements for the Degree of Master of Technology in Computer Science & Information Security*
- **Candidate Metadata:** Candidate Name, University Roll Number / Registration ID.
- **Institutional Emblem:** Official University Crest / Seal (Centered).
- **Bottom Footer:** Department of Computer Science & Engineering, Month & Year (November 2026).

---

### Preliminary Page 2: Inner Title Page
- Exact textual duplicate of Preliminary Page 1 printed on standard bond paper.
- Includes additional formal supervisor attribution:  
  *Under the Guidance and Supervision of: [Supervisor Name, Designation, Department]*

---

### Preliminary Page 3: Declaration of the Candidate (Page iii)
- **Header:** Candidate's Declaration.
- **Official Declaration Text:**  
  *"I hereby declare that the research work presented in this dissertation titled 'Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection' is entirely my own original work conducted under the supervision of [Supervisor Name]. All literature sources, benchmark datasets, and methodologies utilized have been duly acknowledged and cited. I further declare that this work has not been submitted for the award of any other degree or diploma."*
- **Signature:** Candidate Signature, Name, Roll Number, Date, Place.

---

### Preliminary Page 4: Certificate of the Research Supervisor (Page iv)
- **Header:** Supervisor Recommendation Certificate.
- **Official Recommendation Text:**  
  *"This is to certify that the dissertation titled 'Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection', submitted by [Candidate Name] (Roll No: [XXXXX]) in partial fulfillment of the requirements for the award of the degree of Master of Technology in Computer Science & Engineering, is an authentic record of bonafide research work carried out under my supervision and guidance. The dissertation has reached the requisite standard and is recommended for submission and evaluation."*
- **Signatures:** Research Guide / Supervisor, Head of Department (HOD).

---

### Preliminary Page 5: Project Advisory Committee (PAC) Approval Form (Page v)
- **Header:** Project Advisory Committee (PAC) Approval Sheet.
- **Mandatory Institutional Function:** Official departmental evaluation form recording the periodic review milestones, progress evaluation, PAC committee approval, and formal defense clearance by the advisory committee.
- **Key Fields:**
  - Candidate Name, Roll Number, Program (M.Tech CSE / IS).
  - Dissertation Title: *Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*.
  - Review Phase Evaluation Summary (Phase I, Phase II, Final Dissertation Pre-Submission Review).
  - Clearance Recommendation: Approved for Final Defense and Submission.
- **Signatures:** PAC Member 1 (Internal), PAC Member 2 (Internal/Allied), Research Supervisor, Head of Department.

---

### Preliminary Page 6: Acknowledgments (Page vi)
- Formal expression of gratitude to:
  1. The Research Supervisor for continuous technical direction and critical oversight.
  2. The Independent Technical Reviewer (GLM Reviewer R3) for rigorous software QA adjudication and methodological discipline.
  3. The University and Department for computational resources, laboratory access, and administrative support.
  4. The Canadian Institute for Cybersecurity (UNB) for curated open-access network intrusion benchmark datasets (CIC-IDS2017 & CSE-CIC-IDS2018).
  5. Family, peers, and research colleagues for moral encouragement and academic dialogue.

---

### Preliminary Page 7: Abstract / Executive Summary (Page vii)
- **Structure (Strict 1-to-2 Page Limit, ~450–600 Words):**
  - **Context & Operational Motivation:** Base-rate fallacy in high-throughput enterprise flow monitoring; the failure of nominal 99% accuracy; analyst alert fatigue in modern SOCs.
  - **Proposed Framework:** Mathematical formulation of Window-Level Conformal Calibration (Method M2) operating on 15-minute operational blocks with per-attack-type risk budgets ($\alpha \le 1.0\%$).
  - **Experimental Pipeline:** CIC-IDS2017 benchmark (1,062,665 primary training flows; 2,830,743 total parsed flows); port-purged 73-dimensional canonical feature schema; 11 model training runs yielding 9 distinct fitted ensembles across LightGBM, XGBoost, and Random Forest; 10,000-replicate moving-block bootstrap testing.
  - **Core Findings (The Dual Outcome):** Confirmation of flow-level compliance (Test T1 pass, $p = 0.000100$); failure to establish window-level guard-band bounds (Test T2 fail-to-reject); substantial stealth attack recovery (DoS-Slowloris recall $+16.8\%$) alongside operational budget breach across 14/14 clean calibration windows (Outcome B).
  - **Keywords (5–7 Terms):** Network Intrusion Detection Systems (NIDS), Conformal Prediction, Distribution-Free Risk Control, False-Alarm Budgeting, Tree-Based Ensembles, Base-Rate Fallacy.

---

### Preliminary Page 8: Table of Contents (Page viii)
- Exact hierarchical outline of all 10 supervisor-approved chapters, primary sections, and secondary subsections.
- Fully synchronized page numbers generated after final typesetting.

---

### Preliminary Page 9: List of Figures (Page ix)
- Consolidated tabular inventory listing all 7 core figures and 6 supplementary figures.
- Columns: Figure Number, Short Title, Page Number.

---

### Preliminary Page 10: List of Tables (Page x)
- Consolidated tabular inventory listing all 16 dissertation tables.
- Columns: Table Number, Short Title, Page Number.

---

### Preliminary Page 11: List of Abbreviations, Nomenclature & Acronyms (Page xi)
- Comprehensive alphabetical glossary of all technical and statistical terminology:
  - **AUC-ROC:** Area Under the Receiver Operating Characteristic Curve
  - **CIC:** Canadian Institute for Cybersecurity
  - **CRC:** Conformal Risk Control
  - **DoS / DDoS:** Denial of Service / Distributed Denial of Service
  - **FAR:** False Alarm Rate
  - **FDR:** False Discovery Rate
  - **FWER:** Familywise Error Rate
  - **GBDT:** Gradient Boosted Decision Tree
  - **IAT:** Inter-Arrival Time
  - **IPFIX:** Internet Protocol Flow Information Export
  - **LGBM:** Light Gradient Boosting Machine
  - **LODO:** Leave-One-Day-Out (Cross-Day Transfer Regime)
  - **M1:** Marginal Flow-Level Inductive Conformal Prediction Baseline
  - **M2:** Proposed Window-Level Conformal Calibration Framework
  - **MDI:** Mean Decrease in Impurity (Gini Feature Importance)
  - **ML-NIDS:** Machine Learning-based Network Intrusion Detection System
  - **MLP:** Multi-Layer Perceptron
  - **PCAP:** Packet Capture
  - **RF:** Random Forest
  - **S-BTW-PCO:** Supervised Between-Class Peak Contrastive Optimization
  - **SOC:** Security Operations Center
  - **TCP:** Transmission Control Protocol
  - **TLS:** Transport Layer Security
  - **XGBoost:** eXtreme Gradient Boosting
