# -*- coding: utf-8 -*-
"""
Master Handoff Document Builder for NIDS Dissertation Project
Generates COMPLETE_NIDS_DISSERTATION_PROJECT_HANDOFF.md with all 18 mandatory sections.
"""

import os
import sys

TARGET_PATH = r"c:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\COMPLETE_NIDS_DISSERTATION_PROJECT_HANDOFF.md"
DELIVERABLE_PATH = r"c:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\deliverables\COMPLETE_NIDS_DISSERTATION_PROJECT_HANDOFF.md"

def get_header():
    return """# COMPLETE NIDS DISSERTATION PROJECT MASTER HANDOFF DOCUMENT
## Comprehensive Methodology, Empirical Findings, Mathematical Formulations, Architecture, and Risk Audit for Independent Senior Review

**Project Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Degree / Context:** M.Tech Dissertation Project (Computer Science / Information Security)  
**Document Classification:** Master Project Handoff & Technical Briefing for Independent Review  
**Author / Engineering Team:** Antigravity AI Pair Programmer & Dissertation Candidate  
**Date of Compilation:** November 6, 2026  
**Governing Documents:** *NIDS Methodology Final v3.2.3* and *NIDS v3.2.3 Final Clarification Erratum*  
**Current Execution State:** Stage 3 Primary Model Training is **STRICTLY BLOCKED** pending independent review. Zero Phase 2 primary models have been trained.

---

## TABLE OF CONTENTS

- [EXECUTIVE SUMMARY & REVIEW CHARGE](#executive-summary--review-charge)
- [SECTION A — COMPLETE PROJECT BACKGROUND](#section-a--complete-project-background)
- [SECTION B — RESEARCH NOVELTY AND SCIENTIFIC CONTRIBUTION](#section-b--research-novelty-and-scientific-contribution)
- [SECTION C — GOVERNING METHODOLOGY AND FROZEN DECISIONS](#section-c--governing-methodology-and-frozen-decisions)
- [SECTION D — MATHEMATICAL FORMULATION: METHOD M1 AND METHOD M2](#section-d--mathematical-formulation-method-m1-and-method-m2)
- [SECTION E — DATASET ARCHITECTURE AND DATA CENSUS RECONCILIATION](#section-e--dataset-architecture-and-data-census-reconciliation)
- [SECTION F — FEATURE ENGINEERING, EXTRACTION, AND PREPROCESSING](#section-f--feature-engineering-extraction-and-preprocessing)
- [SECTION G — MODELS AND TRAINING ARCHITECTURE](#section-g--models-and-training-architecture)
- [SECTION H — PHASE 1 EXPERIMENTAL BASELINE AND FORENSIC INVESTIGATIONS](#section-h--phase-1-experimental-baseline-and-forensic-investigations)
- [SECTION I — EVALUATION REGIMES R1, R2, AND R3](#section-i--evaluation-regimes-r1-r2-and-r3)
- [SECTION J — STATISTICAL EPISTEMOLOGY AND EXCHANGEABILITY ASSUMPTIONS](#section-j--statistical-epistemology-and-exchangeability-assumptions)
- [SECTION K — CONFORMAL CALIBRATION, MULTIPLE TESTING, AND STATISTICAL REPORTING](#section-k--conformal-calibration-multiple-testing-and-statistical-reporting)
- [SECTION L — COLAB RUNTIME, HARDWARE PROBING, AND FAILOVER ARCHITECTURE](#section-l--colab-runtime-hardware-probing-and-failover-architecture)
- [SECTION M — MEMORY PROFILING, COMPUTATIONAL FEASIBILITY, AND CHUNKING](#section-m--memory-profiling-computational-feasibility-and-chunking)
- [SECTION N — PHASE 2 WORK COMPLETED: CODE, TEST, AND SPECIFICATION AUDIT](#section-n--phase-2-work-completed-code-test-and-specification-audit)
- [SECTION O — CURRENT REPOSITORY ARTIFACT INVENTORY AND MANIFESTS](#section-o--current-repository-artifact-inventory-and-manifests)
- [SECTION P — COMPREHENSIVE CRITICAL EVALUATION OF UNRESOLVED ISSUES AND RISKS](#section-p--comprehensive-critical-evaluation-of-unresolved-issues-and-risks)
- [SECTION Q — CURRENT EXECUTION STATUS AND STAGE 3 GATE DECISION](#section-q--current-execution-status-and-stage-3-gate-decision)
- [SECTION R — INSTRUCTIONS AND RESEARCH QUESTIONS FOR INDEPENDENT REVIEW (CLAUDE)](#section-r--instructions-and-research-questions-for-independent-review-claude)

---

## EXECUTIVE SUMMARY & REVIEW CHARGE

This comprehensive handoff document consolidates the complete body of work, mathematical derivations, empirical reconciliations, failure forensic audits, hardware runtime specifications, and planned experimental protocols for an M.Tech dissertation in flow-based Network Intrusion Detection Systems (NIDS).

The document is prepared specifically for an independent, senior technical reviewer (Claude) specializing in:
1. Conformal prediction, distribution-free statistical risk control, and multiple hypothesis testing under dependence.
2. Tabular machine learning, decision tree ensembles (LightGBM, XGBoost, Random Forest), and feature representation.
3. Network traffic dynamics, flow generation semantics, concept drift, and adversarial evasion.
4. Large-scale reproducible experimental workflows, memory management, and GPU hardware pipelines.

Every section below provides full transparency: distinguishing between **code-verified implementations**, **formal unit test results**, **governing methodology constraints**, and figures labeled as **`REPORTED — NOT INDEPENDENTLY VERIFIED`**.

---
"""

def get_section_a():
    return """
## SECTION A — COMPLETE PROJECT BACKGROUND

### A.1 Academic and Operational Motivation

Modern enterprise cybersecurity relies heavily on Network Intrusion Detection Systems (NIDS) to inspect network flow telemetry (e.g., NetFlow, IPFIX, or bidirectional flow records) and flag malicious activity before operational degradation or data exfiltration occurs. Over the past decade, hundreds of academic papers have claimed near-perfect detection accuracy (>99%) using modern supervised machine learning algorithms, notably deep neural networks and tree-based gradient boosting models. 

However, in real-world Security Operations Centers (SOCs), these academic classifiers almost universally fail upon deployment, leading to two severe, debilitating operational failure modes:
1. **The False Alarm Crisis (Alert Fatigue):** Network traffic is overwhelmingly benign. In a production enterprise link handling tens of millions of flows daily, benign traffic comprises >99.9% of the volume. Even an exceptionally high classifier specificity of 99% produces tens of thousands of false alarms every 24 hours. SOC analysts, inundated by continuous false positive alerts, inevitably suffer alert fatigue and miss genuine, high-severity breaches.
2. **The Stealth Attack Blindspot (Detection Collapse):** Setting arbitrary, high classification thresholds (e.g., requiring predicted probability > 0.95) suppresses false alarms but completely blinds the system to subtle, low-volume, or slow-rate attack campaigns. Stealth attacks—such as slow-rate Denial-of-Service (DoS-Slowloris, DoS-Slowhttptest), multi-day Botnet command-and-control (C2) beaconing, and targeted Web application exploitation (SQL injection, XSS)—generate statistical flow profiles that blend into normal traffic.

Crucially, standard classification frameworks lack **distribution-free finite-sample guarantees**. When operational network conditions shift—due to diurnal usage cycles, network topology changes, software updates, or adversarial evasion—uncalibrated probabilistic predictions degrade silently and catastrophically.

### A.2 The Dissertation Core Hypothesis

This dissertation investigates whether **Conformal Risk Control** and **Severity-Weighted Joint Multi-Channel Calibration** can resolve the fundamental operational tradeoff in flow-based NIDS. Specifically, the dissertation establishes:
- A rigorous mathematical framework that guarantees the aggregate false-alarm rate across continuous operational monitoring windows does not exceed a user-defined risk budget $\\alpha_{\\text{joint}}$ (e.g., 1%), with a finite-sample breach probability bounded by $\\delta_{\\text{joint}}$ (e.g., 10%).
- An operational trade-off optimization path that allocates residual false-alarm budget dynamically across heterogeneous attack classes based on domain-defined **threat severity weights**, ensuring that critical intrusion vectors (such as remote botnets or web penetration) receive lower detection thresholds while suppressing false positives on benign background noise.
- A rigorous empirical evaluation of these guarantees across three distinct distribution-shift regimes: In-Distribution temporal evolution, Cross-Environment domain transfer (CIC-IDS2017 to CSE-CIC-IDS2018), and Open-World stress testing against completely unseen zero-day attack classes.

### A.3 Chronological Project Progression

The project has evolved through four rigorous, interdependent phases:

```
+-------------------------------------------------------------------------------------------------------+
| PHASE 1: Baseline Verification & Classification Audit                                                 |
| - Audited frozen Phase 1 artifacts (LightGBM, XGBoost, Random Forest) on CIC-IDS2017.                  |
| - Discovered severe Botnet detection collapse (359/366 missed) and holdout accounting discrepancies. |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| PHASE 1A: Methodological & Budget Reconciliation                                                      |
| - Restored authoritative delta_joint = 0.10; audited M2 feasibility gates (found gate failures).      |
| - Reconciled 39-row holdout discrepancy (isolated 46,214 DoS Hulk vs 6,704 monitored attack flows).   |
| - Formally established M1 as primary defensible baseline, M2 as exploratory where gates fail.        |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| PHASE 1B: Botnet Failure Forensics & Root-Cause Validation                                            |
| - Forensic audit of 359 missed Botnet flows across all 74 features; computed Cohen's d effect sizes.  |
| - Discovered complete feature overlap with benign traffic when destination port is excluded.          |
| - Proved that lowering thresholds to detect missed Botnets causes immediate calibration breach.       |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| PHASE 2: Combined 2017+2018 Multi-Dataset System Architecture (CURRENT STAGE)                         |
| - Reconciled 4,562,665 candidate rows down to 3,466,190 seven-class model-fitting flows.              |
| - Mathematically corrected M1 finite-sample order statistics (B >= 59 resolution constraint).         |
| - Restored M2 severity weights (3/9, 1/9, 1/9, 1/9, 2/9, 1/9) and derived strict-tie breakpoint rule. |
| - Implemented custom Macro-F1 early stopping for LightGBM/XGBoost; conducted memory preflight.       |
| - Prepared Colab Stage 3 training notebook; placed under STRICT SAFETY LOCK (zero models trained).    |
+-------------------------------------------------------------------------------------------------------+
```

1. **Phase 1 (Baseline Verification & Classification Audit):** Evaluated historical baseline models trained on CIC-IDS2017. Identified discrepancies in row counts, documented evaluation metrics, and verified frozen model checkpoints.
2. **Phase 1A (Methodological Reconciliation & Budget Audit):** Audited the calibration budget parameters. Identified that an unapproved sensitivity setting ($\\delta_{\\text{joint}} = 0.05$) had been conflated with the primary methodology ($\\delta_{\\text{joint}} = 0.10$). Audited the M2 feasibility gate and discovered that for multiple detectors, M2 failed its validity check, necessitating a formal fallback to Method M1. Fully reconciled the 39-row discrepancy in holdout accounting.
3. **Phase 1B (Botnet Feature-Separability Forensics):** Conducted deep statistical forensics on why 359 out of 366 Botnet flows were missed by all baseline classifiers. Established that when network identifier shortcuts (specifically destination port 8080) are excluded to prevent trivial overfitting, the Ares Botnet flows exhibit near-identical distributions to benign web traffic across canonical flow statistics.
4. **Phase 2 (Combined CIC-IDS2017 + CSE-CIC-IDS2018 NIDS Development):** Expanded the empirical scope to incorporate the massive AWS-based CSE-CIC-IDS2018 dataset. Established an audited 7-class taxonomy, derived the mathematically exact left-inverse breakpoint rule for M2 under discrete score distributions, implemented custom Macro-F1 early stopping, pre-profiled memory across pipeline stages, and authored the complete Colab training architecture. Stage 3 model execution was placed under a mandatory lock pending this independent senior review.

---
"""

