import urllib.request
import struct
import zlib
import io
import pyarrow.parquet as pq
import pandas as pd
import numpy as np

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

def probe_partition(p_num):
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
    
    is_bot = (df["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df["IPV4_DST_ADDR"].str.startswith("192.168.100."))
    is_cse = (df["year"] == 2018) & ((df["IPV4_SRC_ADDR"].str.startswith("172.31.")) | (df["IPV4_DST_ADDR"].str.startswith("172.31.")) | (df["IPV4_SRC_ADDR"].str.startswith("18.")) | (df["IPV4_DST_ADDR"].str.startswith("18.")))
    is_nb15 = (df["year"] == 2015) | (df["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df["IPV4_SRC_ADDR"].str.startswith("59.166."))
    is_ton = (df["year"] == 2019) | (df["IPV4_SRC_ADDR"].str.startswith("192.168.1."))
    
    conds = [is_bot, is_cse, is_nb15, is_ton]
    choices = ["BoT-IoT", "CSE-CIC-IDS2018", "UNSW-NB15", "ToN-IoT"]
    df["const"] = np.select(conds, choices, default="OTHER")
    counts = df["const"].value_counts().to_dict()
    attacks = list(df["Attack"].unique())[:5]
    print(f"Part {p_num:>2} ({len(df):,} rows): {counts} | Attacks: {attacks}")
    return counts

if __name__ == "__main__":
    print("--- Scanning Region 1 (Partitions 11 to 19) ---")
    for p in range(11, 20):
        probe_partition(p)
    
    print("\n--- Scanning Region 2 (Partitions 56 to 65) ---")
    for p in range(56, 66):
        probe_partition(p)

