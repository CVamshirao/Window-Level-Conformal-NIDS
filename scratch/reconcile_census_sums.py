# Let's inspect the numbers in Table 1 of PHASE3_DATA_SPLIT_AND_CALIBRATION_AUDIT.md:
p3_partitions = {
    'train_p3_subset': 500000,
    'val_p3_subset': 100000,
    'cal_clean_m2': 204453,
    'test_2018_afternoon': 319916,
    'test_benign_2017': 702570,
    'stress_feb20_loic_http': 576191,
    'stress_feb21_hoic_udp': 687742,
    'holdout_hulk_openworld': 46214
}

for name, count in p3_partitions.items():
    print(f"{name:25s}: {count:10,d}")

total_all = sum(p3_partitions.values())
print("-" * 40)
print(f"Total across all 8 rows   : {total_all:10,d}")

# Notice what happens if you sum rows 3 to 8 (excluding train and val):
eval_only = sum(list(p3_partitions.values())[2:])
print(f"Total evaluation partitions: {eval_only:10,d}")

# What if you sum all except holdout_hulk?
print(f"Total without hulk        : {total_all - 46214:10,d}")

# Where did 3,137,086 come from?
# Look at Table 1:
# Total Benign in Table 1: 400,000 + 80,000 + 204,453 + 137,926 + 702,570 = 1,524,949
# Total Attacks in Table 1: 100,000 + 20,000 + 0 + 181,990 + 0 + 576,191 + 687,742 + 46,214 = 1,612,137
# Sum of Benign + Attacks in Table 1:
print(f"Sum of Benign (1,524,949) + Attacks (1,612,137) = {1524949 + 1612137:10,d}")
print(f"Diff with total_all: {total_all - (1524949 + 1612137)}")