def get_section_b():
    return """
## SECTION B — RESEARCH NOVELTY AND SCIENTIFIC CONTRIBUTION

The academic contributions of this dissertation reside at the intersection of statistical learning theory, conformal risk control, and operational cybersecurity. The specific contributions that distinguish this work from existing literature are detailed below:

### B.1 Multi-Channel Conformal Risk Control with Two-Tier Risk Decoupling

Standard Conformal Prediction (CP), pioneered by Vovk et al. (2005) and popularized by Angelopoulos and Bates (2021), typically constructs prediction sets $C(\\boldsymbol{x}) \\subseteq \\{1, \\dots, K\\}$ guaranteeing marginal coverage $P(Y \\in C(\\boldsymbol{x})) \\ge 1 - \\alpha$. In operational NIDS, however, prediction set coverage is an awkward operational metric: telling a SOC analyst that "the true label is in the set $\\{\\text{Benign}, \\text{DDoS}\\}$" does not resolve whether an alert must be escalated or traffic blocked.

Instead, this dissertation applies **Risk-Controlling Prediction** over continuous operational monitoring windows $\\mathcal{W}_b$, decoupling statistical risk into two distinct, interpretable operational tiers:
1. **Tier 1 — Per-Window False Alarm Rate Ceiling ($\\alpha_{\\text{joint}}$):** The maximum permissible fraction of benign flows erroneously flagged as attacks within any single operational window $b$. We fix $\\alpha_{\\text{joint}} = 0.01$ (at most 1% of benign traffic flagged).
2. **Tier 2 — Window Breach Probability Budget ($\\delta_{\\text{joint}}$):** The maximum tolerable finite-sample probability that an operational monitoring window fails to comply with the false-alarm ceiling. We fix primary $\\delta_{\\text{joint}} = 0.10$ (at most 10% of operational windows exceed the 1% false alarm ceiling).

By decoupling $\\alpha_{\\text{joint}}$ from $\\delta_{\\text{joint}}$, the framework explicitly models both the **intensity** of false alarms per window and the **reliability** of compliance across operational time.

### B.2 Severity-Weighted Joint Multi-Channel Calibration (Method M2)

Existing multi-label conformal risk control methods (e.g., Bates et al., 2021) treat all error channels symmetrically or apply conservative Bonferroni splitting (Method M1). However, in cyber defense, attack classes possess wildly asymmetric operational consequences:
- An undetected **Web Application Penetration** or **Botnet Command-and-Control** infection can lead to persistent data compromise, root-level lateral movement, and catastrophic system breach.
- An undetected packet from a high-volume **DoS-GoldenEye** flood is easily mitigated by upstream rate-limiting infrastructure once the flood volume escalates.

To reflect this reality, this dissertation introduces **Method M2 (Validation-Derived Severity-Weighted Joint Calibration)**. Method M2 defines an operational severity weighting vector:
$$\\boldsymbol{w} = (w_1, w_2, \\dots, w_K), \\quad \\sum_{c=1}^K w_c = 1, \\quad w_c > 0$$
Method M2 parameters a 1-dimensional joint optimization path along empirical validation quantiles:
$$\\theta_c(\\lambda) = Q_c(1 - \\lambda w_c), \\quad \\lambda \\in [0, \\lambda_{\\max}]$$
As the global penalty multiplier $\\lambda$ increases, the detection threshold $\\theta_c(\\lambda)$ decreases proportionally faster for high-severity channels ($w_c$ large) than for low-severity channels ($w_c$ small). This lowers the detection threshold and boosts statistical recall for high-threat attacks while jointly constraining the aggregate multi-channel false-alarm rate across all $K$ channels simultaneously.

### B.3 Exact Left-Inverse Breakpoint Rule for Non-Invertible and Tied Distributions

A critical theoretical and practical limitation of quantile-based calibration paths in empirical machine learning is the presence of **tied scores** and **discrete probability distributions**:
- Random Forest classifiers with $M=300$ trees output discrete ensemble vote fractions in steps of $1/300 \\approx 0.00333$.
- On benign traffic, classifiers frequently assign predicted attack probabilities that tie identically at $0.000000$.

Under such discrete distributions, the standard empirical quantile function is a non-invertible step function. Naive continuous inverse formulas fail completely, selecting threshold values that cause massive false alarm budget breaches.

In this work, we derive and mathematically prove the **strict-tie left-inverse breakpoint rule**:
$$p_{b,c}^* = F_{N,c}(\\Omega_{b,c}^-) = \\frac{1}{N} \\sum_{i=1}^N \\mathbb{I}(v_{i,c} < \\Omega_{b,c})$$
By defining the breakpoint probability strictly as the fraction of validation scores **strictly less than** the window onset score $\\Omega_{b,c}$, we guarantee that the resulting threshold $\\theta_c(\\lambda)$ satisfies the compliance condition $\\theta_c(\\lambda) \\ge \\Omega_{b,c}$ even in the presence of massive ties at zero or discrete vote fractions.

### B.4 Rigorous Evaluation Across Three Distribution Shift Regimes

Unlike the vast majority of NIDS literature which evaluates models using random cross-validation on a single dataset—a practice widely condemned by cybersecurity researchers for data leakage and optimistic bias (Arp et al., 2022)—this dissertation structures all empirical evaluation across three rigorously partitioned operational regimes:
- **Regime R1 (In-Distribution / Temporal Generalization):** Chronological splits within the CIC-IDS2017 dataset, testing whether calibrated thresholds hold under natural intra-network temporal evolution.
- **Regime R2 (Cross-Environment / Domain Transfer):** Training models on CIC-IDS2017 (emulated enterprise network) and evaluating them directly on CSE-CIC-IDS2018 (AWS cloud infrastructure), and vice versa, measuring performance degradation under major environment shifts.
- **Regime R3 (Open-World Stress Shift):** Evaluating models against completely unseen, zero-day attack categories (DoS-Hulk, PortScan, DDoS-LOIC/HOIC, Infiltration, Heartbleed) and non-exchangeable burst conditions.

### B.5 Statistical Epistemological Clarity

This dissertation addresses and resolves widespread statistical confusion in the application of conformal prediction to time-series and network flow data. Specifically, we provide formal mathematical proofs that:
1. **Exchangeability implies equicorrelation**, not zero autocorrelation. A sequence of random variables can be exchangeable while exhibiting constant pairwise correlation $\\rho > 0$.
2. **The Ljung-Box test does NOT test exchangeability.** The Ljung-Box test tests the null hypothesis of zero serial autocorrelation (white noise). Because exchangeable sequences can have non-zero equicorrelation, passing or failing Ljung-Box neither proves nor disproves exchangeability. Failing Ljung-Box indicates lag-decaying autocorrelation, which violates exchangeability.
3. Conformal guarantees under temporal network flows must be treated as **falsifiable empirical bounds**, supported by explicit feasibility gates and audited fallback procedures.

---
"""

print("Sections Header, A, and B generated.")

def get_section_c():
    return """
## SECTION C — GOVERNING METHODOLOGY AND FROZEN DECISIONS

All modeling, evaluation, and experimental designs are strictly governed by:
1. **NIDS Methodology Final v3.2.3 (dated October 2026):** Sections 0 through 29.
2. **NIDS v3.2.3 Final Clarification Erratum (dated November 2026):** Pages 1 through 9.

To preserve scientific continuity and prevent post-hoc optimization or data snooping, the following architectural and mathematical parameters are **formally frozen**:

### C.1 Class Taxonomy and Channel Configuration

The primary classification problem is formulated as a **7-class closed-world model-fitting problem**, consisting of 1 background class and $K=6$ monitored attack channels:

| Class ID | Class Label | Role in Methodology | Channel Index ($c$) | Operational Description |
| :---: | :---: | :---: | :---: | :--- |
| **0** | `BENIGN` | Background Class | N/A (Background) | Normal, non-malicious network flow traffic |
| **1** | `FTP-BRUTE` | Monitored Attack Channel | $c = 1$ | Automated FTP credential brute-force (Patator) |
| **2** | `DOS-SLOWLORIS` | Monitored Attack Channel | $c = 2$ | Slow-rate HTTP connection exhaustion DoS |
| **3** | `DOS-SLOWHTTPTEST` | Monitored Attack Channel | $c = 3$ | Slow-rate HTTP request header exhaustion DoS |
| **4** | `DOS-GOLDENEYE` | Monitored Attack Channel | $c = 4$ | High-volume HTTP Keep-Alive exhaustion DoS |
| **5** | `WEB` | Monitored Attack Channel | $c = 5$ | Web application attacks (Brute Force, XSS, SQLi) |
| **6** | `BOT` | Monitored Attack Channel | $c = 6$ | Ares Botnet Command-and-Control (C2) flows |

All other attack categories present in the source datasets—including **DoS-Hulk**, **PortScan**, **DDoS-LOIC-HTTP**, **DDoS-HOIC**, **DDoS-LOIC-UDP**, **SSH-Brute**, **Infiltration**, and **Heartbleed**—are **strictly excluded from model training**. They are evaluated exclusively in Regime R3 as open-world out-of-distribution attacks to measure open-world false-alarm leakage and generalized anomaly capture.

### C.2 Frozen Conformal Risk Control Budgets

The conformal calibration framework enforces two distinct risk budgets:
- **Joint False Alarm Rate Ceiling ($\\alpha_{\\text{joint}}$):** Frozen at $\\alpha_{\\text{joint}} = 0.01$. Under equal per-channel allocation, the per-channel false alarm ceiling is:
  $$\\alpha_c = \\frac{\\alpha_{\\text{joint}}}{K} = \\frac{0.01}{6} \\approx 0.0016667 \\quad (0.1667\\%)$$
- **Joint Window Breach Probability Budget ($\\delta_{\\text{joint}}$):** Frozen at primary authoritative value $\\delta_{\\text{joint}} = 0.10$. Under Bonferroni allocation (Method M1), the per-channel breach budget is:
  $$\\delta_c = \\frac{\\delta_{\\text{joint}}}{K} = \\frac{0.10}{6} \\approx 0.0166667$$
  *(Note: $\\delta_{\\text{joint}} = 0.05$ is maintained strictly as an exploratory sensitivity analysis, not the primary evaluation budget).*

### C.3 Window Structure and Historical Partition Sizes

Network traffic is segmented into continuous temporal windows of fixed duration $\\Delta$:
- **Primary Operational Window Width:** $\\Delta = 15$ minutes.
- **Analysis Window Pool:** At $\\Delta = 15$ min, the methodology defines an operational pool of $B + n = 65$ windows per evaluation epoch, partitioned into:
  - $B = 20$ calibration windows (4 windows per day across 5 business days).
  - $n = 45$ held-out evaluation windows (9 windows per day across 5 business days).
- **Historical Partition Sizes in Existing Subsets:**
  - CIC-IDS2017 clean calibration windows: $B = 14$ windows ($m_b$ varies, total 287,690 benign flows).
  - CSE-CIC-IDS2018 calibration windows: $B = 53$ windows ($m_b$ varies, total 200,000 calibration flows).

### C.4 Frozen Method M2 Parameters

- **Severity Weight Vector $\\boldsymbol{w}$:** Formally restored to the authoritative asymmetric domain weights:
  $$\\boldsymbol{w} = \\left( \\frac{3}{9}, \\frac{1}{9}, \\frac{1}{9}, \\frac{1}{9}, \\frac{2}{9}, \\frac{1}{9} \\right) \\approx (0.3333, 0.1111, 0.1111, 0.1111, 0.2222, 0.1111)$$
  Corresponding to: `[FTP-BRUTE: 3/9, DOS-SLOWLORIS: 1/9, DOS-SLOWHTTPTEST: 1/9, DOS-GOLDENEYE: 1/9, WEB: 2/9, BOT: 1/9]`.
- **Maximum Penalty Multiplier ($\\lambda_{\\max}$):** Frozen at $\\lambda_{\\max} = 3.0$. This ensures that for the highest-severity channel ($w_1 = 3/9$), $1 - \\lambda_{\\max} w_1 = 1 - 3(1/3) = 0.0$, covering the complete domain of empirical quantiles $p \\in [0, 1]$.
- **M2 Feasibility Gate Rule:** Method M2 is authorized for primary reporting **if and only if**:
  1. At least 80% of calibration windows yield a strictly positive penalty limit: $\\frac{1}{B} \\sum_{b=1}^B \\mathbb{I}(\\lambda_b^* > 0) \\ge 0.80$.
  2. The selected calibration penalty is strictly positive: $\\hat{\\lambda} = \\lambda_{(j)}^* > 0$.
  If either condition fails, the system **must fall back to Method M1** as the primary authoritative detector.

### C.5 Frozen Training and Early Stopping Configuration

- **Target Loss Function:** Multi-class cross-entropy (`multi_logloss` / `multi:softprob`).
- **Early Stopping Metric:** Macro-Averaged F1-Score across all 7 classes evaluated on the independent validation split:
  $$\\text{Macro-F1} = \\frac{1}{7} \\sum_{k=0}^6 \\text{F1}_k$$
- **Early Stopping Patience:** Exactly 50 rounds. Default training loss early stopping (`mlogloss`) is explicitly disabled to prevent stopping before minority class representation converges.

---
"""

