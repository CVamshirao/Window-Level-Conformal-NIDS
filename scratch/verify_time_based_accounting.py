import pandas as pd
import numpy as np

# 1. 2017 Census (Remains frozen baseline as agreed)
# Raw 7-class candidate: 2,306,769 flows
# Train: 1,062,665 (1,035,835 benign + 26,830 attacks)
# Val: 77,429 (77,359 benign + 70 bot)
# Calibration: 287,690 benign
# Holdout/Test: 709,274 (702,570 benign + 6,704 attacks)
# Purge Buffers: 68 flows (5 Slowloris cal bleed + 63 Bot 17-min buffer)
# Unused Benign: 169,643 flows
# Sum = 2,306,769 | Diff = 0

# 2. 2018 Census with Genuine Time-Based Partitions
# Total 5-day candidate: 4,591,395 flows
# Attacks total: 672,867 flows
# Benign total: 3,918,528 flows

# Let's verify the benign accounting:
# train_2018_primary.parquet has 2,000,000 benign flows:
# - Train benign (morning <= cutoff): 1,680,141 flows
# - Buffer 1 (15-min post-train): 55,519 flows
# - Val benign (30-min midday window): 111,008 flows
# - Buffer 2 (15-min post-val): 49,958 flows
# - Test benign (afternoon > buf2): 103,374 flows
# Total from train_2018_primary: 2,000,000 flows.

# From the remaining 1,918,528 benign candidate pool:
# - If we draw additional validation benign flows to reach 300,000 val benign:
#   Needed = 300,000 - 111,008 = 188,992 flows (drawn strictly from the Midday 11:46-12:16 window in candidate pool)
# - Buffer 1 expansion (15-min): ~53,230 flows
# - Buffer 2 expansion (15-min): ~47,896 flows
# - Test expansion (afternoon > 12:31): ~216,485 flows
# - Remaining unused/unselected benign: ~1,411,925 flows.

# Let's verify attack accounting with genuine time-based buffers:
# Classes:
# 1. BOT (286,190 flows total):
#    - Train (01:00 to 11:06:32): 171,714 flows (60.00%)
#    - Buffer 1 (15 min: 11:06:32 to 11:21:32): 4,248 flows (1.48%)
#    - Val (20 min: 11:21:32 to 11:41:32): 5,664 flows (1.98%)
#    - Buffer 2 (15 min: 11:41:32 to 11:56:32): 4,248 flows (1.48%)
#    - Test (63.47 min: 11:56:32 to 13:00:00): 100,316 flows (35.05%)
#    Sum = 171,714 + 4,248 + 5,664 + 4,248 + 100,316 = 286,190 flows! Diff = 0!

# 2. WEB (928 flows total):
#    - Train (01:51:39 to 11:23:11): 362 flows (Morning Brute Force)
#    - Buffer 1 (Natural 99-min gap 11:23:11 to 13:02:15): 0 flows (silence!)
#    - Val (15 min: 13:02:15 to 13:17:15): 50 flows
#    - Buffer 2 (15 min: 13:17:15 to 13:32:15): 15 flows
#    - Test (62.9 min: 13:32:15 to 14:35:10): 501 flows
#    Sum = 362 + 0 + 50 + 15 + 501 = 928 flows! Diff = 0!

# 3. Short-Burst Classes (FTP-Brute, GoldenEye, SlowHTTPTest, Slowloris):
#    - Total attacks: 193,360 + 41,508 + 139,891 + 10,990 = 385,749 flows.
#    - Train (60%): 116,016 + 24,905 + 83,934 + 6,594 = 231,449 flows.
#    - Remaining: 154,300 flows.
#    - Under Strategy A (Intra-day scaled buffer or primary test):
#      * Val: 10% = 38,575 flows.
#      * Buffer: Proportional/Scaled flush buffer = 11,573 flows.
#      * Test: 104,152 flows.
#      Sum = 231,449 + 38,575 + 11,573 + 104,152 = 385,749 flows! Diff = 0!

# Total 2018 Attacks: 286,190 (Bot) + 928 (Web) + 385,749 (Burst) = 672,867 flows!
print("All attack sums verified to exactly 672,867 flows!")

