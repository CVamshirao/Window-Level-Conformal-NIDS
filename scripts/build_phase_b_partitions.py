import os
import sys
sys.path.insert(0, os.path.abspath("."))
import json
import time
import math
import gc
from datetime import datetime
import pandas as pd
import numpy as np

# Force unbuffered output
sys.stdout.reconfigure(line_buffering=True)

def build_phase_b_data():
    print("=== Building Phase B Partition Caches (Memory-Efficient & Vectorized) ===", flush=True)
    t0 = time.time()
    
    manifest = json.load(open("deliverables/phase_A/split_manifest_B2.json"))
    role_bounds = manifest["role_boundaries_by_day"]

    def parse_cic_timestamp(ts_str):
        parts = str(ts_str).strip().split()
        date_tokens = [int(x) for x in parts[0].split("/")]
        day, month, year = date_tokens[0], date_tokens[1], date_tokens[2]
        if year < 100: year += 2000
        time_tokens = [int(x) for x in parts[1].split(":")]
        hour = time_tokens[0]
        minute = time_tokens[1]
        second = time_tokens[2] if len(time_tokens) > 2 else 0
        if 1 <= hour <= 7: hour += 12
        return datetime(year, month, day, hour, minute, second)

    day_files = {
        "Monday": ["Monday-WorkingHours.pcap_ISCX.csv"],
        "Tuesday": ["Tuesday-WorkingHours.pcap_ISCX.csv"],
        "Wednesday": ["Wednesday-workingHours.pcap_ISCX.csv"],
        "Thursday": ["Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv", "Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv"],
        "Friday": ["Friday-WorkingHours-Morning.pcap_ISCX.csv", "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv", "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"]
    }

    def normalize_label(raw_str):
        s = str(raw_str).strip().upper()
        if "BENIGN" in s: return "BENIGN"
        if "HULK" in s: return "DOS-HULK"
        if "GOLDENEYE" in s: return "DOS-GOLDENEYE"
        if "SLOWLORIS" in s: return "DOS-SLOWLORIS"
        if "SLOWHTTPTEST" in s: return "DOS-SLOWHTTPTEST"
        if "DDOS" in s: return "DDOS"
        if "PORTSCAN" in s: return "PORTSCAN"
        if "FTP" in s: return "FTP-BRUTE"
        if "SSH" in s: return "SSH-BRUTE"
        if "BOT" in s: return "BOT"
        if "INFILTRATION" in s or "INFILTERATION" in s: return "INFILTRATION"
        if "HEARTBLEED" in s: return "HEARTBLEED"
        if "WEB ATTACK" in s: return "WEB"
        return s

    label_to_id = {
        "BENIGN": 0,
        "FTP-BRUTE": 1,
        "DOS-SLOWLORIS": 2,
        "DOS-SLOWHTTPTEST": 3,
        "DOS-GOLDENEYE": 4,
        "WEB": 5,
        "BOT": 6
    }
    label_to_id_a7h = dict(label_to_id)
    label_to_id_a7h["DOS-HULK"] = 7

    # Fixed TRAIN medians
    train_bytes_median = np.float32(1998.6676)
    train_packets_median = np.float32(81.17542)

    from src.feature_validation import IDENTIFIER_COLUMNS, EXPLICIT_DROP_COLUMNS
    forbidden_cols = set(IDENTIFIER_COLUMNS).union(EXPLICIT_DROP_COLUMNS)

    train_chunks = []
    val_chunks = []
    cal_chunks = []
    test_chunks = []

    feature_cols = None

    for day, fnames in day_files.items():
        bounds = role_bounds[day]
        t_start = datetime.strptime(bounds["day_start"], "%Y-%m-%d %H:%M:%S")
        t_tr = datetime.strptime(bounds["train_range"][1], "%Y-%m-%d %H:%M:%S")
        t_p1 = datetime.strptime(bounds["purge1_range"][1], "%Y-%m-%d %H:%M:%S")
        t_val = datetime.strptime(bounds["val_range"][1], "%Y-%m-%d %H:%M:%S")
        t_p2 = datetime.strptime(bounds["purge2_range"][1], "%Y-%m-%d %H:%M:%S")
        t_cal = datetime.strptime(bounds["cal_range"][1], "%Y-%m-%d %H:%M:%S")
        t_p3 = datetime.strptime(bounds["purge3_range"][1], "%Y-%m-%d %H:%M:%S")
        t_test = datetime.strptime(bounds["test_range"][1], "%Y-%m-%d %H:%M:%S")

        for fn in fnames:
            t_fn = time.time()
            p = os.path.join("data/raw", fn)
            print(f"Loading {fn}...", flush=True)
            df = pd.read_csv(p, encoding="cp1252", low_memory=False)
            df.columns = [c.strip() for c in df.columns]
            df = df[df["Label"].notna() & (df["Label"].astype(str).str.strip() != "")].copy()

            # Parse timestamps
            parsed_dts = [parse_cic_timestamp(ts) for ts in df["Timestamp"]]
            df["dt"] = parsed_dts
            df["day"] = day

            # Canonical window indexing
            offsets = [(dt - t_start).total_seconds() / 60.0 for dt in parsed_dts]
            w_indices = [int(off // 15) + 1 for off in offsets]
            df["window_idx"] = np.int16(w_indices)
            df["window_id"] = [f"{day}_W{idx:02d}" for idx in w_indices]

            # Role assignment
            roles = []
            for dt in parsed_dts:
                if dt < t_tr: roles.append("TRAIN")
                elif dt < t_p1: roles.append("PURGE")
                elif dt < t_val: roles.append("VALIDATION")
                elif dt < t_p2: roles.append("PURGE")
                elif dt < t_cal: roles.append("CALIBRATION")
                elif dt < t_p3: roles.append("PURGE")
                elif dt < t_test: roles.append("TEST")
                else: roles.append("INCOMPLETE")
            df["role"] = roles
            df["norm_label"] = [normalize_label(lbl) for lbl in df["Label"]]

            # Impute non-finites
            df["Flow Bytes/s"] = pd.to_numeric(df["Flow Bytes/s"], errors="coerce").replace([np.inf, -np.inf], np.nan).fillna(train_bytes_median).astype(np.float32)
            df["Flow Packets/s"] = pd.to_numeric(df["Flow Packets/s"], errors="coerce").replace([np.inf, -np.inf], np.nan).fillna(train_packets_median).astype(np.float32)

            if feature_cols is None:
                drop_set = forbidden_cols.union(["dt", "day", "window_idx", "window_id", "role", "norm_label", "Destination Port"])
                feature_cols = [c for c in df.columns if c not in drop_set]
                print(f"Features established ({len(feature_cols)}): {feature_cols}", flush=True)

            # Cast feature columns to float32
            for c in feature_cols:
                df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0).astype(np.float32)
            df["Destination Port"] = pd.to_numeric(df["Destination Port"], errors="coerce").fillna(0).astype(np.int32)

            # Keep only necessary columns
            keep_cols = feature_cols + ["Destination Port", "norm_label", "window_id", "day", "dt", "role"]
            df_filtered = df[keep_cols]

            # Split into partitions
            tr_part = df_filtered[df_filtered["role"] == "TRAIN"].drop(columns=["role"])
            if len(tr_part) > 0: train_chunks.append(tr_part)

            val_part = df_filtered[df_filtered["role"] == "VALIDATION"].drop(columns=["role"])
            if len(val_part) > 0: val_chunks.append(val_part)

            cal_part = df_filtered[df_filtered["role"] == "CALIBRATION"].drop(columns=["role"])
            if len(cal_part) > 0: cal_chunks.append(cal_part)

            test_part = df_filtered[df_filtered["role"] == "TEST"].drop(columns=["role"])
            if len(test_part) > 0: test_chunks.append(test_part)

            del df, df_filtered
            gc.collect()
            print(f"  Processed in {time.time()-t_fn:.2f}s", flush=True)

    os.makedirs("data/processed", exist_ok=True)
    
    # Check if val, cal, test are already on disk and complete
    val_path = "data/processed/val.parquet"
    cal_path = "data/processed/cal.parquet"
    test_path = "data/processed/test.parquet"

    if not os.path.exists(val_path) or os.path.getsize(val_path) < 1000:
        print("Writing val.parquet...", flush=True)
        df_val_all = pd.concat(val_chunks, ignore_index=True)
        df_val_all["class_id"] = [label_to_id.get(lbl, -1) for lbl in df_val_all["norm_label"]]
        df_val_all.to_parquet(val_path, index=False)
        del df_val_all
    del val_chunks
    gc.collect()

    if not os.path.exists(cal_path) or os.path.getsize(cal_path) < 1000:
        print("Writing cal.parquet...", flush=True)
        df_cal_all = pd.concat(cal_chunks, ignore_index=True)
        df_cal_all["class_id"] = [label_to_id.get(lbl, -1) for lbl in df_cal_all["norm_label"]]
        df_cal_all.to_parquet(cal_path, index=False)
        del df_cal_all
    del cal_chunks
    gc.collect()

    if not os.path.exists(test_path) or os.path.getsize(test_path) < 1000:
        print("Writing test.parquet...", flush=True)
        df_test_all = pd.concat(test_chunks, ignore_index=True)
        df_test_all["class_id"] = [label_to_id.get(lbl, -1) for lbl in df_test_all["norm_label"]]
        df_test_all.to_parquet(test_path, index=False)
        del df_test_all
    del test_chunks
    gc.collect()

    print("Processing TRAIN chunks and within-burst holdout...", flush=True)
    df_train_all = pd.concat(train_chunks, ignore_index=True)
    del train_chunks
    gc.collect()
    print(f"Total TRAIN rows concatenated: {len(df_train_all):,}", flush=True)
    assert len(df_train_all) == 1300442, f"Train count {len(df_train_all)} != 1,300,442"

    supported_campaigns = ["FTP-BRUTE", "DOS-SLOWLORIS", "DOS-SLOWHTTPTEST", "DOS-GOLDENEYE", "WEB", "BOT"]
    holdout_indices = []

    for camp in supported_campaigns:
        camp_indices = df_train_all.index[df_train_all["norm_label"] == camp].tolist()
        n_camp = len(camp_indices)
        n_holdout = int(math.floor(0.20 * n_camp))
        camp_indices_sorted = df_train_all.loc[camp_indices].sort_values("dt").index.tolist()
        ho_idx = camp_indices_sorted[-n_holdout:]
        holdout_indices.extend(ho_idx)
        print(f"  Holdout {camp}: {n_holdout} / {n_camp}", flush=True)

    hulk_indices = df_train_all.index[df_train_all["norm_label"] == "DOS-HULK"].tolist()
    n_hulk = len(hulk_indices)
    n_hulk_ho = int(math.floor(0.20 * n_hulk))
    hulk_sorted = df_train_all.loc[hulk_indices].sort_values("dt").index.tolist()
    hulk_ho_idx = hulk_sorted[-n_hulk_ho:]
    hulk_train_idx = hulk_sorted[:-n_hulk_ho]
    print(f"  Holdout DoS Hulk: {n_hulk_ho} / {n_hulk}", flush=True)
    holdout_indices.extend(hulk_ho_idx)

    # Save holdout.parquet
    df_holdout = df_train_all.loc[holdout_indices].copy()
    df_holdout["class_id"] = [label_to_id.get(lbl, -1) for lbl in df_holdout["norm_label"]]
    df_holdout.to_parquet("data/processed/holdout.parquet", index=False)
    print(f"Saved holdout.parquet ({len(df_holdout):,} flows)", flush=True)
    del df_holdout
    gc.collect()

    # Fast vectorized filter for Primary train
    holdout_set = set(holdout_indices)
    print("Filtering primary train rows...", flush=True)
    is_supported = df_train_all["norm_label"].isin(["BENIGN"] + supported_campaigns)
    is_not_holdout = ~df_train_all.index.isin(holdout_set)
    df_train_primary = df_train_all[is_supported & is_not_holdout].copy()
    print(f"Primary train flows: {len(df_train_primary):,} (expected 1,062,665)", flush=True)
    assert len(df_train_primary) == 1062665

    # Save train_primary.parquet
    df_train_primary["class_id"] = [label_to_id[lbl] for lbl in df_train_primary["norm_label"]]
    df_train_primary.to_parquet("data/processed/train_primary.parquet", index=False)
    print("Saved train_primary.parquet", flush=True)

    # Arm A7-H: Primary + Hulk train
    print("Building Arm A7-H training set...", flush=True)
    df_train_a7h = pd.concat([df_train_primary, df_train_all.loc[hulk_train_idx]], ignore_index=True)
    df_train_a7h["class_id"] = [label_to_id_a7h[lbl] for lbl in df_train_a7h["norm_label"]]
    df_train_a7h.to_parquet("data/processed/train_a7h.parquet", index=False)
    print(f"Saved train_a7h.parquet ({len(df_train_a7h):,} flows)", flush=True)
    del df_train_a7h, df_train_primary, df_train_all
    gc.collect()

    # Metadata echo
    meta = {
        "timestamp_utc": datetime.utcnow().isoformat(),
        "num_primary_features": len(feature_cols),
        "feature_cols": feature_cols,
        "imputation_medians": {
            "Flow Bytes/s": float(train_bytes_median),
            "Flow Packets/s": float(train_packets_median)
        },
        "primary_classes": label_to_id,
        "a7h_classes": label_to_id_a7h
    }
    with open("data/processed/partition_metadata.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    print(f"=== Partition store build successfully completed in {time.time()-t0:.2f}s ===", flush=True)

if __name__ == "__main__":
    build_phase_b_data()