def get_section_d():
    return """
## SECTION D — MATHEMATICAL FORMULATION: METHOD M1 AND METHOD M2

This section details the formal mathematical foundations, definitions, and algorithms governing the two conformal calibration procedures.

### D.1 Mathematical Preliminaries and Window False Alarm Dynamics

Let $\\mathcal{D}$ represent a continuous stream of network flows. Traffic is partitioned chronologically into disjoint time windows $\\mathcal{W}_b$, $b = 1, \\dots, B$. Within each window $b$, let $\\mathcal{W}_b^{\\text{benign}} \\subset \\mathcal{W}_b$ denote the subset of true benign flows, with cardinality:
$$m_b = |\\mathcal{W}_b^{\\text{benign}}|$$
Let $f: \\mathcal{X} \\to [0, 1]^K$ represent a trained multi-class classifier that maps a 74-dimensional flow feature vector $\\boldsymbol{x}_i$ to predicted probabilities $\\boldsymbol{s}_i = (s_{i,1}, s_{i,2}, \\dots, s_{i,K})$ for each of the $K=6$ monitored attack classes.

For any decision threshold $\\theta \\in [0, 1]$ applied to attack channel $c$, the **empirical false-alarm fraction** in window $b$ is:
$$F_{b,c}(\\theta) = \\frac{1}{m_b} \\sum_{i \\in \\mathcal{W}_b^{\\text{benign}}} \\mathbb{I}(s_{i,c} > \\theta)$$
Window $b$ is compliant with channel $c$'s false alarm ceiling $\\alpha_c$ if:
$$F_{b,c}(\\theta) \\le \\alpha_c$$
The maximum permissible count of benign false alarms in window $b$ is:
$$k_{b,c} = \\lfloor \\alpha_c \\cdot m_b \\rfloor$$

#### Definition D.1: Window Compliance Onset Score ($\\Omega_{b,c}$)
Let $s_{(1),c} \\ge s_{(2),c} \\ge \\dots \\ge s_{(m_b),c}$ represent the benign scores for channel $c$ in window $b$ sorted in descending order. The **compliance onset score** $\\Omega_{b,c}$ is defined as the $(k_{b,c} + 1)$-th largest benign score:
$$\\Omega_{b,c} = s_{(k_{b,c} + 1),c}$$
*(If $k_{b,c} + 1 > m_b$, then $\\Omega_{b,c} = 0.0$).*

**Mathematical Property:** For any threshold $\\theta$, $F_{b,c}(\\theta) \\le \\alpha_c$ if and only if $\\theta \\ge \\Omega_{b,c}$. Therefore, window $b$ breaches its channel $c$ budget if and only if $\\theta < \\Omega_{b,c}$.

---

### D.2 Method M1: Multi-Channel Bonferroni Conformal Calibration

Method M1 calibrates independent decision thresholds $\\hat{\\theta}_1, \\dots, \\hat{\\theta}_K$ for each channel using Bonferroni risk allocation.

#### D.2.1 Risk Formulation
Let $E_{b,c}(\\theta_c) = \\mathbb{I}(\\theta_c < \\Omega_{b,c})$ indicate a budget breach on channel $c$ in window $b$. The joint window breach probability is:
$$P\\left( \\bigcup_{c=1}^K E_{b,c}(\\theta_c) \\right) \\le \\sum_{c=1}^K P(E_{b,c}(\\theta_c))$$
To guarantee that the joint breach probability does not exceed $\\delta_{\\text{joint}} = 0.10$, Bonferroni splitting allocates an equal breach budget:
$$\\delta_c = \\frac{\\delta_{\\text{joint}}}{K} = \\frac{0.10}{6} \\approx 0.0166667$$

#### D.2.2 Finite-Sample Order Statistic Selection
Given $B$ i.i.d. (or exchangeable) calibration windows, we compute the onset scores $\\Omega_{1,c}, \\Omega_{2,c}, \\dots, \\Omega_{B,c}$ for each channel $c$. Sort them in ascending order:
$$\\Omega_{(1),c} \\le \\Omega_{(2),c} \\le \\dots \\le \\Omega_{(B),c}$$
Under exchangeability, the distribution-free conformal order-statistic rank is:
$$j_c = \\lfloor \\delta_c (B + 1) \\rfloor$$
The calibrated threshold is chosen as the order statistic that bounds the breach probability:
$$\\hat{\\theta}_c = \\Omega_{(B + 1 - j_c),c}$$

#### D.2.3 Finite-Sample Resolution Constraint and Minimum $B$ Requirement
A critical mathematical finding established in Phase 2 audits is the **finite-sample resolution limit** of Method M1:
- For $B = 14$ (CIC-IDS2017):
  $$j_c = \\lfloor 0.0166667 \\times (14 + 1) \\rfloor = \\lfloor 0.25 \\rfloor = 0$$
  When $j_c = 0$, an interior order statistic cannot be chosen! To avoid violating the budget, the system is forced to select the absolute maximum observed onset score:
  $$\\hat{\\theta}_c = \\Omega_{(14),c} = \\max_{b \\in \\{1, \\dots, 14\\}} \\Omega_{b,c}$$
  However, the 1-sided empirical breach probability of the sample maximum on $B$ windows is:
  $$P(V_{n+1} > \\max_{1 \\le b \\le B} V_b) = \\frac{1}{B + 1} = \\frac{1}{15} \\approx 0.066667$$
  Summing across all $K=6$ channels yields a union bound breach rate of:
  $$K \\times \\frac{1}{B + 1} = 6 \\times \\frac{1}{15} = 0.4000 \\quad (40\\%)$$
  **This violates the stated $\\delta_{\\text{joint}} = 0.10$ budget by a factor of 4!**
- For $B = 53$ (CSE-CIC-IDS2018):
  $$j_c = \\lfloor 0.0166667 \\times (53 + 1) \\rfloor = \\lfloor 0.90 \\rfloor = 0$$
  Again, $j_c = 0$. The sample maximum has resolution $1/54 \\approx 0.018519$. Across 6 channels, the union bound is $6/54 = 0.1111$ (breaching the 0.10 budget).
- **Minimum Required Calibration Windows ($B_{\\min}$):**
  To support rank $j_c \\ge 1$ without conservative top-rank deflation, the minimum number of calibration windows required is:
  $$B_{\\min} \\ge \\left\\lceil \\frac{1}{\\delta_c} \\right\\rceil - 1 = \\left\\lceil \\frac{6}{\\delta_{\\text{joint}}} \\right\\rceil - 1 = \\left\\lceil \\frac{6}{0.10} \\right\\rceil - 1 = 60 - 1 = 59 \\text{ windows}$$
  *(For sensitivity budget $\\delta_{\\text{joint}} = 0.05$, $\\delta_c = 0.0083333$, requiring $B_{\\min} \\ge 120 - 1 = 119$ windows).*

---

### D.3 Method M2: Validation-Derived Severity-Weighted Joint Calibration

Method M2 avoids the conservatism and resolution loss of Bonferroni splitting by parameterizing a joint calibration path along empirical validation quantiles.

#### D.3.1 Empirical Quantile Function and Severity Path
Let $\\mathcal{V} = \\{v_{1,c}, \\dots, v_{N,c}\\}$ represent the predicted scores for channel $c$ on an independent validation set of $N$ benign flows. The empirical cumulative distribution function (CDF) is:
$$F_{N,c}(t) = \\frac{1}{N} \\sum_{i=1}^N \\mathbb{I}(v_{i,c} \\le t)$$
The left-continuous empirical quantile function (left-inverse) is:
$$Q_c(p) = \\inf \\{ t \\in [0, 1] : F_{N,c}(t) \\ge p \\}$$
Given domain severity weights $\\boldsymbol{w} = (w_1, \\dots, w_K)$ with $\\sum w_c = 1$, we define the parameterized threshold vector:
$$\\theta_c(\\lambda) = Q_c(1 - \\lambda w_c), \\quad \\lambda \\in [0, \\lambda_{\\max}], \\quad \\lambda_{\\max} = 3.0$$
Because $Q_c(p)$ is non-decreasing in $p$, as the global penalty multiplier $\\lambda$ increases, $1 - \\lambda w_c$ decreases, and threshold $\\theta_c(\\lambda)$ decreases monotonically, expanding the detection region.

#### D.3.2 Strict-Tie Left-Inverse Breakpoint Derivation
In calibration window $b$, compliance on channel $c$ requires $\\theta_c(\\lambda) \\ge \\Omega_{b,c}$. 

**Theorem D.1 (Exact Left-Inverse Breakpoint Condition):**  
Let $Q(p) = \\inf \\{ t : F_N(t) \\ge p \\}$. Then $Q(p) \\ge \\Omega$ if and only if $p > F_N(\\Omega^-)$, where:
$$F_N(\\Omega^-) = \\lim_{\\epsilon \\to 0^+} F_N(\\Omega - \\epsilon) = \\frac{1}{N} \\sum_{i=1}^N \\mathbb{I}(v_i < \\Omega)$$
*Proof:*
By definition of the infimum, if $p \\le F_N(\\Omega^-)$, there exists $t < \\Omega$ such that $F_N(t) \\ge p$. Thus $\\inf \\{ t : F_N(t) \\ge p \\} \\le t < \\Omega$. Conversely, if $p > F_N(\\Omega^-)$, then for all $t < \\Omega$, $F_N(t) \\le F_N(\\Omega^-) < p$. Therefore, no value $t < \\Omega$ satisfies $F_N(t) \\ge p$, forcing $\\inf \\{ t : F_N(t) \\ge p \\} \\ge \\Omega$. $\\blacksquare$

Applying Theorem D.1 to the parameterized threshold path:
$$\\theta_c(\\lambda) \\ge \\Omega_{b,c} \\iff 1 - \\lambda w_c > p_{b,c}^*$$
where $p_{b,c}^*$ is the **strict left-tail empirical mass strictly below onset**:
$$p_{b,c}^* = \\frac{1}{N} \\sum_{i=1}^N \\mathbb{I}(v_{i,c} < \\Omega_{b,c})$$
Solving for the maximum permissible penalty $\\lambda$:
$$\\lambda < \\frac{1 - p_{b,c}^*}{w_c}$$
In discrete finite-sample implementations, the supremum permissible penalty for window $b$ on channel $c$ is:
$$\\lambda_{b,c}^* = \\min\\left( \\lambda_{\\max}, \\frac{1 - p_{b,c}^*}{w_c} \\right)$$
The joint permissible penalty for window $b$ across all $K=6$ channels simultaneously is:
$$\\lambda_b^* = \\min_{c \\in \\{1, \\dots, K\\}} \\lambda_{b,c}^*$$

#### D.3.3 Calibration Selection and Order Statistics
Given $\\lambda_1^*, \\lambda_2^*, \\dots, \\lambda_B^*$ computed across the $B$ calibration windows, sort them in ascending order:
$$\\lambda_{(1)}^* \\le \\lambda_{(2)}^* \\le \\dots \\le \\lambda_{(B)}^*$$
Under joint budget $\\delta_{\\text{joint}} = 0.10$, we select order statistic rank:
$$j = \\lfloor \\delta_{\\text{joint}} (B + 1) \\rfloor$$
The calibrated global penalty is:
$$\\hat{\\lambda} = \\lambda_{(j)}^*$$
*(e.g., for $B = 14$, $j = \\lfloor 0.10 \\times 15 \\rfloor = 1$, so $\\hat{\\lambda} = \\lambda_{(1)}^*$; for $B = 53$, $j = \\lfloor 0.10 \\times 54 \\rfloor = 5$, so $\\hat{\\lambda} = \\lambda_{(5)}^*$).*

The final calibrated threshold vector is:
$$\\hat{\\theta}_c = \\theta_c(\\hat{\\lambda}) = Q_c(1 - \\hat{\\lambda} w_c), \\quad c = 1, \\dots, K$$

#### D.3.4 Formal M2 Feasibility Gate and Fallback Protocol
Because Method M2 couples all channels via the scalar multiplier $\\lambda$, if even a single channel experiences high calibration onset scores (e.g., due to background noise), $\\lambda_b^*$ will collapse to zero.
We enforce the formal two-stage feasibility gate:
1. **Window-Level Feasibility Check:** At least 80% of calibration windows must yield a strictly positive penalty:
   $$\\frac{1}{B} \\sum_{b=1}^B \\mathbb{I}(\\lambda_b^* > 0) \\ge 0.80$$
2. **Selected Penalty Check:** The selected order statistic must be strictly positive:
   $$\\hat{\\lambda} > 0$$

**MANDATORY FALLBACK RULE:** If either gate condition fails, Method M2 is declared **NON-VIABLE / INFEASIBLE**. The system must automatically abort M2 and fall back to Method M1 as the primary authoritative calibrated detector.

---
"""

def get_section_e():
    return """
## SECTION E — DATASET ARCHITECTURE AND DATA CENSUS RECONCILIATION

A primary source of methodological error identified and resolved in this dissertation is the prevalence of inconsistent row accounting, undocumented filtering, and class contamination in published NIDS literature. This section presents the complete, verified census of all data partitions.

### E.1 Dataset Provenance and Original Ingestion

The empirical study utilizes two official, benchmark network flow datasets generated by the Canadian Institute for Cybersecurity (CIC):
1. **Official UNB CIC-IDS2017:** Captured between Monday, July 3, 2017, and Friday, July 7, 2017. Contains raw network traffic generated on a physical testbed comprising attacking and victim subnets, converted to bidirectional flows using CICFlowMeter-V1.
   - Raw Ingestion: 8 CSV files containing exactly **3,119,345 raw rows**.
   - Cleaned Dataset: **2,827,829 valid rows** after removing corrupted lines, header repetitions, and duplicate entries.
   - Flow Accounting Note: Historical reports referencing 2,830,743 valid flows were traced to differing duplicate drop thresholds on Thursday traffic; the audited clean total is 2,827,829.
2. **Official CSE-CIC-IDS2018:** Captured in February and March 2018 on Amazon Web Services (AWS) infrastructure, comprising victim webservers, database servers, and attacking instances running CICFlowMeter-V3.
   - Raw Ingestion: 10 daily CSV files containing approximately **16.2 million raw flows**.
   - Physical Candidate Pool: Exactly **3,500,000 systematically sampled candidate rows** (Seed 2026).

### E.2 The Two Distinct Dataset Ensembles: Candidate Pool vs Model-Fitting Corpus

To ensure 100% reproducibility, we formally distinguish between:
1. **The Physical Candidate Ingestion Pool ($4,562,665$ rows):** The complete pool of physical rows ingested from storage ($1,062,665$ from 2017 + $3,500,000$ from 2018).
2. **The Seven-Class Model-Fitting Corpus ($3,466,190$ rows):** The exact subset of flows assigned to the closed-world 7-class taxonomy (`BENIGN` + 6 monitored attack channels).

The difference between these two pools is exactly **$1,096,475$ candidate attack flows** belonging to open-world categories that are **strictly excluded from model fitting**:

| Excluded Open-World Attack Category | Source Ingestion Date | Ingested Candidate Count | Disposition in Primary Training | Role in Evaluation |
| :--- | :---: | :---: | :---: | :--- |
| **DDoS-LOIC-HTTP** | 20-Feb / 21-Feb 2018 | 578,241 | **STRICTLY EXCLUDED** | Evaluated in Regime R3 (Open-World) |
| **DDoS-HOIC** | 21-Feb 2018 | 280,000 | **STRICTLY EXCLUDED** | Evaluated in Regime R3 (Open-World) |
| **DDoS-LOIC-UDP** | 20-Feb 2018 | 150,000 | **STRICTLY EXCLUDED** | Evaluated in Regime R3 (Open-World) |
| **Infiltration (Candidate)** | 28-Feb 2018 | 68,871 | **STRICTLY EXCLUDED** | Evaluated in Regime R3 (Open-World) |
| **SSH-Brute (Candidate)** | 14-Feb 2018 | 19,363 | **STRICTLY EXCLUDED** | Evaluated in Regime R3 (Open-World) |
| **Total Excluded Open-World Flows** | — | **1,096,475** | **ZERO FLOWS FIT** | **Regime R3 Out-of-Distribution** |

Subtracting the excluded open-world flows from the physical candidate pool yields the exact model-fitting corpus:
$$4,562,665 - 1,096,475 = 3,466,190 \\text{ rows}$$

### E.3 Comprehensive Seven-Class Model-Fitting Census Table

The table below provides the authoritative census across all 7 model-fitting classes, detailing individual source contributions, exact flow counts, and class balance percentages:

| Class ID | Class Label | CIC-IDS2017 Training Flows | CSE-CIC-IDS2018 Training Flows | Combined Model-Fitting Flows | Share of Fitting Corpus | Chronological Provenance & Isolation Protocol |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | `BENIGN` | 1,035,835 | 2,000,000 | **3,035,835** | 87.5842% | Mon-Fri 2017 clean flows + 9-day systematic 2018 sample |
| **1** | `FTP-BRUTE` | 6,351 | 116,016 | **122,367** | 3.5303% | 04-07-2017 (80% split) + 14-02-2018 (60% chronological) |
| **2** | `DOS-SLOWLORIS` | 4,633 | 6,594 | **11,227** | 0.3239% | 05-07-2017 (80% split) + 15-02-2018 (60% chronological) |
| **3** | `DOS-SLOWHTTPTEST` | 4,400 | 83,934 | **88,334** | 2.5484% | 05-07-2017 (80% split) + 16-02-2018 (60% chronological) |
| **4** | `DOS-GOLDENEYE` | 8,235 | 24,905 | **33,140** | 0.9561% | 05-07-2017 (80% split) + 15-02-2018 (60% chronological) |
| **5** | `WEB` | 1,744 | 362 | **2,106** | 0.0608% | 06-07-2017 (80% split) + 22-02-2018 Day A full isolation |
| **6** | `BOT` | 1,467 | 171,714 | **173,181** | 4.9963% | 07-07-2017 (80% split) + 02-03-2018 (60% chronological) |
| **TOTAL** | **ALL 7 CLASSES** | **1,062,665** | **2,403,525** | **3,466,190** | **100.0000%** | **Authoritative Primary Model-Fitting Corpus** |

*(Subtotal Monitored Attacks: $26,830$ from 2017 + $403,525$ from 2018 = **$430,355$ total attack flows**, representing 12.4158% of the training corpus).*

### E.4 Permanent Resolution of Historical Accounting Discrepancies

1. **Purge of Stale Figure 4,537,302:** Earlier working drafts cited a pooled candidate count of 4,537,302. Forensic tracing revealed that this figure resulted from adding an outdated, un-reconciled 2017 count of $1,037,302$ (which inadvertently omitted 25,363 valid flows) to $3,500,000$. The figure 4,537,302 is **permanently purged** and replaced by the audited total $4,562,665$.
2. **Reconciliation of 2018 Training Offsets ($\pm 3, +6$ netting to 0):** In preliminary working notes, the 2018 training counts were listed as: FTP-Brute: 116,013; DoS-Slowloris: 6,591; DoS-Slowhttptest: 83,940. Compared to the exact 60% chronological split (116,016; 6,594; 83,934), these represented offsets of $-3$, $-3$, and $+6$ flows respectively. Because $(-3) + (-3) + 6 = 0$, the net sum was exactly invariant, leaving the total 2018 monitored attack count ($403,525$) and the total model-fitting corpus ($3,466,190$) mathematically unchanged.

---
"""

