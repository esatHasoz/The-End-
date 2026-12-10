# Split summary: nf3_cse_cic_ids2018

- Method: episode split (gap 30 min, buffer 5 min, single-segment policy `within`)
- Episodes: 21, segments: 30, test segments: 3
- Benign share in test: 20.1%
- Held-out test rows: 343,676 (benign 333,788, attack 9,888); within-episode test rows: 25,219

**Held-out attack classes:** DDoS_attacks-LOIC-HTTP, Infilteration

**Within-episode classes (optimistic):** Bot, Brute_Force_-Web, Brute_Force_-XSS, DDOS_attack-HOIC, DDOS_attack-LOIC-UDP, DoS_attacks-GoldenEye, DoS_attacks-Hulk, DoS_attacks-SlowHTTPTest, DoS_attacks-Slowloris, FTP-BruteForce, SQL_Injection, SSH-Bruteforce

## Classes

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Benign | 1663434 | 1081500 | 231854 | 333788 | 0 | 16292 | 30 | 30 | 3 | segments | True | True |
| Bot | 18888 | 13221 | 2833 | 0 | 2646 | 188 | 1 | 1 | 1 | within_episode | True | False |
| Brute_Force_-Web | 138 | 91 | 19 | 0 | 16 | 12 | 1 | 1 | 0 | within_episode_blocks | False | False |
| Brute_Force_-XSS | 16 | 5 | 4 | 0 | 3 | 4 | 1 | 0 | 0 | within_episode_blocks | False | False |
| DDOS_attack-HOIC | 103389 | 72372 | 15508 | 0 | 14477 | 1032 | 1 | 1 | 0 | within_episode | True | False |
| DDOS_attack-LOIC-UDP | 328 | 220 | 45 | 0 | 45 | 18 | 1 | 1 | 0 | within_episode_blocks | False | False |
| DDoS_attacks-LOIC-HTTP | 28559 | 23210 | 5004 | 204 | 0 | 141 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| DoS_attacks-GoldenEye | 5809 | 4066 | 871 | 0 | 814 | 58 | 1 | 1 | 0 | within_episode | True | False |
| DoS_attacks-Hulk | 10006 | 7004 | 1500 | 0 | 1402 | 100 | 1 | 1 | 0 | within_episode | True | False |
| DoS_attacks-SlowHTTPTest | 7654 | 5357 | 1148 | 0 | 1073 | 76 | 1 | 1 | 0 | within_episode | True | False |
| DoS_attacks-Slowloris | 2548 | 1783 | 382 | 0 | 359 | 24 | 1 | 1 | 0 | within_episode | True | False |
| FTP-BruteForce | 13332 | 9332 | 1999 | 0 | 1869 | 132 | 1 | 1 | 0 | within_episode | True | False |
| Infilteration | 17699 | 6561 | 1414 | 9684 | 0 | 40 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| SQL_Injection | 19 | 6 | 5 | 0 | 4 | 4 | 1 | 0 | 0 | within_episode_blocks | False | False |
| SSH-Bruteforce | 17918 | 12542 | 2687 | 0 | 2511 | 178 | 1 | 1 | 0 | within_episode | True | False |

## Segments

