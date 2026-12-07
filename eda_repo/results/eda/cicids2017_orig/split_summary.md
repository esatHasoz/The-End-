# Split summary: cicids2017_orig

- Method: episode split (gap 30 min, buffer 5 min, single-segment policy `within`)
- Episodes: 18, segments: 23, test segments: 4
- Benign share in test: 15.1%
- Held-out test rows: 499,283 (benign 340,718, attack 158,565); within-episode test rows: 54,783

**Held-out attack classes:** PortScan

**Within-episode classes (optimistic):** Bot, DDoS, DoS GoldenEye, DoS Hulk, DoS Slowhttptest, DoS slowloris, FTP-Patator, Heartbleed, Infiltration, SSH-Patator, Web Attack - Brute Force, Web Attack - Sql Injection, Web Attack - XSS

## Classes

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BENIGN | 2262380 | 1564844 | 331034 | 340718 | 0 | 25784 | 23 | 23 | 4 | segments | True | True |
| Bot | 1966 | 1376 | 294 | 0 | 278 | 18 | 1 | 1 | 1 | within_episode | True | False |
| DDoS | 128027 | 89618 | 19204 | 0 | 17925 | 1280 | 1 | 1 | 1 | within_episode | True | False |
| DoS GoldenEye | 10293 | 7205 | 1543 | 0 | 1443 | 102 | 1 | 1 | 0 | within_episode | True | False |
| DoS Hulk | 223488 | 156441 | 33523 | 0 | 31290 | 2234 | 1 | 1 | 0 | within_episode | True | False |
| DoS Slowhttptest | 5499 | 3849 | 824 | 0 | 772 | 54 | 1 | 1 | 0 | within_episode | True | False |
| DoS slowloris | 5769 | 4038 | 865 | 0 | 810 | 56 | 3 | 1 | 0 | within_episode | True | False |
| FTP-Patator | 7938 | 5556 | 1190 | 0 | 1114 | 78 | 1 | 1 | 0 | within_episode | True | False |
| Heartbleed | 11 | 3 | 2 | 0 | 2 | 4 | 2 | 0 | 0 | within_episode_blocks | False | False |
| Infiltration | 36 | 11 | 11 | 0 | 10 | 4 | 3 | 0 | 0 | within_episode_blocks | False | False |
| PortScan | 158930 | 300 | 64 | 158565 | 0 | 1 | 3 | 2 | 2 | heldout_segments+within_val | True | True |
| SSH-Patator | 5897 | 4127 | 884 | 0 | 828 | 58 | 1 | 1 | 0 | within_episode | True | False |
| Web Attack - Brute Force | 1507 | 1054 | 226 | 0 | 213 | 14 | 1 | 1 | 0 | within_episode | True | False |
| Web Attack - Sql Injection | 21 | 6 | 6 | 0 | 5 | 4 | 1 | 0 | 0 | within_episode_blocks | False | False |
| Web Attack - XSS | 652 | 456 | 97 | 0 | 93 | 6 | 1 | 1 | 0 | within_episode | True | False |

## Segments

| segment | start | end | split | rows | benign | attack | attack_classes |
|---|---|---|---|---|---|---|---|
| 0 | 2017-07-03 08:55:58 | 2017-07-03 10:20:30 | train | 105580 | 105580 | 0 |  |
| 1 | 2017-07-03 10:20:31 | 2017-07-03 11:34:30 | train | 105581 | 105581 | 0 |  |
| 2 | 2017-07-03 11:34:31 | 2017-07-03 13:14:23 | train | 105583 | 105583 | 0 |  |
| 3 | 2017-07-03 13:14:25 | 2017-07-03 15:12:35 | train | 105573 | 105573 | 0 |  |
| 4 | 2017-07-03 15:12:36 | 2017-07-03 17:01:34 | train | 105597 | 105597 | 0 |  |
| 5 | 2017-07-04 08:53:00 | 2017-07-04 10:59:00 | train | 149234 | 141296 | 7938 | FTP-Patator (7,938) |
| 6 | 2017-07-04 11:00:00 | 2017-07-04 13:38:00 | train | 96451 | 96451 | 0 |  |
| 7 | 2017-07-04 13:39:00 | 2017-07-04 15:40:00 | train | 124054 | 118157 | 5897 | SSH-Patator (5,897) |
| 8 | 2017-07-04 15:41:00 | 2017-07-05 09:17:00 | train | 102983 | 102982 | 1 | DoS slowloris (1) |
| 9 | 2017-07-05 09:18:00 | 2017-07-05 11:48:00 | train | 392169 | 147126 | 245043 | DoS Hulk (223,488); DoS GoldenEye (10,293); DoS slowloris (5,763); DoS Slowhttptest (5,499) |
| 10 | 2017-07-05 11:49:00 | 2017-07-05 14:04:00 | train | 88465 | 88465 | 0 |  |
| 11 | 2017-07-05 14:05:00 | 2017-07-05 15:16:00 | train | 86043 | 86035 | 8 | DoS slowloris (5); Heartbleed (3) |
| 12 | 2017-07-05 15:17:00 | 2017-07-05 17:10:00 | train | 86585 | 86577 | 8 | Heartbleed (8) |
| 13 | 2017-07-06 08:59:00 | 2017-07-06 11:04:00 | train | 109156 | 106976 | 2180 | Web Attack - Brute Force (1,507); Web Attack - XSS (652); Web Attack - Sql Injection (21) |
| 14 | 2017-07-06 11:05:00 | 2017-07-06 13:36:00 | train | 87211 | 87211 | 0 |  |
| 15 | 2017-07-06 13:37:00 | 2017-07-06 15:03:00 | train | 86943 | 86925 | 18 | Infiltration (18) |
| 16 | 2017-07-06 15:04:00 | 2017-07-06 15:36:00 | train | 82753 | 82739 | 14 | Infiltration (14) |
| 17 | 2017-07-06 15:37:00 | 2017-07-07 09:03:00 | train | 91418 | 91414 | 4 | Infiltration (4) |
| 18 | 2017-07-07 09:04:00 | 2017-07-07 13:25:00 | test | 200121 | 198148 | 1973 | Bot (1,966); PortScan (7) |
| 19 | 2017-07-07 13:26:00 | 2017-07-07 14:33:00 | train | 61871 | 61506 | 365 | PortScan (365) |
| 20 | 2017-07-07 14:34:00 | 2017-07-07 15:39:00 | test | 223580 | 65022 | 158558 | PortScan (158,558) |
| 21 | 2017-07-07 15:40:00 | 2017-07-07 16:45:00 | test | 205852 | 77825 | 128027 | DDoS (128,027) |
| 22 | 2017-07-07 16:46:00 | 2017-07-07 17:02:00 | test | 9611 | 9611 | 0 |  |