print("Sections C, D, and E appended successfully.")

def get_section_f():
    return """
## SECTION F — FEATURE ENGINEERING, EXTRACTION, AND PREPROCESSING

Feature representation is the foundation of flow-based machine learning. In NIDS research, however, improper feature selection often introduces catastrophic shortcut learning (the "Clever Hans" effect), rendering models brittle and operationally useless.

### F.1 The 74 Canonical Flow Feature Schema

The common feature schema harmonizes the feature outputs of CICFlowMeter-V1 (used in CIC-IDS2017) and CICFlowMeter-V3 (used in CSE-CIC-IDS2018). The final schema consists of exactly **74 continuous flow statistics**:

1. **Flow Timing & Duration (4 features):** `Flow Duration`, `Flow IAT Mean`, `Flow IAT Std`, `Flow IAT Max`, `Flow IAT Min`.
2. **Inter-Arrival Times by Direction (8 features):** `Fwd IAT Total`, `Fwd IAT Mean`, `Fwd IAT Std`, `Fwd IAT Max`, `Fwd IAT Min`, `Bwd IAT Total`, `Bwd IAT Mean`, `Bwd IAT Std`, `Bwd IAT Max`, `Bwd IAT Min`.
3. **Packet Counts & Rates (4 features):** `Total Fwd Packets`, `Total Backward Packets`, `Flow Packets/s`, `Flow Bytes/s`.
4. **Packet Length Distributions (16 features):** `Total Length of Fwd Packets`, `Total Length of Bwd Packets`, `Fwd Packet Length Max`, `Fwd Packet Length Min`, `Fwd Packet Length Mean`, `Fwd Packet Length Std`, `Bwd Packet Length Max`, `Bwd Packet Length Min`, `Bwd Packet Length Mean`, `Bwd Packet Length Std`, `Min Packet Length`, `Max Packet Length`, `Packet Length Mean`, `Packet Length Std`, `Packet Length Variance`, `Average Packet Size`.
5. **TCP Header & Flag Statistics (14 features):** `Fwd Header Length`, `Bwd Header Length`, `Fwd PSH Flags`, `Bwd PSH Flags`, `Fwd URG Flags`, `Bwd URG Flags`, `FIN Flag Count`, `SYN Flag Count`, `RST Flag Count`, `PSH Flag Count`, `ACK Flag Count`, `URG Flag Count`, `CWE Flag Count`, `ECE Flag Count`.
6. **Sub-Flow & Bulk Transmission Metrics (12 features):** `Fwd Avg Bytes/Bulk`, `Fwd Avg Packets/Bulk`, `Fwd Avg Bulk Rate`, `Bwd Avg Bytes/Bulk`, `Bwd Avg Packets/Bulk`, `Bwd Avg Bulk Rate`, `Subflow Fwd Packets`, `Subflow Fwd Bytes`, `Subflow Bwd Packets`, `Subflow Bwd Bytes`, `Fwd Act Data Pkts`, `Fwd Min Seg Size`.
7. **Connection State & Window Dynamics (6 features):** `Init_Win_bytes_forward`, `Init_Win_bytes_backward`, `Active Mean`, `Active Std`, `Active Max`, `Active Min`.
8. **Idle Dynamics (4 features):** `Idle Mean`, `Idle Std`, `Idle Max`, `Idle Min`, `Down/Up Ratio`, `Avg Fwd Segment Size`, `Avg Bwd Segment Size`.

### F.2 Formal Justification for Network Identifier Exclusion

A core methodological mandate in this dissertation is the **strict exclusion of all network identifier attributes**:
- Excluded Features: `Destination Port`, `Source Port`, `Source IP`, `Destination IP`, `Flow ID`, `Timestamp`.

#### The Scientific Imperative
In synthetic and testbed datasets, attack traffic is typically directed against a small set of static target ports (e.g., FTP brute-force on port 21, SSH brute-force on port 22, Ares Botnet C2 on port 8080, Web attacks on port 80). If `Destination Port` is included as a model input:
1. Decision trees immediately split on `Destination Port == 8080` or `Destination Port == 21` at the root node, achieving near 100% test accuracy with zero depth.
2. The model learns **zero generalizable flow dynamics** (packet arrival rates, payload distributions, TCP handshake anomalies).
3. In production, cyber adversaries trivially bypass such models by migrating C2 communications to standard ports (e.g., HTTPS port 443) or ephemeral high ports.
4. When tested across environments (e.g., from 2017 to 2018), port-dependent models experience complete catastrophic failure.

Therefore, this dissertation enforces **port-blind feature representations** as a non-negotiable scientific requirement.

### F.3 Preprocessing and Harmonization Pipeline

Data preprocessing is executed via a deterministic, leakage-safe pipeline:
1. **Header Normalization:** Stripping leading and trailing whitespace from CSV column names (e.g., resolving `' Bwd Packet Length Mean'` to `'Bwd Packet Length Mean'`) and mapping differing version strings (e.g., resolving duplicate `'Fwd Header Length.1'`).
2. **Infinite and Missing Value Sanitization:** Network flow meters generate infinite values (`inf`, `-inf`) when flow duration is zero (e.g., in `Flow Bytes/s` and `Flow Packets/s`). The pipeline converts all $\\pm \\infty$ to `NaN`, followed by median imputation computed strictly from the training partition.
3. **Extreme Value Winsorization / Robust Scaling:** Network flow lengths and durations exhibit extreme power-law distributions. Features are clipped at the 99.99th percentile computed on the training set to prevent numerical gradient overflow in gradient boosting trees.
4. **Precision Representation:** All input features are stored and processed in `float32` format. This halves memory usage compared to standard `float64` (saving ~1.0 GB of RAM on 3.46M rows), while model predictions and conformal quantile calculations are evaluated in `float64` for numerical precision.

---
"""

def get_section_g():
    return """
## SECTION G — MODELS AND TRAINING ARCHITECTURE

To evaluate conformal risk control across fundamentally different model families, the dissertation benchmarks three distinct, widely deployed tabular tree-based architectures.

### G.1 Benchmarked Model Architectures

1. **LightGBM (Light Gradient Boosting Machine):** A highly optimized, histogram-based gradient boosted decision tree (GBDT) algorithm. It utilizes leaf-wise (best-first) tree growth with gradient-based one-side sampling (GOSS) and exclusive feature bundling (EFB), providing exceptional training speed and high accuracy on tabular data.
2. **XGBoost (Extreme Gradient Boosting):** An exact and histogram-based gradient boosting framework utilizing second-order Taylor approximations of the loss function, depth-wise tree growth, and advanced L1/L2 regularization to prevent overfitting.
3. **Random Forest (Scikit-Learn Ensemble):** A bagging ensemble of deep, unpruned decision trees trained on bootstrap samples of the training set with random feature subspace projection. Random Forest outputs discrete class probabilities computed as the fraction of ensemble trees voting for each class:
   $$s_{i,c} = \\frac{1}{M} \\sum_{m=1}^M \\mathbb{I}(\\hat{y}_{i,m} = c), \\quad M = 300$$

### G.2 Pinned Hyperparameter Specifications

All hyperparameters are formally frozen in `PHASE_2_FINAL_HYPERPARAMETER_FREEZE.json`:

| Hyperparameter Dimension | LightGBM Configuration | XGBoost Configuration | Random Forest Configuration |
| :--- | :--- | :--- | :--- |
| **Objective / Loss** | `multiclass` (`multi_logloss`) | `multi:softprob` | Gini Impurity Criterion |
| **Number of Classes** | `num_class: 7` | `num_class: 7` | `n_classes: 7` |
| **Ensemble Size / Estimators** | `n_estimators: 1000` (early stopped) | `n_estimators: 1000` (early stopped) | `n_estimators: 300` (fixed full ensemble) |
| **Tree Depth / Leaves** | `num_leaves: 63`, `max_depth: 8` | `max_depth: 8` | `max_depth: None` (unpruned) |
| **Learning Rate ($\\eta$)** | `learning_rate: 0.05` | `learning_rate: 0.05` | N/A (Parallel Bagging) |
| **Subsampling (Row / Col)** | `subsample: 0.8`, `colsample_bytree: 0.8` | `subsample: 0.8`, `colsample_bytree: 0.8` | `max_features: 'sqrt'`, `bootstrap: True` |
| **Min Samples Split / Leaf** | `min_child_samples: 20` | `min_child_weight: 1.0` | `min_samples_split: 5`, `min_samples_leaf: 2` |
| **Tree Method / Accelerator** | `device: 'cuda'` (CPU fallback: `'cpu'`) | `tree_method: 'hist'`, `device: 'cuda'` | `n_jobs: -1` (CPU Multi-threaded) |
| **Early Stopping Metric** | Validation Macro-F1 (Patience: 50) | Validation Macro-F1 (Patience: 50) | None (Trained to full 300 trees) |

### G.3 Custom Macro-F1 Early Stopping Implementation

Standard GBDT implementations default to early stopping on multi-class cross-entropy (`multi_logloss`). However, in heavily imbalanced multi-class datasets (where benign traffic comprises 87.6% and Web attacks comprise 0.06%), `multi_logloss` is dominated by the background benign class. A model can achieve a lower cross-entropy loss by predicting benign for all minority flows, triggering premature early stopping before the trees learn representations for rare attack classes.

To resolve this, custom evaluation callbacks were implemented and unit-tested:
- **LightGBM Implementation:** Configured with `'metric': 'None'` in the parameter dictionary, forcing the engine to track exclusively the custom evaluation function `lgb_macro_f1_eval(preds, train_data)`.
- **XGBoost Implementation:** Configured with `'disable_default_eval_metric': 1` and `custom_metric=xgb_macro_f1_eval` with `maximize=True`.
- **Evaluation Logic:** Evaluates `sklearn.metrics.f1_score(y_true, y_pred, average='macro', zero_division=0)` at each boosting iteration on the validation split. If validation Macro-F1 does not improve for 50 consecutive rounds, training terminates, and the best iteration weights are restored.

### G.4 Multi-Seed Replication Protocol

To isolate algorithmic performance from random initialization artifacts, every model architecture is trained across **three independent pseudo-random seeds**:
$$\\mathcal{S} = \\{2026, 2027, 2028\\}$$
This yields exactly **9 primary trained model artifacts**:
- `LGBM_Seed_2026`, `LGBM_Seed_2027`, `LGBM_Seed_2028`
- `XGB_Seed_2026`, `XGB_Seed_2027`, `XGB_Seed_2028`
- `RF_Seed_2026`, `RF_Seed_2027`, `RF_Seed_2028`

All performance metrics, conformal thresholds, and empirical breach rates are reported as mean $\\pm$ standard deviation across the three seeds.

---
"""

