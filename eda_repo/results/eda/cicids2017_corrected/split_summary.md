# Split summary: cicids2017_corrected

- Method: episode split (gap 30 min, buffer 5 min, single-segment policy `within`)
- Episodes: 28, segments: 23, test segments: 5
- Benign share in test: 17.6%
- Held-out test rows: 447,784 (benign 288,985, attack 158,799); within-episode test rows: 39,783

**Held-out attack classes:** PortScan

**Within-episode classes (optimistic):** Bot, Bot - Attempted, DDoS, DoS GoldenEye, DoS GoldenEye - Attempted, DoS Hulk, DoS Hulk - Attempted, DoS Slowhttptest, DoS Slowhttptest - Attempted, DoS slowloris, DoS slowloris - Attempted, FTP-Patator, FTP-Patator - Attempted, Heartbleed, Infiltration, Infiltration - Attempted, SSH-Patator, SSH-Patator - Attempted, Web Attack - Brute Force, Web Attack - Brute Force - Attempted, Web Attack - Sql Injection, Web Attack - XSS, Web Attack - XSS - Attempted

## Classes

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BENIGN | 1641843 | 1088658 | 221023 | 288985 | 0 | 43177 | 23 | 23 | 5 | segments | True | True |
| Bot | 738 | 516 | 110 | 0 | 106 | 6 | 1 | 1 | 1 | within_episode | True | False |
| Bot - Attempted | 1469 | 1028 | 220 | 0 | 207 | 14 | 1 | 1 | 1 | within_episode | True | False |
| DDoS | 95123 | 66586 | 14268 | 0 | 13319 | 950 | 1 | 1 | 1 | within_episode | True | False |
| DoS GoldenEye | 7567 | 5296 | 1135 | 0 | 1062 | 74 | 1 | 1 | 0 | within_episode | True | False |
| DoS GoldenEye - Attempted | 80 | 58 | 8 | 0 | 8 | 6 | 1 | 1 | 0 | within_episode_blocks | False | False |
| DoS Hulk | 158469 | 110928 | 23770 | 0 | 22187 | 1584 | 1 | 1 | 0 | within_episode | True | False |
| DoS Hulk - Attempted | 593 | 415 | 88 | 0 | 86 | 4 | 1 | 1 | 0 | within_episode | True | False |
| DoS Slowhttptest | 1742 | 1219 | 261 | 0 | 246 | 16 | 1 | 1 | 0 | within_episode | True | False |
| DoS Slowhttptest - Attempted | 3369 | 2358 | 505 | 0 | 474 | 32 | 1 | 1 | 0 | within_episode | True | False |
| DoS slowloris | 3974 | 2781 | 596 | 0 | 559 | 38 | 1 | 1 | 0 | within_episode | True | False |
| DoS slowloris - Attempted | 1731 | 1211 | 259 | 0 | 245 | 16 | 2 | 1 | 0 | within_episode | True | False |
| FTP-Patator | 3973 | 2781 | 595 | 0 | 559 | 38 | 1 | 1 | 0 | within_episode | True | False |
| FTP-Patator - Attempted | 11 | 3 | 2 | 0 | 2 | 4 | 1 | 0 | 0 | within_episode_blocks | False | False |
| Heartbleed | 11 | 3 | 2 | 0 | 2 | 4 | 2 | 0 | 0 | within_episode_blocks | False | False |
| Infiltration | 32 | 10 | 5 | 0 | 9 | 8 | 3 | 0 | 1 | within_episode_blocks | False | False |
| Infiltration - Attempted | 16 | 5 | 4 | 0 | 3 | 4 | 1 | 0 | 0 | within_episode_blocks | False | False |
| PortScan | 159144 | 283 | 61 | 158799 | 0 | 1 | 3 | 2 | 2 | heldout_segments+within_val | True | True |
| SSH-Patator | 2980 | 2086 | 447 | 0 | 419 | 28 | 2 | 1 | 0 | within_episode | True | False |
| SSH-Patator - Attempted | 8 | 2 | 1 | 0 | 1 | 4 | 1 | 0 | 0 | within_episode_blocks | False | False |
| Web Attack - Brute Force | 151 | 105 | 18 | 0 | 16 | 12 | 1 | 1 | 0 | within_episode_blocks | False | False |
| Web Attack - Brute Force - Attempted | 1214 | 849 | 182 | 0 | 171 | 12 | 1 | 1 | 0 | within_episode | True | False |
| Web Attack - Sql Injection | 12 | 3 | 3 | 0 | 2 | 4 | 1 | 0 | 0 | within_episode_blocks | False | False |
| Web Attack - XSS | 27 | 8 | 8 | 0 | 7 | 4 | 1 | 0 | 0 | within_episode_blocks | False | False |
| Web Attack - XSS - Attempted | 652 | 456 | 97 | 0 | 93 | 6 | 1 | 1 | 0 | within_episode | True | False |

