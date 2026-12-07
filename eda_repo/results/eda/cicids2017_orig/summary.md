# EDA summary: cicids2017_orig

- EDA version: `eda-v3`, seed 42
- Family: cicflowmeter, label column `Label`, benign label `BENIGN`
- Rows: 3,119,345 loaded, 2,830,743 with a valid label, 2,812,414 after cleaning
- Duplicate rows (features + label): 18,329 (removed)
- Conflicting rows (same features, different label): 0 (kept, reported)
- Rows without a valid timestamp: 0
- Model features: 65
- Time parsing: {'method': 'text_mixed_format', 'ampm_fix': 'auto', 'ampm_shifted_rows': 1466965, 'ampm_applied': True}

## Warnings

- 288,602 rows without a label were removed at load.
- 12-hour clock without AM/PM: 1,466,965 rows shifted by 12 h (hours 1-7).
- Classes with fewer than 50 rows in a split: Heartbleed, Infiltration, Web Attack - Sql Injection.

## Data quality

- Columns with inf: Flow Bytes/s, Flow Packets/s
- Columns with NaN: Flow Bytes/s
- Constant columns: Bwd PSH Flags, Bwd URG Flags, Fwd Avg Bytes/Bulk, Fwd Avg Packets/Bulk, Fwd Avg Bulk Rate, Bwd Avg Bytes/Bulk, Bwd Avg Packets/Bulk, Bwd Avg Bulk Rate
- Duplicate columns: Bwd URG Flags = Bwd PSH Flags, SYN Flag Count = Fwd PSH Flags, CWE Flag Count = Fwd URG Flags, Avg Fwd Segment Size = Fwd Packet Length Mean, Avg Bwd Segment Size = Bwd Packet Length Mean, Fwd Header Length.dup1 = Fwd Header Length, Fwd Avg Bytes/Bulk = Bwd PSH Flags, Fwd Avg Packets/Bulk = Bwd PSH Flags, Fwd Avg Bulk Rate = Bwd PSH Flags, Bwd Avg Bytes/Bulk = Bwd PSH Flags, Bwd Avg Packets/Bulk = Bwd PSH Flags, Bwd Avg Bulk Rate = Bwd PSH Flags, Subflow Fwd Packets = Total Fwd Packets, Subflow Bwd Packets = Total Backward Packets

## Class distribution

| class | is_attack | count_raw | count | removed | pct | imbalance_vs_largest |
|---|---|---|---|---|---|---|
| BENIGN | 0 | 2,273,097 | 2,262,380 | 10,717 | 80.4426 | 1 |
| DoS Hulk | 1 | 231,073 | 223,488 | 7,585 | 7.9465 | 10.12 |
| PortScan | 1 | 158,930 | 158,930 | 0 | 5.651 | 14.24 |
| DDoS | 1 | 128,027 | 128,027 | 0 | 4.5522 | 17.67 |
| DoS GoldenEye | 1 | 10,293 | 10,293 | 0 | 0.366 | 219.8 |
| FTP-Patator | 1 | 7,938 | 7,938 | 0 | 0.2822 | 285.01 |
| SSH-Patator | 1 | 5,897 | 5,897 | 0 | 0.2097 | 383.65 |
| DoS slowloris | 1 | 5,796 | 5,769 | 27 | 0.2051 | 392.16 |
| DoS Slowhttptest | 1 | 5,499 | 5,499 | 0 | 0.1955 | 411.42 |
| Bot | 1 | 1,966 | 1,966 | 0 | 0.0699 | 1,150.75 |
| Web Attack - Brute Force | 1 | 1,507 | 1,507 | 0 | 0.0536 | 1,501.25 |
| Web Attack - XSS | 1 | 652 | 652 | 0 | 0.0232 | 3,469.91 |
| Infiltration | 1 | 36 | 36 | 0 | 0.0013 | 62,843.89 |
| Web Attack - Sql Injection | 1 | 21 | 21 | 0 | 0.0007 | 107,732.38 |
| Heartbleed | 1 | 11 | 11 | 0 | 0.0004 | 205,670.91 |

Binary (clean): {'benign': 2262380, 'attack': 550034, 'attack_pct': 19.5574}

## Split

Split info: {'method': 'episode', 'episode_gap_min': 30, 'buffer_min': 5, 'test_benign_share_target': 0.15, 'single_episode_policy': 'within', 'episodes': 18, 'attack_segments': 8, 'segments': 23, 'test_segments': 4, 'degenerate': False, 'benign_test_share': 0.1506, 'heldout_rows': 499283, 'within_test_rows': 54783, 'heldout_attack_rows': 158565, 'heldout_benign_rows': 340718}

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BENIGN | 2,262,380 | 1,564,844 | 331,034 | 340,718 | 0 | 25,784 | 23 | 23 | 4 | segments | 1 | 1 |
| Bot | 1,966 | 1,376 | 294 | 0 | 278 | 18 | 1 | 1 | 1 | within_episode | 1 | 0 |
| DDoS | 128,027 | 89,618 | 19,204 | 0 | 17,925 | 1,280 | 1 | 1 | 1 | within_episode | 1 | 0 |
| DoS GoldenEye | 10,293 | 7,205 | 1,543 | 0 | 1,443 | 102 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS Hulk | 223,488 | 156,441 | 33,523 | 0 | 31,290 | 2,234 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS Slowhttptest | 5,499 | 3,849 | 824 | 0 | 772 | 54 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS slowloris | 5,769 | 4,038 | 865 | 0 | 810 | 56 | 3 | 1 | 0 | within_episode | 1 | 0 |
| FTP-Patator | 7,938 | 5,556 | 1,190 | 0 | 1,114 | 78 | 1 | 1 | 0 | within_episode | 1 | 0 |
| Heartbleed | 11 | 3 | 2 | 0 | 2 | 4 | 2 | 0 | 0 | within_episode_blocks | 0 | 0 |
| Infiltration | 36 | 11 | 11 | 0 | 10 | 4 | 3 | 0 | 0 | within_episode_blocks | 0 | 0 |
| PortScan | 158,930 | 300 | 64 | 158,565 | 0 | 1 | 3 | 2 | 2 | heldout_segments+within_val | 1 | 1 |
| SSH-Patator | 5,897 | 4,127 | 884 | 0 | 828 | 58 | 1 | 1 | 0 | within_episode | 1 | 0 |
| Web Attack - Brute Force | 1,507 | 1,054 | 226 | 0 | 213 | 14 | 1 | 1 | 0 | within_episode | 1 | 0 |
| Web Attack - Sql Injection | 21 | 6 | 6 | 0 | 5 | 4 | 1 | 0 | 0 | within_episode_blocks | 0 | 0 |
| Web Attack - XSS | 652 | 456 | 97 | 0 | 93 | 6 | 1 | 1 | 0 | within_episode | 1 | 0 |