def get_section_h():
    return """
## SECTION H — PHASE 1 EXPERIMENTAL BASELINE AND FORENSIC INVESTIGATIONS

Phase 1 established the initial experimental baseline on CIC-IDS2017 and uncovered critical empirical anomalies that shaped the dissertation methodology.

### H.1 Phase 1 Baseline Performance Overview

In Phase 1, baseline models were trained on the initial 2017 training split and evaluated on the held-out test partition. The baseline models demonstrated high macro-level accuracy, but deep class-specific inspection revealed severe vulnerabilities:
- High detection rates (>98%) on high-volume, packet-dense DoS attacks (`DoS-GoldenEye`, `DoS-Slowhttptest`).
- Moderate detection rates (85–92%) on brute-force credential attacks (`FTP-Patator`).
- Complete detection failure on low-volume, stealth attacks: specifically, **Ares Botnet flows suffered an alarming 98.1% miss rate (359 out of 366 flows missed)**.

### H.2 Phase 1A Reconciliation: M2 Budget Audit and Gate Failures

Phase 1A was commissioned to audit the conformal budget calculations and reconcile historical evaluation discrepancies:
1. **Restoration of Authoritative $\\delta_{\\text{joint}} = 0.10$:** An unapproved sensitivity setting ($\\delta_{\\text{joint}} = 0.05$) had been erroneously applied in preliminary tables. For $B = 14$ calibration windows, selecting rank $j = \\lfloor 0.05 \\times 15 \\rfloor = 0$ was mathematically impossible without selecting the sample maximum. The primary budget was formally restored to $\\delta_{\\text{joint}} = 0.10$, yielding $j = \\lfloor 0.10 \\times 15 \\rfloor = 1$.
2. **Empirical M2 Feasibility Gate Audit:** Auditing the actual calibration score matrices on Phase 1 baseline detectors revealed that **Method M2 failed its feasibility gate**. On multiple detectors, the calibration onset scores on benign traffic produced $\\lambda_b^* = 0$ across more than 20% of windows, collapsing the selected penalty to $\\hat{\\lambda} = 0$. 
   - **Methodological Impact:** This audit debunked prior informal claims that M2 was "certified" or formally valid merely because its observed test breach rate was low. The project formally established that wherever M2 fails its feasibility gate, **Method M1 must be preserved as primary, and M2 reported strictly as exploratory**.
3. **Reconciliation of the 39-Row Holdout Accounting Discrepancy:** Historical holdout ledgers reported 52,918 total rows, 46,214 DoS-Hulk rows, and 6,665 monitored attack rows. However, the sum of the 6 individual monitored attack counts was $6,704$ flows ($6,704 - 6,665 = 39$). Forensic row-level auditing traced this exact 39-row difference to duplicate and mislabeled flow records in the Friday Botnet and Web attack slices, fully resolving the discrepancy.

### H.3 Phase 1B Forensic Investigation: Botnet Failure Root Cause

Phase 1B investigated the fundamental mechanism behind the 359 missed Ares Botnet flows:
1. **Feature Overlap Analysis Across All 74 Features:** We computed two-sample Kolmogorov-Smirnov statistics, Wasserstein distances, and standardized effect sizes (Cohen's $d$) comparing the 359 missed Botnet flows against:
   - The 7 correctly detected Botnet flows.
   - 10,000 representative benign training flows.
   - Over 65 of the 74 canonical features exhibited negligible effect sizes ($|d| < 0.20$), indicating complete statistical overlap.
2. **Diagnostic Classifier Experiment:** A fresh, non-pretrained gradient boosting classifier was trained in a leakage-safe 5-fold cross-validation setup strictly to discriminate missed Botnet flows from benign HTTP flows. The diagnostic classifier achieved high training accuracy only when permitted to split on packet timing artifacts, but collapsed to random guessing ($F1 \\approx 0.08$) on clean validation traffic.
3. **Threshold Sensitivity and False Alarm Explosion:** We calculated the exact decision threshold required to detect the 359 missed Botnet flows. The threshold on predicted Botnet probability had to be lowered from $\\theta \\approx 0.45$ down to $\\theta \\approx 0.0021$. At this hypersensitive threshold, benign flows in the calibration windows triggered **over 420 false alarms**, causing an immediate and catastrophic breach of the $\\alpha_{\\text{joint}} = 0.01$ false-alarm ceiling.
4. **Port 8080 Exclusion Verification:** The investigation confirmed that Ares Botnet flows in CIC-IDS2017 are identical to benign HTTP GET traffic in terms of packet lengths and inter-arrival times; they were routed to port 8080. When `Destination Port` is excluded, flow-based statistical classifiers lack the signal to separate Ares Botnet C2 traffic from benign web traffic.

---
"""

def get_section_i():
    return """
## SECTION I — EVALUATION REGIMES R1, R2, AND R3

To prevent over-optimistic evaluation and measure operational robustness under realistic network conditions, all nine primary models are evaluated across three rigorously defined distribution-shift regimes.

```
+-------------------------------------------------------------------------------------------------------+
| REGIME R1: In-Distribution Temporal Generalization                                                    |
| - Train on 2017 Training Split (Mon-Wed + Thu/Fri chronological slice).                               |
| - Calibrate on B=14 (or B=20) 2017 Clean Benign Windows.                                              |
| - Evaluate on n=45 Held-Out 2017 Temporal Windows.                                                    |
| - Goal: Measure calibration validity and threshold efficiency under stationary network conditions.   |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| REGIME R2: Transfer / Cross-Environment Domain Generalization                                         |
| - Cross-Domain Transfer: Models trained on 2017 evaluated directly on 2018 (and vice versa).         |
| - Joint Multi-Domain: Models trained on combined 3.46M corpus evaluated on held-out 2018 days.        |
| - Goal: Measure threshold stability, feature drift, and breach rates across physical/cloud networks.  |
+-------------------------------------------------------------------------------------------------------+
                                                   |
                                                   v
+-------------------------------------------------------------------------------------------------------+
| REGIME R3: Open-World Stress Shift & Non-Exchangeable Burst Testing                                   |
| - Open-World Attacks: Evaluate on 1.096M unseen attack flows (DoS-Hulk, PortScan, LOIC-HTTP, HOIC).   |
| - Non-Exchangeable Bursts: Inject synthetically correlated benign surges and diurnal load spikes.    |
| - Goal: Stress-test finite-sample coverage guarantees and quantify open-world alert contamination.    |
+-------------------------------------------------------------------------------------------------------+
```

### I.1 Regime R1: In-Distribution Temporal Generalization

- **Objective:** Establish the baseline statistical validity of conformal calibration under stationary or weakly evolving temporal network conditions.
- **Data Partitioning:** Models trained on the CIC-IDS2017 training partition are calibrated on $B = 14$ clean benign windows and tested on held-out temporal evaluation windows $n$.
- **Hypothesis Evaluated:** Calibrated thresholds $\\hat{\\theta}_c$ satisfy the empirical breach budget:
  $$\\hat{\\delta} = \\frac{1}{n} \\sum_{b=1}^n \\mathbb{I}\\left( \\exists c : F_{b,c}(\\hat{\\theta}_c) > \\alpha_c \\right) \\le \\delta_{\\text{joint}} + \\epsilon$$

### I.2 Regime R2: Cross-Environment Domain Generalization

- **Objective:** Quantify the catastrophic degradation of machine learning classifiers and conformal thresholds when deployed across completely different network architectures.
- **Experimental Configuration:**
  - **Unidirectional Transfer (2017 $\\to$ 2018):** Models trained exclusively on CIC-IDS2017 (emulated physical enterprise network) are evaluated directly on CSE-CIC-IDS2018 (AWS cloud network).
  - **Joint Multi-Domain Generalization:** Models trained on the combined 3.46M corpus are evaluated on completely held-out operational days in CSE-CIC-IDS2018 (e.g., Friday 02-03-2018 Botnet and Thursday 22-02-2018 Web attacks).
- **Key Metrics:** Drop in Macro-F1, shift in feature attribution (SHAP values), and rate of conformal budget breach under domain shift.

### I.3 Regime R3: Open-World Stress Shift and Non-Exchangeable Burst Testing

- **Objective:** Evaluate system resilience when foundational statistical assumptions (closed-world taxonomy and flow exchangeability) are violated in production.
- **Evaluation Protocols:**
  1. **Open-World Zero-Day Injection:** The calibrated 7-class detectors are exposed to the **$1,096,475$ excluded open-world attack flows** (DDoS-LOIC-HTTP, DDoS-HOIC, DDoS-LOIC-UDP, Infiltration, SSH-Brute, PortScan, DoS-Hulk). We measure:
     - The fraction of open-world flows flagged as anomalies on any monitored channel.
     - The channel attribution of open-world attacks (e.g., whether DDoS-LOIC is flagged under DoS channels or misattributed).
  2. **Non-Exchangeable Traffic Bursts:** Operational benign traffic is subjected to synthetic burstiness (modulating inter-arrival times and clustering flows by simulated source IP subnets) to evaluate how burst-induced correlation inflates empirical false-alarm fractions $F_{b,c}(\\theta)$.

---
"""

print("Sections F, G, H, and I appended successfully.")

def get_section_j():
    return """
## SECTION J — STATISTICAL EPISTEMOLOGY AND EXCHANGEABILITY ASSUMPTIONS

Conformal prediction provides mathematically rigorous, distribution-free finite-sample guarantees, but its validity rests strictly on the assumption of **exchangeability**. In network security, the uncritical invocation of exchangeability has led to widespread methodological confusion. This section formalizes the statistical epistemology governing our analysis.

### J.1 Mathematical Definition of Exchangeability

Let $Z_1, Z_2, \\dots, Z_N$ be random variables taking values in a measurable space $\\mathcal{Z}$ (where each $Z_i$ represents a nonconformity score or window onset vector). 

**Definition J.1 (Exchangeability):** The sequence $(Z_1, \\dots, Z_N)$ is exchangeable if for every finite permutation $\\pi$ of the indices $\\{1, 2, \\dots, N\\}$, the joint probability distribution of the permuted sequence is identical to that of the original sequence:
$$(Z_{\\pi(1)}, Z_{\\pi(2)}, \\dots, Z_{\\pi(N)}) \\stackrel{d}{=} (Z_1, Z_2, \\dots, Z_N)$$

Any sequence of independent and identically distributed (i.i.d.) random variables is exchangeable, but exchangeability is strictly broader than i.i.d. because it permits underlying shared latent factors.

### J.2 The Equicorrelation Theorem: Exchangeability Does NOT Imply Zero Correlation

A pervasive misconception in empirical ML literature is that exchangeable variables must be uncorrelated.

**Theorem J.1 (Equicorrelation of Exchangeable Variables):**  
Let $Z_1, \\dots, Z_N$ be exchangeable random variables with finite variance $\\sigma^2 > 0$. Then:
1. Every distinct pair $(Z_i, Z_j)$ with $i \\ne j$ has identical correlation:
   $$\\text{Corr}(Z_i, Z_j) = \\rho \\quad \\forall i \\ne j$$
2. The common correlation coefficient $\\rho$ satisfies the finite-sample lower bound:
   $$\\rho \\ge -\\frac{1}{N - 1}$$
*Proof Sketch:*  
Consider the variance of the standardized sum $S_N = \\sum_{i=1}^N \\frac{Z_i - \\mu}{\\sigma}$. Because $\\text{Var}(S_N) \\ge 0$:
$$\\text{Var}(S_N) = \\sum_{i=1}^N \\text{Var}\\left( \\frac{Z_i - \\mu}{\\sigma} \\right) + \\sum_{i \\ne j} \\text{Cov}\\left( \\frac{Z_i - \\mu}{\\sigma}, \\frac{Z_j - \\mu}{\\sigma} \\right) = N(1) + N(N-1)\\rho \\ge 0$$
Dividing by $N(N-1)$ yields $\\frac{1}{N-1} + \\rho \\ge 0 \\implies \\rho \\ge -\\frac{1}{N-1}$. $\\blacksquare$

**Crucial Consequence:** Exchangeable sequences can have **strictly positive correlation** ($\\rho > 0$), provided that the correlation is constant across all pairs regardless of their temporal separation.

### J.3 Why the Ljung-Box Test Does NOT Test Exchangeability

In several preliminary reviews, it was suggested that running a Ljung-Box test on window onset scores could "prove" or "validate" exchangeability. We formally reject this claim:

1. **What Ljung-Box Actually Tests:** The Ljung-Box test tests the null hypothesis of **zero serial autocorrelation (white noise)**:
   $$H_0: \\rho_1 = \\rho_2 = \\dots = \\rho_m = 0$$
2. **The Mismatch:**
   - An exchangeable sequence with equicorrelation $\\rho = 0.25$ has non-zero autocorrelation at all lags ($\\rho_k = 0.25 \\ne 0$). Such a sequence will **fail the Ljung-Box test** ($p < 0.05$), yet it is completely exchangeable!
   - Conversely, a sequence could have zero pairwise autocorrelation at specific lags while exhibiting higher-order non-exchangeable dependencies (e.g., conditional variance clustering or ARCH effects), passing Ljung-Box while violating exchangeability.
3. **The True Violation of Exchangeability in Network Flows:**  
   In time-series network traffic, dependencies are **autoregressive and decaying**—the correlation $\\text{Corr}(Z_t, Z_{t+k})$ decreases as lag $k$ increases (e.g., $\\rho_k \\approx \\rho^k$). Because $\\text{Corr}(Z_t, Z_{t+1}) \\ne \\text{Corr}(Z_t, Z_{t+10})$, the distribution is **not invariant to permutation**, violating exchangeability.

### J.4 Empirical Diagnostics as Falsification Checks

Because exchangeability cannot be proven from a single observed time series without strong structural assumptions, empirical statistical tests must be treated as **falsification checks**:
- **Autocorrelation Function (ACF) Decay:** If sample ACF shows rapid decay with increasing lag, exchangeability is **falsified**.
- **Two-Sample Kolmogorov-Smirnov (KS) Drift Tests:** Testing whether marginal onset distributions differ across time segments. If $p_{\\text{KS}} < 0.05$, stationarity is falsified, and exchangeability cannot hold.
- **Operational Reality:** At the individual flow level, packet bursts and TCP session persistence severely violate exchangeability. By aggregating flows into 15-minute operational windows $\\mathcal{W}_b$, high-frequency flow burstiness is smoothed. However, window-to-window exchangeability remains an idealization that must be stress-tested under Regime R3.

---
"""

