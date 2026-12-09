# A4 teşhis raporu

## 5g_nidd

- EDA sürümü: eda-v3
- Test görünümleri: {'heldout': {'rows': 165440, 'benign': 18847, 'attack': 146593}, 'within': {'rows': 18847, 'benign': 18847, 'attack': 0}, 'all': {'rows': 165440, 'benign': 18847, 'attack': 146593}}
- Label shuffle AUC, 5 tekrar (ortalama 0.5 civarı olmalı; tek bir saldırı kümesi testi dolduruyorsa tek tek tekrarlar 0.5'ten uzaklaşabilir): {'heldout': {'mean': 0.49, 'min': 0.4516, 'max': 0.5248}, 'within': None, 'all': {'mean': 0.49, 'min': 0.4516, 'max': 0.5248}}
- Saldırı test satırlarının train'de neredeyse aynısının olma oranı (log ölçekte yuvarlanmış feature vektörü): {'heldout': 0.3635, 'within': None, 'all': 0.3635}

**Uyarılar:** Tek feature ile heldout macro-F1 > 0.9: sTtl, sHops, dTtl, dHops; Held-out saldırı satırlarının %36.4'inin train'de neredeyse aynısı var.

Held-out test sınıfları: HTTPFlood (64,211), SlowrateDoS (37,032), UDPFlood (29,401), Benign (18,847), TCPConnectScan (10,019), SYNFlood (4,929), SYNScan (673), ICMPFlood (198), UDPScan (130)

Within test sınıfları: Benign (18,847)

En güçlü tek feature'lar (derinliği 3 ağaç, binary macro-F1):

| feature | heldout_f1 | within_f1 | all_f1 |
|---|---|---|---|
| sTtl | 0.9925 |  | 0.9925 |
| sHops | 0.9791 |  | 0.9791 |
| dTtl | 0.9474 |  | 0.9474 |
| dHops | 0.9474 |  | 0.9474 |
| SrcBytes | 0.8194 |  | 0.8194 |
| sMeanPktSz | 0.7713 |  | 0.7713 |
| SrcPkts | 0.7516 |  | 0.7516 |
| DstLoad | 0.7515 |  | 0.7515 |
| TotPkts | 0.751 |  | 0.751 |
| DstRate | 0.7366 |  | 0.7366 |

## tii_ssrc_23

- EDA sürümü: eda-v3
- Test görünümleri: {'heldout': {'rows': 2465884, 'benign': 240, 'attack': 2465644}, 'within': {'rows': 240, 'benign': 240, 'attack': 0}, 'all': {'rows': 2465884, 'benign': 240, 'attack': 2465644}}
- Label shuffle AUC, 5 tekrar (ortalama 0.5 civarı olmalı; tek bir saldırı kümesi testi dolduruyorsa tek tek tekrarlar 0.5'ten uzaklaşabilir): {'heldout': {'mean': 0.3635, 'min': 0.1686, 'max': 0.6664}, 'within': None, 'all': {'mean': 0.3635, 'min': 0.1686, 'max': 0.6664}}
- Saldırı test satırlarının train'de neredeyse aynısının olma oranı (log ölçekte yuvarlanmış feature vektörü): {'heldout': 0.2829, 'within': None, 'all': 0.2829}

**Uyarılar:** Held-out saldırı satırlarının %28.3'inin train'de neredeyse aynısı var.

Held-out test sınıfları: DoS (2,018,153), Information Gathering (373,170), Mirai (72,335), Bruteforce (1,986), Benign (240)

Within test sınıfları: Benign (240)

En güçlü tek feature'lar (derinliği 3 ağaç, binary macro-F1):

| feature | heldout_f1 | within_f1 | all_f1 |
|---|---|---|---|
| Fwd Packet Length Min | 0.8507 |  | 0.8507 |
| Bwd Bytes/Bulk Avg | 0.6298 |  | 0.6298 |
| Bwd Bulk Rate Avg | 0.5423 |  | 0.5423 |
| Bwd Packet/Bulk Avg | 0.5327 |  | 0.5327 |
| Packet Length Max | 0.5223 |  | 0.5223 |
| Fwd Packet Length Std | 0.5186 |  | 0.5186 |
| Bwd Packet Length Std | 0.5126 |  | 0.5126 |
| Bwd Packet Length Max | 0.5113 |  | 0.5113 |
| Fwd Header Length | 0.511 |  | 0.511 |
| Bwd IAT Std | 0.5106 |  | 0.5106 |
