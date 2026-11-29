table_data = [
    # Attack, Total, Train, Val, Cal, Test
    ("FTP-BruteForce", 16, 8, 1, 1, 6),
    ("SSH-Bruteforce", 14, 7, 1, 1, 5),
    ("DoS_attacks-GoldenEye", 12, 6, 1, 1, 4),
    ("DoS_attacks-Slowloris", 10, 4, 1, 1, 4),
    ("DoS_attacks-SlowHTTPTest", 11, 5, 1, 1, 4),
    ("DoS_attacks-Hulk", 18, 8, 2, 1, 7),
    ("DDoS_attacks-LOIC—HTTP", 15, 7, 1, 1, 6),
]

print(f"{'Attack Category':<28} | {'Total':<6} | {'Train':<6} | {'Val':<6} | {'Cal':<6} | {'Test':<6} | {'Check'}")
print("-" * 75)
for name, tot, tr, val, cal, tst in table_data:
    chk = "OK" if (tr + val + cal + tst == tot) else "FAIL"
    print(f"{name:<28} | {tot:<6} | {tr:<6} | {val:<6} | {cal:<6} | {tst:<6} | {chk}")

tot_all = sum(x[1] for x in table_data)
tr_all = sum(x[2] for x in table_data)
val_all = sum(x[3] for x in table_data)
cal_all = sum(x[4] for x in table_data)
tst_all = sum(x[5] for x in table_data)
print("-" * 75)
print(f"{'TOTAL ATTACK INSTANCES':<28} | {tot_all:<6} | {tr_all:<6} | {val_all:<6} | {cal_all:<6} | {tst_all:<6} | OK")