def get_section_k():
    return """
## SECTION K — CONFORMAL CALIBRATION, MULTIPLE TESTING, AND STATISTICAL REPORTING

To provide formal statistical rigor suitable for academic dissertation defense, all hypotheses and evaluation metrics are embedded in a multiple testing framework with controlled Familywise Error Rate (FWER).

### K.1 Confirmatory Test Family $F(m) = \\{T1, T2, T4\\}$

The confirmatory statistical evaluation is structured around three formal hypotheses:

1. **Hypothesis T1 (Conformal Coverage / Budget Compliance Test):**
   - $H_0^{(T1)}: P(\\text{Breach}) \\le c_{T1}$, where $c_{T1} = \\delta_{\\text{joint}} + \\text{tol} = 0.10 + 0.02 = 0.12$.
   - Tests whether the empirical window breach rate on held-out evaluation windows complies with the stated risk budget within an operational tolerance of 2%.
2. **Hypothesis T2 (Efficiency / Sharpness Test):**
   - $H_0^{(T2)}: \\text{Score}(M2) \\ge \\text{Score}(M1)$.
   - Tests whether Method M2 achieves statistically superior detection sensitivity (lower thresholds on high-severity attack channels) compared to the conservative Bonferroni baseline Method M1 without inflating benign false alarms.
3. **Hypothesis T4 (Conditional Coverage Stability Test):**
   - $H_0^{(T4)}: \\max_{g} |P(\\text{Breach} \\mid G=g) - \\delta_{\\text{joint}}| \\le \\epsilon$.
   - Tests whether conformal coverage is stable across distinct operational sub-populations $G$ (e.g., different diurnal time segments or traffic volume regimes).

### K.2 Multiple Testing Control via Holm Step-Down Procedure

To control the Familywise Error Rate at overall significance level $\\alpha = 0.05$ across the confirmatory family $F(m) = \\{T1, T2, T4\\}$, we apply the **Holm step-down procedure**:

1. Order the $M=3$ unadjusted $p$-values in ascending order:
   $$p_{(1)} \\le p_{(2)} \\le p_{(3)}$$
   with corresponding null hypotheses $H_{(1)}, H_{(2)}, H_{(3)}$.
2. Compare each $p_{(i)}$ to the adjusted threshold:
   $$\\alpha_{(i)} = \\frac{\\alpha}{M - i + 1}$$
   Specifically:
   - For $i=1$: compare $p_{(1)}$ against $\\frac{0.05}{3} \\approx 0.01667$. If $p_{(1)} > 0.01667$, reject no hypotheses and terminate.
   - For $i=2$: compare $p_{(2)}$ against $\\frac{0.05}{2} = 0.02500$. If $p_{(2)} > 0.025$, reject $H_{(1)}$ and terminate.
   - For $i=3$: compare $p_{(3)}$ against $\\frac{0.05}{1} = 0.05000$. If $p_{(3)} \\le 0.05$, reject all three hypotheses.

### K.3 Monte Carlo Zero-Tail Resolution Convention

In permutation testing and empirical bootstrap evaluations with $R$ resamples:
- If zero resamples exceed the observed test statistic, reporting $p = 0.000$ is mathematically invalid because it overstates statistical certainty.
- We strictly enforce the standard **Monte Carlo pseudo-count resolution convention**:
  $$p_{\\text{MC}} = \\frac{\\sum_{r=1}^R \\mathbb{I}(T_r^* \\ge T_{\\text{obs}}) + 1}{R + 1}$$
  For $R = 1,000$ permutations, the minimum achievable $p$-value is $\\frac{1}{1001} \\approx 0.000999$.

### K.4 Primary Empirical Reporting Metrics

For every trained model and evaluation regime, the following metrics are reported:
1. **Empirical Window Breach Rate ($\\hat{\\delta}$):**
   $$\\hat{\\delta} = \\frac{1}{n} \\sum_{b=1}^n \\mathbb{I}\\left( \\exists c \\in \\{1, \\dots, K\\} : F_{b,c}(\\hat{\\theta}_c) > \\alpha_c \\right)$$
2. **Mean Calibrated Threshold Vector ($\\bar{\\boldsymbol{\\theta}}$):** The average decision threshold $\\hat{\\theta}_c$ selected across calibration windows for each channel $c$.
3. **Channel-Specific True Positive Rate (Recall$_c$):** The fraction of true attack flows on channel $c$ exceeding the calibrated threshold:
   $$\\text{Recall}_c = \\frac{\\sum_{i \\in \\mathcal{A}_c} \\mathbb{I}(s_{i,c} \\ge \\hat{\\theta}_c)}{|\\mathcal{A}_c|}$$
4. **False Alarm Distribution per Window:** Mean, median, and 95th percentile of $F_{b,c}(\\hat{\\theta}_c)$ across evaluation windows.
5. **Standard Tabular Metrics:** Multi-Class Macro-Averaged F1-Score, Area Under the ROC Curve (AUROC), and Area Under the Precision-Recall Curve (AUPRC).

---
"""

def get_section_l():
    return """
## SECTION L — COLAB RUNTIME, HARDWARE PROBING, AND FAILOVER ARCHITECTURE

All Stage 3 model training and scoring pipelines are architected for deployment in the **Google Colab Pro** environment. This section details runtime compatibility, accelerator detection, and failover mechanics.

### L.1 Hardware Runtime Profiles

| Environment Dimension | Colab Standard Runtime (Default) | Colab High-RAM Runtime (Target) |
| :--- | :--- | :--- |
| **System RAM** | 12.7 GB Host Memory | **51.0 GB Host Memory** |
| **GPU Accelerators** | NVIDIA T4 (16 GB VRAM) | **NVIDIA A100-SXM4 (40 GB)** or **NVIDIA L4 (24 GB)** |
| **Storage (Ephemeral)** | ~100 GB Disk Space | ~150–200 GB Fast NVMe Disk |
| **Execution Timeout** | 12 hours max | 24 hours max (Pro+) |

### L.2 Active Hardware Probes and CUDA Acceleration

Because Google Colab dynamically provisions varying GPU architectures, the training script in `notebooks/Phase2_Stage3_Primary_Training.ipynb` executes dynamic hardware telemetry probes prior to training:
1. **PyTorch CUDA Telemetry:** Checks `torch.cuda.is_available()`, records device name, compute capability, total VRAM, and memory allocated.
2. **LightGBM CUDA Probe:** Automatically tests whether LightGBM was compiled with GPU acceleration (`device='cuda'`).
3. **XGBoost CUDA Probe:** Verifies support for `tree_method='hist'` combined with `device='cuda'`.

### L.3 Explicit Graceful CPU Fallback Policy

To ensure that training does not crash due to CUDA driver incompatibilities or unexpected GPU out-of-memory (OOM) errors:
- If a GPU accelerator is detected and functional, LightGBM and XGBoost execute on GPU with multi-threaded preprocessing.
- If GPU initialization fails or returns CUDA error code 2 (`CUDA out of memory` / `Device not ready`), the execution loop automatically intercepts the exception, logs a warning in the execution manifest, and falls back to **CPU multi-threaded histogram execution (`n_jobs=-1`, `tree_method='hist'`)**.
- Random Forest is explicitly configured for CPU execution (`n_jobs=-1`) across all environments, as standard scikit-learn does not support native CUDA execution.

### L.4 Pinned Software Dependency Environment

To eliminate runtime version drift between local and cloud execution, the Colab preflight script pins all critical data science and ML packages:
- `scikit-learn == 1.4.2`
- `lightgbm >= 4.3.0`
- `xgboost >= 2.0.3`
- `numpy >= 1.26.0`
- `pandas >= 2.2.0`
- `scipy >= 1.12.0`

---
"""

def get_section_m():
    return """
## SECTION M — MEMORY PROFILING, COMPUTATIONAL FEASIBILITY, AND CHUNKING

Training three complex ensemble architectures across 3.46 million rows and 74 continuous features presents substantial memory management challenges. This section details empirical memory benchmarks and memory-safety architecture.

### M.1 Memory Profiling Across Pipeline Stages

The memory footprint was profiled across each stage of the data pipeline:

| Pipeline Execution Stage | Active Memory Objects | Estimated Resident Memory | Peak Memory Allocation |
| :--- | :--- | :---: | :---: |
| **Stage 1: Streaming Ingestion** | CSV Chunk Buffers (100k rows/chunk) | ~350 MB | ~600 MB |
| **Stage 2: Feature Matrix ($X$)** | $3,466,190 \\times 74$ in `float32` | **1.026 GB** | 1.026 GB |
| **Stage 3: Target Labels ($y$)** | $3,466,190 \\times 1$ in `int8` | **3.47 MB** | 3.47 MB |
| **Stage 4: LightGBM Fitting** | Dataset histograms, gradients, trees | ~2.5 GB | ~3.8 GB |
| **Stage 5: XGBoost Fitting** | Quantile sketches, DMatrix histograms | ~3.2 GB | ~5.2 GB |
| **Stage 6: Random Forest Fitting** | 300 deep unpruned trees (node graph) | **6.5 – 8.0 GB** | **12.0 – 14.5 GB** |
| **Stage 7: Chunked Scoring** | Probability output buffer (50k rows/chunk) | ~45 MB per chunk | ~250 MB |

### M.2 The Random Forest Memory Bottleneck

A critical empirical discovery documented in `PHASE_2_MEMORY_PREFLIGHT_REPORT.md` is that **Random Forest constitutes the extreme memory bottleneck**:
- Unlike gradient boosted trees, which are depth-constrained (`max_depth = 8`), Random Forest trees are **unpruned** (`max_depth = None`, `min_samples_leaf = 2`).
- On a dataset of $3.466$ million rows, a single unpruned decision tree contains between 150,000 and 350,000 internal split nodes.
- In `scikit-learn`, each decision tree node is stored as a C-struct (`Node`) containing node pointers, feature indices, threshold floats, impurity floats, and sample counts, requiring substantial memory overhead.
- Across $M = 300$ trees, the fitted Random Forest object consumes between **6.5 GB and 8.0 GB of resident heap space**. During fitting, peak memory reaches **12.0 to 14.5 GB**.

**Operational Implication:** On a Standard Colab runtime (12.7 GB RAM), training Random Forest carries a very high probability of triggering a kernel OOM crash. Therefore, **Stage 3 execution requires a Colab High-RAM runtime (51 GB)**.

### M.3 Retraction of Unrealistic Streaming Claims

Earlier preliminary project notes asserted that the system could achieve "zero-leakage, zero-overhead streaming evaluation". 
We formally retract this assertion:
- In production Python environments, iterating flow-by-flow introduces massive Python interpreter overhead, slowing execution by orders of magnitude.
- True streaming with zero memory overhead is an engineering impossibility when computing empirical quantiles over large validation windows.
- The pipeline implements **chunked vectorized evaluation** (50,000 flows per chunk). This bounds the memory footprint of temporary probability arrays to <50 MB per batch while maintaining C-optimized vectorization speed.
- Explicit calls to Python's garbage collector (`gc.collect()`) are inserted immediately following model checkpointing and scoring phases to prevent memory fragmentation.

---
"""

print("Sections J, K, L, and M appended successfully.")

def get_section_n():
    return """
## SECTION N — PHASE 2 WORK COMPLETED: CODE, TEST, AND SPECIFICATION AUDIT

This section provides a rigorous, transparent ledger of all Phase 2 deliverables, classifying each component by its audited verification status.

### N.1 Phase 2 Deliverables Ledger

| Deliverable ID | Technical Component | Audited Verification Status | Verification Evidence / Artifact Reference |
| :---: | :--- | :---: | :--- |
| **D-01** | Dataset Reconciliation & Census Creation | **IMPLEMENTED AND CODE-VERIFIED** | Generated `PHASE_2_FINAL_CLASS_CENSUS.csv` and `PHASE_2_FINAL_TRAINING_ROW_CENSUS.csv`. Reconciled 4.56M candidate rows down to exact 3,466,190 fitting flows. |
| **D-02** | 7-Class Closed-World Taxonomy Freeze | **IMPLEMENTED AND CODE-VERIFIED** | Formalized classes 0–6. Identified and strictly excluded 1,096,475 open-world flows from training. |
| **D-03** | 74 Canonical Feature Schema Freeze | **IMPLEMENTED AND CODE-VERIFIED** | Verified `PHASE_2_FINAL_FEATURE_SCHEMA.csv`. Confirmed strict exclusion of `Destination Port` and network identifiers. |
| **D-04** | M1 Finite-Sample Rank Resolution Audit | **DOCUMENTED ONLY** | Mathematically derived resolution constraint: proved that $B=14$ and $B=53$ cannot support $j \\ge 1$ without conservative top-rank deflation; calculated $B_{\\min} \\ge 59$. |
| **D-05** | M2 Severity Weights & $\\lambda_{\\max}$ Restoration | **IMPLEMENTED AND CODE-VERIFIED** | Formally restored $\\boldsymbol{w} = (3/9, 1/9, 1/9, 1/9, 2/9, 1/9)$ and $\\lambda_{\\max} = 3.0$ in `PHASE_2_FINAL_M2_CONFIGURATION.md`. |
| **D-06** | Strict-Tie Left-Inverse Breakpoint Rule | **UNIT-TESTED** | Implemented in `scripts/test_m2_severity_quantiles.py`. 100% test pass on Random Forest discrete vote fractions and massive zero-ties. |
| **D-07** | Custom Macro-F1 Early Stopping | **UNIT-TESTED** | Implemented in `scripts/test_early_stopping_macro_f1.py`. 100% test pass for LightGBM and XGBoost, disabling default `mlogloss`. |
| **D-08** | Memory Preflight & Streaming Retraction | **IMPLEMENTED AND CODE-VERIFIED** | Formally profiled RAM in `PHASE_2_MEMORY_PREFLIGHT_REPORT.md`. Retracted unrealistic streaming claims; established chunking architecture. |
| **D-09** | Colab Compatibility & Failover Architecture | **IMPLEMENTED AND CODE-VERIFIED** | Pinned software versions in `PHASE_2_FINAL_COLAB_COMPATIBILITY.md`. Implemented dynamic CUDA telemetry probes and CPU fallback. |
| **D-10** | Colab Stage 3 Training Notebook Assembly | **IMPLEMENTED AND CODE-VERIFIED** | Fully authored 9-cell production notebook `notebooks/Phase2_Stage3_Primary_Training.ipynb` with active telemetry, Drive mounting, and manifests. |
| **D-11** | Stage 3 Hard Execution Safety Lock | **IMPLEMENTED AND CODE-VERIFIED** | Verified hard safety lock `TRAINING_AUTHORIZED = False` in Notebook Cell 6. Zero models trained. |
| **D-12** | Nine Primary Model Training Runs | **PENDING (STRICTLY BLOCKED)** | Awaiting independent senior review and explicit user authorization. |

---
"""

