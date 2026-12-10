# Split summary: nf3_unsw_nb15

- Method: episode split (gap 30 min, buffer 5 min, single-segment policy `within`)
- Episodes: 23, segments: 10, test segments: 1
- Benign share in test: 51.2%
- Held-out test rows: 1,132,338 (benign 1,037,516, attack 94,822); within-episode test rows: 666

**Held-out attack classes:** Analysis, DoS, Exploits, Fuzzers, Generic, Reconnaissance, Shellcode

**Within-episode classes (optimistic):** Backdoor, Worms

## Classes

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Analysis | 1226 | 219 | 47 | 959 | 0 | 1 | 2 | 2 | 1 | heldout_segments+within_val | False | True |
| Backdoor | 4621 | 3234 | 693 | 0 | 648 | 46 | 2 | 1 | 1 | within_episode | True | False |
| Benign | 2024460 | 807843 | 174167 | 1037516 | 0 | 4934 | 10 | 10 | 1 | segments | True | True |
| DoS | 5945 | 508 | 109 | 5325 | 0 | 3 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| Exploits | 42651 | 4579 | 987 | 37058 | 0 | 27 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| Fuzzers | 33044 | 4849 | 1045 | 27121 | 0 | 29 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| Generic | 8066 | 476 | 103 | 7485 | 0 | 2 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| Reconnaissance | 16878 | 1721 | 371 | 14776 | 0 | 10 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| Shellcode | 2378 | 230 | 49 | 2098 | 0 | 1 | 2 | 2 | 1 | heldout_segments+within_val | False | True |
| Worms | 158 | 109 | 19 | 0 | 18 | 12 | 2 | 1 | 1 | within_episode_blocks | False | False |

## Segments

| segment | start | end | split | rows | benign | attack | attack_classes |
|---|---|---|---|---|---|---|---|
| 0 | 2015-01-22 11:49:41 | 2015-01-22 14:17:28.845000029 | train | 213816 | 198387 | 15429 | Fuzzers (5,923); Exploits (5,593); Reconnaissance (2,102); DoS (620); Generic (581); Shellcode (280); Analysis (267); Backdoor (43); Worms (20) |
| 1 | 2015-01-22 14:17:28.950000048 | 2015-01-22 15:34:58.316999912 | train | 98569 | 98569 | 0 |  |
| 2 | 2015-01-22 15:34:58.411000013 | 2015-01-22 16:51:19.276000023 | train | 98564 | 98564 | 0 |  |
| 3 | 2015-01-22 16:51:19.377999783 | 2015-01-22 18:04:42.830000162 | train | 98575 | 98575 | 0 |  |
| 4 | 2015-01-22 18:04:42.838000059 | 2015-01-22 19:18:29.098999977 | train | 98570 | 98570 | 0 |  |
| 5 | 2015-01-22 19:18:29.126000166 | 2015-01-22 20:48:03.494000196 | train | 98570 | 98570 | 0 |  |
| 6 | 2015-01-22 20:48:03.545999765 | 2015-01-22 21:58:58.633999825 | train | 98567 | 98567 | 0 |  |
| 7 | 2015-01-22 21:58:58.736999989 | 2015-01-22 23:16:22.703999996 | train | 98570 | 98570 | 0 |  |
| 8 | 2015-01-22 23:16:22.801999807 | 2015-01-23 00:25:23.759000063 | train | 98572 | 98572 | 0 |  |
| 9 | 2015-02-18 00:23:27.657999754 | 2015-02-18 12:29:24.927000046 | test | 1137054 | 1037516 | 99538 | Exploits (37,058); Fuzzers (27,121); Reconnaissance (14,776); Generic (7,485); DoS (5,325); Backdoor (4,578); Shellcode (2,098); Analysis (959); Worms (138) |
