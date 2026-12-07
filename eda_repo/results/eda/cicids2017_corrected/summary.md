# EDA summary: cicids2017_corrected

- EDA version: `eda-v3`, seed 42
- Family: cicflowmeter, label column `Label`, benign label `BENIGN`
- Rows: 2,100,814 loaded, 2,100,814 with a valid label, 2,084,929 after cleaning
- Duplicate rows (features + label): 15,885 (removed)
- Conflicting rows (same features, different label): 4 (kept, reported)
- Rows without a valid timestamp: 0
- Model features: 76
- Time parsing: {'method': 'text_inferred_format', 'ampm_fix': 'auto', 'ampm_shifted_rows': 0, 'ampm_applied': False}

## Warnings

- 9,144 '- Attempted' rows, policy: keep.
- Classes with fewer than 50 rows in a split: DoS GoldenEye - Attempted, FTP-Patator - Attempted, Heartbleed, Infiltration, Infiltration - Attempted, SSH-Patator - Attempted, Web Attack - Brute Force, Web Attack - Sql Injection, Web Attack - XSS.

## Data quality

- Columns with inf: Flow Bytes/s, Flow Packets/s
- Columns with NaN: Flow Bytes/s, Flow IAT Mean, Flow IAT Std, Flow IAT Max, Flow IAT Min
- Constant columns: none
- Duplicate columns: Average Packet Size = Packet Length Mean, Fwd Segment Size Avg = Fwd Packet Length Mean, Bwd Segment Size Avg = Bwd Packet Length Mean

## Class distribution

| class | is_attack | count_raw | count | removed | pct | imbalance_vs_largest |
|---|---|---|---|---|---|---|
| BENIGN | 0 | 1,657,693 | 1,641,843 | 15,850 | 78.7481 | 1 |
| PortScan | 1 | 159,151 | 159,144 | 7 | 7.6331 | 10.32 |
| DoS Hulk | 1 | 158,469 | 158,469 | 0 | 7.6007 | 10.36 |
| DDoS | 1 | 95,123 | 95,123 | 0 | 4.5624 | 17.26 |
| DoS GoldenEye | 1 | 7,567 | 7,567 | 0 | 0.3629 | 216.97 |
| DoS slowloris | 1 | 4,001 | 3,974 | 27 | 0.1906 | 413.15 |
| FTP-Patator | 1 | 3,973 | 3,973 | 0 | 0.1906 | 413.25 |
| DoS Slowhttptest - Attempted | 1 | 3,369 | 3,369 | 0 | 0.1616 | 487.34 |
| SSH-Patator | 1 | 2,980 | 2,980 | 0 | 0.1429 | 550.95 |
| DoS Slowhttptest | 1 | 1,742 | 1,742 | 0 | 0.0836 | 942.5 |
| DoS slowloris - Attempted | 1 | 1,731 | 1,731 | 0 | 0.083 | 948.49 |
| Bot - Attempted | 1 | 1,470 | 1,469 | 1 | 0.0705 | 1,117.66 |
| Web Attack - Brute Force - Attempted | 1 | 1,214 | 1,214 | 0 | 0.0582 | 1,352.42 |
| Bot | 1 | 738 | 738 | 0 | 0.0354 | 2,224.72 |
| Web Attack - XSS - Attempted | 1 | 652 | 652 | 0 | 0.0313 | 2,518.16 |
| DoS Hulk - Attempted | 1 | 593 | 593 | 0 | 0.0284 | 2,768.71 |
| Web Attack - Brute Force | 1 | 151 | 151 | 0 | 0.0072 | 10,873.13 |
| DoS GoldenEye - Attempted | 1 | 80 | 80 | 0 | 0.0038 | 20,523.04 |
| Infiltration | 1 | 32 | 32 | 0 | 0.0015 | 51,307.59 |
| Web Attack - XSS | 1 | 27 | 27 | 0 | 0.0013 | 60,809 |
| Infiltration - Attempted | 1 | 16 | 16 | 0 | 0.0008 | 102,615.19 |
| Web Attack - Sql Injection | 1 | 12 | 12 | 0 | 0.0006 | 136,820.25 |
| Heartbleed | 1 | 11 | 11 | 0 | 0.0005 | 149,258.45 |
| FTP-Patator - Attempted | 1 | 11 | 11 | 0 | 0.0005 | 149,258.45 |
| SSH-Patator - Attempted | 1 | 8 | 8 | 0 | 0.0004 | 205,230.38 |

