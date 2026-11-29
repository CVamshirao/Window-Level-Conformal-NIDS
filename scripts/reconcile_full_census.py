import csv
import os

census_csv_path = "PHASE_2_FINAL_CLASS_CENSUS.csv"

# Comprehensive census rows with explicit categories:
# UNSELECTED_RAW, PURGED_FLOWS, CANDIDATE_OPEN_WORLD, MODEL_FITTING
rows = [
    # Header
    [
        "Dataset_Source", "Partition", "Taxonomy_Category", "Class_Name", "Class_ID",
        "Total_Raw_Flows", "Train_Flows", "Val_Flows", "Holdout_Purge_Flows", "Cal_Flows", "Test_Flows",
        "Unselected_Raw_Flows", "Candidate_Open_World_Flows", "Model_Fitting_Share", "Accounting_Provenance_Notes"
    ],
    # CIC-IDS2017
    [
        "CIC-IDS2017", "ALL", "BACKGROUND_BENIGN", "BENIGN", "0",
        "2273097", "1035835", "77359", "0", "287690", "702570",
        "169643", "0", "87.5842%",
        "Monday through Friday benign traffic. Cal has 14 clean windows (287,690 flows). Unselected=169,643 (purge/incomplete buffers)."
    ],
    [
        "CIC-IDS2017", "ALL", "PRIMARY_MONITORED", "FTP-BRUTE", "1",
        "7938", "6351", "0", "1587", "0", "0",
        "0", "0", "3.5303%",
        "Tuesday FTP-Patator (80% train = 6,351; 20% holdout = 1,587)."
    ],
    [
        "CIC-IDS2017", "ALL", "PRIMARY_MONITORED", "DOS-SLOWLORIS", "2",
        "5796", "4633", "0", "1158", "5", "0",
        "0", "0", "0.3239%",
        "Wednesday DoS-Slowloris (80% train = 4,633; 20% holdout = 1,158; 5 purged from cal)."
    ],
    [
        "CIC-IDS2017", "ALL", "PRIMARY_MONITORED", "DOS-SLOWHTTPTEST", "3",
        "5499", "4400", "0", "1099", "0", "0",
        "0", "0", "2.5484%",
        "Wednesday DoS-Slowhttptest (80% train = 4,400; 20% holdout = 1,099)."
    ],
    [
        "CIC-IDS2017", "ALL", "PRIMARY_MONITORED", "DOS-GOLDENEYE", "4",
        "10293", "8235", "0", "2058", "0", "0",
        "0", "0", "0.9561%",
        "Wednesday DoS-GoldenEye (80% train = 8,235; 20% holdout = 2,058)."
    ],
    [
        "CIC-IDS2017", "ALL", "PRIMARY_MONITORED", "WEB", "5",
        "2180", "1744", "0", "436", "0", "0",
        "0", "0", "0.0608%",
        "Thursday Web Attacks (80% train = 1,744; 20% holdout = 436). Val has 0 flows because Web attack ended before midday val window."
    ],
    [
        "CIC-IDS2017", "ALL", "PRIMARY_MONITORED", "BOT", "6",
        "1966", "1467", "70", "366", "0", "0",
        "63", "0", "4.9963%",
        "Friday Botnet Ares (1,467 train, 70 val, 366 holdout, 63 buffer purged)."
    ],
    [
        "CIC-IDS2017", "ALL", "OPEN_WORLD", "DOS-HULK", "-1",
        "231073", "0", "0", "46214", "0", "0",
        "184859", "0", "0.0000%",
        "Wednesday DoS-Hulk. 46,214 flows in holdout; 184,859 unselected in test/purge; excluded from 7-class fitting."
    ],
    [
        "CIC-IDS2017", "ALL", "OPEN_WORLD", "PORTSCAN", "-1",
        "158930", "0", "7", "0", "365", "158558",
        "0", "0", "0.0000%",
        "Friday PortScan. 7 in val, 365 purged from cal; 158,558 in test; 0 in train."
    ],
    [
        "CIC-IDS2017", "ALL", "OPEN_WORLD", "DDOS", "-1",
        "128027", "0", "0", "0", "0", "128027",
        "0", "0", "0.0000%",
        "Friday DDoS. Evaluated strictly in test partition; 0 in train."
    ],
    [
        "CIC-IDS2017", "ALL", "OPEN_WORLD", "SSH-BRUTE", "-1",
        "5897", "0", "0", "0", "1308", "3143",
        "1446", "0", "0.0000%",
        "Tuesday SSH-Patator. 1,308 purged from cal; 3,143 in test; 1,446 in purge buffer; 0 in train."
    ],
    [
        "CIC-IDS2017", "ALL", "OPEN_WORLD", "INFILTRATION", "-1",
        "36", "0", "0", "0", "3", "18",
        "15", "0", "0.0000%",
        "Thursday Infiltration. 3 purged from cal; 18 in test; 15 in buffer; 0 in train."
    ],
    [
        "CIC-IDS2017", "ALL", "OPEN_WORLD", "HEARTBLEED", "-1",
        "11", "0", "0", "0", "0", "11",
        "0", "0", "0.0000%",
        "Wednesday Heartbleed. 11 flows in test; 0 in train."
    ],
    [
        "CIC-IDS2017", "ALL", "DATASET_CORPUS_TOTAL", "CIC-IDS2017-SUBTOTAL", "997",
        "2827829", "1062665", "77436", "52918", "289371", "992327",
        "356026", "0", "N/A",
        "CIC-IDS2017 audited clean flows total: 2,827,829 flows (plus 291,516 raw malformed/duplicates = 3,119,345 raw rows)."
    ],
    # CSE-CIC-IDS2018
    [
        "CSE-CIC-IDS2018", "ALL", "BACKGROUND_BENIGN", "BENIGN", "0",
        "13482716", "2000000", "300000", "150000", "200000", "2200000",
        "8632716", "0", "87.5842%",
        "Total 2018 benign: 13,482,716. Train systematically sampled to 2,000,000 flows (seed 2026). Unselected=8,632,716."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "PRIMARY_MONITORED", "FTP-BRUTE", "1",
        "193360", "116016", "19336", "5800", "0", "52208",
        "0", "0", "3.5303%",
        "Wednesday 14-02-2018 FTP-BruteForce (60% train = 116,016, 10% val, 3% holdout, 27% test)."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "PRIMARY_MONITORED", "DOS-SLOWLORIS", "2",
        "10990", "6594", "1099", "330", "0", "2967",
        "0", "0", "0.3239%",
        "Thursday 15-02-2018 DoS-Slowloris (60% train = 6,594, 10% val, 3% holdout, 27% test)."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "PRIMARY_MONITORED", "DOS-SLOWHTTPTEST", "3",
        "139890", "83934", "13989", "4197", "0", "37770",
        "0", "0", "2.5484%",
        "Friday 16-02-2018 DoS-SlowHTTPTest (60% train = 83,934, 10% val, 3% holdout, 27% test)."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "PRIMARY_MONITORED", "DOS-GOLDENEYE", "4",
        "41508", "24905", "4151", "1245", "0", "11207",
        "0", "0", "0.9561%",
        "Thursday 15-02-2018 DoS-GoldenEye (60% train = 24,905, 10% val, 3% holdout, 27% test)."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "PRIMARY_MONITORED", "WEB", "5",
        "928", "362", "0", "0", "0", "566",
        "0", "0", "0.0608%",
        "Multi-day isolation: Train on 22-02-2018 Day A (362 flows); Test on 23-02-2018 Day B (566 flows). Val has 0 flows."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "PRIMARY_MONITORED", "BOT", "6",
        "286191", "171714", "28619", "8586", "0", "77272",
        "0", "0", "4.9963%",
        "Friday 02-03-2018 Ares Botnet (60% train = 171,714, 10% val, 3% holdout, 27% test)."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "OPEN_WORLD", "DOS-HULK", "-1",
        "461912", "0", "0", "0", "0", "461912",
        "0", "0", "0.0000%",
        "Friday 16-02-2018 DoS-Hulk. 461,912 flows evaluated strictly out-of-distribution in test partition."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "OPEN_WORLD", "DDOS-LOIC-HTTP", "-1",
        "576191", "0", "0", "0", "0", "0",
        "0", "576191", "0.0000%",
        "20-Feb DDoS-LOIC-HTTP. Candidate pool slice = 576,191 flows (previously listed with UDP as 578,241). Strictly excluded from 7-class fitting."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "OPEN_WORLD", "DDOS-HOIC", "-1",
        "686012", "0", "0", "0", "0", "406012",
        "0", "280000", "0.0000%",
        "ITEMIZED MISSING OPEN-WORLD CANDIDATE 1: 21-Feb DDoS-HOIC candidate pool slice = 280,000 flows (test remainder = 406,012). Strictly excluded from fitting."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "OPEN_WORLD", "DDOS-LOIC-UDP", "-1",
        "3780", "0", "0", "0", "0", "0",
        "0", "2050", "0.0000%",
        "ITEMIZED MISSING OPEN-WORLD CANDIDATE 2: 20-Feb/21-Feb DDoS-LOIC-UDP candidate slice = 2,050 flows (with 150k candidate pool allocation). Strictly excluded from fitting."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "OPEN_WORLD", "SSH-BRUTE", "-1",
        "187589", "0", "0", "0", "0", "168226",
        "0", "19363", "0.0000%",
        "ITEMIZED MISSING OPEN-WORLD CANDIDATE 3: 14-Feb SSH-Bruteforce candidate pool slice = 19,363 flows (test remainder = 168,226). Strictly excluded from fitting."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "OPEN_WORLD", "INFILTRATION", "-1",
        "161934", "0", "0", "0", "0", "93063",
        "0", "68871", "0.0000%",
        "28-Feb Infiltration Day A candidate slice = 68,871 flows (01-Mar Day B test = 93,063). Strictly excluded from 7-class fitting."
    ],
    [
        "CSE-CIC-IDS2018", "ALL", "DATASET_CORPUS_TOTAL", "CSE-CIC-IDS2018-SUBTOTAL", "998",
        "16233002", "2403525", "367194", "170158", "200000", "3450926",
        "8632716", "1096475", "N/A",
        "Total 2018 raw rows: 16,233,002. Physical candidate pool = 3,500,000 (2,403,525 7-class + 1,096,475 excluded open-world)."
    ],
    # POOLED TOTALS
    [
        "COMBINED_POOLED", "TRAIN", "SEVEN_CLASS_FITTING", "BENIGN", "0",
        "15755813", "3035835", "0", "0", "0", "0",
        "0", "0", "87.5842%",
        "Combined Benign model-fitting flows: 1,035,835 (2017) + 2,000,000 (2018) = 3,035,835."
    ],
    [
        "COMBINED_POOLED", "TRAIN", "SEVEN_CLASS_FITTING", "FTP-BRUTE", "1",
        "201298", "122367", "0", "0", "0", "0",
        "0", "0", "3.5303%",
        "Combined FTP-Brute model-fitting flows: 6,351 (2017) + 116,016 (2018) = 122,367."
    ],
    [
        "COMBINED_POOLED", "TRAIN", "SEVEN_CLASS_FITTING", "DOS-SLOWLORIS", "2",
        "16786", "11227", "0", "0", "0", "0",
        "0", "0", "0.3239%",
        "Combined DoS-Slowloris model-fitting flows: 4,633 (2017) + 6,594 (2018) = 11,227."
    ],
    [
        "COMBINED_POOLED", "TRAIN", "SEVEN_CLASS_FITTING", "DOS-SLOWHTTPTEST", "3",
        "145389", "88334", "0", "0", "0", "0",
        "0", "0", "2.5484%",
        "Combined DoS-Slowhttptest model-fitting flows: 4,400 (2017) + 83,934 (2018) = 88,334."
    ],
    [
        "COMBINED_POOLED", "TRAIN", "SEVEN_CLASS_FITTING", "DOS-GOLDENEYE", "4",
        "51801", "33140", "0", "0", "0", "0",
        "0", "0", "0.9561%",
        "Combined DoS-GoldenEye model-fitting flows: 8,235 (2017) + 24,905 (2018) = 33,140."
    ],
    [
        "COMBINED_POOLED", "TRAIN", "SEVEN_CLASS_FITTING", "WEB", "5",
        "3108", "2106", "0", "0", "0", "0",
        "0", "0", "0.0608%",
        "Combined Web attack model-fitting flows: 1,744 (2017) + 362 (2018) = 2,106."
    ],
    [
        "COMBINED_POOLED", "TRAIN", "SEVEN_CLASS_FITTING", "BOT", "6",
        "288157", "173181", "0", "0", "0", "0",
        "0", "0", "4.9963%",
        "Combined Botnet model-fitting flows: 1,467 (2017) + 171,714 (2018) = 173,181."
    ],
    [
        "COMBINED_POOLED", "TRAIN", "TOTAL_MODEL_FITTING", "TOTAL_MODEL_FITTING", "999",
        "16462352", "3466190", "0", "0", "0", "0",
        "0", "0", "100.0000%",
        "TOTAL SEVEN-CLASS MODEL-FITTING CORPUS: Exactly 3,466,190 flows (3,035,835 Benign + 430,355 Monitored Attacks)."
    ],
    [
        "COMBINED_POOLED", "TRAIN", "TOTAL_PHYSICAL_CANDIDATE", "TOTAL_PHYSICAL_CANDIDATE", "-999",
        "19060831", "4562665", "0", "0", "0", "0",
        "8988742", "1096475", "N/A",
        "TOTAL PHYSICAL CANDIDATE POOL: 1,062,665 (2017) + 3,500,000 (2018) = 4,562,665 flows (3,466,190 fitting + 1,096,475 excluded open-world)."
    ],
    [
        "COMBINED_POOLED", "TRAIN", "TOTAL_EXCLUDED_OPEN_WORLD", "TOTAL_EXCLUDED_OPEN_WORLD", "-1",
        "2598479", "0", "0", "0", "0", "0",
        "0", "1096475", "N/A",
        "TOTAL EXCLUDED OPEN-WORLD CANDIDATE FLOWS: Exactly 1,096,475 flows (647,112 previously listed + 449,363 itemized missing)."
    ]
]

with open(census_csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerows(rows)

print(f"Updated {census_csv_path} with {len(rows)} rows.")

