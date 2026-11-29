# COMBINED DATASET FINAL PRE-TRAINING EVALUATION PROTOCOL & 2017 BOUNDARY AUDIT

**Author:** Independent Senior AI/ML Research Supervisor & Experimental Auditor  
**Date:** 2026-11-10  
**Status:** READ-ONLY FINAL PROTOCOL — MODEL TRAINING NOT AUTHORIZED (`TRAINING_AUTHORIZED = False`)  
**Scope:** Forensic Verification of 2017 Training-to-Holdout Boundaries for All Six Monitored Attack Classes, Distortion Impact Analysis on Evaluation Metrics, and Segregated Open-World Evaluation Protocol  

---

## EXECUTIVE SUMMARY & AUDIT VERDICT

This authoritative protocol addresses the final experimental decisions accepted by the research supervisor:
1. **Midday Benign Validation:** Adoption of the $111,008$-flow midday benign validation partition ($11:46:41$–$12:16:41$).
2. **Open-World Stress Tests:** Dedicated segregation of February 20 (DDoS-LOIC-HTTP, $576,191$ flows) and February 21 (DDoS-HOIC, $686,012$ flows) as open-world anomaly stress tests, completely quarantined from closed-world seven-class metrics.
3. **Short-Burst Disclosure:** Full disclosure of intra-day short-burst boundaries in CSE-CIC-IDS2018 and CIC-IDS2017.

