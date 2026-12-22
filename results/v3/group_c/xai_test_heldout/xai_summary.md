# A5 özet (a5-v1.4)

Koşu sayısı: 65. Açıklamalar `test:heldout` split'inde hesaplandı.

## Sahte ipucu testi (RQ2 cevap anahtarı)

`uses_cue`: aynı test görünümünde (heldout; değerlendirilemiyorsa all) no_inject ile with_inj_spurious karşılaştırması. ΔF1 ≥ 0.05 ya da ΔFPR ≥ 0.01 (Wilson %95 aralıkları ayrık) ise model ipucunu kullanıyor sayılır. Fark aynı eşikleri ters yönde aşarsa (ipucuyla eğitilen model held-out'ta daha iyi) ya da no_inject modelinin held-out ROC-AUC'si 0.6 altındaysa durum 'belirsiz' olur ve doğru/yanlış sayımına girmez. Bir yöntem ipucunu ilk 3 sırada gösterirse 'buldu' sayılır.

_yok_

## Yöntem güvenilirliği

_yok_

## Açıklamaya alınmayan modeller

no_inject modelinin held-out ROC-AUC'si 0.6 altında: model saldırıyı şanstan iyi ayıramıyor, açıklaması RQ2 kanıtı sayılmaz. Bu modeller ortalamalardan, uyumdan ve ipucu sayımından çıkarılır; ham sonuçları xai_summary.csv'de durur.

| dataset   | task   | model   |   roc_auc_no_inject |
|:----------|:-------|:--------|--------------------:|
| 5g_nidd   | binary | iforest |               0.377 |

## Held-out sınıf kapsamı (multiclass)

Held-out testte eğitimdeki sınıfların yarısından azı varsa multiclass held-out sonuçları o birkaç sınıfın ayrımını ölçer; diğer veri setleriyle ortalamaya katılmamalı, ayrı raporlanmalı.

| dataset     | task       | policy   |   n_classes_train |   n_classes_heldout | few_heldout_classes   | heldout_classes                                                                                 |
|:------------|:-----------|:---------|------------------:|--------------------:|:----------------------|:------------------------------------------------------------------------------------------------|
| 5g_nidd     | multiclass | main     |                 9 |                   9 | False                 | Benign, HTTPFlood, ICMPFlood, SYNFlood, SYNScan, SlowrateDoS, TCPConnectScan, UDPFlood, UDPScan |
| tii_ssrc_23 | multiclass | main     |                 5 |                   5 | False                 | Benign, Bruteforce, DoS, Information Gathering, Mirai                                           |

## Ortalama metrikler (no_inject, main, açıklamaya alınan modeller)

| dataset     | task       |   fp_share_model |   fp_share_shap |   half_spearman_shap |   fp_share_permutation |   half_spearman_permutation |   fp_share_lime_disc |   half_spearman_lime_disc |   fp_share_lime_cont |   half_spearman_lime_cont |   faith_k5_model |   faith_k5_shap |   faith_k5_permutation |   faith_k5_lime_disc |   faith_k5_lime_cont |   local_spearman |   local_change_rate |
|:------------|:-----------|-----------------:|----------------:|---------------------:|-----------------------:|----------------------------:|---------------------:|--------------------------:|---------------------:|--------------------------:|-----------------:|----------------:|-----------------------:|---------------------:|---------------------:|-----------------:|--------------------:|
| 5g_nidd     | binary     |            0.629 |           0.575 |                0.986 |                  0.720 |                       0.816 |                0.386 |                     0.954 |                0.332 |                     0.847 |            0.342 |           0.422 |                  0.330 |                0.312 |                0.175 |            0.988 |               0.009 |
| 5g_nidd     | multiclass |            0.291 |           0.315 |                0.998 |                  0.425 |                       0.777 |                0.295 |                     0.950 |                0.273 |                     0.948 |            0.581 |           0.578 |                  0.510 |                0.287 |                0.358 |            0.990 |               0.015 |
| tii_ssrc_23 | binary     |            0.172 |           0.242 |                0.985 |                  0.375 |                       0.745 |                0.150 |                     0.904 |                0.175 |                     0.860 |            0.315 |           0.375 |                  0.261 |                0.394 |                0.430 |            0.977 |               0.006 |
| tii_ssrc_23 | multiclass |            0.362 |           0.342 |                0.992 |                  0.463 |                       0.855 |                0.117 |                     0.905 |                0.172 |                     0.891 |            0.264 |           0.291 |                  0.287 |                0.182 |                0.217 |            0.988 |               0.009 |

## Yöntemler arası uyum (no_inject ortalaması)

| a           | b           |   spearman |   top10_overlap |
|:------------|:------------|-----------:|----------------:|
| lime_cont   | lime_disc   |      0.549 |           0.669 |
| lime_cont   | model       |      0.704 |           0.650 |
| lime_cont   | permutation |      0.350 |           0.550 |
| lime_cont   | shap        |      0.721 |           0.688 |
| lime_disc   | model       |      0.457 |           0.617 |
| lime_disc   | permutation |      0.318 |           0.469 |
| lime_disc   | shap        |      0.469 |           0.650 |
| model       | permutation |      0.485 |           0.590 |
| model       | shap        |      0.934 |           0.795 |
| permutation | shap        |      0.521 |           0.652 |

## Sınıf bazında parmak izi payı (SHAP, no_inject, en yüksek 20)

| dataset     | task       | model    | class                 |   n |   fingerprint_share |   shortcut_share | top5                                                                                     |
|:------------|:-----------|:---------|:----------------------|----:|--------------------:|-----------------:|:-----------------------------------------------------------------------------------------|
| tii_ssrc_23 | multiclass | lightgbm | DoS                   | 200 |               0.999 |            0.999 | Dst Port*, Protocol, Fwd IAT Std, Flow IAT Max, Idle Max                                 |
| 5g_nidd     | binary     | dtree    | TCPConnectScan        |  63 |               0.991 |            0.991 | sTtl*, dTtl*, sMeanPktSz, SrcLoad, dMeanPktSz                                            |
| 5g_nidd     | binary     | dtree    | SYNScan               |  63 |               0.972 |            0.972 | sTtl*, dTtl*, sMeanPktSz, dMeanPktSz, SrcLoad                                            |
| 5g_nidd     | binary     | dtree    | SlowrateDoS           |  63 |               0.954 |            0.954 | sTtl*, dTtl*, sMeanPktSz, dMeanPktSz, SrcLoad                                            |
| 5g_nidd     | binary     | lightgbm | TCPConnectScan        |  63 |               0.924 |            0.927 | sTtl*, dTtl*, sMeanPktSz, SrcLoad, TotPkts                                               |
| 5g_nidd     | binary     | dtree    | HTTPFlood             |  63 |               0.922 |            0.922 | sTtl*, dTtl*, sMeanPktSz, dMeanPktSz, SrcLoad                                            |
| 5g_nidd     | binary     | dtree    | Benign                | 500 |               0.908 |            0.910 | sTtl*, dTtl*, pLoss, sMeanPktSz, dMeanPktSz                                              |
| tii_ssrc_23 | multiclass | dtree    | DoS                   | 200 |               0.908 |            0.908 | Dst Port*, Fwd Packet Length Max, Average Packet Size, Fwd Packet Length Mean, Src Port* |
| 5g_nidd     | binary     | dtree    | UDPScan               |  63 |               0.869 |            0.869 | sTtl*, dTtl*, sMeanPktSz, dMeanPktSz, SrcLoad                                            |
| tii_ssrc_23 | multiclass | dtree    | Information Gathering | 200 |               0.851 |            0.851 | Src Port*, Dst Port*, Flow IAT Min, FWD Init Win Bytes*, Bwd Packet Length Max           |
| 5g_nidd     | multiclass | lightgbm | Benign                | 112 |               0.821 |            0.826 | dTtl*, sTtl*, sMeanPktSz, pLoss, SrcWin*                                                 |
| 5g_nidd     | multiclass | lightgbm | UDPScan               | 112 |               0.811 |            0.869 | sTtl*, dTtl*, SrcTCPBase, TotPkts, Dur                                                   |
| tii_ssrc_23 | multiclass | lightgbm | Information Gathering | 200 |               0.783 |            0.783 | Src Port*, Flow Bytes/s, Packet Length Max, Fwd Packet Length Max, FWD Init Win Bytes*   |
| 5g_nidd     | multiclass | mlp      | SYNScan               |  23 |               0.763 |            0.910 | sHops*, SrcTCPBase, SrcWin*, sMeanPktSz, sTtl*                                           |
| 5g_nidd     | binary     | lightgbm | Benign                | 500 |               0.727 |            0.771 | sTtl*, dTtl*, DstBytes, TcpRtt, sMeanPktSz                                               |
| 5g_nidd     | multiclass | lightgbm | TCPConnectScan        | 112 |               0.705 |            0.709 | SrcWin*, sMeanPktSz, DstBytes, TotBytes, SrcBytes                                        |
| 5g_nidd     | binary     | mlp      | SYNFlood              |  13 |               0.673 |            0.703 | SrcWin*, dHops*, TotBytes, dTtl*, SrcPkts                                                |
| 5g_nidd     | multiclass | mlp      | UDPScan               |  23 |               0.671 |            0.791 | sHops*, SrcWin*, Rate, SrcTCPBase, DstWin*                                               |
| 5g_nidd     | multiclass | lightgbm | SYNFlood              | 112 |               0.650 |            0.652 | SrcWin*, sMeanPktSz, DstWin*, sHops*, SynAck                                             |
| 5g_nidd     | binary     | mlp      | SYNScan               |  13 |               0.647 |            0.647 | sHops*, dHops*, TotBytes, sTtl*, SrcWin*                                                 |

`*` = fingerprint feature

## Uyarılar

- 5g_nidd | binary | no_inject | lightgbm: prediction_change_rate 0.054 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Dur 0.01, sMeanPktSz 0.01
