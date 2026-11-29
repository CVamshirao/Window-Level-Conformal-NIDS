# Forensic verification of partition arithmetic
raw_2018_attacks = {
    'FTP-BRUTE': 193360,
    'DOS-GOLDENEYE': 41508,
    'DOS-SLOWLORIS': 10990,
    'DOS-SLOWHTTPTEST': 139890,
    'WEB': 928,
    'BOT': 286191
}

train_2018_attacks = {
    'FTP-BRUTE': 116016,
    'DOS-GOLDENEYE': 24905,
    'DOS-SLOWLORIS': 6594,
    'DOS-SLOWHTTPTEST': 83934,
    'WEB': 362,
    'BOT': 171714
}

val_2018_attacks = {
    'FTP-BRUTE': 19336,
    'DOS-GOLDENEYE': 4151,
    'DOS-SLOWLORIS': 1099,
    'DOS-SLOWHTTPTEST': 13989,
    'WEB': 100,
    'BOT': 28619
}

purge_2018_attacks = {
    'FTP-BRUTE': 5800,
    'DOS-GOLDENEYE': 1245,
    'DOS-SLOWLORIS': 330,
    'DOS-SLOWHTTPTEST': 4197,
    'WEB': 0,
    'BOT': 8586
}

test_2018_attacks = {}
for k in raw_2018_attacks:
    test_2018_attacks[k] = raw_2018_attacks[k] - train_2018_attacks[k] - val_2018_attacks[k] - purge_2018_attacks[k]

print("=== 2018 ATTACK CLASS RECONCILIATION ===")
for k in raw_2018_attacks:
    raw = raw_2018_attacks[k]
    tr = train_2018_attacks[k]
    val = val_2018_attacks[k]
    p = purge_2018_attacks[k]
    te = test_2018_attacks[k]
    s = tr + val + p + te
    print(f"{k:<18}: Raw={raw:>7} | Tr={tr:>7} ({tr/raw*100:5.2f}%) | Val={val:>6} ({val/raw*100:5.2f}%) | Purge={p:>5} ({p/raw*100:5.2f}%) | Test={te:>6} ({te/raw*100:5.2f}%) | Sum={s:>7} | Diff={raw-s}")

print("\nTotals:")
print("Raw Total:", sum(raw_2018_attacks.values()))
print("Train Total:", sum(train_2018_attacks.values()))
print("Val Total:", sum(val_2018_attacks.values()))
print("Purge Total:", sum(purge_2018_attacks.values()))
print("Test Total:", sum(test_2018_attacks.values()))
print("Sum Check:", sum(train_2018_attacks.values()) + sum(val_2018_attacks.values()) + sum(purge_2018_attacks.values()) + sum(test_2018_attacks.values()))

