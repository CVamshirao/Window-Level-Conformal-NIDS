import itertools

attacks = {
    'DDOS_attack-HOIC': 85797,
    'FTP-BruteForce': 32136,
    'DDoS_attacks-LOIC-HTTP': 24232,
    'SSH-Bruteforce': 15544,
    'DoS_attacks-SlowHTTPTest': 8772,
    'DoS_attacks-Hulk': 8389,
    'DoS_attacks-GoldenEye': 5211,
    'DoS_attacks-Slowloris': 2976,
    'DDOS_attack-LOIC-UDP': 299,
    'Brute_Force_-Web': 72,
    'Brute_Force_-XSS': 35,
    'SQL_Injection': 20
}

target = 8209
print(f"Target: {target}")

# Check differences between sums of classes
all_subsets = []
for r in range(1, len(attacks) + 1):
    for combo in itertools.combinations(attacks.items(), r):
        s = sum(v for k, v in combo)
        if s == target or abs(s - target) < 100:
            print(f"Subset sum {s}: {[k for k, v in combo]}")

# Also check 183483 - 175274
# What about Hulk (8389) - something (180)?
# What about SlowHTTPTest (8772) - something?
# What about GoldenEye (5211) + Slowloris (2976) = 8187 (diff 22)?
print(f"GoldenEye (5211) + Slowloris (2976) = {5211 + 2976} (diff from 8209 is {target - (5211 + 2976)})")
print(f"GoldenEye (5211) + Slowloris (2976) + SQL_Inj (20) = {5211 + 2976 + 20} (diff {target - 8207})")

# Let's search previous transcripts or files for "175,274" or "175274" or "8,209" or "8209"!

