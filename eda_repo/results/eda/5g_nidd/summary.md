# EDA summary: 5g_nidd

- EDA version: `eda-v3`, seed 42
- Family: cicflowmeter, label column `Class`, benign label `Benign`
- Rows: 1,215,890 loaded, 1,215,890 with a valid label, 394,580 after cleaning
- Duplicate rows (features + label): 821,310 (removed)
- Conflicting rows (same features, different label): 632,401 (kept, reported)
- Rows without a valid timestamp: 0
- Model features: 34
- Time parsing: {'method': 'row_order'}

## Warnings

- No timestamp: file row order is used as time. The split is only as valid as the file order.
- Classes with fewer than 50 rows in a split: UDPScan.

## Data quality

- Columns with inf: none
- Columns with NaN: sTos, dTos, sTtl, dTtl, sHops, dHops, SrcGap, DstGap, SrcWin, DstWin, sVid, dVid, SrcTCPBase, DstTCPBase
- Constant columns: sVid, dVid
- Duplicate columns: RunTime = Dur, Mean = Dur, Sum = Dur, Min = Dur, Max = Dur

## Class distribution

| class | is_attack | count_raw | count | removed | pct | imbalance_vs_largest |
|---|---|---|---|---|---|---|
| HTTPFlood | 1 | 140,812 | 140,011 | 801 | 35.4836 | 1 |
| Benign | 0 | 477,737 | 82,234 | 395,503 | 20.8409 | 1.7 |
| SlowrateDoS | 1 | 73,124 | 73,001 | 123 | 18.5009 | 1.92 |
| UDPFlood | 1 | 457,340 | 67,283 | 390,057 | 17.0518 | 2.08 |
| TCPConnectScan | 1 | 20,052 | 20,040 | 12 | 5.0788 | 6.99 |
| SYNFlood | 1 | 9,721 | 9,721 | 0 | 2.4636 | 14.4 |
| SYNScan | 1 | 20,043 | 1,342 | 18,701 | 0.3401 | 104.33 |
| ICMPFlood | 1 | 1,155 | 619 | 536 | 0.1569 | 226.19 |
| UDPScan | 1 | 15,906 | 329 | 15,577 | 0.0834 | 425.57 |

Binary (clean): {'benign': 82234, 'attack': 312346, 'attack_pct': 79.1591}

## Split

Split info: {'method': 'episode', 'episode_gap_min': 30, 'buffer_min': 5, 'test_benign_share_target': 0.15, 'single_episode_policy': 'within', 'episodes': 17, 'attack_segments': 8, 'segments': 18, 'test_segments': 2, 'degenerate': False, 'benign_test_share': 0.2292, 'heldout_rows': 165440, 'within_test_rows': 0, 'heldout_attack_rows': 146593, 'heldout_benign_rows': 18847}

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Benign | 82,234 | 51,639 | 10,834 | 18,847 | 0 | 914 | 18 | 18 | 2 | segments | 1 | 1 |
| HTTPFlood | 140,011 | 62,045 | 13,376 | 64,211 | 0 | 379 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| ICMPFlood | 619 | 345 | 74 | 198 | 0 | 2 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| SYNFlood | 9,721 | 3,923 | 846 | 4,929 | 0 | 23 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| SYNScan | 1,342 | 548 | 118 | 673 | 0 | 3 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| SlowrateDoS | 73,001 | 29,443 | 6,347 | 37,032 | 0 | 179 | 3 | 3 | 1 | heldout_segments+within_val | 1 | 1 |
| TCPConnectScan | 20,040 | 8,203 | 1,768 | 10,019 | 0 | 50 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| UDPFlood | 67,283 | 31,008 | 6,685 | 29,401 | 0 | 189 | 2 | 2 | 1 | heldout_segments+within_val | 1 | 1 |
| UDPScan | 329 | 164 | 35 | 130 | 0 | 0 | 2 | 2 | 1 | heldout_segments+within_val | 0 | 1 |

Time ranges: {'train': ['2000-01-01 00:00:00', '2000-01-03 13:12:06'], 'val': ['2000-01-01 00:15:48', '2000-01-03 15:29:00'], 'test': ['2000-01-03 15:39:00', '2000-01-05 13:36:19']}

**Classes with too few rows in a split:** UDPScan

## Identifier and leakage columns

- Dropped: Attack Tool, Attack Type, Cause, Label, Offset, Proto, State, Unnamed: 0, dDSb, sDSb
- Redundant (constant or duplicate): Max, Mean, Min, RunTime, Sum, dVid, sVid
- Port columns kept as shortcut candidates: none
- Review manually: none

## Shortcut candidates (train, single-feature AUROC)

| feature | score | auroc | auroc_tree | direction | is_port | suspicious |
|---|---|---|---|---|---|---|
| Rate | 0.9615 | 0.6133 | 0.9615 | - | 0 | 1 |
| SrcLoad | 0.9421 | 0.5882 | 0.9421 | - | 0 | 0 |
| Load | 0.9383 | 0.5761 | 0.9383 | - | 0 | 0 |
| SrcRate | 0.9356 | 0.5808 | 0.9356 | - | 0 | 0 |
| Dur | 0.9181 | 0.5833 | 0.9181 | - | 0 | 0 |
| SrcBytes | 0.881 | 0.6069 | 0.881 | - | 0 | 0 |
| TotBytes | 0.8515 | 0.5199 | 0.8515 | - | 0 | 0 |
| SrcTCPBase | 0.8509 | 0.5038 | 0.8509 | - | 0 | 0 |
| SynAck | 0.8453 | 0.8245 | 0.8453 | + | 0 | 0 |
| TcpRtt | 0.8332 | 0.8225 | 0.8332 | + | 0 | 0 |
| sMeanPktSz | 0.8325 | 0.5111 | 0.8325 | - | 0 | 0 |
| SrcWin | 0.8292 | 0.5291 | 0.8292 | - | 0 | 0 |
| DstTCPBase | 0.8232 | 0.5022 | 0.8232 | + | 0 | 0 |
| AckDat | 0.8212 | 0.8185 | 0.8212 | + | 0 | 0 |
| SrcPkts | 0.8153 | 0.5749 | 0.8153 | - | 0 | 0 |

## Correlated groups (train, Spearman)

- DstBytes, DstPkts, dMeanPktSz
- Load, SrcLoad, SrcRate
- TotBytes, TotPkts
- SrcBytes, SrcPkts
- DstLoad, DstRate
- Loss, pLoss
- AckDat, TcpRtt

## Sampling

- train cap per class: 200000, rows 187,318 -> 187,318
- val cap per class: 50000, rows 40,083 -> 40,083
- test: not sampled, 165,440 rows

## Injected spurious feature

- Agreement with the binary label per split: {'train': 0.9899, 'val': 0.9899, 'test': 0.6729} (train/val should be about the strength, test label-independent)
