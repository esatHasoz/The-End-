# Split summary: 5g_nidd

- Method: episode split (gap 30 min, buffer 5 min, single-segment policy `within`)
- Episodes: 17, segments: 18, test segments: 2
- Benign share in test: 22.9%
- Held-out test rows: 165,440 (benign 18,847, attack 146,593); within-episode test rows: 0

**Held-out attack classes:** HTTPFlood, ICMPFlood, SYNFlood, SYNScan, SlowrateDoS, TCPConnectScan, UDPFlood, UDPScan

**Within-episode classes (optimistic):** none

## Classes

| class | n | train | val | test_heldout | test_within | gap | segments | major_segments | test_segments | method | ok | heldout_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Benign | 82234 | 51639 | 10834 | 18847 | 0 | 914 | 18 | 18 | 2 | segments | True | True |
| HTTPFlood | 140011 | 62045 | 13376 | 64211 | 0 | 379 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| ICMPFlood | 619 | 345 | 74 | 198 | 0 | 2 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| SYNFlood | 9721 | 3923 | 846 | 4929 | 0 | 23 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| SYNScan | 1342 | 548 | 118 | 673 | 0 | 3 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| SlowrateDoS | 73001 | 29443 | 6347 | 37032 | 0 | 179 | 3 | 3 | 1 | heldout_segments+within_val | True | True |
| TCPConnectScan | 20040 | 8203 | 1768 | 10019 | 0 | 50 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| UDPFlood | 67283 | 31008 | 6685 | 29401 | 0 | 189 | 2 | 2 | 1 | heldout_segments+within_val | True | True |
| UDPScan | 329 | 164 | 35 | 130 | 0 | 0 | 2 | 2 | 1 | heldout_segments+within_val | False | True |

## Segments

| segment | start | end | split | rows | benign | attack | attack_classes |
|---|---|---|---|---|---|---|---|
| 0 | 2000-01-01 00:00:00 | 2000-01-01 05:14:04 | train | 18845 | 7535 | 11310 | TCPConnectScan (10,021); SYNScan (669); ICMPFlood (421); UDPScan (199) |
| 1 | 2000-01-01 05:14:05 | 2000-01-01 05:24:30 | train | 626 | 626 | 0 |  |
| 2 | 2000-01-01 05:24:31 | 2000-01-01 16:57:18 | train | 41568 | 3686 | 37882 | UDPFlood (37,882) |
| 3 | 2000-01-01 16:57:19 | 2000-01-01 18:01:06 | train | 3828 | 3828 | 0 |  |
| 4 | 2000-01-01 18:01:07 | 2000-01-01 19:04:53 | train | 3827 | 3827 | 0 |  |
| 5 | 2000-01-01 19:04:54 | 2000-01-01 20:08:41 | train | 3828 | 3828 | 0 |  |
| 6 | 2000-01-01 20:08:42 | 2000-01-01 21:12:28 | train | 3827 | 3827 | 0 |  |
| 7 | 2000-01-01 21:12:29 | 2000-01-01 22:16:15 | train | 3827 | 3827 | 0 |  |
| 8 | 2000-01-01 22:16:16 | 2000-01-01 23:20:03 | train | 3828 | 3828 | 0 |  |
| 9 | 2000-01-01 23:20:04 | 2000-01-02 00:23:50 | train | 3827 | 3827 | 0 |  |
| 10 | 2000-01-02 00:23:51 | 2000-01-02 01:27:38 | train | 3828 | 3828 | 0 |  |
| 11 | 2000-01-02 01:27:39 | 2000-01-02 04:21:10 | train | 10412 | 5620 | 4792 | SYNFlood (4,792) |
| 12 | 2000-01-02 04:21:11 | 2000-01-03 02:31:56 | train | 79846 | 4046 | 75800 | HTTPFlood (75,800) |
| 13 | 2000-01-03 02:31:57 | 2000-01-03 02:59:18 | train | 1642 | 1642 | 0 |  |
| 14 | 2000-01-03 02:59:19 | 2000-01-03 05:56:15 | train | 10617 | 4533 | 6084 | SlowrateDoS (6,084) |
| 15 | 2000-01-03 05:56:16 | 2000-01-03 15:33:59 | train | 34664 | 4779 | 29885 | SlowrateDoS (29,885) |
| 16 | 2000-01-03 15:34:00 | 2000-01-04 07:03:43 | test | 55784 | 10434 | 45350 | UDPFlood (29,401); TCPConnectScan (10,019); SYNFlood (4,929); SYNScan (673); ICMPFlood (198); UDPScan (130) |
| 17 | 2000-01-04 07:03:44 | 2000-01-05 13:36:19 | test | 109956 | 8713 | 101243 | HTTPFlood (64,211); SlowrateDoS (37,032) |