Binary (clean): {'benign': 1641843, 'attack': 443086, 'attack_pct': 21.2519}

## Split

Split info: {'method': 'episode', 'episode_gap_min': 30, 'buffer_min': 5, 'test_benign_share_target': 0.15, 'single_episode_policy': 'within', 'episodes': 28, 'attack_segments': 8, 'segments': 23, 'test_segments': 5, 'degenerate': False, 'benign_test_share': 0.176, 'heldout_rows': 447784, 'within_test_rows': 39783, 'heldout_attack_rows': 158799, 'heldout_benign_rows': 288985}

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BENIGN | 1,641,843 | 1,088,658 | 221,023 | 288,985 | 0 | 43,177 | 23 | 23 | 5 | segments | 1 | 1 |
| Bot | 738 | 516 | 110 | 0 | 106 | 6 | 1 | 1 | 1 | within_episode | 1 | 0 |
| Bot - Attempted | 1,469 | 1,028 | 220 | 0 | 207 | 14 | 1 | 1 | 1 | within_episode | 1 | 0 |
| DDoS | 95,123 | 66,586 | 14,268 | 0 | 13,319 | 950 | 1 | 1 | 1 | within_episode | 1 | 0 |
| DoS GoldenEye | 7,567 | 5,296 | 1,135 | 0 | 1,062 | 74 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS GoldenEye - Attempted | 80 | 58 | 8 | 0 | 8 | 6 | 1 | 1 | 0 | within_episode_blocks | 0 | 0 |
| DoS Hulk | 158,469 | 110,928 | 23,770 | 0 | 22,187 | 1,584 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS Hulk - Attempted | 593 | 415 | 88 | 0 | 86 | 4 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS Slowhttptest | 1,742 | 1,219 | 261 | 0 | 246 | 16 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS Slowhttptest - Attempted | 3,369 | 2,358 | 505 | 0 | 474 | 32 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS slowloris | 3,974 | 2,781 | 596 | 0 | 559 | 38 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS slowloris - Attempted | 1,731 | 1,211 | 259 | 0 | 245 | 16 | 2 | 1 | 0 | within_episode | 1 | 0 |
| FTP-Patator | 3,973 | 2,781 | 595 | 0 | 559 | 38 | 1 | 1 | 0 | within_episode | 1 | 0 |
| FTP-Patator - Attempted | 11 | 3 | 2 | 0 | 2 | 4 | 1 | 0 | 0 | within_episode_blocks | 0 | 0 |
| Heartbleed | 11 | 3 | 2 | 0 | 2 | 4 | 2 | 0 | 0 | within_episode_blocks | 0 | 0 |
| Infiltration | 32 | 10 | 5 | 0 | 9 | 8 | 3 | 0 | 1 | within_episode_blocks | 0 | 0 |
| Infiltration - Attempted | 16 | 5 | 4 | 0 | 3 | 4 | 1 | 0 | 0 | within_episode_blocks | 0 | 0 |
| PortScan | 159,144 | 283 | 61 | 158,799 | 0 | 1 | 3 | 2 | 2 | heldout_segments+within_val | 1 | 1 |
| SSH-Patator | 2,980 | 2,086 | 447 | 0 | 419 | 28 | 2 | 1 | 0 | within_episode | 1 | 0 |
| SSH-Patator - Attempted | 8 | 2 | 1 | 0 | 1 | 4 | 1 | 0 | 0 | within_episode_blocks | 0 | 0 |
| Web Attack - Brute Force | 151 | 105 | 18 | 0 | 16 | 12 | 1 | 1 | 0 | within_episode_blocks | 0 | 0 |
| Web Attack - Brute Force - Attempted | 1,214 | 849 | 182 | 0 | 171 | 12 | 1 | 1 | 0 | within_episode | 1 | 0 |
| Web Attack - Sql Injection | 12 | 3 | 3 | 0 | 2 | 4 | 1 | 0 | 0 | within_episode_blocks | 0 | 0 |
| Web Attack - XSS | 27 | 8 | 8 | 0 | 7 | 4 | 1 | 0 | 0 | within_episode_blocks | 0 | 0 |
| Web Attack - XSS - Attempted | 652 | 456 | 97 | 0 | 93 | 6 | 1 | 1 | 0 | within_episode | 1 | 0 |

