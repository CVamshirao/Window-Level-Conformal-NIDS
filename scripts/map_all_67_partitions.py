import urllib.request
import struct
import zlib
import io
import concurrent.futures
import pyarrow.parquet as pq
import pandas as pd
import numpy as np
import json

ZIP_URL = "https://data.mendeley.com/public-files/datasets/nv729tbdgz/files/2e5f4f53-1e01-4f5c-9407-6cd8c714bfae/file_downloaded"
file_size = 2608415457
cd_size = 8332
cd_offset = 2608407103

req = urllib.request.Request(ZIP_URL, headers={"User-Agent": "Mozilla/5.0", "Range": f"bytes={cd_offset}-{cd_offset + cd_size - 1}"})
with urllib.request.urlopen(req) as resp:
    cd_data = resp.read()

pos = 0
entries = {}
while pos < len(cd_data):
    if cd_data[pos:pos+4] != b"PK\x01\x02":
        break
    header = cd_data[pos:pos+46]
    sig, v_made, v_needed, flags, comp_method, mod_time, mod_date, crc32, comp_size, uncomp_size, fn_len, extra_len, comment_len, disk_start, int_attr, ext_attr, local_hdr_offset = struct.unpack("<IHHHHHHIIIHHHHHII", header)
    fn = cd_data[pos+46:pos+46+fn_len].decode("utf-8", errors="ignore")
    if fn.endswith(".parquet"):
        p_num = int(fn.split("_part_")[1].split(".parquet")[0])
        entries[p_num] = {
            "filename": fn,
            "local_hdr_offset": local_hdr_offset,
            "comp_size": comp_size,
            "uncomp_size": uncomp_size,
            "crc32": crc32
        }
    pos += 46 + fn_len + extra_len + comment_len

def analyze_partition(p_num):
    info = entries[p_num]
    req_hdr = urllib.request.Request(ZIP_URL, headers={"User-Agent": "Mozilla/5.0", "Range": f"bytes={info['local_hdr_offset']}-{info['local_hdr_offset'] + 128}"})
    with urllib.request.urlopen(req_hdr) as resp:
        hdr = resp.read()
    sig, v, fl, m, mt, md, crc, cs, us, fn_len, ex_len = struct.unpack("<IHHHHHIIIHH", hdr[:30])
    data_start = info["local_hdr_offset"] + 30 + fn_len + ex_len
    data_end = data_start + info["comp_size"] - 1
    
    req_data = urllib.request.Request(ZIP_URL, headers={"User-Agent": "Mozilla/5.0", "Range": f"bytes={data_start}-{data_end}"})
    dec = zlib.decompressobj(-zlib.MAX_WBITS)
    buf = io.BytesIO()
    with urllib.request.urlopen(req_data) as resp:
        while chunk := resp.read(1024 * 1024):
            u = dec.decompress(chunk)
            if u: buf.write(u)
        u = dec.flush()
        if u: buf.write(u)
    
    buf.seek(0)
    t = pq.read_table(buf, columns=["FLOW_START_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Attack", "Label"])
    df = t.to_pandas()
    df["year"] = pd.to_datetime(df["FLOW_START_MILLISECONDS"], unit="ms").dt.year
    
    # Accurate classification
    is_bot = (df["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df["IPV4_DST_ADDR"].str.startswith("192.168.100."))
    is_ton = (df["year"] == 2019) | (df["IPV4_SRC_ADDR"].str.startswith("192.168.1."))
    is_nb15 = (df["year"] == 2015) | (df["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df["IPV4_SRC_ADDR"].str.startswith("59.166.")) | (df["IPV4_SRC_ADDR"].str.startswith("149.171.126."))
    is_cse = (df["year"] == 2018) & ~is_bot & ~is_ton & ~is_nb15
    
    total = len(df)
    n_cse = int(is_cse.sum())
    n_bot = int(is_bot.sum())
    n_ton = int(is_ton.sum())
    n_nb15 = int(is_nb15.sum())
    
    res = {
        "partition": p_num,
        "total_rows": total,
        "cse_rows": n_cse,
        "cse_pct": round(n_cse / total * 100, 2),
        "bot_rows": n_bot,
        "ton_rows": n_ton,
        "nb15_rows": n_nb15,
        "is_pure_cse": bool(n_cse == total),
        "attacks": list(df["Attack"].value_counts().head(5).to_dict().keys())
    }
    return res

if __name__ == "__main__":
    print(f"Starting parallel scan of all 67 partitions with ThreadPoolExecutor...")
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        future_to_p = {executor.submit(analyze_partition, p): p for p in range(67)}
        for future in concurrent.futures.as_completed(future_to_p):
            p = future_to_p[future]
            try:
                res = future.result()
                results[p] = res
                print(f"Done part {p:>2}: CSE = {res['cse_pct']:>6.2f}% ({res['cse_rows']:,}/{res['total_rows']:,}) | Attacks: {res['attacks'][:3]}")
            except Exception as e:
                print(f"Error on part {p}: {e}")
    
    # Save full map
    with open("deliverables/bigflow_cohort_design/colab_empirical_audit/all_67_partitions_map.json", "w") as f:
        json.dump([results[i] for i in range(67) if i in results], f, indent=2)
    
    # Analyze pure runs
    sorted_res = [results[i] for i in range(67) if i in results]
    pure_cse = [r["partition"] for r in sorted_res if r["cse_pct"] >= 99.0]
    print("\nPartitions with >= 99% CSE-CIC-IDS2018:", pure_cse)
    
    pure_ton = [r["partition"] for r in sorted_res if r["ton_rows"] / r["total_rows"] >= 0.99]
    print("Partitions with >= 99% ToN-IoT:", pure_ton)
    
    pure_bot = [r["partition"] for r in sorted_res if r["bot_rows"] / r["total_rows"] >= 0.99]
    print("Partitions with >= 99% BoT-IoT:", pure_bot)