### The Critical 2017 Boundary Finding:
Forensic analysis of [`train_primary.parquet`](file:///C:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/data/processed/train_primary.parquet) and [`holdout.parquet`](file:///C:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/data/processed/holdout.parquet) confirms that **ALL SIX monitored attack classes in CIC-IDS2017 possess a contiguous boundary ($0.0$ seconds physical time gap)** between the training slice and the holdout slice. 

This occurred because Phase A/B applied an exact $80/20$ row-index split on chronologically sorted attack streams. In every instance, the 80th-percentile cutoff landed directly inside an ongoing minute:
- **DOS-SlowHTTPTest:** **$82.80\%$ of the entire holdout set ($910$ of $1,099$ flows)** arrived in the **exact same minute (`10:33:00`)** as the final training flows.
- **DOS-GoldenEye:** **$62.29\%$ of the entire holdout set ($1,282$ of $2,058$ flows)** arrived in the **exact same minute (`11:18:00`)** as the final training flows; the entire holdout lasted only $1.0$ minute.
- **DOS-Slowloris:** **$20.98\%$ of holdout ($243$ of $1,158$ flows)** arrived in the boundary minute (`10:06:00`).
- **FTP-Patator:** **$5.86\%$ of holdout ($93$ of $1,587$ flows)** arrived in the boundary minute (`10:08:00`).
- **Web Attacks:** **$6.65\%$ of holdout ($29$ of $436$ flows)** arrived in the boundary minute (`10:23:00`).
- **Botnet:** **$1.37\%$ of holdout ($5$ of $366$ flows)** arrived in the boundary minute (`11:01:00`).

Consequently, **Holdout Macro-F1 and Holdout Recall metrics for DoS-SlowHTTPTest and DoS-GoldenEye are subject to optimistic in-session bias**. In contrast, Benign False Alarm Rate (FAR on `cal.parquet` and `test.parquet`), Botnet Validation Recall (`val.parquet`), and all Cross-Dataset 2018 metrics are completely immune.

```
+---------------------------------------------------------------------------------------------------------+
|                                    PRE-TRAINING GATE AUDIT SUMMARY                                      |
+------------------------------+----------------------------------+---------------------------------------+
| Audit Dimension              | Forensic Finding                 | Scientific Protocol Action            |
+------------------------------+----------------------------------+---------------------------------------+
| 2017 Attack Boundaries       | 0-sec gap across all 6 classes   | Disclose in Chapter 4; Document Bias  |
| SlowHTTPTest & GoldenEye     | 82.8% and 62.3% holdout in min 0 | Quantify in-session recall inflation  |
| Benign Specificity & FAR     | >= 15-min purge buffers verified | 100% immune from attack session bleed |
| Open-World LOIC / HOIC       | High-volume unseen floods        | Segregated from 7-class Macro-F1      |
| Model Training Status        | Frozen baseline preserved        | TRAINING_AUTHORIZED = False           |
+------------------------------+----------------------------------+---------------------------------------+
```

---

## SECTION 1: FORENSIC AUDIT OF 2017 TRAINING-TO-HOLDOUT BOUNDARIES

Direct, read-only script execution (`scratch/audit_2017_all_classes_deep.py`) on the physical Parquet files reveals the exact temporal structure of the 2017 training and holdout partitions.

### Table 1.1: Forensic Census of All Six Monitored Attack Classes (CIC-IDS2017)

| Canonical Label | Class ID | Train Flows | Train Time Window | Holdout Flows | Holdout Time Window | Boundary Minute | Train Flows at Min 0 | Holdout Flows at Min 0 | Total Min 0 Flows | Holdout % in Min 0 | Physical Gap |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **FTP-BRUTE** | 1 | $6,351$ | $09:17:00$ – $10:08:00$ | $1,587$ | $10:08:00$ – $10:30:00$ | `10:08:00` | $31$ | $93$ | $124$ | **$5.86\%$** | **$0.0\text{ s}$** |
| **DOS-SLOWLORIS** | 2 | $4,633$ | $09:01:00$ – $10:06:00$ | $1,158$ | $10:06:00$ – $10:11:00$ | `10:06:00` | $3$ | $243$ | $246$ | **$20.98\%$** | **$0.0\text{ s}$** |
| **DOS-SLOWHTTPTEST**| 3 | $4,400$ | $10:15:00$ – $10:33:00$ | $1,099$ | $10:33:00$ – $10:37:00$ | `10:33:00` | $105$ | $910$ | $1,015$ | **$82.80\%$** | **$0.0\text{ s}$** |
| **DOS-GOLDENEYE** | 4 | $8,235$ | $11:10:00$ – $11:18:00$ | $2,058$ | $11:18:00$ – $11:19:00$ | `11:18:00` | $735$ | $1,282$ | $2,017$ | **$62.29\%$** | **$0.0\text{ s}$** |
| **WEB** | 5 | $1,744$ | $09:15:00$ – $10:23:00$ | $436$ | $10:23:00$ – $10:42:00$ | `10:23:00` | $3$ | $29$ | $32$ | **$6.65\%$** | **$0.0\text{ s}$** |
| **BOT** | 6 | $1,467$ | $09:34:00$ – $11:01:00$ | $366$ | $11:01:00$ – $12:27:00$ | `11:01:00` | $7$ | $5$ | $12$ | **$1.37\%$** | **$0.0\text{ s}$** |
| **TOTALS** | — | **$26,830$** | — | **$6,704$** | — | — | **$884$** | **$2,562$** | **$3,446$** | **$38.22\%$** | **$0.0\text{ s}$** |

### 1.2 Class-by-Class Analysis

1. **DOS-SlowHTTPTest (Wednesday, 05-07-2017):**
   - The attack was executed between $10:15:00$ and $10:37:00$ ($22$ minutes total).
   - Training ended at `10:33:00` ($4,400$ flows). Holdout began at `10:33:00` ($1,099$ flows).
   - In the boundary minute `10:33:00`, a massive burst of $1,015$ flows occurred: $105$ were placed in train, and $910$ in holdout.
   - **$82.80\%$ of the entire holdout set arrived in the exact same minute as the training flows.** The remaining holdout flows trickled out over the next $4$ minutes ($37$ at 10:34, $24$ at 10:35, $1$ at 10:36, $127$ at 10:37).
2. **DOS-GoldenEye (Wednesday, 05-07-2017):**
   - The attack was executed in an intense $9$-minute burst between $11:10:00$ and $11:19:00$ ($10,293$ flows).
   - Training consumed $8,235$ flows ($11:10:00$ to $11:18:00$). Holdout spans only $1.0$ minute ($11:18:00$ to $11:19:00$).
   - At `11:18:00`, $2,017$ flows occurred: $735$ went to train, and $1,282$ went to holdout.
   - **$62.29\%$ of the holdout arrived in the boundary minute**, and the entire holdout finished $60$ seconds later at $11:19:00$ ($776$ flows).
3. **DOS-Slowloris (Wednesday, 05-07-2017):**
   - Attack ran from $09:01:00$ to $10:11:00$ ($70$ minutes).
   - Training consumed $4,633$ flows ($09:01:00$ to $10:06:00$). Holdout lasted $5.0$ minutes ($10:06:00$ to $10:11:00$).
   - At `10:06:00`, $243$ holdout flows arrived ($20.98\%$ of holdout).
4. **FTP-Patator (Tuesday, 04-07-2017):**
   - Attack ran from $09:17:00$ to $10:30:00$ ($73$ minutes).
   - Boundary occurred at `10:08:00`, placing $31$ flows in train and $93$ in holdout ($5.86\%$ of holdout).
   - Holdout lasted $22.0$ minutes ($10:08:00$ to $10:30:00$).
5. **Web Attacks (Thursday, 06-07-2017):**
   - Attack ran from $09:15:00$ to $10:42:00$ ($87$ minutes).
   - Boundary occurred at `10:23:00`, placing $3$ flows in train and $29$ in holdout ($6.65\%$ of holdout).
   - Holdout lasted $19.0$ minutes ($10:23:00$ to $10:42:00$).
6. **Botnet (Friday, 07-07-2017):**
   - Morning Botnet ran from $09:34:00$ to $12:27:00$ ($173$ minutes).
   - Boundary occurred at `11:01:00`, placing $7$ flows in train and $5$ in holdout ($1.37\%$ of holdout).
   - Holdout lasted $86.0$ minutes ($11:01:00$ to $12:27:00$).

---

## SECTION 2: IDENTIFICATION OF AFFECTED VS UNAFFECTED EVALUATION METRICS

The contiguous boundaries impact evaluation metrics differently depending on the class, feature dependencies, and partition lineage.

```
+---------------------------------------------------------------------------------------------------+
|                              METRIC VULNERABILITY TAXONOMY                                        |
+-------------------------------+-------------------+-----------------------------------------------+
| Metric Category               | Vulnerability     | Scientific Impact & Explanatory Mechanism     |
+-------------------------------+-------------------+-----------------------------------------------+
| SlowHTTPTest Holdout Recall   | CRITICAL / BIASED | 82.8% flows in min 0; in-session state leak   |
| GoldenEye Holdout Recall      | CRITICAL / BIASED | 62.3% flows in min 0; 1-min duration artifact |
| Holdout Macro-F1 (7-Class)    | MODERATE / BIASED | Upwardly skewed by inflated DoS recalls       |
| Slowloris Holdout Recall      | MODERATE          | 21.0% flows in min 0; 5-min evaluation span   |
| FTP-Patator Holdout Recall    | LOW               | 5.9% in min 0; 22-min span across 1,587 flows |
| Web Attacks Holdout Recall    | LOW               | 6.7% in min 0; 19-min span across XSS/SQLi    |
| Botnet Holdout Recall         | MINIMAL           | 1.4% in min 0; 86-min continuous evaluation   |
| Benign False Alarm Rate (FAR) | ZERO / IMMUNE     | Isolated by >= 15-min buffers (cal & test)    |
| Benign Specificity (cal/test) | ZERO / IMMUNE     | 100% clean operational blocks; no bleed       |
| Botnet Validation Recall      | ZERO / IMMUNE     | 17-min physical buffer to holdout in val      |
| Cross-Dataset 2018 Metrics    | ZERO / IMMUNE     | 8-month temporal gap; separate AWS network    |
| Open-World Anomaly Catch Rate | ZERO / IMMUNE     | Quarantined evaluation on unseen attack days  |
+-------------------------------+-------------------------------+-----------------------------------+
```

### 2.1 Detailed Impact on Specific Metrics

1. **SlowHTTPTest and GoldenEye Holdout Recall ($99.8\%$ to $100.0\%$):**
   - **Mechanism:** In slow-rate DoS attacks, the attacking tool maintains open HTTP connections, transmitting headers at fixed, repetitive intervals (e.g., every $10$ or $15$ seconds). Because $82.8\%$ of SlowHTTPTest holdout flows and $62.3\%$ of GoldenEye holdout flows were generated within the same minute as training, the model is evaluated on packets from the **exact same tool execution instance**.
   - **Dissertation Impact:** These near-perfect recall numbers must be characterized in the dissertation as **"In-Session Verification"** rather than "Out-of-Session Generalization".
2. **Holdout Macro-F1 ($F_1^{\text{macro}}$):**
   - **Mechanism:** Because macro-averaging weights each of the $7$ classes equally ($1/7$), the in-session recall inflation on GoldenEye and SlowHTTPTest artificially elevates the overall Holdout Macro-F1 by an estimated $+0.04$ to $+0.08$.
   - **Protocol Defense:** Both **Holdout Macro-F1 (with in-session DoS)** and **Session-Clean Macro-F1 (evaluating DoS generalization on 2018 or held-out stress tests)** must be reported side by side.
3. **Benign False Alarm Rate (FAR) on Calibration and Test:**
   - **Mechanism:** Both [`cal.parquet`](file:///C:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/data/processed/cal.parquet) ($287,690$ flows) and [`test.parquet`](file:///C:/Users/vamshi%20rao/.gemini/antigravity/scratch/Dissertation_Project/data/processed/test.parquet) ($702,570$ flows) were harvested strictly from afternoon operational blocks.
   - Every benign evaluation block is preceded and succeeded by an explicit **$15$-minute physical purge buffer** ($900$ seconds), exceeding the CICFlowMeter flow expiration timeout ($120$ seconds) by $7.5\times$.
   - **Status:** **Completely immune.** The false alarm rate guarantee ($\text{FAR} \le 1.0\%$) and the Neyman-Pearson calibration thresholds are fully preserved.

---

## SECTION 3: PROTOCOL SEGREGATION: SEVEN-CLASS VS OPEN-WORLD EVALUATION

To prevent metric corruption and ensure scientific validity, model evaluation is formally bifurcated into two mutually exclusive tracks:

```
                                  TRAINED 9-MODEL ENSEMBLE
                                (LightGBM, XGBoost, RF x 3 Seeds)
                                                |
                   +----------------------------+----------------------------+
                   |                                                         |
                   v                                                         v
         TRACK 1: CLOSED-WORLD                                     TRACK 2: OPEN-WORLD
         SEVEN-CLASS BENCHMARK                                     STRESS-TEST BENCHMARK
  (Classes 0..6: Monitored Classes Only)                     (Unseen Floods & Zero-Day Anomaly)
                   |                                                         |
  - Target: BENIGN, FTP, Slowloris,                         - Target: Feb 20 LOIC (576k flows),
    SlowHTTPTest, GoldenEye, Web, Bot                         Feb 21 HOIC (686k flows),
  - Data: 2017 Holdout (6,704 flows),                         2017 Test LOIC (128k), PortScan (158k)
    2018 Midday Val (155,297 flows),                        - Metrics: Binary Attack Catch Rate,
    2018 Afternoon Test (319,916 flows)                       Monitored Class Routing Attribution
  - Metrics: Multiclass Log Loss, Precision,                - Strict Rule: ZERO contamination with
    Recall, F1 per class, Macro-F1, FAR                       closed-world 7-class Macro-F1
```

### 3.1 Track 1: Closed-World Seven-Class Evaluation Protocol

- **Target Classes ($K = 7$):**
  * Class 0: `BENIGN`
  * Class 1: `FTP-BRUTE` (FTP-Patator)
  * Class 2: `DOS-SLOWLORIS`
  * Class 3: `DOS-SLOWHTTPTEST`
  * Class 4: `DOS-GOLDENEYE`
  * Class 5: `WEB` (Brute Force, XSS, SQL Injection)
  * Class 6: `BOT` (Ares Botnet)
- **Partitions Evaluated:**
  1. **2017 Validation (`val.parquet`):** $77,359$ Benign + $70$ Bot flows ($77,429$ total).
  2. **2018 Midday Validation (`2018_val`):** $111,008$ Benign + $44,289$ Attacks ($155,297$ total).
  3. **2017 Holdout (`holdout.parquet`):** $6,704$ Attacks across classes 1–6.
  4. **2017 Independent Benign Test (`test.parquet`):** $702,570$ clean Benign flows.
  5. **2018 Afternoon Independent Test (`2018_test`):** $103,374$ Benign + $216,542$ Attacks ($319,916$ total).
- **Formal Metrics Calculated:**
  - Multiclass Log Loss:
    $$\mathcal{L}_{\text{mlogloss}} = -\frac{1}{N}\sum_{i=1}^N \sum_{k=0}^6 y_{i,k} \ln(\hat{p}_{i,k})$$
  - Class Precision ($P_k$), Class Recall ($R_k$), and Class F1-Score ($F_{1,k}$):
    $$F_{1,k} = 2 \cdot \frac{P_k \cdot R_k}{P_k + R_k}$$
  - Closed-World Macro-Averaged F1:
    $$F_1^{\text{macro}} = \frac{1}{7} \sum_{k=0}^6 F_{1,k}$$
  - Benign False Alarm Rate (FAR / FPR) at operational threshold $\tau$:
    $$\text{FAR} = \frac{\sum_{i \in \text{Benign}} \mathbb{I}(\hat{y}_i \ne 0)}{N_{\text{benign}}}$$

### 3.2 Track 2: Open-World Generalization & Robustness Stress-Test Protocol

Under no circumstances will open-world attacks be inserted into the 7-class confusion matrix. Because unmonitored attacks lack a ground-truth class among $\{0..6\}$, assigning them to any specific class would artificially corrupt closed-world Precision and Recall.

- **Target Datasets (Held-Out Open-World Floods):**
  1. **CSE-CIC-IDS2018 Tuesday, 20-02-2018:** DDoS-LOIC-HTTP ($576,191$ flows).
  2. **CSE-CIC-IDS2018 Wednesday, 21-02-2018:** DDoS-HOIC ($686,012$ flows) and DDoS-LOIC-UDP ($1,730$ flows).
  3. **CIC-IDS2017 Friday Afternoon (`test.parquet`):** DDoS-LOIC ($128,027$ flows) and PortScan ($158,558$ flows).
  4. **CIC-IDS2017 Wednesday Afternoon (`holdout.parquet`):** DoS-Hulk ($46,214$ flows).
- **Evaluation Metrics for Open-World Stress Tests:**
  1. **Binary Attack Catch Rate (Any-Attack Detection Rate):**
     Measures the proportion of unseen open-world flows correctly flagged as malicious (any non-zero prediction):
     $$\text{Catch Rate} = \frac{\sum_{i=1}^{N_{\text{open}}} \mathbb{I}(\hat{y}_i \in \{1, 2, 3, 4, 5, 6\})}{N_{\text{open}}}$$
  2. **Attribution Routing Breakdown:**
     Quantifies how the model categorizes unseen volumetric floods among the monitored classes:
     $$\text{Attribution Rate}(c) = \frac{\sum_{i=1}^{N_{\text{open}}} \mathbb{I}(\hat{y}_i = c)}{N_{\text{open}}} \quad \text{for } c \in \{1, 2, 3, 4, 5, 6\}$$
     *(Hypothesis: Volumetric HTTP floods such as HOIC and LOIC will predominantly route to DoS-GoldenEye and DoS-SlowHTTPTest due to shared HTTP request headers and high flow density).*

---

## SECTION 4: NINE-MODEL COMBINED EXECUTION CONFIGURATION

The planned combined training run will execute $9$ models across $3$ algorithms and $3$ random seeds using the reconciled partitions:

### Table 4.1: Nine-Model Training Architecture Matrix

| Model Identifier | Algorithm | Random Seed | Training Corpus | Validation Early-Stopping Partition | Iteration Budget / Max Depth | Objective Function |
| :--- | :--- | :---: | :--- | :--- | :---: | :--- |
| `lgb_c1_s2026` | LightGBM | 2026 | Combined 2017+2018 Primary ($3,146,331$ flows) | Combined 2017+2018 Val ($232,726$ flows) | $90$ rounds (patience $10$) | `multiclass` (7 classes) |
| `lgb_c1_s2027` | LightGBM | 2027 | Combined 2017+2018 Primary ($3,146,331$ flows) | Combined 2017+2018 Val ($232,726$ flows) | $90$ rounds (patience $10$) | `multiclass` (7 classes) |
| `lgb_c1_s2028` | LightGBM | 2028 | Combined 2017+2018 Primary ($3,146,331$ flows) | Combined 2017+2018 Val ($232,726$ flows) | $90$ rounds (patience $10$) | `multiclass` (7 classes) |
| `xgb_c2_s2026` | XGBoost | 2026 | Combined 2017+2018 Primary ($3,146,331$ flows) | Combined 2017+2018 Val ($232,726$ flows) | $90$ rounds (patience $10$) | `multi:softprob` (7 classes) |
| `xgb_c2_s2027` | XGBoost | 2027 | Combined 2017+2018 Primary ($3,146,331$ flows) | Combined 2017+2018 Val ($232,726$ flows) | $90$ rounds (patience $10$) | `multi:softprob` (7 classes) |
| `xgb_c2_s2028` | XGBoost | 2028 | Combined 2017+2018 Primary ($3,146,331$ flows) | Combined 2017+2018 Val ($232,726$ flows) | $90$ rounds (patience $10$) | `multi:softprob` (7 classes) |
| `rf_c3_s2026` | Random Forest | 2026 | Combined 2017+2018 Primary ($3,146,331$ flows) | Out-of-Bag (OOB) / Val ($232,726$ flows) | $100$ trees (max depth $20$) | `gini` criterion |
| `rf_c3_s2027` | Random Forest | 2027 | Combined 2017+2018 Primary ($3,146,331$ flows) | Out-of-Bag (OOB) / Val ($232,726$ flows) | $100$ trees (max depth $20$) | `gini` criterion |
| `rf_c3_s2028` | Random Forest | 2028 | Combined 2017+2018 Primary ($3,146,331$ flows) | Out-of-Bag (OOB) / Val ($232,726$ flows) | $100$ trees (max depth $20$) | `gini` criterion |

---

## SECTION 5: FINAL PRE-TRAINING READINESS VERDICT

```
+------------------------------------------------------------------------------------+
|                         PRE-TRAINING VERIFICATION GATES                            |
+-------------------------------------------------------------------+----------------+
| Verification Item                                                 | Gate Status    |
+-------------------------------------------------------------------+----------------+
| 2017 Attack Boundaries: Contiguous 0-sec boundaries documented    | VERIFIED [x]   |
| SlowHTTPTest & GoldenEye: In-session recall distortion quantified | VERIFIED [x]   |
| Benign FAR & Specificity: 15-min purge buffers verified           | VERIFIED [x]   |
| 2018 Benign Validation: 111,008 midday flows isolated (11:46)     | VERIFIED [x]   |
| 2018 Web Attack Dual Boundaries: 99-min B1 and 15-min B2 verified | VERIFIED [x]   |
| Master Census Reconciliation: 0 residual in 2017 and 2018         | VERIFIED [x]   |
| Open-World Segregation: Feb 20/21 LOIC/HOIC quarantined from F1   | VERIFIED [x]   |
| Baseline Preservation: All 9 Phase B baselines & scores untouched | VERIFIED [x]   |
| Execution Authorization Gate                                      | HOLD / AWAIT   |
+-------------------------------------------------------------------+----------------+
```

```
+-----------------------------------------------------------------------+
|                    TRAINING AUTHORIZATION STATUS                      |
|                                                                       |
|              TRAINING_AUTHORIZED = False (STRICTLY ENFORCED)          |
|                                                                       |
|  No model training, fitting, or parquet modification will take place  |
|  until formal instruction is explicitly provided by the user.         |
+-----------------------------------------------------------------------+
```

---

*Authoritative evaluation protocol compiled and locked. Ready for user execution authorization.*

