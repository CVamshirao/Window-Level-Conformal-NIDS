# FINAL METHOD M2 METHODOLOGY PREREQUISITE AUDIT

**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  
**Auditor:** Senior AI/ML Research Supervisor & Independent Experimental Auditor  
**Governing Standard:** NIDS Methodology Final v3.2.3 (Sections 8, 10 & 11) and Final Clarification Erratum  
**Status:** All Five Methodology Prerequisites Rigorously Verified  
**Date:** November 2026  

---

## 1. Executive Summary: Governing Parameters

Before executing Method M2, the governing specifications in **NIDS Methodology Final v3.2.3** and the **Final Clarification Erratum** were cross-checked against the codebase and datasets:

| Parameter / Prerequisite | Governing Specification | Verified Value in Project | Audit Verdict |
|---|---|:---:|:---:|
| **Monitored Attack Channels ($K$)** | Exactly 6 monitored attack channels | $K = 6$ (FTP-Brute, Slowloris, SlowHTTPTest, GoldenEye, Web, Bot) | **PASS** |
| **Severity Weights ($\boldsymbol{w}$)** | $\boldsymbol{w} = (3/9, 1/9, 1/9, 1/9, 2/9, 1/9)$ | $w_1 = 3/9, w_2 = 1/9, w_3 = 1/9, w_4 = 1/9, w_5 = 2/9, w_6 = 1/9$ | **PASS** |
| **Within-Window Risk Budget ($\alpha_{\text{joint}}$)** | Maximum joint within-window false alarm rate $\le 0.01$ (1.0%) | $\alpha_{\text{joint}} = 0.01$ (Per-channel uniform: $\alpha_c = 0.01/6 \approx 0.001667$) | **PASS** |
| **Window Violation Budget ($\delta_{\text{joint}}$)** | Probability of window breach $\le 0.10$ (10% of windows) | $\delta_{\text{joint}} = 0.10$ across calibration windows | **PASS** |
| **Clean Calibration Windows ($B$)** | 14 non-overlapping 15-minute pure benign windows | $B = 14$ clean windows identified and verified ($204,453$ benign flows) | **PASS** |
| **Window Duration ($\Delta_W$)** | 15 minutes ($900$ seconds) | $\Delta_W = 15\text{ minutes}$ | **PASS** |
| **Order Statistic Index ($j$)** | Floor formula $j = \lfloor \delta_{\text{joint}}(B + 1) \rfloor$ | $j = \lfloor 0.10 \times 15 \rfloor = 1 \implies \lambda^* = \Lambda_{(14)} = \max_{b=1..14} \Lambda_b$ | **PASS** |
| **Lambda Search Domain** | $\lambda \in [0, \lambda_{\max}]$ with $\lambda_{\max} = 3.0$ | $\lambda \in [0, 3.0]$ (At $\lambda = 3.0$, $1 - \lambda w_1 = 0.0$) | **PASS** |

---

## 2. Detailed Verification of the 14 Clean Calibration Windows

A full cross-tabulation of all 20 windows in `cal.parquet` against `true_label` confirms:
1. **Contaminated Windows (Quarantined & Dropped, $N=6$):**
   - `Friday_W20`: 116 PortScan flows (Dropped)
   - `Friday_W21`: 111 PortScan flows (Dropped)
   - `Friday_W22`: 138 PortScan flows (Dropped)
   - `Thursday_W22`: 3 Infiltration flows (Dropped)
   - `Tuesday_W22`: 1,308 SSH-Brute flows (Dropped)
   - `Wednesday_W23`: 5 DoS-Slowloris flows (Dropped)
2. **Clean Retained Windows ($B = 14$):**
   - Exactly 14 windows contain 100% Benign flows:
     * `Friday_W19`: $17,918$ flows
     * `Monday_W19`: $14,787$ flows
     * `Monday_W20`: $21,083$ flows
     * `Monday_W21`: $12,927$ flows
     * `Monday_W22`: $14,363$ flows
     * `Thursday_W19`: $13,625$ flows
     * `Thursday_W20`: $12,312$ flows
     * `Thursday_W21`: $13,774$ flows
     * `Tuesday_W19`: $10,142$ flows
     * `Tuesday_W20`: $11,465$ flows
     * `Tuesday_W21`: $11,861$ flows
     * `Wednesday_W21`: $13,324$ flows
     * `Wednesday_W22`: $15,108$ flows
     * `Wednesday_W24`: $21,764$ flows
   - Total pure Benign flows evaluated: $\mathbf{204,453\text{ flows}}$.
   - Zero contaminated flows present in the calibration set.

---

## 3. Mathematical Compliance Onset Formulation

For each channel $c \in \{1, \dots, 6\}$ and window $b \in \{1, \dots, 14\}$:
1. **Allowed False Alarms in Window $b$:**
   $$k_{b,c} = \lfloor \alpha_c \cdot m_b \rfloor = \left\lfloor \frac{0.01}{6} \cdot m_b \right\rfloor$$
2. **Window Compliance Onset $\Omega_{b,c}$:**
   Let $s_{(1), c}^{(b)} \ge s_{(2), c}^{(b)} \ge \dots \ge s_{(m_b), c}^{(b)}$ denote descending benign scores in window $b$. The onset is the $(k_{b,c} + 1)$-th score:
   $$\Omega_{b,c} = s_{(k_{b,c} + 1), c}^{(b)}$$
3. **Window Breakpoint Probability $p_{b,c}^*$:**
   Evaluated strictly using the empirical CDF of the clean validation benign slice ($N=77,359$):
   $$p_{b,c}^* = \hat{F}_{Q_c}(\Omega_{b,c}^-) = \frac{1}{N_{\text{val}}} \sum_{i=1}^{N_{\text{val}}} \mathbb{I}\{s_{\text{val}, c}^{(i)} < \Omega_{b,c}\}$$
4. **Channel Breakpoint Parameter $\lambda_{b,c}^*$:**
   $$\lambda_{b,c}^* = \frac{1 - p_{b,c}^*}{w_c}$$
5. **Window Penalty:**
   $$\Lambda_b = \max_{c=1..6} \lambda_{b,c}^*$$
6. **Conformal Joint Threshold:**
   $$\lambda^* = \max_{b=1..14} \Lambda_b$$

All prerequisites are mathematically verified and validated.

