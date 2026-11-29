"""
Unit tests for Label Mapping Totality (T9).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Validates:
  - T9: Every raw label in CIC-IDS2017, CSE-CIC-IDS2018, and UNSW-NB15 maps to a canonical family
    or is explicitly excluded (Table 9).
"""

import pytest
from src.label_mapping import map_raw_label, LABEL_MAP_2017, LABEL_MAP_2018, LABEL_MAP_UNSW


def test_t9_cic_ids2017_labels_totality():
    raw_labels = [
        "BENIGN",
        "DoS Hulk",
        "DoS GoldenEye",
        "DoS Slowloris",
        "DoS Slowhttptest",
        "DDoS",
        "Web Attack - Brute Force",
        "Web Attack - XSS",
        "Web Attack - SQL Injection",
        "FTP-Patator",
        "SSH-Patator",
        "Bot",
        "PortScan",
        "Infiltration",
        "Heartbleed"
    ]
    for lbl in raw_labels:
        canonical, is_excluded = map_raw_label("CIC-IDS2017", lbl)
        assert canonical is not None
        if lbl in ("Infiltration", "Heartbleed"):
            assert is_excluded is True
            assert canonical == "EXCLUDED-TINY"
        else:
            assert is_excluded is False


def test_t9_cse_cic_ids2018_labels_totality():
    raw_labels = [
        "Benign",
        "DoS attacks-Hulk",
        "DoS attacks-GoldenEye",
        "DoS attacks-Slowloris",
        "DoS attacks-SlowHTTPTest",
        "DDOS attack-HOIC",
        "DDoS attacks-LOIC-HTTP",
        "DDOS attack-LOIC-UDP",
        "Brute Force -Web",
        "Brute Force -XSS",
        "SQL Injection",
        "FTP-Brute Force",
        "SSH-Bruteforce",
        "Bot",
        "Infilteration",
        "Heartbleed"
    ]
    for lbl in raw_labels:
        canonical, is_excluded = map_raw_label("CSE-CIC-IDS2018", lbl)
        assert canonical is not None
        if lbl in ("Infilteration", "Heartbleed"):
            assert is_excluded is True
            assert canonical == "EXCLUDED-TINY"


def test_t9_unsw_nb15_labels_totality():
    raw_labels = [
        "Normal",
        "DoS",
        "Exploits",
        "Generic",
        "Fuzzers",
        "Reconnaissance",
        "Backdoors",
        "Analysis",
        "Shellcode",
        "Worms"
    ]
    for lbl in raw_labels:
        canonical, is_excluded = map_raw_label("UNSW-NB15", lbl)
        assert canonical is not None
        if lbl == "Worms":
            assert is_excluded is True
            assert canonical == "EXCLUDED-TINY"


def test_unrecognized_label_raises_key_error():
    with pytest.raises(KeyError):
        map_raw_label("CIC-IDS2017", "UNKNOWN_ROGUE_ATTACK")