Time ranges: {'train': ['2017-07-03 08:55:58', '2017-07-07 16:10:00'], 'val': ['2017-07-04 10:02:00', '2017-07-07 16:13:00'], 'test': ['2017-07-04 10:11:00', '2017-07-07 17:02:00']}

**Classes with too few rows in a split:** Heartbleed, Infiltration, Web Attack - Sql Injection

## Identifier and leakage columns

- Dropped: Destination IP, Flow ID, Source IP, Timestamp
- Redundant (constant or duplicate): Avg Bwd Segment Size, Avg Fwd Segment Size, Bwd Avg Bulk Rate, Bwd Avg Bytes/Bulk, Bwd Avg Packets/Bulk, Bwd PSH Flags, Bwd URG Flags, CWE Flag Count, Fwd Avg Bulk Rate, Fwd Avg Bytes/Bulk, Fwd Avg Packets/Bulk, Fwd Header Length.dup1, SYN Flag Count, Subflow Bwd Packets, Subflow Fwd Packets
- Port columns kept as shortcut candidates: Source Port, Destination Port
- Review manually: none

## Shortcut candidates (train, single-feature AUROC)

| feature | score | auroc | auroc_tree | direction | is_port | suspicious |
|---|---|---|---|---|---|---|
| Destination Port | 0.9446 | 0.5266 | 0.9446 | - | 1 | 0 |
| Average Packet Size | 0.9411 | 0.6919 | 0.9411 | + | 0 | 0 |
| Bwd Packet Length Mean | 0.9355 | 0.6916 | 0.9355 | + | 0 | 0 |
| Bwd Packet Length Max | 0.9351 | 0.6961 | 0.9351 | + | 0 | 0 |
| Total Length of Bwd Packets | 0.9326 | 0.6736 | 0.9326 | + | 0 | 0 |
| Subflow Bwd Bytes | 0.9326 | 0.6736 | 0.9326 | + | 0 | 0 |
| Max Packet Length | 0.9312 | 0.706 | 0.9312 | + | 0 | 0 |
| Packet Length Std | 0.9249 | 0.7065 | 0.9249 | + | 0 | 0 |
| Packet Length Variance | 0.9249 | 0.7065 | 0.9249 | + | 0 | 0 |
| Fwd Packet Length Max | 0.9249 | 0.5536 | 0.9249 | - | 0 | 0 |
| Packet Length Mean | 0.9238 | 0.6983 | 0.9238 | + | 0 | 0 |
| Total Length of Fwd Packets | 0.8913 | 0.5413 | 0.8913 | - | 0 | 0 |
| Subflow Fwd Bytes | 0.8913 | 0.5413 | 0.8913 | - | 0 | 0 |
| Init_Win_bytes_backward | 0.8872 | 0.6156 | 0.8872 | + | 0 | 0 |
| Total Backward Packets | 0.8866 | 0.5905 | 0.8866 | + | 0 | 0 |

## Correlated groups (train, Spearman)

- Average Packet Size, Bwd Packet Length Max, Bwd Packet Length Mean, Max Packet Length, Packet Length Mean, Packet Length Std, Packet Length Variance, Subflow Bwd Bytes, Total Length of Bwd Packets
- Flow Duration, Flow IAT Max, Flow IAT Mean, Flow IAT Std, Flow Packets/s, Fwd Packets/s
- Fwd Packet Length Max, Subflow Fwd Bytes, Total Length of Fwd Packets
- Fwd IAT Max, Fwd IAT Mean, Fwd IAT Total
- Bwd IAT Max, Bwd IAT Mean, Bwd IAT Total
- Active Max, Active Mean, Active Min
- Idle Max, Idle Mean, Idle Min
- Fwd Header Length, Total Fwd Packets
- Bwd Header Length, Total Backward Packets
- Fwd Packet Length Min, Min Packet Length
- ECE Flag Count, RST Flag Count

## Sampling

- train cap per class: 200000, rows 1,838,884 -> 474,040
- val cap per class: 50000, rows 389,767 -> 108,733
- test: not sampled, 554,066 rows

## Injected spurious feature

- Agreement with the binary label per split: {'train': 0.99, 'val': 0.9901, 'test': 0.5805} (train/val should be about the strength, test label-independent)
