# EDA summary: nf3_unsw_nb15

- EDA version: `eda-v3`, seed 42
- Family: netflow_v3, label column `Attack`, benign label `Benign`
- Rows: 2,365,424 loaded, 2,365,424 with a valid label, 2,139,427 after cleaning
- Duplicate rows (features + label): 225,997 (removed)
- Conflicting rows (same features, different label): 3,647 (kept, reported)
- Rows without a valid timestamp: 0
- Model features: 48
- Time parsing: {'method': 'epoch_ms', 'ampm_fix': 'off', 'ampm_shifted_rows': 0}

## Warnings

- Classes with fewer than 50 rows in a split: Analysis, Shellcode, Worms.

## Data quality

- Columns with inf: SRC_TO_DST_SECOND_BYTES, DST_TO_SRC_SECOND_BYTES
- Columns with NaN: SRC_TO_DST_SECOND_BYTES
- Constant columns: none
- Duplicate columns: MAX_IP_PKT_LEN = LONGEST_FLOW_PKT

## Class distribution

| class | is_attack | count_raw | count | removed | pct | imbalance_vs_largest |
|---|---|---|---|---|---|---|
| Benign | 0 | 2,237,731 | 2,024,460 | 213,271 | 94.6263 | 1 |
| Exploits | 1 | 42,748 | 42,651 | 97 | 1.9936 | 47.47 |
| Fuzzers | 1 | 33,816 | 33,044 | 772 | 1.5445 | 61.27 |
| Reconnaissance | 1 | 17,074 | 16,878 | 196 | 0.7889 | 119.95 |
| Generic | 1 | 19,651 | 8,066 | 11,585 | 0.377 | 250.99 |
| DoS | 1 | 5,980 | 5,945 | 35 | 0.2779 | 340.53 |
| Backdoor | 1 | 4,659 | 4,621 | 38 | 0.216 | 438.1 |
| Shellcode | 1 | 2,381 | 2,378 | 3 | 0.1112 | 851.33 |
| Analysis | 1 | 1,226 | 1,226 | 0 | 0.0573 | 1,651.27 |
| Worms | 1 | 158 | 158 | 0 | 0.0074 | 12,813.04 |

Binary (clean): {'benign': 2024460, 'attack': 114967, 'attack_pct': 5.3737}

## Split

Split info: {'method': 'episode', 'episode_gap_min': 30, 'buffer_min': 5, 'test_benign_share_target': 0.15, 'single_episode_policy': 'within', 'episodes': 23, 'attack_segments': 2, 'segments': 10, 'test_segments': 1, 'degenerate': False, 'benign_test_share': 0.5125, 'heldout_rows': 1132338, 'within_test_rows': 666, 'heldout_attack_rows': 94822, 'heldout_benign_rows': 1037516}

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Analysis | 1,226 | 219 | 47 | 959 | 0 | 1 | 2 | 2 | 1 | heldout_segments+within_val | 0 | 1 |
| Backdoor | 4,621 | 3,234 | 693 | 0 | 648 | 46 | 2 | 1 | 1 | within_episode | 1 | 0 |
| Benign | 2,024,460 | 807,843 | 174,167 | 1,037,516 | 0 | 4,934 | 10 | 10 | 1 | segments | 1 | 1 |
| DoS | 5,945 | 508 | 109 | 5,325 | 0 | 3 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| Exploits | 42,651 | 4,579 | 987 | 37,058 | 0 | 27 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| Fuzzers | 33,044 | 4,849 | 1,045 | 27,121 | 0 | 29 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| Generic | 8,066 | 476 | 103 | 7,485 | 0 | 2 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| Reconnaissance | 16,878 | 1,721 | 371 | 14,776 | 0 | 10 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| Shellcode | 2,378 | 230 | 49 | 2,098 | 0 | 1 | 2 | 2 | 1 | heldout_segments+within_val | 0 | 1 |
| Worms | 158 | 109 | 19 | 0 | 18 | 12 | 2 | 1 | 1 | within_episode_blocks | 0 | 0 |

