# Split summary: tii_ssrc_23

- Method: episode split (gap 30 min, buffer 5 min, single-segment policy `within`)
- Episodes: 19, segments: 16, test segments: 3
- Benign share in test: 18.4%
- Held-out test rows: 2,465,884 (benign 240, attack 2,465,644); within-episode test rows: 0

**Held-out attack classes:** Bruteforce, DoS, Information Gathering, Mirai

**Within-episode classes (optimistic):** none

## Classes

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Benign | 1301 | 832 | 184 | 240 | 0 | 45 | 8 | 8 | 1 | segments | True | True |
| Bruteforce | 35172 | 27165 | 5856 | 1986 | 0 | 165 | 5 | 5 | 1 | heldout_segments+within_val | True | True |
| DoS | 7490852 | 4479566 | 965770 | 2018153 | 0 | 27363 | 7 | 5 | 1 | heldout_segments+within_val | True | True |
| Information Gathering | 1038362 | 544480 | 117387 | 373170 | 0 | 3325 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| Mirai | 88311 | 13078 | 2819 | 72335 | 0 | 79 | 3 | 3 | 1 | heldout_segments+within_val | True | True |

## Segments

| segment | start | end | split | rows | benign | attack | attack_classes |
|---|---|---|---|---|---|---|---|
| 0 | 1970-01-01 04:08:55 | 1970-01-01 04:16:00 | train | 65120 | 0 | 65120 | DoS (65,120) |
| 1 | 1970-01-01 04:41:57 | 1970-01-01 08:46:05 | train | 4232213 | 609 | 4231604 | DoS (3,564,680); Information Gathering (665,192); Bruteforce (1,732) |
| 2 | 1970-01-01 08:47:32 | 1970-01-01 10:01:39 | test | 375416 | 260 | 375156 | Information Gathering (373,170); Bruteforce (1,986) |
| 3 | 1970-01-01 10:04:40 | 1970-01-01 10:23:19 | train | 11 | 11 | 0 |  |
| 4 | 1970-01-01 22:11:43 | 1970-01-01 23:29:21 | train | 1760564 | 0 | 1760564 | DoS (1,760,564) |
| 5 | 1970-01-02 03:09:01 | 1970-01-02 03:15:43 | train | 5 | 5 | 0 |  |
| 6 | 1970-01-02 03:17:46 | 1970-01-02 04:46:19 | train | 2734 | 279 | 2455 | Bruteforce (2,455) |
| 7 | 1970-01-02 04:49:58 | 1970-01-02 05:02:23 | train | 47 | 47 | 0 |  |
| 8 | 1970-01-02 05:02:27 | 1970-01-02 05:18:59 | train | 48 | 48 | 0 |  |
| 9 | 1970-01-02 05:19:02 | 1970-01-02 06:31:52 | train | 82751 | 42 | 82709 | DoS (82,304); Bruteforce (405) |
| 10 | 1970-01-02 08:08:48 | 1970-01-02 10:43:47 | train | 28595 | 0 | 28595 | Bruteforce (28,594); DoS (1) |
| 11 | 1970-01-02 22:40:35 | 1970-01-02 23:46:51 | train | 30 | 0 | 30 | DoS (30) |
| 12 | 1970-01-03 03:17:02 | 1970-01-03 06:19:45 | test | 2018153 | 0 | 2018153 | DoS (2,018,153) |
| 13 | 2023-02-07 15:43:32 | 2023-02-07 16:10:01 | train | 13364 | 0 | 13364 | Mirai (13,364) |
| 14 | 2023-02-08 00:49:48 | 2023-02-08 00:50:05 | train | 2612 | 0 | 2612 | Mirai (2,612) |
| 15 | 2023-02-08 02:45:16 | 2023-02-08 04:17:06 | test | 72335 | 0 | 72335 | Mirai (72,335) |
