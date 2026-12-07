# A4 teşhis raporu

## cicids2017_orig

- EDA sürümü: eda-v3
- Test görünümleri: {'heldout': {'rows': 499283, 'benign': 340718, 'attack': 158565}, 'within': {'rows': 395501, 'benign': 340718, 'attack': 54783}, 'all': {'rows': 554066, 'benign': 340718, 'attack': 213348}}
- Label shuffle AUC, 5 tekrar (ortalama 0.5 civarı olmalı; tek bir saldırı kümesi testi dolduruyorsa tek tek tekrarlar 0.5'ten uzaklaşabilir): {'heldout': {'mean': 0.4165, 'min': 0.3585, 'max': 0.4659}, 'within': {'mean': 0.4677, 'min': 0.3989, 'max': 0.558}, 'all': {'mean': 0.4296, 'min': 0.3688, 'max': 0.4696}}
- Saldırı test satırlarının train'de neredeyse aynısının olma oranı (log ölçekte yuvarlanmış feature vektörü): {'heldout': 0.0051, 'within': 0.2115, 'all': 0.0581}

**Uyarılar:** Within saldırı satırlarının %21.1'inin train'de neredeyse aynısı var: episode içi bölmenin şişirdiğinin kanıtı.

Held-out test sınıfları: BENIGN (340,718), PortScan (158,565)

Within test sınıfları: BENIGN (340,718), DoS Hulk (31,290), DDoS (17,925), DoS GoldenEye (1,443), FTP-Patator (1,114), SSH-Patator (828), DoS slowloris (810), DoS Slowhttptest (772), Bot (278), Web Attack - Brute Force (213), Web Attack - XSS (93), Infiltration (10), Web Attack - Sql Injection (5), Heartbleed (2)

En güçlü tek feature'lar (derinliği 3 ağaç, binary macro-F1):

| feature | heldout_f1 | within_f1 | all_f1 |
|---|---|---|---|
| Fwd Packet Length Max | 0.7974 | 0.6719 | 0.8189 |
| Max Packet Length | 0.7916 | 0.6629 | 0.8126 |
| Packet Length Mean | 0.7796 | 0.6527 | 0.803 |
| Source Port | 0.6574 | 0.5294 | 0.6805 |
| Protocol | 0.6236 | 0.4939 | 0.6568 |
| Flow IAT Min | 0.5954 | 0.4409 | 0.6165 |
| Fwd Packet Length Min | 0.4619 | 0.5007 | 0.5253 |
| Min Packet Length | 0.4565 | 0.4951 | 0.5202 |
| Bwd Packet Length Std | 0.4057 | 0.7598 | 0.4829 |
| Fwd URG Flags | 0.4056 | 0.4628 | 0.3808 |

## cicids2017_corrected

- EDA sürümü: eda-v3
- Test görünümleri: {'heldout': {'rows': 447784, 'benign': 288985, 'attack': 158799}, 'within': {'rows': 328768, 'benign': 288985, 'attack': 39783}, 'all': {'rows': 487567, 'benign': 288985, 'attack': 198582}}
- Label shuffle AUC, 5 tekrar (ortalama 0.5 civarı olmalı; tek bir saldırı kümesi testi dolduruyorsa tek tek tekrarlar 0.5'ten uzaklaşabilir): {'heldout': {'mean': 0.5314, 'min': 0.4635, 'max': 0.5728}, 'within': {'mean': 0.4996, 'min': 0.4432, 'max': 0.5255}, 'all': {'mean': 0.5251, 'min': 0.4594, 'max': 0.5626}}
- Saldırı test satırlarının train'de neredeyse aynısının olma oranı (log ölçekte yuvarlanmış feature vektörü): {'heldout': 0.0434, 'within': 0.0591, 'all': 0.0465}

**Uyarılar:** Tek feature ile heldout macro-F1 > 0.9: RST Flag Count; Tek feature ile within macro-F1 > 0.9: Total Length of Bwd Packet, Packet Length Variance, Packet Length Std, Bwd Packet Length Std, Bwd Packet Length Mean, Bwd Packet Length Max, Bwd Init Win Bytes, Packet Length Max

Held-out test sınıfları: BENIGN (288,985), PortScan (158,799)

Within test sınıfları: BENIGN (288,985), DoS Hulk (22,187), DDoS (13,319), DoS GoldenEye (1,062), FTP-Patator (559), DoS slowloris (559), DoS Slowhttptest - Attempted (474), SSH-Patator (419), DoS Slowhttptest (246), DoS slowloris - Attempted (245), Bot - Attempted (207), Web Attack - Brute Force - Attempted (171), Bot (106), Web Attack - XSS - Attempted (93), DoS Hulk - Attempted (86), Web Attack - Brute Force (16), Infiltration (9), DoS GoldenEye - Attempted (8), Web Attack - XSS (7), Infiltration - Attempted (3), Web Attack - Sql Injection (2), FTP-Patator - Attempted (2), Heartbleed (2), SSH-Patator - Attempted (1)

En güçlü tek feature'lar (derinliği 3 ağaç, binary macro-F1):

| feature | heldout_f1 | within_f1 | all_f1 |
|---|---|---|---|
| RST Flag Count | 0.9358 | 0.8305 | 0.9377 |
| Protocol | 0.7702 | 0.6107 | 0.7896 |
| Fwd Packet Length Min | 0.7701 | 0.6106 | 0.7895 |
| Packet Length Min | 0.7698 | 0.6102 | 0.7892 |
| Bwd Packet Length Min | 0.7687 | 0.609 | 0.7882 |
| FWD Init Win Bytes | 0.6046 | 0.6514 | 0.6527 |
| Src Port | 0.6038 | 0.4318 | 0.6166 |
| Fwd Seg Size Min | 0.5748 | 0.6126 | 0.6246 |
| Idle Mean | 0.4232 | 0.2597 | 0.4485 |
| Idle Max | 0.416 | 0.254 | 0.4419 |
