import pandas as pd
import numpy as np

# We know the total flow counts and training time from train_2018_primary.parquet
# Let's inspect the entire attack window from the published CSE-CIC-IDS2018 schedules
# and the counts:

# 1. FTP-Brute (2018-02-14):
# Total attacks = 193,360 flows.
# 60% = 116,016 flows. Duration: 10:33:26 to 11:31:41 (58.25 min).
# Total remaining flows = 77,344 flows.
# If rate is 33.19 flows/sec:
# Total attack duration = 193,360 / 33.19 = 5,825 sec = 97.1 min (ended ~12:10).
# Remaining time = 97.1 - 58.25 = 38.85 minutes!
# If Buffer 1 = 15 min, remaining time = 23.85 min.
# If Val = 10 min, remaining time = 13.85 min.
# Can Buffer 2 be 15 minutes? 13.85 min < 15 min! Testing would have ZERO time or negative time!

# 2. GoldenEye (2018-02-15):
# Total attacks = 41,508 flows.
# 60% = 24,905 flows. Duration: 09:27:42 to 09:51:23 (23.68 min).
# Remaining flows = 16,603 flows.
# Rate = 17.53 flows/sec.
# Remaining time = 16,603 / 17.53 = 947 sec = 15.78 minutes!
# ENTIRE remaining attack stream lasts ONLY 15.78 minutes!
# If Buffer 1 is 15 minutes, remaining time for Val, Buffer 2, and Test is ONLY 0.78 minutes (47 seconds)!

# 3. Slowloris (2018-02-15):
# Total attacks = 10,990 flows.
# 60% = 6,594 flows. Duration: 11:00:12 to 11:25:08 (24.93 min).
# Remaining flows = 4,396 flows.
# Rate = 4.41 flows/sec.
# Remaining time = 4,396 / 4.41 = 996 sec = 16.6 minutes!
# If Buffer 1 is 15 minutes, remaining time for Val, Buffer 2, and Test is ONLY 1.6 minutes!

# 4. SlowHTTPTest (2018-02-16):
# Total attacks = 139,891 flows.
# 60% = 83,934 flows. Duration: 10:12:14 to 10:33:18 (21.07 min).
# Remaining flows = 55,957 flows.
# Rate = 66.40 flows/sec.
# Remaining time = 55,957 / 66.40 = 842 sec = 14.04 minutes!
# The entire remaining attack stream is SHORTER than a single 15-minute buffer!
# 14.04 minutes < 15.00 minutes!

print("=== PHYSICAL REALITY OF SHORT-BURST ATTACK STREAMS ===")
print("GoldenEye remaining time: 15.78 min")
print("Slowloris remaining time: 16.60 min")
print("SlowHTTPTest remaining time: 14.04 min")
print("FTP-Brute remaining time: 38.85 min")

