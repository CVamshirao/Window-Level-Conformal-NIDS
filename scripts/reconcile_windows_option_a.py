import datetime

# 288 canonical windows of 15 minutes each across 72 hours of capture timeline
# Assume start at Day 1 00:00:00 (e.g. 2018-02-14 00:00:00 UTC)
start_dt = datetime.datetime(2018, 2, 14, 0, 0, 0)

windows = []
for idx in range(1, 289):
    w_start = start_dt + datetime.timedelta(minutes=(idx - 1) * 15)
    w_end = w_start + datetime.timedelta(minutes=15)
    windows.append({
        'widx': idx,
        'wid': f"W{idx:03d}",
        'start': w_start,
        'end': w_end,
        'role': 'UNASSIGNED'
    })

# Allocate partitions:
# TRAIN: 144 windows (W001 - W144)
for w in windows[0:144]:
    w['role'] = 'TRAIN'

# PURGE 1: 1 window (W145)
windows[144]['role'] = 'PURGE_1'

# VALIDATION: 28 windows (W146 - W173)
for w in windows[145:173]:
    w['role'] = 'VALIDATION'

# PURGE 2: 1 window (W174)
windows[173]['role'] = 'PURGE_2'

# CALIBRATION: 43 windows (W175 - W217)
for w in windows[174:217]:
    w['role'] = 'CALIBRATION'

# PURGE 3: 1 window (W218)
windows[217]['role'] = 'PURGE_3'

# TEST: 68 windows (W219 - W286)
for w in windows[218:286]:
    w['role'] = 'TEST'

# REMAINING: W287, W288
for w in windows[286:288]:
    w['role'] = 'INCOMPLETE_REMAINDER'

print("Window Allocation Summary:")
from collections import Counter
counts = Counter([w['role'] for w in windows])
for role, count in counts.items():
    print(f"  {role:<22}: {count} windows")

print(f"\nRemaining two windows:")
for w in windows[286:288]:
    print(f"  Window {w['wid']}: {w['start'].strftime('%Y-%m-%d %H:%M:%S')} to {w['end'].strftime('%Y-%m-%d %H:%M:%S')} | Role: {w['role']}")

