# A4 teşhis raporu

## nf3_unsw_nb15

- EDA sürümü: eda-v3
- Test görünümleri: {'heldout': {'rows': 1132338, 'benign': 1037516, 'attack': 94822}, 'within': {'rows': 1038182, 'benign': 1037516, 'attack': 666}, 'all': {'rows': 1133004, 'benign': 1037516, 'attack': 95488}}
- Label shuffle AUC, 5 tekrar (ortalama 0.5 civarı olmalı; tek bir saldırı kümesi testi dolduruyorsa tek tek tekrarlar 0.5'ten uzaklaşabilir): {'heldout': {'mean': 0.4323, 'min': 0.35, 'max': 0.5457}, 'within': {'mean': 0.3208, 'min': 0.2432, 'max': 0.4434}, 'all': {'mean': 0.4315, 'min': 0.3492, 'max': 0.545}}
- Saldırı test satırlarının train'de neredeyse aynısının olma oranı (log ölçekte yuvarlanmış feature vektörü): {'heldout': 0.1223, 'within': 0.0661, 'all': 0.1219}

**Uyarılar:** Tek feature ile heldout macro-F1 > 0.9: MAX_TTL, MIN_TTL, MIN_IP_PKT_LEN, SHORTEST_FLOW_PKT

Held-out test sınıfları: Benign (1,037,516), Exploits (37,058), Fuzzers (27,121), Reconnaissance (14,776), Generic (7,485), DoS (5,325), Shellcode (2,098), Analysis (959)

Within test sınıfları: Benign (1,037,516), Backdoor (648), Worms (18)

En güçlü tek feature'lar (derinliği 3 ağaç, binary macro-F1):

| feature | heldout_f1 | within_f1 | all_f1 |
|---|---|---|---|
| MAX_TTL | 0.9941 | 0.6943 | 0.9941 |
| MIN_TTL | 0.9934 | 0.6811 | 0.9934 |
| MIN_IP_PKT_LEN | 0.9923 | 0.671 | 0.9923 |
| SHORTEST_FLOW_PKT | 0.9779 | 0.6387 | 0.9775 |
| DST_TO_SRC_AVG_THROUGHPUT | 0.808 | 0.4881 | 0.8086 |
| SRC_TO_DST_SECOND_BYTES | 0.7405 | 0.4717 | 0.7412 |
| DST_TO_SRC_SECOND_BYTES | 0.714 | 0.4798 | 0.7147 |
| OUT_PKTS | 0.7098 | 0.4694 | 0.7107 |
| OUT_BYTES | 0.6847 | 0.4578 | 0.6854 |
| TCP_WIN_MAX_OUT | 0.6804 | 0.4486 | 0.6813 |

## nf3_cse_cic_ids2018

- EDA sürümü: eda-v3
- Test görünümleri: {'heldout': {'rows': 343676, 'benign': 333788, 'attack': 9888}, 'within': {'rows': 359007, 'benign': 333788, 'attack': 25219}, 'all': {'rows': 368895, 'benign': 333788, 'attack': 35107}}
- Label shuffle AUC, 5 tekrar (ortalama 0.5 civarı olmalı; tek bir saldırı kümesi testi dolduruyorsa tek tek tekrarlar 0.5'ten uzaklaşabilir): {'heldout': {'mean': 0.5096, 'min': 0.4525, 'max': 0.5584}, 'within': {'mean': 0.5247, 'min': 0.4069, 'max': 0.5875}, 'all': {'mean': 0.5205, 'min': 0.4471, 'max': 0.5726}}
- Saldırı test satırlarının train'de neredeyse aynısının olma oranı (log ölçekte yuvarlanmış feature vektörü): {'heldout': 0.6098, 'within': 0.5663, 'all': 0.5786}

**Uyarılar:** Tek feature ile within macro-F1 > 0.9: MAX_TTL, MIN_TTL, TCP_WIN_MAX_OUT, TCP_WIN_MAX_IN; Within saldırı satırlarının %56.6'inin train'de neredeyse aynısı var: episode içi bölmenin şişirdiğinin kanıtı.; Held-out saldırı satırlarının %61.0'inin train'de neredeyse aynısı var.

Held-out test sınıfları: Benign (333,788), Infilteration (9,684), DDoS_attacks-LOIC-HTTP (204)

Within test sınıfları: Benign (333,788), DDOS_attack-HOIC (14,477), Bot (2,646), SSH-Bruteforce (2,511), FTP-BruteForce (1,869), DoS_attacks-Hulk (1,402), DoS_attacks-SlowHTTPTest (1,073), DoS_attacks-GoldenEye (814), DoS_attacks-Slowloris (359), DDOS_attack-LOIC-UDP (45), Brute_Force_-Web (16), SQL_Injection (4), Brute_Force_-XSS (3)

En güçlü tek feature'lar (derinliği 3 ağaç, binary macro-F1):

| feature | heldout_f1 | within_f1 | all_f1 |
|---|---|---|---|
| OUT_BYTES | 0.5272 | 0.7201 | 0.7146 |
| SERVER_TCP_FLAGS | 0.5187 | 0.7286 | 0.7219 |
| MAX_TTL | 0.5113 | 0.9269 | 0.8439 |
| MIN_TTL | 0.5037 | 0.9269 | 0.8429 |
| TCP_WIN_MAX_OUT | 0.4975 | 0.928 | 0.8506 |
| DST_TO_SRC_IAT_AVG | 0.494 | 0.7498 | 0.6991 |
| TCP_WIN_MAX_IN | 0.4939 | 0.951 | 0.8673 |
| SRC_TO_DST_SECOND_BYTES | 0.4918 | 0.7132 | 0.6797 |
| L7_PROTO | 0.4915 | 0.8173 | 0.7763 |
| DST_TO_SRC_SECOND_BYTES | 0.4909 | 0.6878 | 0.6538 |