Time ranges: {'train': ['2017-07-03 13:55:58', '2017-07-07 21:10:22'], 'val': ['2017-07-04 14:24:34', '2017-07-07 21:13:23'], 'test': ['2017-07-04 14:24:34', '2017-07-07 22:02:40']}

**Classes with too few rows in a split:** DoS GoldenEye - Attempted, FTP-Patator - Attempted, Heartbleed, Infiltration, Infiltration - Attempted, SSH-Patator - Attempted, Web Attack - Brute Force, Web Attack - Sql Injection, Web Attack - XSS

## Identifier and leakage columns

- Dropped: Dst IP, Flow ID, Src IP, Timestamp
- Redundant (constant or duplicate): Average Packet Size, Bwd Segment Size Avg, Fwd Segment Size Avg
- Port columns kept as shortcut candidates: Src Port, Dst Port
- Review manually: none

## Shortcut candidates (train, single-feature AUROC)

| feature | score | auroc | auroc_tree | direction | is_port | suspicious |
|---|---|---|---|---|---|---|
| Bwd Packet Length Max | 0.9881 | 0.9273 | 0.9881 | + | 0 | 1 |
| Bwd Packet Length Mean | 0.986 | 0.9205 | 0.986 | + | 0 | 1 |
| Packet Length Max | 0.9847 | 0.9349 | 0.9847 | + | 0 | 1 |
| Total Length of Bwd Packet | 0.9837 | 0.8832 | 0.9837 | + | 0 | 1 |
| Bwd Init Win Bytes | 0.9793 | 0.7842 | 0.9793 | + | 0 | 1 |
| Packet Length Std | 0.9767 | 0.9405 | 0.9767 | + | 0 | 1 |
| Packet Length Variance | 0.9767 | 0.9405 | 0.9767 | + | 0 | 1 |
| Subflow Bwd Bytes | 0.9742 | 0.911 | 0.9742 | + | 0 | 1 |
| Bwd Packet Length Std | 0.9701 | 0.955 | 0.9701 | + | 0 | 1 |
| Fwd Packet Length Max | 0.9683 | 0.5282 | 0.9683 | - | 0 | 1 |
| Packet Length Mean | 0.9655 | 0.9185 | 0.9655 | + | 0 | 1 |
| Total Length of Fwd Packet | 0.9563 | 0.544 | 0.9563 | - | 0 | 1 |
| ACK Flag Count | 0.9484 | 0.7139 | 0.9484 | + | 0 | 0 |
| Dst Port | 0.9454 | 0.6479 | 0.9454 | + | 1 | 0 |
| PSH Flag Count | 0.9421 | 0.6942 | 0.9421 | + | 0 | 0 |

## Correlated groups (train, Spearman)

- Bwd Packets/s, Flow Duration, Flow IAT Max, Flow IAT Mean, Flow IAT Std, Flow Packets/s, Fwd IAT Max, Fwd IAT Mean, Fwd IAT Total, Fwd Packets/s
- Bwd Packet Length Max, Bwd Packet Length Std, Packet Length Max, Packet Length Std, Packet Length Variance
- Bwd Packet Length Min, Fwd Packet Length Min, Packet Length Min, Protocol
- Bwd IAT Max, Bwd IAT Mean, Bwd IAT Total
- Fwd Bulk Rate Avg, Fwd Bytes/Bulk Avg, Fwd Packet/Bulk Avg
- Bwd Bulk Rate Avg, Bwd Bytes/Bulk Avg, Bwd Packet/Bulk Avg
- Active Max, Active Mean, Active Min
- Idle Max, Idle Mean, Idle Min
- Fwd Packet Length Max, Total Length of Fwd Packet
- Fwd Packet Length Mean, Subflow Fwd Bytes
- Fwd PSH Flags, PSH Flag Count
- Packet Length Mean, Subflow Bwd Bytes
- CWR Flag Count, ECE Flag Count

## Sampling

- train cap per class: 200000, rows 1,287,648 -> 398,990
- val cap per class: 50000, rows 263,668 -> 92,645
- test: not sampled, 487,567 rows

## Injected spurious feature

- Agreement with the binary label per split: {'train': 0.9899, 'val': 0.99, 'test': 0.5647} (train/val should be about the strength, test label-independent)