Time ranges: {'train': ['2015-01-22 11:49:41', '2015-02-18 12:12:54.109000'], 'val': ['2015-01-22 13:08:53.547000', '2015-02-18 12:24:20.384000'], 'test': ['2015-02-18 00:23:27.843000', '2015-02-18 12:29:24.927000']}

**Classes with too few rows in a split:** Analysis, Shellcode, Worms

## Identifier and leakage columns

- Dropped: FLOW_END_MILLISECONDS, FLOW_START_MILLISECONDS, IPV4_DST_ADDR, IPV4_SRC_ADDR, Label
- Redundant (constant or duplicate): MAX_IP_PKT_LEN
- Port columns kept as shortcut candidates: L4_SRC_PORT, L4_DST_PORT
- Review manually: DNS_QUERY_ID

## Shortcut candidates (train, single-feature AUROC)

| feature | score | auroc | auroc_tree | direction | is_port | suspicious |
|---|---|---|---|---|---|---|
| MIN_TTL | 1 | 0.9981 | 1 | + | 0 | 1 |
| MAX_TTL | 1 | 0.9981 | 1 | + | 0 | 1 |
| MIN_IP_PKT_LEN | 0.9995 | 0.9965 | 0.9995 | - | 0 | 1 |
| SHORTEST_FLOW_PKT | 0.9764 | 0.8721 | 0.9764 | - | 0 | 1 |
| TCP_WIN_MAX_OUT | 0.9728 | 0.6643 | 0.9728 | + | 0 | 1 |
| SERVER_TCP_FLAGS | 0.9662 | 0.8594 | 0.9662 | - | 0 | 1 |
| TCP_WIN_MAX_IN | 0.965 | 0.5151 | 0.965 | - | 0 | 1 |
| DST_TO_SRC_AVG_THROUGHPUT | 0.9577 | 0.9577 | 0.9526 | - | 0 | 1 |
| SRC_TO_DST_SECOND_BYTES | 0.9251 | 0.8786 | 0.9251 | - | 0 | 0 |
| L7_PROTO | 0.8833 | 0.7503 | 0.8833 | - | 0 | 0 |
| OUT_PKTS | 0.8824 | 0.8091 | 0.8824 | - | 0 | 0 |
| DST_TO_SRC_IAT_MAX | 0.8753 | 0.6479 | 0.8753 | + | 0 | 0 |
| OUT_BYTES | 0.8708 | 0.8255 | 0.8708 | - | 0 | 0 |
| DST_TO_SRC_SECOND_BYTES | 0.8652 | 0.8161 | 0.8652 | - | 0 | 0 |
| TCP_FLAGS | 0.8627 | 0.7817 | 0.8627 | - | 0 | 0 |

## Correlated groups (train, Spearman)

- DST_TO_SRC_IAT_AVG, DST_TO_SRC_IAT_MAX, DST_TO_SRC_IAT_STDDEV, SRC_TO_DST_IAT_AVG, SRC_TO_DST_IAT_MAX, SRC_TO_DST_IAT_STDDEV
- IN_PKTS, NUM_PKTS_UP_TO_128_BYTES, OUT_PKTS, RETRANSMITTED_OUT_PKTS
- DURATION_IN, DURATION_OUT, FLOW_DURATION_MILLISECONDS
- DNS_QUERY_ID, DNS_QUERY_TYPE, DNS_TTL_ANSWER
- OUT_BYTES, RETRANSMITTED_OUT_BYTES
- DST_TO_SRC_AVG_THROUGHPUT, SRC_TO_DST_SECOND_BYTES
- DST_TO_SRC_SECOND_BYTES, SRC_TO_DST_AVG_THROUGHPUT
- ICMP_IPV4_TYPE, ICMP_TYPE

## Sampling

- train cap per class: 200000, rows 823,768 -> 215,925
- val cap per class: 50000, rows 177,590 -> 53,423
- test: not sampled, 1,133,004 rows

## Injected spurious feature

- Agreement with the binary label per split: {'train': 0.9899, 'val': 0.9903, 'test': 0.8995} (train/val should be about the strength, test label-independent)