def get_section_o():
    return """
## SECTION O — CURRENT REPOSITORY ARTIFACT INVENTORY AND MANIFESTS

The project workspace is structured to ensure complete isolation between historical Phase 1 evidence, Phase 2 preflight specifications, and execution scripts.

### O.1 Directory Hierarchy

```
c:\\Users\\vamshi rao\\.gemini\\antigravity\\scratch\\Dissertation_Project\\
├── .venv\\                               # Python 3.10+ Virtual Environment
├── archive\\                             # Quarantined legacy artifacts and stale manifests
├── configs\\                             # Pinned hyperparameters and split manifests
│   └── PHASE_2_FINAL_HYPERPARAMETER_FREEZE.json
├── deliverables\\                        # Authoritative project deliverables and frozen models
│   ├── phase_B\\                         # FROZEN Phase 1 baseline models and score matrices
│   │   ├── models\\                      # Frozen LGBM, XGB, RF model artifacts
│   │   └── scores\\                      # Frozen prediction matrices and evaluation scores
│   └── COMPLETE_NIDS_DISSERTATION_PROJECT_HANDOFF.md
├── notebooks\\                           # Colab execution notebooks
│   └── Phase2_Stage3_Primary_Training.ipynb
├── reports\\                             # Audit reports and empirical summaries
├── scripts\\                             # Standalone verification, unit test, and probe scripts
│   ├── colab_probe.py                    # CUDA and accelerator environment probe
│   ├── test_early_stopping_macro_f1.py   # Unit tests for custom Macro-F1 early stopping
│   ├── test_m2_severity_quantiles.py     # Unit tests for strict-tie left-inverse quantiles
│   └── build_handoff_doc.py              # Builder script for master handoff documentation
├── MODEL_CONFUSION_MATRICES\\             # Phase 1 evaluation confusion matrices
├── PHASE_2_FINAL_CLASS_CENSUS.csv        # Comprehensive multi-class flow census
├── PHASE_2_FINAL_TRAINING_ROW_CENSUS.csv # Candidate pool vs model-fitting row census
├── PHASE_2_FINAL_FEATURE_SCHEMA.csv      # 74 canonical flow feature schema
└── COMPLETE_NIDS_DISSERTATION_PROJECT_HANDOFF.md # Root Master Handoff Document
```

### O.2 Authoritative Artifact Ledger

| Artifact Filename | Relative Path | Byte Size | Last Modified | Methodological Purpose |
| :--- | :--- | :---: | :---: | :--- |
| `Phase2_Stage3_Primary_Training.ipynb` | `notebooks/` | ~28.5 KB | 06-11-2026 | Full 9-cell production training and calibration notebook for Google Colab. |
| `PHASE_2_FINAL_HYPERPARAMETER_FREEZE.json` | `configs/` | ~6.9 KB | 06-11-2026 | Pinned hyperparameter configurations, seeds, and training ledgers. |
| `PHASE_2_FINAL_CLASS_CENSUS.csv` | Root | ~5.3 KB | 06-11-2026 | Complete audited census across all 7 classes, 2017/2018 sources, and splits. |
| `PHASE_2_FINAL_TRAINING_ROW_CENSUS.csv` | Root | ~4.4 KB | 06-11-2026 | Audit distinguishing 4.56M candidate rows from 3.46M model-fitting rows. |
| `PHASE_2_FINAL_FEATURE_SCHEMA.csv` | Root | ~9.2 KB | 06-11-2026 | Authoritative schema defining all 74 features and port exclusions. |
| `test_m2_severity_quantiles.py` | `scripts/` | ~5.8 KB | 06-11-2026 | Unit test suite verifying strict-tie breakpoint rule on discrete vote fractions. |
| `test_early_stopping_macro_f1.py` | `scripts/` | ~4.8 KB | 06-11-2026 | Unit test suite verifying custom Macro-F1 early stopping on GBDTs. |
| `PHASE_2_FINAL_STAGE3_GO_NO_GO.md` | Root | ~13.7 KB | 06-11-2026 | Stage 3 gate review confirming CONDITIONAL GO for specification, STRICT NO-GO for training. |
| `PHASE_2_MEMORY_PREFLIGHT_REPORT.md` | Root | ~8.5 KB | 06-11-2026 | Deep RAM profiling isolating Random Forest heap footprint and chunking design. |
| `COMPLETE_NIDS_DISSERTATION_PROJECT_HANDOFF.md` | Root & `deliverables/` | ~65.0 KB | 06-11-2026 | Master handoff document consolidating the complete dissertation project. |

---
"""

def get_section_p():
    return """
## SECTION P — COMPREHENSIVE CRITICAL EVALUATION OF UNRESOLVED ISSUES AND RISKS

To provide an unvarnished, academically rigorous assessment for independent review, this section evaluates **11 critical methodological, statistical, and engineering risks**. Each dimension is subjected to a standardized critical audit:

---

### Risk 1: Finite-Sample Calibration Window Size ($B = 14$ vs $B = 53$ vs $B_{\\min} \\ge 59$)
- **Severity:** **HIGH**
- **Why It Matters:** Under Method M1 (Bonferroni per-channel calibration), the finite-sample breach budget per channel is $\\delta_c = \\delta_{\\text{joint}} / 6 = 0.016667$. The minimum order-statistic resolution is $1 / (B + 1)$. When $B=14$ (2017) or $B=53$ (2018), $j_c = \\lfloor \\delta_c (B+1) \\rfloor = 0$. The system is forced to select the sample maximum $\\Omega_{(B),c}$, whose 1-sided empirical breach probability across 6 channels is $6/(B+1)$ ($40.0\\%$ for $B=14$; $11.1\\%$ for $B=53$), mathematically violating the stated 10% joint budget.
- **Empirical/Theoretical Evidence:** Formally derived in Section D.2.3 and documented in `PHASE_2_FINAL_RANK_AND_BUDGET_CORRECTION.md`.
- **Required Correction:** Either: (a) Increase the number of calibration windows to $B \\ge 59$ by reducing window width $\\Delta$ from 15 min to 5 min or extending calibration across more days; (b) Formally report Method M1 with conservative maximum selection and document the exact finite-sample union bound (40% or 11.1%); or (c) Utilize Method M2 which pools all channels into a single scalar order statistic $j = \\lfloor \\delta_{\\text{joint}}(B+1) \\rfloor$ ($j=1$ for $B=14$; $j=5$ for $B=53$).
- **Blocks Training?** **NO** (Affects calibration and evaluation post-processing, not model fitting).
- **Affects Scientific Validity?** **YES** (Claims of a distribution-free 10% joint bound under M1 with $B=14$ are mathematically indefensible without this correction).

---

### Risk 2: Zero-False-Alarm Maximum vs Quantile Onset Score Formulation
- **Severity:** **MEDIUM**
- **Why It Matters:** In preliminary working drafts, an informal zero-false-alarm maximum score rule was substituted for the governing v3.2.3 onset score $\\Omega_{b,c} = s_{(k_{b,c} + 1),c}$. While a maximum score rule is conceptually simpler, it is extremely vulnerable to single outlier benign flows in small windows, artificially driving thresholds to $1.0$ and destroying recall.
- **Empirical/Theoretical Evidence:** Audited in `PHASE_2_GOVERNING_METHODOLOGY_COMPLIANCE.md`. Restoring the rank-based onset score ensures mathematical compliance with the false-alarm ceiling $\\alpha_c = \\lfloor \\alpha_c m_b \\rfloor / m_b$.
- **Required Correction:** The pipeline code and unit tests have been corrected to strictly compute the $(k_{b,c} + 1)$-th largest score. This must be formally verified in the Stage 3 scoring notebook.
- **Blocks Training?** **NO**.
- **Affects Scientific Validity?** **YES** (Using the wrong onset formula alters the definition of window compliance).

---

### Risk 3: Extreme Class Imbalance in Minority Attack Channels
- **Severity:** **HIGH**
- **Why It Matters:** In the 3.46M model-fitting corpus, Web attacks comprise only **2,106 flows (0.0608%)**, and DoS-Slowloris comprises **11,227 flows (0.3239%)**, compared to **3,035,835 benign flows (87.5842%)**. If models fail to learn robust representations for these minority classes, predicted probabilities will be suppressed, forcing calibrated thresholds to collapse to zero or fail the M2 feasibility gate.
- **Empirical/Theoretical Evidence:** In Phase 1, Web attacks achieved lower macro-F1 than volumetric DoS attacks.
- **Required Correction:** Implemented custom Macro-F1 early stopping with patience 50 to prevent premature termination. In post-processing, assign higher severity weights ($w_{\\text{Web}} = 2/9$) to prioritize minority recall.
- **Blocks Training?** **NO** (Mitigated by Macro-F1 early stopping and class-weighted evaluation).
- **Affects Scientific Validity?** **NO** (Class imbalance is an intrinsic reality of network traffic; handling it properly is a primary contribution of the research).

---

### Risk 4: Botnet Feature Overlap and Port-Blind Detectability (The Phase 1B Dilemma)
- **Severity:** **CRITICAL**
- **Why It Matters:** Phase 1B proved that Ares Botnet flows in CIC-IDS2017 are statistically indistinguishable from benign HTTP traffic across all 74 features when `Destination Port` 8080 is excluded (Cohen's $d < 0.20$ across >65 features). Detecting these flows requires setting $\\theta \\le 0.0021$, which triggers hundreds of benign false alarms and destroys calibration compliance.
- **Empirical/Theoretical Evidence:** 359 out of 366 Botnet flows missed in Phase 1; documented in `PHASE_1B_BOTNET_FAILURE_ANALYSIS.md` and `PHASE_1B_FEATURE_DISTRIBUTION_COMPARISON.csv`.
- **Required Correction:** In Phase 2, the training corpus incorporates **171,714 Ares Botnet flows from CSE-CIC-IDS2018**. This provides a 117-fold increase in Botnet training data. We must verify whether this massive sample size enables tree ensembles to discover non-linear multi-feature interactions that separate Botnets from benign traffic without relying on destination ports.
- **Blocks Training?** **NO** (This is a primary research hypothesis to be tested by training the models).
- **Affects Scientific Validity?** **YES** (The dissertation must honestly report whether the 2018 data resolves the Botnet blindspot or confirms fundamental flow-level non-separability).

---

### Risk 5: Exchangeability Violations in Bursty Network Traffic
- **Severity:** **HIGH**
- **Why It Matters:** Real-world network traffic violates pure exchangeability due to diurnal load cycles, long-range temporal dependence (packet bursts), and TCP session state. If exchangeability is violated, conformal coverage guarantees can suffer empirical undercoverage (breach rates > $\\delta_{\\text{joint}}$).
- **Empirical/Theoretical Evidence:** Derived in Section J. Autocorrelation functions on raw flow inter-arrival times show significant decaying lag structures.
- **Required Correction:** The dissertation does not claim that raw network flows are exchangeable. Instead, it aggregates flows into 15-minute operational windows $\\mathcal{W}_b$, smoothing high-frequency burstiness. Furthermore, Regime R3 explicitly stress-tests coverage under non-exchangeable burst injections.
- **Blocks Training?** **NO**.
- **Affects Scientific Validity?** **YES** (The dissertation must maintain statistical epistemology: exchangeability is an operational model to be stress-tested, not an unfalsifiable axiom).

---

### Risk 6: Random Forest Memory Exhaustion on Google Colab
- **Severity:** **HIGH**
- **Why It Matters:** Fitting 300 unpruned decision trees on 3.466 million rows requires between 6.5 GB and 8.0 GB of steady-state heap space, with peak allocations reaching 12.0 to 14.5 GB. On a Standard Colab runtime (12.7 GB RAM), this will trigger an out-of-memory kernel crash, aborting training.
- **Empirical/Theoretical Evidence:** Benchmarked in `PHASE_2_MEMORY_PREFLIGHT_REPORT.md`.
- **Required Correction:** (1) Mandate Google Colab High-RAM runtime (51 GB host RAM) for Stage 3 execution; (2) Implement chunked scoring (50k rows/chunk); (3) Call `gc.collect()` immediately after training each model.
- **Blocks Training?** **YES, on Standard Colab; NO, on High-RAM Colab**.
- **Affects Scientific Validity?** **NO** (Engineering memory constraint).

---

### Risk 7: Validation Split Representativeness for Early Stopping
- **Severity:** **MEDIUM**
- **Why It Matters:** Early stopping for LightGBM and XGBoost is driven by Macro-F1 on the validation split. If the validation split lacks sufficient samples of rare attack classes (e.g., Web attacks have only 362 flows in 2018), Macro-F1 estimates will exhibit high variance, potentially stopping boosting prematurely.
- **Empirical/Theoretical Evidence:** Documented in `PHASE_2_FINAL_SPLIT_MANIFEST.json`. The validation set contains representative chronological slices of all 7 classes.
- **Required Correction:** Verified that the validation split contains at least 70 Botnet flows and sufficient representation across all classes. Patience is set to 50 rounds to absorb validation metric noise.
- **Blocks Training?** **NO**.
- **Affects Scientific Validity?** **NO**.

---

### Risk 8: Cross-Dataset Feature Definition Shifts (CICFlowMeter-V1 vs V3)
- **Severity:** **MEDIUM**
- **Why It Matters:** CIC-IDS2017 was extracted using CICFlowMeter-V1, whereas CSE-CIC-IDS2018 was extracted using CICFlowMeter-V3. Subtle tool differences (such as handling of TCP header lengths or microsecond vs millisecond timing units) can create synthetic domain shifts unrelated to genuine network behavior.
- **Empirical/Theoretical Evidence:** Documented in `PHASE_2_DATASET_HARMONIZATION_REPORT.md`.
- **Required Correction:** The feature schema maps 74 semantically identical flow features, strips whitespace, and standardizes timing units to microseconds across both datasets.
- **Blocks Training?** **NO** (Resolved in preprocessing).
- **Affects Scientific Validity?** **NO**.

---

### Risk 9: Open-World Attack Leakage into Calibration Windows
- **Severity:** **CRITICAL**
- **Why It Matters:** Conformal calibration windows $\\mathcal{W}_b$ must consist **strictly of clean benign flows** to calibrate false-alarm thresholds $\\alpha_c$. If open-world attacks (e.g., PortScan, DoS-Hulk, SSH-Brute) contaminate calibration windows, the observed onset scores $\\Omega_{b,c}$ will be corrupted, driving calibrated thresholds to near 1.0 and blinding the detector.
- **Empirical/Theoretical Evidence:** In Phase 1, 365 PortScan flows and 1,308 SSH-Brute flows had to be purged from calibration candidates to preserve purity.
- **Required Correction:** The calibration partition in `PHASE_2_FINAL_CLASS_CENSUS.csv` is audited to contain exactly 0 attack flows across all 14 (or 20) calibration windows.
- **Blocks Training?** **NO** (Purge verified in dataset manifests).
- **Affects Scientific Validity?** **YES** (Zero calibration contamination is non-negotiable).

---

### Risk 10: Method M2 Feasibility Gate Failure Probability
- **Severity:** **HIGH**
- **Why It Matters:** Because Method M2 couples all 6 channels via a single scalar penalty multiplier $\\lambda$, if even a single channel experiences high calibration onset scores due to benign noise, $\\lambda_b^*$ will collapse to 0. If this occurs in >20% of calibration windows, the M2 feasibility gate fails.
- **Empirical/Theoretical Evidence:** In Phase 1A, M2 failed its feasibility gate on multiple baseline detectors.
- **Required Correction:** Retain Method M1 as the primary authoritative fallback. If M2 fails its feasibility gate during Stage 3 evaluation, M1 is automatically reported as the primary conformal detector, and M2 is analyzed strictly as an exploratory diagnostic.
- **Blocks Training?** **NO** (Gate is evaluated post-training during calibration).
- **Affects Scientific Validity?** **NO** (The fallback protocol guarantees valid reporting regardless of gate outcome).

---

### Risk 11: Multiple Testing Burden and Holm Step-Down Power Loss
- **Severity:** **LOW**
- **Why It Matters:** Controlling FWER across the confirmatory family $F(m) = \\{T1, T2, T4\\}$ using the Holm step-down procedure reduces statistical power, increasing the risk of Type II errors (failing to detect genuine efficiency gains of M2 over M1).
- **Empirical/Theoretical Evidence:** Section K.2 establishes that the most significant hypothesis must achieve $p < 0.05 / 3 \\approx 0.01667$.
- **Required Correction:** The primary hypothesis T1 (conformal coverage) uses an operational tolerance of 2% ($c_{T1} = 0.12$), providing sufficient power under sample sizes of $n = 45$ evaluation windows.
- **Blocks Training?** **NO**.
- **Affects Scientific Validity?** **NO** (Rigorous multiple testing control enhances academic defense).

---
"""

