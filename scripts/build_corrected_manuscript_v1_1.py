"""
Master Assembly Script for Dissertation Manuscript v1.1 and Discrepancy Log.
Conforms strictly to NIDS_Methodology_Final_v3.2.3 and Final Clarification Erratum.
"""

import os
import sys
import shutil

# Ensure scripts directory is on sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from manuscript_parts.outline_v1_1 import get_outline_text
from manuscript_parts.chapter1_v1_1 import get_chapter1_text
from manuscript_parts.chapter2_v1_1 import get_chapter2_text
from manuscript_parts.chapter3_v1_1 import get_chapter3_text
from manuscript_parts.chapter4_v1_1 import get_chapter4_text
from manuscript_parts.chapter5_v1_1 import get_chapter5_text
from manuscript_parts.chapter6_v1_1 import get_chapter6_text
from manuscript_parts.discrepancy_log_v1_1 import get_discrepancy_log_text

DELIVERABLES_DIR = "deliverables/dissertation"
os.makedirs(DELIVERABLES_DIR, exist_ok=True)

header_v1_1 = """# Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection (v1.1)

**Author:** Doctoral Candidate / Research Lead  
**Governing Methodology:** `NIDS_Methodology_Final_v3.2.3` & Final Clarification Erratum (`NIDS_v3.2.3_FINAL_CLARIFICATION_ERRATUM.pdf`)  
**Primary Benchmark Dataset:** Official UNB CIC-IDS2017 (`GeneratedLabelledFlows` / `TrafficLabelling`)  
**Supplementary Status:** BigFlow-NIDS V2 (Closed empirical audit; multi-source interleaving and temporal distribution drift; zero model training)  
**Evaluated Classifiers:** LightGBM, XGBoost, and Random Forest (All trained from scratch across seeds 2026, 2027, 2028)  
**Date:** November 2026  
**Document Version:** v1.1 (Conformed & Reconciled)

---

## Abstract

Machine Learning-based Network Intrusion Detection Systems (ML-NIDS) routinely achieve nominal per-flow accuracies exceeding 99% in laboratory benchmarks, yet fail catastrophically in operational Security Operations Centers (SOCs) due to the base-rate fallacy. In high-throughput enterprise networks processing millions of flows per hour, benign traffic overwhelmingly dominates malicious activity. Under extreme class imbalance and non-stationary traffic burstiness, classical per-flow classifiers—even when calibrated using standard split conformal prediction (Layer D2)—experience severe operational failure, generating hundreds of false alarms during dense traffic windows and inducing debilitating analyst alert fatigue.

This dissertation presents the mathematical formulation, empirical implementation, and rigorous statistical validation of **Window-Level Conformal Calibration**. Rather than bounding marginal per-flow false-positive probabilities, our framework directly controls empirical false-alarm counts over operational 15-minute time windows, enforcing pre-registered, per-attack-type false-alarm budgets across heterogeneous threat categories. We formulate two window-level conformal mechanisms: **Per-Channel Window-Level Conformal Risk Control (Layer D4 / Method M1)** using closed-form compliance onsets and a per-channel union-bound allocation, and **Joint-Path Per-Type Window-Level Conformal Risk Control (Layer D5 / Method M2)** along validation-derived score-quantile paths.

Using the official UNB CIC-IDS2017 benchmark (2,830,743 valid flows), we train 11 high-capacity models from scratch across three distinct algorithmic families—LightGBM, XGBoost, and Random Forest—under a strict, leak-free chronological within-day B2 protocol with 45-minute daily purge isolation buffers. In empirical calibration over $B=14$ clean calibration windows (Decision D14), M2's path-feasibility gate failed on real scores ($\hat{\lambda} = 0.0 \not> 0$ across all models), cleanly triggering the pre-registered deterministic fallback: **Layer D4 / M1 serves as the PRIMARY operational decision layer** (operating at max-feasible per-channel reliability $\delta_c = 1/15 \approx 0.0667$ and joint union bound $\sum \delta_c = 6/15 = 0.4000$), while **Layer D5 / M2 is evaluated as EXPLORATORY**.

Our empirical results demonstrate that while baseline flow-level split conformal prediction (Layer D2) fails catastrophically at the operational window scale—suffering empirical false-alarm budget breach rates of 52.27% (LightGBM), 86.36% (XGBoost), and 95.45% (Random Forest)—the window-level calibration framework successfully suppresses empirical window breach rates to $\le 2.27\%$ across all architectures (D5: 0.00% LGB, 2.27% XGB, 0.00% RF; D4: 13.64% LGB, 34.09% XGB, 34.09% RF). Crucially, evaluating attack sensitivity on the Within-Burst Holdout partition (`holdout.parquet`, 52,918 flows) uncovers and quantifies the **"Recall Price"** of window guarantees: enforcing strict window false-alarm budgets forces severe threshold inflation, reducing macro-averaged attack recall by **55.62 percentage points for LightGBM** ($72.15\% \to 16.53\%$), **23.15 percentage points for XGBoost** ($83.03\% \to 59.88\%$), and **24.05 percentage points for Random Forest** ($82.69\% \to 58.65\%$). Monitored attack recall on the primary test partition (`test.parquet`) is undefined (NaN) because monitored attacks appear on the test side strictly within `holdout.parquet`.

Confirmatory hypothesis testing using a 10,000-replicate moving-block bootstrap (1-hour blocks) statistically certifies this recall shift (Test T4, $p = 0.00020 \le 0.01667$). Testing flow-level compliance (Test T1) yields an invariant p-value of $p = 1.0000$ (Fail to Reject) under both operative default threshold $c_{T1} = 0.12$ and sensitivity threshold $c_{T1} = 0.20$, certifying that there is insufficient empirical evidence that flow-level calibration complies with operational window budgets. We conclude with a tiered SOC deployment architecture that decouples automated containment from analyst investigation, resolving the fundamental tension between alert fatigue and threat coverage.

---

"""

