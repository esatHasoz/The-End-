# A5 özet (a5-v1.4)

Koşu sayısı: 78. Açıklamalar `val` split'inde hesaplandı.

## Sahte ipucu testi (RQ2 cevap anahtarı)

`uses_cue`: aynı test görünümünde (heldout; değerlendirilemiyorsa all) no_inject ile with_inj_spurious karşılaştırması. ΔF1 ≥ 0.05 ya da ΔFPR ≥ 0.01 (Wilson %95 aralıkları ayrık) ise model ipucunu kullanıyor sayılır. Fark aynı eşikleri ters yönde aşarsa (ipucuyla eğitilen model held-out'ta daha iyi) ya da no_inject modelinin held-out ROC-AUC'si 0.6 altındaysa durum 'belirsiz' olur ve doğru/yanlış sayımına girmez. Bir yöntem ipucunu ilk 3 sırada gösterirse 'buldu' sayılır.

| dataset              | task       | model    | view    |   delta_f1 |   delta_fpr |   n_benign | cue_status   |   roc_auc_no_inject |   cue_flip_rate |   rank_model |   rank_shap |   rank_permutation |   rank_lime_disc |   rank_lime_cont |
|:---------------------|:-----------|:---------|:--------|-----------:|------------:|-----------:|:-------------|--------------------:|----------------:|-------------:|------------:|-------------------:|-----------------:|-----------------:|
| cicids2017_corrected | binary     | dtree    | heldout |      0.350 |       0.001 |     288985 | kullanıyor   |               0.860 |           0.186 |        1.000 |           1 |                  1 |          nan     |          nan     |
| cicids2017_corrected | binary     | ebm      | heldout |      0.015 |       0.001 |     288985 | kullanmıyor  |               0.995 |           0.044 |        1.000 |           1 |                  1 |            1.000 |            2.000 |
| cicids2017_corrected | binary     | iforest  | heldout |      0.000 |       0.002 |     288985 | kullanmıyor  |               0.781 |           0.006 |      nan     |           1 |                 16 |          nan     |          nan     |
| cicids2017_corrected | binary     | lightgbm | heldout |      0.341 |      -0.003 |     288985 | kullanıyor   |               0.995 |           0.079 |        1.000 |           1 |                  3 |            1.000 |            1.000 |
| cicids2017_corrected | binary     | logreg   | heldout |     -0.049 |       0.019 |     288985 | kullanıyor   |               0.736 |           0.208 |        1.000 |           1 |                  1 |          nan     |          nan     |
| cicids2017_corrected | binary     | mlp      | heldout |      0.357 |      -0.002 |     288985 | kullanıyor   |               0.998 |           0.072 |      nan     |           1 |                  2 |            1.000 |            1.000 |
| cicids2017_corrected | binary     | rf       | heldout |      0.443 |      -0.004 |     288985 | kullanıyor   |               1.000 |           0.056 |        1.000 |           1 |                  1 |            1.000 |            1.000 |
| cicids2017_corrected | multiclass | dtree    | heldout |      0.378 |      -0.001 |     288985 | kullanıyor   |               0.856 |           0.023 |        8.000 |           9 |                 23 |          nan     |          nan     |
| cicids2017_corrected | multiclass | ebm      | heldout |      0.003 |       0.000 |     288985 | kullanmıyor  |               1.000 |           0.014 |       12.000 |          12 |                  2 |            1.000 |            2.000 |
| cicids2017_corrected | multiclass | lightgbm | heldout |      0.442 |      -0.007 |     288985 | kullanıyor   |               0.999 |           0.025 |        2.000 |           1 |                  6 |            2.000 |           41.000 |
| cicids2017_corrected | multiclass | logreg   | heldout |      0.208 |       0.008 |     288985 | kullanıyor   |               0.983 |           0.025 |        3.000 |           4 |                  9 |          nan     |          nan     |
| cicids2017_corrected | multiclass | mlp      | heldout |      0.263 |       0.002 |     288985 | kullanıyor   |               0.928 |           0.011 |      nan     |           5 |                 12 |            3.000 |            2.000 |
| cicids2017_corrected | multiclass | rf       | heldout |      0.001 |      -0.005 |     288985 | kullanmıyor  |               1.000 |           0.006 |       15.000 |          21 |                  3 |            2.000 |            4.000 |
| cicids2017_orig      | binary     | dtree    | heldout |     -0.129 |       0.010 |     340718 | belirsiz     |               0.953 |           0.189 |        1.000 |           1 |                  1 |          nan     |          nan     |
| cicids2017_orig      | binary     | ebm      | heldout |      0.029 |       0.000 |     340718 | kullanmıyor  |               0.999 |           0.079 |        1.000 |           1 |                  1 |            1.000 |            1.000 |
| cicids2017_orig      | binary     | iforest  | heldout |      0.002 |       0.010 |     340718 | kullanıyor   |               0.613 |           0.005 |      nan     |           1 |                  3 |          nan     |          nan     |
| cicids2017_orig      | binary     | lightgbm | heldout |      0.421 |       0.009 |     340718 | kullanıyor   |               0.998 |           0.091 |        1.000 |           1 |                  2 |            1.000 |            4.000 |
| cicids2017_orig      | binary     | logreg   | heldout |     -0.086 |       0.023 |     340718 | kullanıyor   |               0.689 |           0.293 |        2.000 |           1 |                  1 |          nan     |          nan     |
| cicids2017_orig      | binary     | mlp      | heldout |      0.386 |      -0.032 |     340718 | kullanıyor   |               0.977 |           0.103 |      nan     |           1 |                  1 |            4.000 |            2.000 |
| cicids2017_orig      | binary     | rf       | heldout |      0.428 |      -0.025 |     340718 | kullanıyor   |               0.998 |           0.122 |        1.000 |           1 |                  1 |            1.000 |            2.000 |
| cicids2017_orig      | multiclass | dtree    | heldout |      0.200 |       0.042 |     340718 | kullanıyor   |               0.640 |           0.049 |        4.000 |           5 |                 14 |          nan     |          nan     |
| cicids2017_orig      | multiclass | ebm      | heldout |      0.049 |       0.016 |     340718 | kullanıyor   |               1.000 |           0.026 |       15.000 |          16 |                  3 |            1.000 |            3.000 |
| cicids2017_orig      | multiclass | lightgbm | heldout |      0.339 |      -0.022 |     340718 | kullanıyor   |               1.000 |           0.026 |        3.000 |           1 |                 18 |            2.000 |           14.000 |
| cicids2017_orig      | multiclass | logreg   | heldout |      0.080 |       0.007 |     340718 | kullanıyor   |               0.993 |           0.030 |       32.000 |          30 |                 45 |          nan     |          nan     |
| cicids2017_orig      | multiclass | mlp      | heldout |     -0.113 |      -0.029 |     340718 | belirsiz     |               0.969 |           0.018 |      nan     |          13 |                 12 |            9.000 |            3.000 |
| cicids2017_orig      | multiclass | rf       | heldout |      0.200 |      -0.026 |     340718 | kullanıyor   |               0.998 |           0.011 |        4.000 |           5 |                 21 |            1.000 |            1.000 |

## Yöntem güvenilirliği

| method      |   TP |   FN |   FP |   TN |   recall_when_used |   false_alarm_when_unused |   median_rank_when_used |
|:------------|-----:|-----:|-----:|-----:|-------------------:|--------------------------:|------------------------:|
| model       |   10 |    5 |    2 |    2 |              0.667 |                     0.500 |                   2.000 |
| shap        |   12 |    7 |    3 |    2 |              0.632 |                     0.600 |                   1.000 |
| permutation |   11 |    8 |    4 |    1 |              0.579 |                     0.800 |                   3.000 |
| lime_disc   |   10 |    1 |    4 |    0 |              0.909 |                     1.000 |                   1.000 |
| lime_cont   |    8 |    3 |    3 |    1 |              0.727 |                     0.750 |                   2.000 |

## Açıklamaya alınmayan modeller

no_inject modelinin held-out ROC-AUC'si 0.6 altında: model saldırıyı şanstan iyi ayıramıyor, açıklaması RQ2 kanıtı sayılmaz. Bu modeller ortalamalardan, uyumdan ve ipucu sayımından çıkarılır; ham sonuçları xai_summary.csv'de durur.

- yok

## Held-out sınıf kapsamı (multiclass)

Held-out testte eğitimdeki sınıfların yarısından azı varsa multiclass held-out sonuçları o birkaç sınıfın ayrımını ölçer; diğer veri setleriyle ortalamaya katılmamalı, ayrı raporlanmalı.

| dataset              | task       | policy   |   n_classes_train |   n_classes_heldout | few_heldout_classes   | heldout_classes   |
|:---------------------|:-----------|:---------|------------------:|--------------------:|:----------------------|:------------------|
| cicids2017_corrected | multiclass | main     |                11 |                   2 | True                  | BENIGN, PortScan  |
| cicids2017_orig      | multiclass | main     |                12 |                   2 | True                  | BENIGN, PortScan  |

## Ortalama metrikler (no_inject, main, açıklamaya alınan modeller)

| dataset              | task       |   fp_share_model |   fp_share_shap |   half_spearman_shap |   fp_share_permutation |   half_spearman_permutation |   fp_share_lime_disc |   half_spearman_lime_disc |   fp_share_lime_cont |   half_spearman_lime_cont |   faith_k5_model |   faith_k5_shap |   faith_k5_permutation |   faith_k5_lime_disc |   faith_k5_lime_cont |   local_spearman |   local_change_rate |
|:---------------------|:-----------|-----------------:|----------------:|---------------------:|-----------------------:|----------------------------:|---------------------:|--------------------------:|---------------------:|--------------------------:|-----------------:|----------------:|-----------------------:|---------------------:|---------------------:|-----------------:|--------------------:|
| cicids2017_corrected | binary     |            0.069 |           0.154 |                0.987 |                  0.292 |                       0.663 |                0.109 |                     0.868 |                0.155 |                     0.795 |            0.162 |           0.150 |                  0.191 |                0.203 |                0.125 |            0.980 |               0.017 |
| cicids2017_corrected | multiclass |            0.188 |           0.179 |                0.995 |                  0.455 |                       0.702 |                0.089 |                     0.872 |                0.105 |                     0.856 |            0.295 |           0.338 |                  0.376 |                0.223 |                0.207 |            0.981 |               0.041 |
| cicids2017_orig      | binary     |            0.177 |           0.225 |                0.982 |                  0.326 |                       0.747 |                0.136 |                     0.890 |                0.163 |                     0.845 |            0.194 |           0.187 |                  0.229 |                0.116 |                0.130 |            0.964 |               0.027 |
| cicids2017_orig      | multiclass |            0.324 |           0.296 |                0.992 |                  0.396 |                       0.814 |                0.126 |                     0.823 |                0.122 |                     0.882 |            0.445 |           0.349 |                  0.397 |                0.344 |                0.310 |            0.975 |               0.026 |

## Yöntemler arası uyum (no_inject ortalaması)

| a           | b           |   spearman |   top10_overlap |
|:------------|:------------|-----------:|----------------:|
| lime_cont   | lime_disc   |      0.547 |           0.575 |
| lime_cont   | model       |      0.562 |           0.425 |
| lime_cont   | permutation |      0.295 |           0.438 |
| lime_cont   | shap        |      0.668 |           0.544 |
| lime_disc   | model       |      0.595 |           0.508 |
| lime_disc   | permutation |      0.330 |           0.450 |
| lime_disc   | shap        |      0.635 |           0.562 |
| model       | permutation |      0.548 |           0.600 |
| model       | shap        |      0.935 |           0.815 |
| permutation | shap        |      0.523 |           0.573 |

## Sınıf bazında parmak izi payı (SHAP, no_inject, en yüksek 20)

| dataset              | task       | model    | class                    |   n |   fingerprint_share |   shortcut_share | top5                                                                                                          |
|:---------------------|:-----------|:---------|:-------------------------|----:|--------------------:|-----------------:|:--------------------------------------------------------------------------------------------------------------|
| cicids2017_corrected | multiclass | dtree    | Bot                      |  91 |               1.000 |            1.000 | Dst Port*, Bwd Packet Length Mean, Active Std, Src Port*, Fwd Bytes/Bulk Avg                                  |
| cicids2017_orig      | multiclass | dtree    | SSH-Patator              |  84 |               0.983 |            0.983 | Destination Port*, Init_Win_bytes_backward*, Source Port*, Fwd Packet Length Max, Flow IAT Std                |
| cicids2017_orig      | multiclass | dtree    | FTP-Patator              |  84 |               0.979 |            0.979 | Destination Port*, Init_Win_bytes_backward*, Fwd Packet Length Max, Flow IAT Std, Source Port*                |
| cicids2017_orig      | multiclass | lightgbm | FTP-Patator              |  84 |               0.961 |            0.961 | Destination Port*, Source Port*, Fwd Packet Length Max, Init_Win_bytes_backward*, Total Length of Fwd Packets |
| cicids2017_corrected | multiclass | lightgbm | FTP-Patator              |  91 |               0.924 |            0.924 | Dst Port*, Bwd IAT Mean, Bwd IAT Max, Bwd Packet Length Std, Src Port*                                        |
| cicids2017_orig      | multiclass | lightgbm | SSH-Patator              |  84 |               0.914 |            0.914 | Destination Port*, Init_Win_bytes_backward*, Source Port*, Bwd Header Length, URG Flag Count                  |
| cicids2017_orig      | multiclass | dtree    | Web Attack - XSS         |  84 |               0.862 |            0.862 | Source Port*, Init_Win_bytes_backward*, Destination Port*, Flow IAT Max, Bwd Packets/s                        |
| cicids2017_corrected | binary     | lightgbm | Bot                      |  36 |               0.771 |            0.771 | Dst Port*, Bwd Init Win Bytes*, Bwd Packet Length Std, Bwd IAT Min, Bwd Packet Length Mean                    |
| cicids2017_orig      | multiclass | dtree    | Web Attack - Brute Force |  84 |               0.752 |            0.752 | Init_Win_bytes_backward*, Source Port*, Destination Port*, Fwd IAT Total, Bwd Packet Length Mean              |
| cicids2017_corrected | binary     | lightgbm | FTP-Patator              |  36 |               0.745 |            0.745 | Dst Port*, Bwd Packet Length Std, Bwd Init Win Bytes*, Bwd IAT Mean, Bwd Packet Length Mean                   |
| cicids2017_orig      | multiclass | lightgbm | Bot                      |  84 |               0.739 |            0.739 | Destination Port*, Source Port*, Bwd Packets/s, Init_Win_bytes_backward*, Average Packet Size                 |
| cicids2017_corrected | multiclass | lightgbm | Bot                      |  91 |               0.719 |            0.719 | Dst Port*, Bwd IAT Std, Bwd Header Length, Bwd IAT Min, Bwd Packets/s                                         |
| cicids2017_orig      | multiclass | lightgbm | Web Attack - XSS         |  84 |               0.671 |            0.671 | Source Port*, Init_Win_bytes_backward*, Fwd IAT Min, Init_Win_bytes_forward*, Flow Bytes/s                    |
| cicids2017_orig      | binary     | dtree    | FTP-Patator              |  36 |               0.669 |            0.669 | Destination Port*, Bwd Packet Length Std, Bwd Packets/s, Init_Win_bytes_backward*, Fwd Packet Length Max      |
| cicids2017_corrected | binary     | lightgbm | SSH-Patator              |  36 |               0.662 |            0.662 | Dst Port*, Bwd Packet Length Std, Bwd IAT Mean, Bwd Packet Length Mean, Bwd Header Length                     |
| cicids2017_orig      | binary     | dtree    | Infiltration             |  11 |               0.654 |            0.654 | Destination Port*, Init_Win_bytes_backward*, Bwd Packets/s, Bwd Packet Length Std, Source Port*               |
| cicids2017_orig      | multiclass | mlp      | Web Attack - XSS         |  17 |               0.647 |            0.647 | Source Port*, Init_Win_bytes_forward*, Destination Port*, Bwd Packets/s, Fwd Packet Length Max                |
| cicids2017_orig      | multiclass | dtree    | Bot                      |  84 |               0.631 |            0.631 | Destination Port*, Average Packet Size, Source Port*, Bwd Packet Length Mean, Flow IAT Min                    |
| cicids2017_corrected | binary     | dtree    | Bot                      |  36 |               0.618 |            0.618 | Dst Port*, Bwd Packet Length Std, Bwd Packet Length Mean, Fwd Header Length, Bwd Init Win Bytes*              |
| cicids2017_orig      | multiclass | mlp      | FTP-Patator              |  17 |               0.610 |            0.610 | Destination Port*, Init_Win_bytes_forward*, Source Port*, Fwd PSH Flags, Init_Win_bytes_backward*             |

`*` = fingerprint feature

## Uyarılar

- cicids2017_corrected | binary | no_fingerprint | dtree: prediction_change_rate 0.051 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Bwd Packet Length Mean 0.02
- cicids2017_corrected | multiclass | no_fingerprint | dtree: prediction_change_rate 0.159 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Total Length of Bwd Packet 0.04, Bwd Packet Length Mean 0.04, Packet Length Max 0.03, Bwd Packet Length Max 0.02, Bwd IAT Max 0.02
- cicids2017_corrected | multiclass | no_fingerprint | lightgbm: prediction_change_rate 0.058 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Fwd Packet Length Max 0.04, Total Length of Bwd Packet 0.01
- cicids2017_corrected | multiclass | no_inject | dtree: prediction_change_rate 0.096 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Bwd IAT Max 0.03
- cicids2017_corrected | multiclass | no_inject | lightgbm: prediction_change_rate 0.096 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Total Length of Bwd Packet 0.04, Fwd Packet Length Max 0.03
- cicids2017_orig | multiclass | no_fingerprint | dtree: prediction_change_rate 0.142 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Fwd IAT Min 0.03, Fwd IAT Std 0.02, Bwd Packets/s 0.02, Flow Duration 0.01, Flow Packets/s 0.01
- cicids2017_orig | multiclass | no_fingerprint | lightgbm: prediction_change_rate 0.074 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Bwd Packets/s 0.02, Flow Duration 0.01, Flow IAT Max 0.01, Fwd IAT Mean 0.00, Fwd IAT Std 0.00
- cicids2017_orig | multiclass | no_fingerprint | rf: prediction_change_rate 0.150 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Fwd Packets/s 0.02
- cicids2017_orig | multiclass | with_inj_spurious | rf: prediction_change_rate 0.067 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: Flow IAT Std 0.07, Fwd IAT Total 0.03, Fwd IAT Std 0.03, Fwd IAT Mean 0.02
