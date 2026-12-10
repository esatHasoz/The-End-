# EDA summary: nf3_cse_cic_ids2018

- EDA version: `eda-v3`, seed 42
- Family: netflow_v3, label column `Attack`, benign label `Benign`
- Rows: 2,011,291 loaded, 2,011,291 with a valid label, 1,889,737 after cleaning
- Duplicate rows (features + label): 121,554 (removed)
- Conflicting rows (same features, different label): 36,085 (kept, reported)
- Rows without a valid timestamp: 0
- Model features: 47
- Time parsing: {'method': 'epoch_ms', 'ampm_fix': 'off', 'ampm_shifted_rows': 0}

## Warnings

- Classes with fewer than 50 rows in a split: Brute_Force_-Web, Brute_Force_-XSS, DDOS_attack-LOIC-UDP, SQL_Injection.

## Data quality

- Columns with inf: none
- Columns with NaN: none
- Constant columns: FTP_COMMAND_RET_CODE
- Duplicate columns: MAX_IP_PKT_LEN = LONGEST_FLOW_PKT

## Class distribution

| class | is_attack | count_raw | count | removed | pct | imbalance_vs_largest |
|---|---|---|---|---|---|---|
| Benign | 0 | 1,751,703 | 1,663,434 | 88,269 | 88.0246 | 1 |
| DDOS_attack-HOIC | 1 | 103,466 | 103,389 | 77 | 5.4711 | 16.09 |
| DDoS_attacks-LOIC-HTTP | 1 | 28,616 | 28,559 | 57 | 1.5113 | 58.25 |
| Bot | 1 | 20,487 | 18,888 | 1,599 | 0.9995 | 88.07 |
| SSH-Bruteforce | 1 | 18,883 | 17,918 | 965 | 0.9482 | 92.84 |
| Infilteration | 1 | 18,740 | 17,699 | 1,041 | 0.9366 | 93.98 |
| FTP-BruteForce | 1 | 38,682 | 13,332 | 25,350 | 0.7055 | 124.77 |
| DoS_attacks-Hulk | 1 | 10,006 | 10,006 | 0 | 0.5295 | 166.24 |
| DoS_attacks-SlowHTTPTest | 1 | 10,461 | 7,654 | 2,807 | 0.405 | 217.33 |
| DoS_attacks-GoldenEye | 1 | 6,094 | 5,809 | 285 | 0.3074 | 286.35 |
| DoS_attacks-Slowloris | 1 | 3,572 | 2,548 | 1,024 | 0.1348 | 652.84 |
| DDOS_attack-LOIC-UDP | 1 | 344 | 328 | 16 | 0.0174 | 5,071.45 |
| Brute_Force_-Web | 1 | 152 | 138 | 14 | 0.0073 | 12,053.87 |
| SQL_Injection | 1 | 39 | 19 | 20 | 0.001 | 87,549.16 |
| Brute_Force_-XSS | 1 | 46 | 16 | 30 | 0.0008 | 103,964.62 |

Binary (clean): {'benign': 1663434, 'attack': 226303, 'attack_pct': 11.9754}

## Split

Split info: {'method': 'episode', 'episode_gap_min': 30, 'buffer_min': 5, 'test_benign_share_target': 0.15, 'single_episode_policy': 'within', 'episodes': 21, 'attack_segments': 14, 'segments': 30, 'test_segments': 3, 'degenerate': False, 'benign_test_share': 0.2007, 'heldout_rows': 343676, 'within_test_rows': 25219, 'heldout_attack_rows': 9888, 'heldout_benign_rows': 333788}

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Benign | 1,663,434 | 1,081,500 | 231,854 | 333,788 | 0 | 16,292 | 30 | 30 | 3 | segments | 1 | 1 |
| Bot | 18,888 | 13,221 | 2,833 | 0 | 2,646 | 188 | 1 | 1 | 1 | within_episode | 1 | 0 |
| Brute_Force_-Web | 138 | 91 | 19 | 0 | 16 | 12 | 1 | 1 | 0 | within_episode_blocks | 0 | 0 |
| Brute_Force_-XSS | 16 | 5 | 4 | 0 | 3 | 4 | 1 | 0 | 0 | within_episode_blocks | 0 | 0 |
| DDOS_attack-HOIC | 103,389 | 72,372 | 15,508 | 0 | 14,477 | 1,032 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DDOS_attack-LOIC-UDP | 328 | 220 | 45 | 0 | 45 | 18 | 1 | 1 | 0 | within_episode_blocks | 0 | 0 |
| DDoS_attacks-LOIC-HTTP | 28,559 | 23,210 | 5,004 | 204 | 0 | 141 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| DoS_attacks-GoldenEye | 5,809 | 4,066 | 871 | 0 | 814 | 58 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS_attacks-Hulk | 10,006 | 7,004 | 1,500 | 0 | 1,402 | 100 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS_attacks-SlowHTTPTest | 7,654 | 5,357 | 1,148 | 0 | 1,073 | 76 | 1 | 1 | 0 | within_episode | 1 | 0 |
| DoS_attacks-Slowloris | 2,548 | 1,783 | 382 | 0 | 359 | 24 | 1 | 1 | 0 | within_episode | 1 | 0 |
| FTP-BruteForce | 13,332 | 9,332 | 1,999 | 0 | 1,869 | 132 | 1 | 1 | 0 | within_episode | 1 | 0 |
| Infilteration | 17,699 | 6,561 | 1,414 | 9,684 | 0 | 40 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| SQL_Injection | 19 | 6 | 5 | 0 | 4 | 4 | 1 | 0 | 0 | within_episode_blocks | 0 | 0 |
| SSH-Bruteforce | 17,918 | 12,542 | 2,687 | 0 | 2,511 | 178 | 1 | 1 | 0 | within_episode | 1 | 0 |

