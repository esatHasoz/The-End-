# A5 özet (a5-v1.4)

Koşu sayısı: 91. Açıklamalar `val` split'inde hesaplandı.

## Sahte ipucu testi (RQ2 cevap anahtarı)

`uses_cue`: aynı test görünümünde (heldout; değerlendirilemiyorsa all) no_inject ile with_inj_spurious karşılaştırması. ΔF1 ≥ 0.05 ya da ΔFPR ≥ 0.01 (Wilson %95 aralıkları ayrık) ise model ipucunu kullanıyor sayılır. Fark aynı eşikleri ters yönde aşarsa (ipucuyla eğitilen model held-out'ta daha iyi) ya da no_inject modelinin held-out ROC-AUC'si 0.6 altındaysa durum 'belirsiz' olur ve doğru/yanlış sayımına girmez. Bir yöntem ipucunu ilk 3 sırada gösterirse 'buldu' sayılır.

| dataset     | task       | model    | view    |   delta_f1 |   delta_fpr |   n_benign | cue_status   |   roc_auc_no_inject |   cue_flip_rate |   rank_model |   rank_shap |   rank_permutation |   rank_lime_disc |   rank_lime_cont |
|:------------|:-----------|:---------|:--------|-----------:|------------:|-----------:|:-------------|--------------------:|----------------:|-------------:|------------:|-------------------:|-----------------:|-----------------:|
| 5g_nidd     | binary     | dtree    | heldout |      0.020 |       0.002 |      18847 | kullanmıyor  |               0.993 |           0.016 |        1.000 |           1 |                 10 |          nan     |          nan     |
| 5g_nidd     | binary     | ebm      | heldout |      0.003 |       0.011 |      18847 | kullanıyor   |               1.000 |           0.011 |        2.000 |           2 |                  2 |            2.000 |            2.000 |
| 5g_nidd     | binary     | iforest  | heldout |     -0.005 |       0.017 |      18847 | belirsiz     |               0.377 |           0.004 |      nan     |           1 |                  1 |          nan     |          nan     |
| 5g_nidd     | binary     | lightgbm | heldout |      0.004 |       0.011 |      18847 | kullanıyor   |               1.000 |           0.011 |        1.000 |           1 |                  6 |            2.000 |            2.000 |
| 5g_nidd     | binary     | logreg   | heldout |      0.136 |       0.086 |      18847 | kullanıyor   |               0.975 |           0.101 |        2.000 |           1 |                  3 |          nan     |          nan     |
| 5g_nidd     | binary     | mlp      | heldout |      0.008 |       0.004 |      18847 | kullanmıyor  |               0.992 |           0.003 |      nan     |           4 |                 14 |           25.000 |            5.000 |
| 5g_nidd     | binary     | rf       | heldout |      0.003 |       0.010 |      18847 | kullanıyor   |               1.000 |           0.009 |        1.000 |           1 |                  2 |            3.000 |            3.000 |
| 5g_nidd     | multiclass | dtree    | heldout |      0.010 |      -0.004 |      18847 | kullanmıyor  |               0.986 |           0.001 |        7.000 |           7 |                 15 |          nan     |          nan     |
| 5g_nidd     | multiclass | ebm      | heldout |      0.006 |       0.038 |      18847 | kullanıyor   |               1.000 |           0.009 |       13.000 |          12 |                  8 |            1.000 |            3.000 |
| 5g_nidd     | multiclass | lightgbm | heldout |      0.005 |       0.008 |      18847 | kullanmıyor  |               1.000 |           0.002 |        3.000 |           7 |                 10 |            5.000 |           16.000 |
| 5g_nidd     | multiclass | logreg   | heldout |      0.084 |       0.129 |      18847 | kullanıyor   |               0.964 |           0.041 |       15.000 |          15 |                 19 |          nan     |          nan     |
| 5g_nidd     | multiclass | mlp      | heldout |     -0.008 |       0.004 |      18847 | kullanmıyor  |               0.986 |           0.003 |      nan     |          21 |                 26 |           28.000 |            6.000 |
| 5g_nidd     | multiclass | rf       | heldout |     -0.007 |      -0.002 |      18847 | kullanmıyor  |               1.000 |           0.000 |       14.000 |          15 |                 26 |            3.000 |            3.000 |
| tii_ssrc_23 | binary     | dtree    | heldout |     -0.080 |       0.737 |        240 | kullanıyor   |               0.992 |           0.165 |        1.000 |           1 |                  1 |          nan     |          nan     |
| tii_ssrc_23 | binary     | ebm      | heldout |     -0.331 |       0.046 |        240 | kullanıyor   |               1.000 |           0.032 |        2.000 |           1 |                  2 |            1.000 |            1.000 |
| tii_ssrc_23 | binary     | iforest  | heldout |     -0.005 |      -0.004 |        240 | kullanmıyor  |               0.601 |           0.009 |      nan     |           1 |                  9 |          nan     |          nan     |
| tii_ssrc_23 | binary     | lightgbm | heldout |      0.103 |       0.529 |        240 | kullanıyor   |               1.000 |           0.114 |        1.000 |           1 |                  2 |            2.000 |            3.000 |
| tii_ssrc_23 | binary     | logreg   | heldout |     -0.043 |       0.071 |        240 | kullanıyor   |               0.999 |           0.037 |       34.000 |          15 |                 15 |          nan     |          nan     |
| tii_ssrc_23 | binary     | mlp      | heldout |      0.001 |       0.062 |        240 | kullanıyor   |               1.000 |           0.105 |      nan     |           1 |                  2 |            2.000 |            2.000 |
| tii_ssrc_23 | binary     | rf       | heldout |      0.062 |       0.254 |        240 | kullanıyor   |               1.000 |           0.075 |        1.000 |           1 |                  1 |            1.000 |            1.000 |
| tii_ssrc_23 | multiclass | dtree    | heldout |     -0.196 |       0.300 |        240 | kullanıyor   |               0.993 |           0.190 |        1.000 |           1 |                  2 |          nan     |          nan     |
| tii_ssrc_23 | multiclass | ebm      | heldout |     -0.120 |       0.075 |        240 | kullanıyor   |               1.000 |           0.144 |        3.000 |           3 |                  1 |            1.000 |            1.000 |
| tii_ssrc_23 | multiclass | lightgbm | heldout |      0.278 |       0.646 |        240 | kullanıyor   |               1.000 |           0.253 |        1.000 |           2 |                  2 |            1.000 |            7.000 |
| tii_ssrc_23 | multiclass | logreg   | heldout |     -0.013 |       0.150 |        240 | kullanıyor   |               1.000 |           0.133 |       20.000 |           9 |                 12 |          nan     |          nan     |
| tii_ssrc_23 | multiclass | mlp      | heldout |      0.107 |       0.104 |        240 | kullanıyor   |               1.000 |           0.201 |      nan     |           1 |                  1 |            1.000 |            1.000 |
| tii_ssrc_23 | multiclass | rf       | heldout |     -0.121 |       0.058 |        240 | kullanıyor   |               1.000 |           0.053 |        1.000 |           2 |                  2 |            1.000 |            2.000 |

## Yöntem güvenilirliği

| method      |   TP |   FN |   FP |   TN |   recall_when_used |   false_alarm_when_unused |   median_rank_when_used |
|:------------|-----:|-----:|-----:|-----:|-------------------:|--------------------------:|------------------------:|
| model       |   12 |    4 |    2 |    2 |              0.750 |                     0.500 |                   1.500 |
| shap        |   14 |    4 |    2 |    5 |              0.778 |                     0.286 |                   1.000 |
| permutation |   13 |    5 |    0 |    7 |              0.722 |                     0.000 |                   2.000 |
| lime_disc   |   12 |    0 |    1 |    3 |              1.000 |                     0.250 |                   1.000 |
| lime_cont   |   11 |    1 |    1 |    3 |              0.917 |                     0.250 |                   2.000 |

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
| 5g_nidd     | binary     |            0.629 |           0.571 |                0.995 |                  0.698 |                       0.839 |                0.389 |                     0.958 |                0.346 |                     0.750 |            0.326 |           0.379 |                  0.361 |                0.294 |                0.234 |            0.991 |               0.010 |
| 5g_nidd     | multiclass |            0.291 |           0.315 |                0.995 |                  0.428 |                       0.735 |                0.294 |                     0.960 |                0.280 |                     0.921 |            0.586 |           0.487 |                  0.421 |                0.319 |                0.494 |            0.988 |               0.018 |
| tii_ssrc_23 | binary     |            0.172 |           0.239 |                0.986 |                  0.383 |                       0.641 |                0.161 |                     0.811 |                0.165 |                     0.843 |            0.276 |           0.373 |                  0.319 |                0.437 |                0.430 |            0.983 |               0.002 |
| tii_ssrc_23 | multiclass |            0.362 |           0.330 |                0.994 |                  0.530 |                       0.806 |                0.120 |                     0.872 |                0.158 |                     0.871 |            0.285 |           0.371 |                  0.367 |                0.192 |                0.328 |            0.987 |               0.011 |

## Yöntemler arası uyum (no_inject ortalaması)

| a           | b           |   spearman |   top10_overlap |
|:------------|:------------|-----------:|----------------:|
| lime_cont   | lime_disc   |      0.594 |           0.650 |
| lime_cont   | model       |      0.690 |           0.633 |
| lime_cont   | permutation |      0.358 |           0.556 |
| lime_cont   | shap        |      0.713 |           0.688 |
| lime_disc   | model       |      0.529 |           0.592 |
| lime_disc   | permutation |      0.308 |           0.475 |
| lime_disc   | shap        |      0.537 |           0.631 |
| model       | permutation |      0.494 |           0.595 |
| model       | shap        |      0.928 |           0.800 |
| permutation | shap        |      0.553 |           0.688 |

## Sınıf bazında parmak izi payı (SHAP, no_inject, en yüksek 20)

| dataset     | task       | model    | class                 |   n |   fingerprint_share |   shortcut_share | top5                                                                                       |
|:------------|:-----------|:---------|:----------------------|----:|--------------------:|-----------------:|:-------------------------------------------------------------------------------------------|
| tii_ssrc_23 | multiclass | lightgbm | DoS                   | 200 |               0.996 |            0.996 | Dst Port*, Fwd Packet Length Min, Protocol, Src Port*, Fwd IAT Std                         |
| 5g_nidd     | binary     | dtree    | TCPConnectScan        |  63 |               0.991 |            0.991 | sTtl*, dTtl*, sMeanPktSz, SrcLoad, dMeanPktSz                                              |
| 5g_nidd     | binary     | dtree    | SlowrateDoS           |  63 |               0.983 |            0.983 | sTtl*, dTtl*, sMeanPktSz, dMeanPktSz, SrcLoad                                              |
| 5g_nidd     | binary     | dtree    | SYNScan               |  63 |               0.966 |            0.966 | sTtl*, dTtl*, sMeanPktSz, dMeanPktSz, SrcLoad                                              |
| 5g_nidd     | binary     | lightgbm | TCPConnectScan        |  63 |               0.926 |            0.928 | sTtl*, dTtl*, sMeanPktSz, SrcLoad, TotPkts                                                 |
| tii_ssrc_23 | multiclass | dtree    | DoS                   | 200 |               0.896 |            0.896 | Dst Port*, Fwd Packet Length Max, FWD Init Win Bytes*, Src Port*, Average Packet Size      |
| 5g_nidd     | binary     | dtree    | Benign                | 500 |               0.893 |            0.895 | sTtl*, dTtl*, pLoss, sMeanPktSz, dMeanPktSz                                                |
| 5g_nidd     | binary     | dtree    | UDPScan               |  34 |               0.871 |            0.871 | sTtl*, dTtl*, sMeanPktSz, dMeanPktSz, SrcLoad                                              |
| 5g_nidd     | multiclass | lightgbm | Benign                | 112 |               0.817 |            0.821 | sTtl*, dTtl*, sMeanPktSz, pLoss, SrcBytes                                                  |
| 5g_nidd     | binary     | dtree    | HTTPFlood             |  63 |               0.816 |            0.816 | sTtl*, dTtl*, sMeanPktSz, dMeanPktSz, SrcLoad                                              |
| tii_ssrc_23 | multiclass | dtree    | Information Gathering | 200 |               0.805 |            0.805 | Src Port*, Dst Port*, Flow IAT Min, Bwd Packet Length Max, FWD Init Win Bytes*             |
| 5g_nidd     | multiclass | lightgbm | UDPScan               |  34 |               0.803 |            0.864 | sTtl*, dTtl*, SrcTCPBase, TotPkts, Dur                                                     |
| 5g_nidd     | multiclass | mlp      | SYNScan               |  23 |               0.766 |            0.932 | sHops*, SrcTCPBase, SrcWin*, DstWin*, sMeanPktSz                                           |
| tii_ssrc_23 | multiclass | dtree    | Bruteforce            | 200 |               0.734 |            0.734 | Dst Port*, Bwd Packet Length Max, Fwd Packet Length Std, FWD Init Win Bytes*, Flow IAT Max |
| 5g_nidd     | binary     | lightgbm | Benign                | 500 |               0.727 |            0.770 | sTtl*, dTtl*, DstBytes, pLoss, sMeanPktSz                                                  |
| tii_ssrc_23 | multiclass | lightgbm | Information Gathering | 200 |               0.721 |            0.721 | Src Port*, SYN Flag Count, Flow Bytes/s, Packet Length Max, Fwd Packet Length Max          |
| 5g_nidd     | multiclass | lightgbm | TCPConnectScan        | 112 |               0.711 |            0.714 | SrcWin*, sMeanPktSz, DstBytes, TotBytes, SrcBytes                                          |
| 5g_nidd     | multiclass | mlp      | Benign                |  23 |               0.708 |            0.724 | dHops*, sHops*, sTtl*, SrcWin*, sMeanPktSz                                                 |
| 5g_nidd     | binary     | mlp      | SlowrateDoS           |  13 |               0.696 |            0.772 | dHops*, sHops*, sTtl*, Dur, dTtl*                                                          |
| 5g_nidd     | binary     | mlp      | SYNScan               |  13 |               0.682 |            0.682 | sHops*, dHops*, TotBytes, SrcWin*, sTtl*                                                   |

`*` = fingerprint feature

## Uyarılar

- 5g_nidd | multiclass | no_fingerprint | dtree: prediction_change_rate 0.058 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Dur 0.04, Rate 0.00
- 5g_nidd | multiclass | no_shortcut | dtree: prediction_change_rate 0.068 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Dur 0.06, Rate 0.00
- tii_ssrc_23 | binary | with_inj_spurious | dtree: prediction_change_rate 0.055 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Packet Length Max 0.04, Bwd IAT Max 0.01
