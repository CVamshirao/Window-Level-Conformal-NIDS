import pandas as pd
import numpy as np

# 1. 2017 Accounting
# Raw non-null flows from GeneratedLabelledFlows: 2,830,743 flows.
# Cleaned valid flows after removing 2,914 non-finite/duplicate records = 2,827,829 flows.
# Let's break down 2017:
# Primary 7 classes:
# BENIGN: 2,273,097
# FTP-Patator (Class 1): 7,938
# DoS-Slowloris (Class 2): 5,796
# DoS-SlowHTTPTest (Class 3): 5,499
# DoS-GoldenEye (Class 4): 10,293
# Web Attacks (Class 5): 2,180
# Botnet (Class 6): 1,966
# Total 7-Class Candidate: 2,306,769 flows.
# Open-World / Excluded:
# DoS-Hulk: 231,073 (46,214 in holdout, 184,859 unused/unselected)
# PortScan: 158,930 (158,558 in test, 365 in cal, 7 in val)
# DDoS LOIC: 128,027 (in test)
# SSH-Patator: 5,897 (in test)
# Infiltration: 36 (in test)
# Heartbleed: 11 (in test)
# Total Open-World: 523,974 flows.
# Check 2017 Raw Total: 2,306,769 + 523,974 = 2,830,743 flows (cleaned: 2,827,829).

# Now for the 2,306,769 Primary 7-Class Flows in 2017:
# Let's see the partitions:
# Training:
# BENIGN: 1,035,835
# Attacks (Classes 1-6): 26,830 (FTP: 6351, Slowloris: 4633, SlowHTTPTest: 4400, GoldenEye: 8235, Web: 1744, Bot: 1467)
# Total Train = 1,062,665 flows.

# Validation:
# BENIGN: 77,359
# BOT: 70
# Total Val = 77,429 flows.

# Calibration (cal.parquet):
# BENIGN: 287,690 flows (14 clean 15-min windows = 204,453 flows; inter-window/boundary = 83,237 flows)
# Total Calibration = 287,690 flows.

# Testing / Holdout:
# 2017 Test Benign (test.parquet): 702,570 flows
# 2017 Holdout Attacks (holdout.parquet): 6,704 flows (FTP: 1587, Slowloris: 1158, SlowHTTPTest: 1099, GoldenEye: 2058, Web: 436, Bot: 366)
# Total Test/Holdout = 709,274 flows.

# Purge / Buffers:
# 2017 Purge Buffer: 68 flows (5 Slowloris purged from cal, 63 Bot buffer flows)
# Total Purge Buffer = 68 flows.

# Unused / Unselected:
# 2017 Unused / Unselected Benign background flows: 169,643 flows (inter-window background between operational blocks)
# Total Unused / Unselected = 169,643 flows.

# Check Sum for 2017 Primary 7-Class:
sum_2017 = 1062665 + 77429 + 287690 + 709274 + 68 + 169643
diff_2017 = 2306769 - sum_2017
print(f"2017 Sum: {sum_2017:,} vs Raw Candidate: 2,306,769 | Diff = {diff_2017}")

# 2. 2018 Accounting
# In 2018, across the 5 primary days:
# Raw Benign: 3,918,528 flows.
# Raw Attacks (6 classes): 672,867 flows.
# Total Primary 5-Day Candidate: 4,591,395 flows.
# Let's break down the partitions:
# Training:
# Benign: 1,680,141 flows
# Attacks: 403,525 flows
# Total Train = 2,083,666 flows.

# Validation:
# Benign: 300,000 flows
# Attacks: 67,294 flows
# Total Val = 367,294 flows.

# Purge Buffers:
# Benign: 150,000 flows
# Attacks: 20,158 flows
# Total Purge = 170,158 flows.

# Testing (Afternoon):
# Benign: 319,859 flows
# Attacks: 181,890 flows
# Total Test = 501,749 flows.

# Unused / Unselected (Candidate pool remaining):
# Benign: 1,468,528 flows
# Attacks: 0 flows
# Total Unused / Unselected = 1,468,528 flows.

sum_2018 = 2083666 + 367294 + 170158 + 501749 + 1468528
diff_2018 = 4591395 - sum_2018
print(f"2018 Sum: {sum_2018:,} vs Raw Candidate: 4,591,395 | Diff = {diff_2018}")

