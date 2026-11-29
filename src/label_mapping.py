"""
Label Mapping and Canonical Harmonisation Module.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 10: Table 9)
  - Addendum v2.1 (Correction 1, 4, 5)
"""

from typing import Dict, Optional, Tuple

# Table 9 Canonical family label mappings
LABEL_MAP_2017: Dict[str, str] = {
    "BENIGN": "BENIGN",
    "DOS HULK": "DOS-HULK",
    "DOS GOLDENEYE": "DOS-GOLDENEYE",
    "DOS SLOWLORIS": "DOS-SLOWLORIS",
    "DOS SLOWHTTPTEST": "DOS-SLOWHTTPTEST",
    "DDOS": "DDOS",
    "WEB ATTACK \x96 BRUTE FORCE": "WEB",
    "WEB ATTACK - BRUTE FORCE": "WEB",
    "WEB ATTACK \x96 XSS": "WEB",
    "WEB ATTACK - XSS": "WEB",
    "WEB ATTACK \x96 SQL INJECTION": "WEB",
    "WEB ATTACK - SQL INJECTION": "WEB",
    "FTP-PATATOR": "FTP-BRUTE",
    "SSH-PATATOR": "SSH-BRUTE",
    "BOT": "BOT",
    "PORTSCAN": "PORTSCAN",
    "INFILTRATION": "EXCLUDED-TINY",
    "HEARTBLEED": "EXCLUDED-TINY"
}

LABEL_MAP_2018: Dict[str, str] = {
    "BENIGN": "BENIGN",
    "DOS ATTACKS-HULK": "DOS-HULK-2018",
    "DOS ATTACKS-GOLDENEYE": "DOS-GOLDENEYE",
    "DOS ATTACKS-SLOWLORIS": "DOS-SLOWLORIS",
    "DOS ATTACKS-SLOWHTTPTEST": "DOS-SLOWHTTPTEST",
    "DDOS ATTACK-HOIC": "DDOS",
    "DDOS ATTACKS-LOIC-HTTP": "DDOS",
    "DDOS ATTACK-LOIC-UDP": "DDOS",
    "BRUTE FORCE -WEB": "WEB",
    "BRUTE FORCE -XSS": "WEB",
    "SQL INJECTION": "WEB",
    "FTP-BRUTE FORCE": "FTP-BRUTE",
    "SSH-BRUTEFORCE": "SSH-BRUTE",
    "BOT": "BOT",
    "INFILTERATION": "EXCLUDED-TINY",
    "HEARTBLEED": "EXCLUDED-TINY"
}

LABEL_MAP_UNSW: Dict[str, str] = {
    "NORMAL": "BENIGN",
    "DOS": "DOS-GENERIC",
    "EXPLOITS": "EXPLOITS",
    "GENERIC": "GENERIC",
    "FUZZERS": "FUZZERS",
    "RECONNAISSANCE": "RECON",
    "BACKDOORS": "BACKDOORS",
    "BACKDOOR": "BACKDOORS",
    "ANALYSIS": "ANALYSIS",
    "SHELLCODE": "SHELLCODE",
    "WORMS": "EXCLUDED-TINY"
}


def normalize_label_string(raw_label: str) -> str:
    """Strips whitespace, converts to uppercase, replaces multiple spaces."""
    s = str(raw_label).strip().upper()
    return " ".join(s.split())


def map_raw_label(
    dataset_name: str,
    raw_label: str
) -> Tuple[str, bool]:
    """
    Maps a raw dataset label to its canonical channel family.
    Returns:
      (canonical_family, is_excluded)
    """
    clean_label = normalize_label_string(raw_label)
    dname = dataset_name.upper()

    if "2017" in dname:
        mapping = LABEL_MAP_2017
    elif "2018" in dname:
        mapping = LABEL_MAP_2018
    elif "UNSW" in dname:
        mapping = LABEL_MAP_UNSW
    else:
        raise ValueError(f"Unknown dataset: {dataset_name}")

    if clean_label not in mapping:
        raise KeyError(
            f"Unrecognized raw label '{raw_label}' (normalized: '{clean_label}') for dataset {dataset_name}. "
            f"Must be mapped or explicitly registered as excluded."
        )

    canonical = mapping[clean_label]
    is_excluded = (canonical == "EXCLUDED-TINY")
    return canonical, is_excluded