| segment | start | end | split | rows | benign | attack | attack_classes |
|---|---|---|---|---|---|---|---|
| 0 | 2018-02-14 12:28:08.390000105 | 2018-02-14 14:03:26.355000019 | train | 29898 | 29898 | 0 |  |
| 1 | 2018-02-14 14:03:27.129999875 | 2018-02-14 16:40:26.403000116 | train | 59587 | 46255 | 13332 | FTP-BruteForce (13,332) |
| 2 | 2018-02-14 16:40:27.580999851 | 2018-02-14 17:31:21.151000023 | train | 12135 | 12135 | 0 |  |
| 3 | 2018-02-14 17:31:21.576999903 | 2018-02-14 20:02:29.998000145 | train | 60257 | 42339 | 17918 | SSH-Bruteforce (17,918) |
| 4 | 2018-02-14 20:02:30.406000137 | 2018-02-15 12:57:42.443000078 | train | 33391 | 33391 | 0 |  |
| 5 | 2018-02-15 12:57:42.519999981 | 2018-02-15 14:35:58.351000071 | train | 37965 | 32156 | 5809 | DoS_attacks-GoldenEye (5,809) |
| 6 | 2018-02-15 14:36:00.300999880 | 2018-02-15 16:11:33.943000078 | train | 32065 | 29517 | 2548 | DoS_attacks-Slowloris (2,548) |
| 7 | 2018-02-15 16:11:35.572000027 | 2018-02-15 19:36:18.403000116 | train | 51517 | 51517 | 0 |  |
| 8 | 2018-02-15 19:36:18.500000 | 2018-02-16 13:42:14.217000008 | train | 51517 | 51517 | 0 |  |
| 9 | 2018-02-16 13:42:14.315000057 | 2018-02-16 15:35:13.812000036 | train | 45088 | 37434 | 7654 | DoS_attacks-SlowHTTPTest (7,654) |
| 10 | 2018-02-16 15:35:13.971999884 | 2018-02-16 17:15:27.687000036 | train | 24131 | 24131 | 0 |  |
| 11 | 2018-02-16 17:15:27.900000095 | 2018-02-16 18:28:21.947999954 | train | 30200 | 20194 | 10006 | DoS_attacks-Hulk (10,006) |
| 12 | 2018-02-16 18:28:22.203000069 | 2018-02-20 13:43:55.993000031 | train | 69166 | 69166 | 0 |  |
| 13 | 2018-02-20 13:43:56.246999979 | 2018-02-20 16:10:07.851999998 | train | 70163 | 41808 | 28355 | DDoS_attacks-LOIC-HTTP (28,355) |
| 14 | 2018-02-20 16:10:08.862000227 | 2018-02-20 16:44:17.667999983 | train | 7488 | 7488 | 0 |  |
| 15 | 2018-02-20 16:44:18.236000061 | 2018-02-20 17:59:02.843000174 | test | 20602 | 20398 | 204 | DDoS_attacks-LOIC-HTTP (204) |
| 16 | 2018-02-20 17:59:03.342000246 | 2018-02-21 13:38:52.128999949 | train | 81411 | 81411 | 0 |  |
| 17 | 2018-02-21 13:38:52.322999954 | 2018-02-21 15:13:16.811000109 | train | 29999 | 29671 | 328 | DDOS_attack-LOIC-UDP (328) |
| 18 | 2018-02-21 15:13:16.849999905 | 2018-02-21 17:41:08.759000063 | train | 38541 | 38541 | 0 |  |
| 19 | 2018-02-21 17:41:08.843000174 | 2018-02-21 19:35:53.217000008 | train | 138866 | 35477 | 103389 | DDOS_attack-HOIC (103,389) |
| 20 | 2018-02-21 19:35:53.332999945 | 2018-02-22 00:37:01.571000099 | train | 34442 | 34442 | 0 |  |
| 21 | 2018-02-22 12:22:15.039000034 | 2018-02-22 21:56:29.611999989 | train | 192229 | 192056 | 173 | Brute_Force_-Web (138); SQL_Injection (19); Brute_Force_-XSS (16) |
| 22 | 2018-02-22 22:07:29.740000010 | 2018-02-23 14:58:11.208999872 | train | 60300 | 60300 | 0 |  |
| 23 | 2018-02-23 14:58:11.235000134 | 2018-02-23 18:18:00.846000195 | train | 60300 | 60300 | 0 |  |
| 24 | 2018-02-23 18:18:00.942000151 | 2018-02-28 10:39:47.679000139 | train | 60301 | 60301 | 0 |  |
| 25 | 2018-02-28 12:20:52.703000069 | 2018-02-28 22:09:39.747999907 | train | 187722 | 179707 | 8015 | Infilteration (8,015) |
| 26 | 2018-02-28 22:09:49.782000065 | 2018-03-01 00:27:46.598999977 | train | 355 | 355 | 0 |  |
| 27 | 2018-03-01 12:15:40.193999767 | 2018-03-01 22:01:32.126000166 | test | 199798 | 190114 | 9684 | Infilteration (9,684) |
| 28 | 2018-03-01 22:01:36.788000107 | 2018-03-02 13:47:12.865999937 | train | 23124 | 23124 | 0 |  |
| 29 | 2018-03-02 13:47:13.491000175 | 2018-03-02 20:04:25.246999979 | test | 147179 | 128291 | 18888 | Bot (18,888) |