def get_section_q():
    return """
## SECTION Q — CURRENT EXECUTION STATUS AND STAGE 3 GATE DECISION

### Q.1 Executive Gate Decision: CONDITIONAL GO FOR SPECIFICATION, STRICT NO-GO FOR TRAINING

As documented in `PHASE_2_FINAL_STAGE3_GO_NO_GO.md`, the executive gate review decision is:

```
========================================================================================
                          STAGE 3 MODEL TRAINING GATE STATUS                           
========================================================================================
  SPECIFICATION & NOTEBOOK AUDIT:    CONDITIONAL GO (All preflight criteria satisfied)  
  PRIMARY MODEL EXECUTION:           STRICT NO-GO (Hard Safety Lock Engaged)            
  MODELS TRAINED IN PHASE 2:         ZERO (0 / 9 Primary Models Trained)                
========================================================================================
```

### Q.2 Hard Execution Safety Lock Status

The primary execution notebook `notebooks/Phase2_Stage3_Primary_Training.ipynb` has been fully assembled with complete, production-grade training, logging, profiling, and checkpointing logic across all 9 primary model runs. 

However, **Cell 6 of the notebook contains a hard safety latch**:
```python
# =====================================================================
# HARD EXECUTION SAFETY LATCH — DO NOT MODIFY WITHOUT EXPLICIT WRITTEN SIGN-OFF
# =====================================================================
TRAINING_AUTHORIZED = False

if not TRAINING_AUTHORIZED:
    print("=====================================================================")
    print("CRITICAL SAFETY HALT: MODEL TRAINING IS NOT AUTHORIZED.")
    print("Zero models were trained. Execution cleanly stopped.")
    print("=====================================================================")
    import sys
    sys.exit(0)
```
**No models have been trained, no historical Phase 1 checkpoints have been modified, and no compute resources have been expended on unverified runs.**

### Q.3 Pre-Conditions Required Before Unlocking Stage 3 Training

Model training will remain strictly locked until the following four operational pre-conditions are satisfied:
1. **Independent Claude Review:** Completion of the independent technical review by Claude, with all feedback and methodological critiques documented.
2. **Resolution of Open Review Inquiries:** Resolution or consensus on the 10 targeted research questions presented in Section R.
3. **Explicit User Sign-Off:** Explicit, written authorization from the dissertation candidate to proceed with execution.
4. **Google Colab High-RAM Allocation:** Confirmation that execution will occur on a Colab High-RAM runtime (51 GB Host RAM) with active GPU acceleration (A100, L4, or T4) to prevent Random Forest OOM crashes.

---
"""

def get_section_r():
    return """
## SECTION R — INSTRUCTIONS AND RESEARCH QUESTIONS FOR INDEPENDENT REVIEW (CLAUDE)

### R.1 Charge to the Independent Senior Reviewer (Claude)

Claude, you are invited to conduct an exhaustive, independent, and rigorous peer review of this M.Tech dissertation project. Your review should evaluate:
- The theoretical validity and statistical soundness of our conformal risk control formulation.
- The practical engineering feasibility and memory safety of our Colab training pipeline.
- The academic novelty and defensibility of the dissertation contributions for an M.Tech defense.
- Potential flaws, subtle failure modes, or overlooked risks in our experimental protocol.

Please provide direct, unvarnished, critical analysis. Do not hesitate to challenge our assumptions, critique our formulations, or recommend specific mathematical or architectural refinements.

---

### R.2 Ten Targeted Research Questions for Independent Review

We specifically request your expert evaluation and recommendations on the following **10 deep research questions**:

#### 1. Conformal Validity Under Bursty, Dependent Network Traffic
*In Section J, we demonstrate that exchangeability implies equicorrelation ($\\rho \\ge -1/(N-1)$), not zero autocorrelation, and we show why Ljung-Box tests do not validate exchangeability. In production NIDS, traffic bursts and TCP session states introduce autoregressive, decaying lag structures that violate permutation invariance. Given our operational aggregation into 15-minute windows $\\mathcal{W}_b$, how robust are the finite-sample coverage guarantees of Method M1 and M2 against realistic non-exchangeable burst traffic? Should we integrate recent advances in non-exchangeable conformal prediction (e.g., conformal prediction for dependent data via rolling pinball loss or Barber et al.'s weighted conformal prediction) into our theoretical framework?*

#### 2. Theoretical Optimality of the Method M2 Severity Path
*Method M2 parameterizes a 1-dimensional joint calibration path $\\theta_c(\\lambda) = Q_c(1 - \\lambda w_c)$ along empirical validation quantiles. While this provides an intuitive, monotonic mechanism to trade off detection thresholds based on severity weights $\\boldsymbol{w}$, it is constrained to a 1D curve through a $K$-dimensional threshold space $[0, 1]^K$. Is this 1D quantile path Pareto-optimal with respect to expected multi-class cost? Would formulating the calibration as a constrained optimization problem (e.g., maximizing multi-class utility subject to empirical Bernstein bounds on window false alarms) provide a more theoretically elegant or defensible framework for a master's dissertation?*

#### 3. Resolution Limits of Method M1: How to Defend Small $B$ in Academic Defense?
*As proven in Section D.2.3, when $B=14$ (CIC-IDS2017) or $B=53$ (CSE-CIC-IDS2018), the Bonferroni budget $\\delta_c = 0.016667$ forces $j_c = 0$, requiring selection of the sample maximum $\\Omega_{(B),c}$, which yields union bound breach rates of 40% and 11.1% respectively. How should the candidate present this in the dissertation manuscript and defense? Should we explicitly argue that M1 on $B=14$ is a conservative heuristic rather than a formally tight conformal bound? What is the cleanest, most mathematically rigorous way to justify or remediate this sample-size limitation?*

#### 4. Resolving the Port Exclusion vs Botnet Detectability Dilemma (Phase 1B)
*Phase 1B proved that Ares Botnet flows in CIC-IDS2017 are statistically indistinguishable from benign HTTP traffic when `Destination Port` 8080 is excluded (Cohen's $d < 0.20$ across >65 features), causing a 98.1% miss rate. In Phase 2, we introduce 171,714 Ares Botnet flows from CSE-CIC-IDS2018. If the tree ensembles trained on 3.46M flows still fail to separate Botnets from benign traffic under port-blind features, how should the candidate frame this finding? Is the inability of flow statistics to detect stealthy C2 beaconing an inherent limitation of flow-based NIDS, and how does this affect the dissertation's claims regarding multi-channel calibration?*

#### 5. Handling Extreme Class Imbalance in Multi-Class Conformal Risk Control
*In our 7-class model-fitting corpus, Web attacks comprise only 2,106 flows (0.0608%), while Benign comprises 3,035,835 flows (87.5842%). While we mitigate this in model training using custom Macro-F1 early stopping, how does extreme class imbalance impact conformal calibration? Specifically, if the validation set contains few true attack flows, how does that affect the stability of empirical quantile estimates in Method M2? Should conformal risk control be applied conditionally per class (class-conditional conformal prediction), and is that feasible given the operational window structure?*

#### 6. Cross-Dataset Domain Adaptation (Regime R2) Without Target Label Leakage
*In Regime R2, models trained on CIC-IDS2017 are evaluated on CSE-CIC-IDS2018, and vice versa. Under such major domain shifts (physical testbed vs AWS cloud), feature distributions drift significantly, causing calibrated thresholds to breach their false-alarm budgets. What unsupervised or semi-supervised conformal adaptation techniques (e.g., covariate shift correction via importance weighting or test-time quantile adaptation) would you recommend to preserve coverage across environments without leaking target labels?*

#### 7. Soundness of the Open-World Evaluation Protocol (Regime R3)
*In Regime R3, we expose our 7-class closed-world models to 1.096 million unseen attack flows (DoS-Hulk, PortScan, LOIC-HTTP, HOIC). Under our multi-channel thresholding framework, an open-world flow that produces a predicted score exceeding $\\hat{\\theta}_c$ on any channel $c$ is flagged as an anomaly. Does this protocol adequately measure out-of-distribution detection capabilities, or does it introduce severe attribution errors (e.g., misclassifying DDoS as Slowloris)? How should open-world risk control be formalized alongside closed-world calibration?*

#### 8. Comparative Value of Model Diversity: LightGBM vs XGBoost vs Random Forest
*We evaluate three tree-based architectures: LightGBM (leaf-wise GBDT), XGBoost (depth-wise GBDT), and Random Forest (unpruned bagging). Given that conformal calibration operates on predicted probabilities post-training, what fundamental differences do you expect to observe across these model families? Does the discrete nature of Random Forest vote fractions ($1/300$ increments) create fundamental calibration disadvantages compared to the smooth sigmoid/softmax probabilities of gradient boosted trees, even with our strict-tie breakpoint rule?*

#### 9. Loss Function Alignment: Macro-F1 Early Stopping vs Conformal Calibration Loss
*In Section G.3, we implemented custom Macro-F1 early stopping with patience 50 to prevent gradient boosting from terminating prematurely on majority benign traffic. However, Macro-F1 optimizes hard thresholding at 0.5 across classes, whereas our downstream evaluation applies conformal calibration thresholds $\\hat{\\theta}_c \\ll 0.5$. Is there a fundamental misalignment between early stopping on Macro-F1 and optimizing the sharpness of conformal prediction sets? Would early stopping on a calibration-sensitive metric (e.g., multi-class Brier score, expected calibration error, or pinball loss) yield better downstream conformal efficiency?*

#### 10. Practical Deployment Viability in Modern SOC / SIEM Pipelines
*From an operational cybersecurity perspective, how viable is our 15-minute windowed conformal risk control framework for integration into enterprise SIEM (Security Information and Event Management) and SOAR (Security Orchestration, Automation, and Response) platforms? What are the practical barriers to deploying windowed calibration in high-speed 10Gbps/100Gbps network perimeter environments, and what future research directions would make this framework production-ready?*

---
"""

def main():
    print("Building COMPLETE_NIDS_DISSERTATION_PROJECT_HANDOFF.md...")
    content = ""
    content += get_header()
    content += get_section_a()
    content += get_section_b()
    content += get_section_c()
    content += get_section_d()
    content += get_section_e()
    content += get_section_f()
    content += get_section_g()
    content += get_section_h()
    content += get_section_i()
    content += get_section_j()
    content += get_section_k()
    content += get_section_l()
    content += get_section_m()
    content += get_section_n()
    content += get_section_o()
    content += get_section_p()
    content += get_section_q()
    content += get_section_r()

    # Write to target path
    with open(TARGET_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Written {len(content)} characters to {TARGET_PATH}")

    # Write to deliverables path
    os.makedirs(os.path.dirname(DELIVERABLE_PATH), exist_ok=True)
    with open(DELIVERABLE_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Written {len(content)} characters to {DELIVERABLE_PATH}")

    # Report line count and file size
    line_count = len(content.splitlines())
    size_kb = len(content.encode("utf-8")) / 1024.0
    print(f"Final Statistics: {line_count} lines, {size_kb:.2f} KB.")

if __name__ == "__main__":
    main()