## Segments

| segment | start | end | split | rows | benign | attack | attack_classes |
|---|---|---|---|---|---|---|---|
| 0 | 2017-07-03 13:55:58 | 2017-07-03 15:14:30 | train | 73886 | 73886 | 0 |  |
| 1 | 2017-07-03 15:14:31 | 2017-07-03 16:33:07 | train | 73885 | 73885 | 0 |  |
| 2 | 2017-07-03 16:33:08 | 2017-07-03 18:33:33 | train | 73905 | 73905 | 0 |  |
| 3 | 2017-07-03 18:33:34 | 2017-07-03 20:18:06 | train | 73851 | 73851 | 0 |  |
| 4 | 2017-07-03 20:18:07 | 2017-07-03 22:01:34 | train | 73933 | 73933 | 0 |  |
| 5 | 2017-07-04 13:53:44 | 2017-07-04 15:50:12 | train | 102130 | 98146 | 3984 | FTP-Patator (3,973); FTP-Patator - Attempted (11) |
| 6 | 2017-07-04 15:50:16 | 2017-07-04 18:38:59 | train | 75942 | 75942 | 0 |  |
| 7 | 2017-07-04 18:39:09 | 2017-07-04 20:41:19 | train | 87307 | 84320 | 2987 | SSH-Patator (2,979); SSH-Patator - Attempted (8) |
| 8 | 2017-07-04 20:41:21 | 2017-07-05 14:18:45 | train | 76497 | 76495 | 2 | SSH-Patator (1); DoS slowloris - Attempted (1) |
| 9 | 2017-07-05 14:18:46 | 2017-07-05 16:49:47 | train | 282199 | 104675 | 177524 | DoS Hulk (158,469); DoS GoldenEye (7,567); DoS slowloris (3,974); DoS Slowhttptest - Attempted (3,369); DoS Slowhttptest (1,742); DoS slowloris - Attempted (1,730); DoS Hulk - Attempted (593); DoS GoldenEye - Attempted (80) |
| 10 | 2017-07-05 16:49:49 | 2017-07-05 19:04:52 | train | 62844 | 62844 | 0 |  |
| 11 | 2017-07-05 19:04:53 | 2017-07-05 20:17:26 | train | 62872 | 62869 | 3 | Heartbleed (3) |
| 12 | 2017-07-05 20:17:27 | 2017-07-05 22:10:14 | train | 62994 | 62986 | 8 | Heartbleed (8) |
| 13 | 2017-07-06 13:59:00 | 2017-07-06 16:05:32 | train | 82197 | 80141 | 2056 | Web Attack - Brute Force - Attempted (1,214); Web Attack - XSS - Attempted (652); Web Attack - Brute Force (151); Web Attack - XSS (27); Web Attack - Sql Injection (12) |
| 14 | 2017-07-06 16:05:33 | 2017-07-06 18:41:47 | train | 68800 | 68800 | 0 |  |
| 15 | 2017-07-06 18:41:48 | 2017-07-06 20:09:57 | train | 68382 | 68348 | 34 | Infiltration (18); Infiltration - Attempted (16) |
| 16 | 2017-07-06 20:09:58 | 2017-07-06 20:37:57 | train | 68914 | 68903 | 11 | Infiltration (11) |
| 17 | 2017-07-06 20:37:58 | 2017-07-07 14:04:12 | test | 69037 | 69034 | 3 | Infiltration (3) |
| 18 | 2017-07-07 14:04:13 | 2017-07-07 18:25:56 | test | 152331 | 150119 | 2212 | Bot - Attempted (1,469); Bot (738); PortScan (5) |
| 19 | 2017-07-07 18:25:57 | 2017-07-07 19:33:17 | train | 46433 | 46088 | 345 | PortScan (345) |
| 20 | 2017-07-07 19:33:31 | 2017-07-07 20:40:11 | test | 208034 | 49240 | 158794 | PortScan (158,794) |
| 21 | 2017-07-07 20:40:12 | 2017-07-07 21:46:09 | test | 131734 | 36611 | 95123 | DDoS (95,123) |
| 22 | 2017-07-07 21:46:10 | 2017-07-07 22:02:40 | test | 6822 | 6822 | 0 |  |