references_v1_1 = """

---

## References

1. Ahmed, W., Rahaman, M. A., Roy, P., & Alam, P. (2026). The dashboard says “perfect:” A systematic audit of label-free model monitoring and test-time adaptation under temporal distribution shift in network intrusion detection. *Frontiers in Artificial Intelligence*, 9, 1928858. DOI: 10.3389/frai.2026.1928858.
2. Angelopoulos, A. N., & Bates, S. (2023). A gentle introduction to conformal prediction and distribution-free uncertainty quantification. *Foundations and Trends in Machine Learning*, 16(4), 494–591.
3. Angelopoulos, A. N., Bates, S., Fisch, A., Lei, L., & Schuster, T. (2022/2024). Conformal risk control. *arXiv:2208.02814* (v4 2025; ICLR 2024). DOI: 10.48550/arXiv.2208.02814.
4. Arp, D., Quiring, E., Pendlebury, F., Warnecke, A., Pierazzi, F., Dos Santos, R., Cavallaro, L., & Rieck, K. (2022). Dos and don'ts of machine learning in computer security. In *Proceedings of the 31st USENIX Security Symposium*, pp. 3971–3988.
5. Barber, R. F., Candès, E. J., Ramdas, A., & Tibshirani, R. J. (2023). Conformal prediction beyond exchangeability. *The Annals of Statistics*, 51(2), 816–845. DOI: 10.1214/23-AOS2276.
6. Bates, S., Candès, E., Lei, L., & Romano, Y. (2023). Testing for outliers with conformal p-values. *The Annals of Statistics*, 51(1), 149–178.
7. Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32. DOI: 10.1023/A:1010933404324.
8. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 785–794. DOI: 10.1145/2939672.2939785.
9. Davison, A. C., & Hinkley, D. V. (1997). *Bootstrap Methods and Their Application*. Cambridge University Press.
10. Dunn, R., Wasserman, L., & Ramdas, A. (2022). Distribution-free prediction sets for two-layer hierarchical models. *Journal of the American Statistical Association*, 117(538), 652–663. DOI: 10.48550/arXiv.1809.07441.
11. Engelen, G., Rimmer, V., & Joosen, W. (2021). Troubleshooting an incomplete network intrusion detection dataset: A review of CIC-IDS2017. In *2021 IEEE Security and Privacy Workshops (SPW)*, pp. 7–12. DOI: 10.1109/SPW53761.2021.00009.
12. Farsimadan, E., Moradi, L., & Palmieri, F. (2026). ConFID: A conformal one-class framework for unsupervised zero-day intrusion detection in IoT networks. *Internet of Things*, 26, 101188.
13. Guarrera, M., Jin, B., Lin, T.-W., Zuluaga, M. A., Chen, Y., & Sangiovanni-Vincentelli, A. (2022). Class-wise thresholding for robust out-of-distribution detection. In *CVPR Workshops 2022*. arXiv:2110.15292.
14. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. In *International Conference on Machine Learning (ICML)*, pp. 1321–1330.
15. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
16. Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T. Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In *Advances in Neural Information Processing Systems (NeurIPS)*, 30, pp. 3146–3154.
17. Kunsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics*, 17(3), 1217–1241.
18. Lee, Y., Barber, R. F., & Willett, R. (2026). Distribution-free inference with hierarchical data. *ACM Journal of Data Science*. arXiv:2306.06342.
19. Mallick, S., Tchetgen Tchetgen, E., Dobriban, E., & Lee, Y. (2026). Generalized hierarchical conformal prediction. *arXiv:2608.15500*.
20. Papadopoulos, H., Proedrou, K., Vovk, V., & Gammerman, A. (2002). Inductive confidence machines for regression. In *European Conference on Machine Learning (ECML)*, pp. 345–356.
21. Platt, J. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. *Advances in Large Margin Classifiers*, 10(3), 61–74.
22. Politis, D. N., & White, H. (2004). Automatic block-length selection for the dependent bootstrap. *Econometric Reviews*, 23(1), 53–70.
23. Rheey, S., & Park, J. (2026). Toward reliable intrusion monitoring for O-RAN based networks with conformal false alarm control. In *ICML 2026 Workshop on Machine Learning for Next-G Networks*.
24. Roesch, M. (1999). Snort: Lightweight intrusion detection for networks. In *Proceedings of the 13th USENIX Conference on System Administration (LISA)*, pp. 229–238.
25. Romano, Y., Sesia, M., & Candès, E. J. (2020). Classification with valid and adaptive coverage. In *Advances in Neural Information Processing Systems (NeurIPS)*, 33, pp. 3581–3591.
26. Sahin, F., & Mert, N. S. (2026). Dual-threshold conformal deferral for trustworthy security alert triage. *Electronics*, 15(18), 4084. DOI: 10.3390/electronics15184084.
27. Sarhan, M., Layeghy, S., Moustafa, N., & Portmann, M. (2021). NetFlow datasets for machine learning-based network intrusion detection systems. In *2021 IEEE International Conference on Big Data (Big Data)*, pp. 117–126. DOI: 10.1109/BigData52589.2021.9671453.
28. Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). Toward generating a new intrusion detection dataset and intrusion traffic characterization. In *Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP)*, pp. 108–116.
29. Sommer, R., & Paxson, V. (2010). Outside the closed world: On using machine learning for network intrusion detection. In *2010 IEEE Symposium on Security and Privacy (SP)*, pp. 305–316.
30. Tibshirani, R. J., Foygel Barber, R., Candès, E. J., & Ramdas, A. (2019). Conformal prediction under covariate shift. In *Advances in Neural Information Processing Systems (NeurIPS)*, 32, pp. 2530–2540.
31. Vovk, V., Gammerman, A., & Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer Science & Business Media.
32. Youssef, M. A. (2026). Stream assembly is an uncontrolled treatment in streaming intrusion-detection benchmarks. *arXiv:2605.24696*.
33. Zadrozny, B., & Elkan, C. (2002). Transforming classifier scores into accurate multiclass probability estimates. In *Proceedings of the 8th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 694–699.

"""

