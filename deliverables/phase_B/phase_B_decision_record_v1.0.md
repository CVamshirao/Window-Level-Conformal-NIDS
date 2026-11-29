# NIDS Dissertation — Phase B Methodological Decision Record (v1.0)

**Document ID:** `NIDS-PHASE-B-DECISION-RECORD-V1.0`  
**Effective Date:** 2026-11-02  
**Status:** **AUTHORITATIVE & USER-APPROVED**  
**Dissertation Title:** *Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*  
**Dataset:** Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)  
**Phase A Baseline Status:** **VERIFIED (RECONCILED & FROZEN v2)**  
**Phase B Execution Status:** **AUTHORIZED**  

---

## Executive Notice

This decision record formally logs the closure of outstanding methodology decisions D12 and D14, authorizing the commencement of Phase B (model training, evaluation, and conformal calibration). In accordance with academic integrity guidelines, these entries represent formal, user-approved project design selections; they are not an institutional supervisor signature.

---

## 1. Decision D12 — T1 Statistical Trigger Parameter Selection

### 1.1 Decision Summary
- **Selected Parameter:** $c_{T1} = 2\delta = \mathbf{0.20}$
- **Permissible Tolerance ($\delta$):** $\delta = \mathbf{0.10}$
- **Rejected Alternative:** $c_{T1} = 0.12$ (Formally Rejected)

### 1.2 Methodological Justification
1. **Statistical Power & Noise Robustness:** Under finite-sample window-level evaluation ($15$-minute windows with typical benign densities of $5,000$ to $25,000$ flows per window), an overly strict trigger of $c_{T1} = 0.12$ ($1.2\times$ budget) produces excessive false triggers due to small-sample Poisson fluctuations and bursty background traffic.
2. **Alignment with Target Tolerance:** Setting $c_{T1} = 2\delta = 0.20$ establishes a 20% relative tolerance margin above the calibrated nominal false-alarm budget ($\alpha = 0.05$ or per-channel budgets $\alpha_c$). This provides superior statistical power to distinguish true systematic calibration violations from stochastic arrival jitter.
3. **Invariance of Other Parameters:** The selection of $c_{T1} = 0.20$ is strictly isolated to the T1 statistical trigger. It does not alter $\alpha_{\text{joint}} = 0.01$, $\delta_{\text{joint}} = 0.10$, the severity weights, or any other statistical testing threshold.

---

## 2. Decision D14 — Calibration Contamination Policy for M2

### 2.1 Decision Summary
- **Selected Policy:** `DROP_CONTAMINATED_WINDOWS`
- **Effective M2 Calibration Window Pool Size ($B$):** $B = \mathbf{14}$
- **Total Historical B2 Calibration Windows:** $20$ (Nominal: 4 windows/day $\times$ 5 days)
- **Excluded Contaminated Windows:** Exactly $6$ calendar windows

### 2.2 Exhaustive List of Excluded Contaminated Calibration Windows
The following six calendar windows in the Calibration partition contain active attack flows and are strictly excluded from the M2 window-level calibration pool:

1. **`Tuesday_W22`** ($14:08:00$ – $14:23:00$): Contains $1,308$ SSH-Patator attack flows.
2. **`Wednesday_W23`** ($14:12:00$ – $14:27:00$): Contains $5$ DoS slowloris attack flows.
3. **`Thursday_W22`** ($14:14:00$ – $14:29:00$): Contains $3$ Infiltration attack flows.
4. **`Friday_W20`** ($13:44:00$ – $13:59:00$): Contains $116$ PortScan attack flows.
5. **`Friday_W21`** ($13:59:00$ – $14:14:00$): Contains $111$ PortScan attack flows.
6. **`Friday_W22`** ($14:14:00$ – $14:29:00$): Contains $138$ PortScan attack flows.

### 2.3 Pool of 14 Eligible Clean Calibration Windows for M2
The M2 window-level calibration pool consists strictly of the 14 completely attack-free calibration windows:
- **Monday (4 clean windows):** `Monday_W20`, `Monday_W21`, `Monday_W22`, `Monday_W23`
- **Tuesday (3 clean windows):** `Tuesday_W20`, `Tuesday_W21`, `Tuesday_W23`
- **Wednesday (3 clean windows):** `Wednesday_W21`, `Wednesday_W22`, `Wednesday_W24`
- **Thursday (3 clean windows):** `Thursday_W20`, `Thursday_W21`, `Thursday_W23`
- **Friday (1 clean window):** `Friday_W19` (0-based W18 / canonical W19)

### 2.4 Separation of M1 Flow-Level and M2 Window-Level Calibration
- **M1 Flow-Level Calibration:** Conformal non-conformity scores are computed strictly on benign flows from the calibration partition. Attack flows in the calibration windows are excluded from flow-level quantile estimation per the frozen M1 methodology.
- **M2 Window-Level Calibration:** Window-level calibration relies on aggregate window statistics and requires fully clean baseline windows. The 6 contaminated windows are purged from the M2 candidate pool, yielding exactly $B = 14$ clean calibration windows ($B \ge 9$ floor satisfied).
- **Preservation of B2 Partition Split:** All 20 calendar windows remain allocated to the Calibration role in the historical B2 dataset split manifest and audit tables. The `DROP_CONTAMINATED_WINDOWS` policy operates solely as an evaluative filter for M2 conformal pool selection, strictly preserving raw dataset and split integrity.

---

## 3. Scope of Phase B Authorization

With decisions D12 and D14 formally recorded:
1. **Model Training Authorization:** Training from scratch of the 3 primary models (LightGBM, XGBoost, Random Forest) across registered random seeds (2026, 2027, 2028) is authorized.
2. **Sensitivity Training Authorization:** Following validation of the 9 primary runs, the 2 registered LightGBM sensitivity runs (Arm A7-H: DoS Hulk inclusion; Arm C5: Destination Port inclusion) are authorized.
3. **Strict Boundaries Maintained:** Zero pretrained models, zero synthetic records, zero neural networks, and zero ensemble/stacking architectures. Phase A freeze artifacts remain unchanged.

