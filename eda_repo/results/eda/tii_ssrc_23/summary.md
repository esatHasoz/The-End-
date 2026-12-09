# EDA summary: tii_ssrc_23

- EDA version: `eda-v3`, seed 42
- Family: cicflowmeter, label column `Class`, benign label `Benign`
- Rows: 8,656,767 loaded, 8,656,767 with a valid label, 8,653,998 after cleaning
- Duplicate rows (features + label): 2,769 (removed)
- Conflicting rows (same features, different label): 35 (kept, reported)
- Rows without a valid timestamp: 0
- Model features: 72
- Time parsing: {'method': 'text_inferred_format', 'ampm_fix': 'off', 'ampm_shifted_rows': 0}

## Data quality

- Columns with inf: none
- Columns with NaN: none
- Constant columns: Bwd PSH Flags, Bwd URG Flags, Fwd Bytes/Bulk Avg, Fwd Packet/Bulk Avg, Fwd Bulk Rate Avg
- Duplicate columns: Bwd URG Flags = Bwd PSH Flags, Fwd Segment Size Avg = Fwd Packet Length Mean, Bwd Segment Size Avg = Bwd Packet Length Mean, Fwd Bytes/Bulk Avg = Bwd PSH Flags, Fwd Packet/Bulk Avg = Bwd PSH Flags, Fwd Bulk Rate Avg = Bwd PSH Flags

## Class distribution

| class | is_attack | count_raw | count | removed | pct | imbalance_vs_largest |
|---|---|---|---|---|---|---|
| DoS | 1 | 7,490,929 | 7,490,852 | 77 | 86.5594 | 1 |
| Information Gathering | 1 | 1,038,363 | 1,038,362 | 1 | 11.9986 | 7.21 |
| Mirai | 1 | 91,002 | 88,311 | 2,691 | 1.0205 | 84.82 |
| Bruteforce | 1 | 35,172 | 35,172 | 0 | 0.4064 | 212.98 |
| Benign | 0 | 1,301 | 1,301 | 0 | 0.015 | 5,757.76 |

Binary (clean): {'benign': 1301, 'attack': 8652697, 'attack_pct': 99.985}

## Split

Split info: {'method': 'episode', 'episode_gap_min': 30, 'buffer_min': 5, 'test_benign_share_target': 0.15, 'single_episode_policy': 'within', 'episodes': 19, 'attack_segments': 11, 'segments': 16, 'test_segments': 3, 'degenerate': False, 'benign_test_share': 0.1845, 'heldout_rows': 2465884, 'within_test_rows': 0, 'heldout_attack_rows': 2465644, 'heldout_benign_rows': 240}

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Benign | 1,301 | 832 | 184 | 240 | 0 | 45 | 8 | 8 | 1 | segments | 1 | 1 |
| Bruteforce | 35,172 | 27,165 | 5,856 | 1,986 | 0 | 165 | 5 | 5 | 1 | heldout_segments+within_val | 1 | 1 |
| DoS | 7,490,852 | 4,479,566 | 965,770 | 2,018,153 | 0 | 27,363 | 7 | 5 | 1 | heldout_segments+within_val | 1 | 1 |
| Information Gathering | 1,038,362 | 544,480 | 117,387 | 373,170 | 0 | 3,325 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| Mirai | 88,311 | 13,078 | 2,819 | 72,335 | 0 | 79 | 3 | 3 | 1 | heldout_segments+within_val | 1 | 1 |

Time ranges: {'train': ['1970-01-01 04:08:55', '2023-02-07 16:08:06'], 'val': ['1970-01-01 07:46:58', '2023-02-08 00:50:05'], 'test': ['1970-01-01 08:55:16', '2023-02-08 04:17:06']}

## Identifier and leakage columns

- Dropped: Label, Timestamp, Traffic Subtype, Traffic Type
- Redundant (constant or duplicate): Bwd PSH Flags, Bwd Segment Size Avg, Bwd URG Flags, Fwd Bulk Rate Avg, Fwd Bytes/Bulk Avg, Fwd Packet/Bulk Avg, Fwd Segment Size Avg
- Port columns kept as shortcut candidates: Src Port, Dst Port
- Review manually: none

## Shortcut candidates (train, single-feature AUROC)

| feature | score | auroc | auroc_tree | direction | is_port | suspicious |
|---|---|---|---|---|---|---|
| FWD Init Win Bytes | 0.9118 | 0.5829 | 0.9118 | + | 0 | 0 |
| Packet Length Max | 0.9044 | 0.678 | 0.9044 | - | 0 | 0 |
| Flow IAT Min | 0.8875 | 0.833 | 0.8875 | + | 0 | 0 |
| Total Fwd Packet | 0.8858 | 0.8858 | 0.8362 | - | 0 | 0 |
| Flow IAT Std | 0.8556 | 0.7431 | 0.8556 | - | 0 | 0 |
| Fwd Packet Length Max | 0.8507 | 0.6497 | 0.8507 | - | 0 | 0 |
| Src Port | 0.8502 | 0.7181 | 0.8502 | - | 1 | 0 |
| Fwd IAT Std | 0.8347 | 0.8031 | 0.8347 | - | 0 | 0 |
| Fwd IAT Total | 0.8256 | 0.8256 | 0.8162 | - | 0 | 0 |
| Fwd IAT Mean | 0.8248 | 0.606 | 0.8248 | - | 0 | 0 |
| Fwd Packet Length Mean | 0.8108 | 0.5598 | 0.8108 | - | 0 | 0 |
| Packet Length Mean | 0.8096 | 0.6477 | 0.8096 | - | 0 | 0 |
| Total Length of Fwd Packet | 0.7986 | 0.6695 | 0.7986 | - | 0 | 0 |
| RST Flag Count | 0.7941 | 0.7941 | 0.7855 | + | 0 | 0 |
| Fwd IAT Max | 0.7819 | 0.652 | 0.7819 | - | 0 | 0 |

## Correlated groups (train, Spearman)

- Average Packet Size, Fwd Packet Length Max, Fwd Packet Length Mean, Fwd Packet Length Min, Packet Length Max, Packet Length Mean, Total Length of Fwd Packet
- Flow Duration, Flow IAT Max, Flow IAT Mean, Flow Packets/s, Fwd Packets/s
- Fwd IAT Max, Fwd IAT Mean, Fwd IAT Min, Fwd IAT Total
- Bwd IAT Max, Bwd IAT Mean, Bwd IAT Min, Bwd IAT Total
- Bwd Packet Length Max, Bwd Packet Length Mean, Total Length of Bwd Packet
- Bwd Bulk Rate Avg, Bwd Bytes/Bulk Avg, Bwd Packet/Bulk Avg
- Active Max, Active Mean, Active Min
- Idle Max, Idle Mean, Idle Min
- Fwd URG Flags, URG Flag Count
- Packet Length Std, Packet Length Variance

## Sampling

- train cap per class: 200000, rows 5,065,121 -> 441,075
- val cap per class: 50000, rows 1,092,016 -> 108,859
- test: not sampled, 2,465,884 rows

## Injected spurious feature

- Agreement with the binary label per split: {'train': 0.99, 'val': 0.99, 'test': 0.9997} (train/val should be about the strength, test label-independent)
