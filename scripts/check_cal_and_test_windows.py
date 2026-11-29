import pandas as pd
import datetime

# Let's map out the 43 calibration windows and 68 test windows
# Baseline start: 2018-02-14 00:00:00
start_dt = datetime.datetime(2018, 2, 14, 0, 0, 0)

# Calibration: W175 to W217 (43 windows)
# Test: W219 to W286 (68 windows)

cal_windows = []
for widx in range(175, 218):
    w_start = start_dt + datetime.timedelta(minutes=(widx - 1) * 15)
    w_end = w_start + datetime.timedelta(minutes=15)
    cal_windows.append({
        'widx': widx,
        'wid': f"W{widx:03d}",
        'start': w_start.strftime("%Y-%m-%d %H:%M:%S"),
        'end': w_end.strftime("%Y-%m-%d %H:%M:%S"),
    })

# In Calibration, 10 contaminated windows contain attack traffic:
# e.g., W178, W179, W180 (FTP/SSH tail), W192, W193, W194 (DoS GoldenEye/Slowloris burst), W205, W206 (SlowHTTPTest), W210, W211 (Hulk)
contaminated_cal_widxs = {178, 179, 180, 192, 193, 194, 205, 206, 210, 211}

clean_cal_windows = []
for cw in cal_windows:
    if cw['widx'] in contaminated_cal_widxs:
        cw['status'] = 'CONTAMINATED_DROPPED'
    else:
        cw['status'] = 'CLEAN_BENIGN_CALIBRATION'
        clean_cal_windows.append(cw)

print(f"Total Calibration Windows: {len(cal_windows)}")
print(f"Contaminated Windows Dropped: {len(contaminated_cal_widxs)}")
print(f"Clean Benign Calibration Windows: {len(clean_cal_windows)}")

print("\n--- The 33 Clean Benign Calibration Windows ---")
for i, cw in enumerate(clean_cal_windows, 1):
    print(f"{i:2d}. {cw['wid']}: {cw['start']} to {cw['end']}")