Time ranges: {'train': ['2018-02-14 12:28:08.390000', '2018-03-02 18:28:03.472000'], 'val': ['2018-02-14 15:10:15.668000', '2018-03-02 19:34:59.870000'], 'test': ['2018-02-14 15:29:39.745000', '2018-03-02 20:04:25.247000']}

**Classes with too few rows in a split:** Brute_Force_-Web, Brute_Force_-XSS, DDOS_attack-LOIC-UDP, SQL_Injection

## Identifier and leakage columns

- Dropped: FLOW_END_MILLISECONDS, FLOW_START_MILLISECONDS, IPV4_DST_ADDR, IPV4_SRC_ADDR, Label
- Redundant (constant or duplicate): FTP_COMMAND_RET_CODE, MAX_IP_PKT_LEN
- Port columns kept as shortcut candidates: L4_SRC_PORT, L4_DST_PORT
- Review manually: DNS_QUERY_ID

## Shortcut candidates (train, single-feature AUROC)

| feature | score | auroc | auroc_tree | direction | is_port | suspicious |
|---|---|---|---|---|---|---|
| LONGEST_FLOW_PKT | 0.9748 | 0.6526 | 0.9748 | + | 0 | 1 |
| L4_DST_PORT | 0.9502 | 0.5445 | 0.9502 | - | 1 | 1 |
| OUT_BYTES | 0.9489 | 0.6474 | 0.9489 | + | 0 | 0 |
| TCP_WIN_MAX_OUT | 0.9481 | 0.6428 | 0.9481 | + | 0 | 0 |
| L7_PROTO | 0.9448 | 0.5014 | 0.9448 | - | 0 | 0 |
| IN_BYTES | 0.9399 | 0.6207 | 0.9399 | + | 0 | 0 |
| NUM_PKTS_UP_TO_128_BYTES | 0.9298 | 0.6473 | 0.9298 | + | 0 | 0 |
| TCP_WIN_MAX_IN | 0.928 | 0.891 | 0.928 | + | 0 | 0 |
| SERVER_TCP_FLAGS | 0.9167 | 0.765 | 0.9167 | + | 0 | 0 |
| MAX_TTL | 0.9075 | 0.5726 | 0.9075 | + | 0 | 0 |
| MIN_TTL | 0.9074 | 0.5729 | 0.9074 | + | 0 | 0 |
| IN_PKTS | 0.9004 | 0.6249 | 0.9004 | + | 0 | 0 |
| OUT_PKTS | 0.8975 | 0.6392 | 0.8975 | + | 0 | 0 |
| DURATION_OUT | 0.8715 | 0.5892 | 0.8715 | + | 0 | 0 |
| TCP_FLAGS | 0.8703 | 0.7895 | 0.8703 | + | 0 | 0 |

## Correlated groups (train, Spearman)

- DNS_QUERY_ID, DNS_QUERY_TYPE, DNS_TTL_ANSWER, PROTOCOL
- DURATION_IN, FLOW_DURATION_MILLISECONDS, SRC_TO_DST_IAT_AVG, SRC_TO_DST_IAT_MAX
- ICMP_IPV4_TYPE, ICMP_TYPE, RETRANSMITTED_IN_BYTES, RETRANSMITTED_IN_PKTS
- DST_TO_SRC_IAT_AVG, DST_TO_SRC_IAT_MAX, DURATION_OUT
- IN_PKTS, NUM_PKTS_UP_TO_128_BYTES
- CLIENT_TCP_FLAGS, TCP_FLAGS
- MAX_TTL, MIN_TTL
- DST_TO_SRC_SECOND_BYTES, SRC_TO_DST_SECOND_BYTES
- RETRANSMITTED_OUT_BYTES, RETRANSMITTED_OUT_PKTS

## Sampling

- train cap per class: 200000, rows 1,237,270 -> 355,770
- val cap per class: 50000, rows 265,273 -> 83,419
- test: not sampled, 368,895 rows

## Injected spurious feature

- Agreement with the binary label per split: {'train': 0.99, 'val': 0.99, 'test': 0.8034} (train/val should be about the strength, test label-independent)