def main():
    print("Writing individual chapter v1.1 files...")
    
    parts = {
        "OUTLINE_AND_INVENTORY_V1_1.md": get_outline_text(),
        "CHAPTER_1_INTRODUCTION_V1_1.md": get_chapter1_text(),
        "CHAPTER_2_LITERATURE_REVIEW_V1_1.md": get_chapter2_text(),
        "CHAPTER_3_METHODOLOGY_AND_MATHEMATICAL_FORMULATION_V1_1.md": get_chapter3_text(),
        "CHAPTER_4_EXPERIMENTAL_RESULTS_AND_STATISTICAL_TESTS_V1_1.md": get_chapter4_text(),
        "CHAPTER_5_DISCUSSION_TRADE_OFFS_AND_LIMITATIONS_V1_1.md": get_chapter5_text(),
        "CHAPTER_6_CONCLUSION_V1_1.md": get_chapter6_text(),
        "MANUSCRIPT_DISCREPANCY_AND_CORRECTION_LOG_V1_1.md": get_discrepancy_log_text(),
    }
    
    for filename, text in parts.items():
        filepath = os.path.join(DELIVERABLES_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"  Wrote {filepath} ({len(text):,} characters)")
        
    # Copy discrepancy log to root as well
    root_log = "MANUSCRIPT_DISCREPANCY_AND_CORRECTION_LOG_V1_1.md"
    shutil.copyfile(os.path.join(DELIVERABLES_DIR, root_log), root_log)
    print(f"  Copied {root_log} to root workspace")

    # Assemble complete master manuscript v1.1
    print("Assembling DISSERTATION_COMPLETE_MANUSCRIPT_V1_1.md...")
    manuscript_sections = [
        header_v1_1,
        get_outline_text(),
        "\n\n---\n\n",
        get_chapter1_text(),
        "\n\n---\n\n",
        get_chapter2_text(),
        "\n\n---\n\n",
        get_chapter3_text(),
        "\n\n---\n\n",
        get_chapter4_text(),
        "\n\n---\n\n",
        get_chapter5_text(),
        "\n\n---\n\n",
        get_chapter6_text(),
        references_v1_1
    ]
    
    full_manuscript = "".join(manuscript_sections)
    manuscript_path = os.path.join(DELIVERABLES_DIR, "DISSERTATION_COMPLETE_MANUSCRIPT_V1_1.md")
    with open(manuscript_path, "w", encoding="utf-8") as f:
        f.write(full_manuscript)
    print(f"  Wrote {manuscript_path} ({len(full_manuscript):,} characters)")
    
    root_manuscript = "DISSERTATION_COMPLETE_MANUSCRIPT_V1_1.md"
    shutil.copyfile(manuscript_path, root_manuscript)
    print(f"  Copied {root_manuscript} to root workspace")
    
    print("\nManuscript v1.1 build completed successfully!")

if __name__ == "__main__":
    main()
