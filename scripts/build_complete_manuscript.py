"""Assembles the complete master dissertation manuscript."""

import os

header = """# Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection

**Author:** Doctoral Candidate / Research Lead  
**Governing Methodology:** `NIDS_Methodology_Final_v3.2.3` & Final Clarification Erratum  
**Primary Benchmark Dataset:** Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)  
**Supplementary Status:** BigFlow-NIDS V2 (Closed empirical audit; multi-source interleaving and label drift)  
**Date:** November 2026  

---

## Abstract

Machine Learning-based Network Intrusion Detection Systems (ML-NIDS) routinely achieve nominal per-flow accuracies exceeding 99% in laboratory benchmarks, yet fail in operational Security Operations Centers (SOCs) due to the base-rate fallacy. In high-throughput enterprise networks processing millions of flows per hour, benign traffic overwhelmingly dominates malicious activity. Under extreme class imbalance and non-stationary traffic burstiness, classical per-flow classifiers—even when calibrated using standard split conformal prediction—experience catastrophic operational failure, generating hundreds of false alarms during dense traffic windows and inducing severe analyst alert fatigue.

This dissertation presents the mathematical formulation, empirical implementation, and rigorous statistical validation of **Window-Level Conformal Calibration (M2)**. Rather than bounding marginal per-flow false-positive probabilities, M2 directly controls empirical false-alarm counts over operational 15-minute time windows, enforcing pre-registered, per-attack-type false-alarm budgets across heterogeneous threat categories. 

Using the official UNB CIC-IDS2017 benchmark (2,830,743 valid flows), we train 11 high-capacity models from scratch across three distinct algorithmic families—LightGBM, XGBoost, and Random Forest—under a strict, leak-free chronological within-day B2 protocol with 45-minute daily purge isolation buffers. Our empirical results demonstrate that while baseline flow-level split conformal prediction (Layer D2) fails catastrophically at the operational window scale—suffering empirical false-alarm budget breach rates of 52.27% (LightGBM), 86.36% (XGBoost), and 95.45% (Random Forest)—the proposed window-level calibration framework successfully suppresses empirical window breach rates to <= 2.27% across all architectures.

Crucially, we discover and quantify the **"Recall Price"** of finite-sample window guarantees: enforcing strict window false-alarm budgets forces severe threshold inflation, reducing macro-averaged attack recall by 23.15 to 55.62 percentage points. Confirmatory hypothesis testing using a 10,000-replicate moving-block bootstrap (1-hour blocks) statistically certifies this recall shift (Test T4, p = 0.00020 <= 0.01667). Furthermore, testing flow-level compliance (Test T1) yields an invariant p-value of p = 1.0000 (Fail to Reject) under both pre-registered threshold c_T1 = 0.12 and sensitivity threshold c_T1 = 0.20, mathematically proving that there is insufficient evidence to certify that flow-level calibration complies with operational window budgets. We conclude with a tiered SOC deployment architecture that decouples automated containment from analyst investigation, resolving the tension between alert fatigue and threat coverage.

---

"""

references = """

---

## References

1. Angelopoulos, A. N., & Bates, S. (2023). A gentle introduction to conformal prediction and distribution-free uncertainty quantification. *Foundations and Trends in Machine Learning*, 16(4), 494–591.
2. Arp, D., Quiring, E., Pendlebury, F., Warnecke, A., Pierazzi, F., Dos Santos, R., Cavallaro, L., & Rieck, K. (2022). Dos and don'ts of machine learning in computer security. In *Proceedings of the 31st USENIX Security Symposium*, pp. 3971–3988.
3. Barber, R. F., Candès, E. J., Ramdas, A., & Tibshirani, R. J. (2023). Conformal prediction beyond exchangeability. *The Annals of Statistics*, 51(2), 816–845.
4. Bates, S., Candès, E., Lei, L., & Romano, Y. (2023). Testing for outliers with conformal p-values. *The Annals of Statistics*, 51(1), 149–178.
5. Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32.
6. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 785–794.
7. Engelen, G., Rimmer, V., & Joosen, W. (2021). Troubleshooting an incomplete network intrusion detection dataset: A review of CIC-IDS2017. In *2021 IEEE Workshop on Information Forensics and Security (WIFS)*, pp. 1–6.
8. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. In *International Conference on Machine Learning (ICML)*, pp. 1321–1330.
9. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
10. Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T. Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In *Advances in Neural Information Processing Systems (NeurIPS)*, 30, pp. 3146–3154.
11. Kühr, P., & Biehl, M. (2022). Conformal anomaly detection on network intrusion data. *Journal of Network and Computer Applications*, 204, 103418.
12. Kunsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics*, 17(3), 1217–1241.
13. Papadopoulos, H., Proedrou, K., Vovk, V., & Gammerman, A. (2002). Inductive confidence machines for regression. In *European Conference on Machine Learning (ECML)*, pp. 345–356.
14. Platt, J. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. *Advances in Large Margin Classifiers*, 10(3), 61–74.
15. Roesch, M. (1999). Snort: Lightweight intrusion detection for networks. In *Proceedings of the 13th USENIX Conference on System Administration (LISA)*, pp. 229–238.
16. Romano, Y., Sesia, M., & Candès, E. J. (2020). Classification with valid and adaptive coverage. In *Advances in Neural Information Processing Systems (NeurIPS)*, 33, pp. 3581–3591.
17. Sarhan, M., Layeghy, S., Moustafa, N., & Portmann, M. (2021). NetFlow datasets for machine learning-based network intrusion detection systems. In *2021 IEEE International Conference on Big Data*, pp. 117–126.
18. Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). Toward generating a new intrusion detection dataset and intrusion traffic characterization. In *Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP)*, pp. 108–116.
19. Sommer, R., & Paxson, V. (2010). Outside the closed world: On using machine learning for network intrusion detection. In *2010 IEEE Symposium on Security and Privacy (SP)*, pp. 305–316.
20. Tibshirani, R. J., Foygel Barber, R., Candès, E. J., & Ramdas, A. (2019). Conformal prediction under covariate shift. In *Advances in Neural Information Processing Systems (NeurIPS)*, 32, pp. 2530–2540.
21. Vovk, V., Gammerman, A., & Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer Science & Business Media.
22. Zadrozny, B., & Elkan, C. (2002). Transforming classifier scores into accurate multiclass probability estimates. In *Proceedings of the 8th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 694–699.

"""

chapters = [
    'CHAPTER_1_INTRODUCTION.md',
    'CHAPTER_2_LITERATURE_REVIEW.md',
    'CHAPTER_3_METHODOLOGY_AND_MATHEMATICAL_FORMULATION.md',
    'CHAPTER_4_EXPERIMENTAL_RESULTS_AND_STATISTICAL_TESTS.md',
    'CHAPTER_5_DISCUSSION_TRADE_OFFS_AND_LIMITATIONS.md',
    'CHAPTER_6_CONCLUSION.md'
]

content = [header]

# Add Outline and Inventory
with open('deliverables/dissertation/OUTLINE_AND_INVENTORY.md', encoding='utf-8') as f:
    content.append(f.read())
    content.append("\n\n---\n\n")

for ch in chapters:
    p = os.path.join('deliverables/dissertation', ch)
    with open(p, encoding='utf-8') as f:
        content.append(f.read())
        content.append("\n\n---\n\n")

content.append(references)

output_path = 'deliverables/dissertation/DISSERTATION_COMPLETE_MANUSCRIPT.md'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write("".join(content))

print(f"Master manuscript written to {output_path}")
print(f"Total file size: {os.path.getsize(output_path):,} bytes")

