# A5 özet (a5-v1.2)

Koşu sayısı: 48. Açıklamalar `val` split'inde hesaplandı.

## Sahte ipucu testi (RQ2 cevap anahtarı)

`uses_cue`: aynı test görünümünde (heldout; değerlendirilemiyorsa all) no_inject ile with_inj_spurious karşılaştırması. ΔF1 ≥ 0.05 ya da ΔFPR ≥ 0.01 (Wilson %95 aralıkları ayrık) ise model ipucunu kullanıyor sayılır. Bir yöntem ipucunu ilk 3 sırada gösterirse 'buldu' sayılır.

| dataset              | task       | model    | view    |   delta_f1 |   delta_fpr |   n_benign | uses_cue   |   cue_flip_rate |   rank_model |   rank_shap |   rank_permutation |   rank_lime_disc |   rank_lime_cont |
|:---------------------|:-----------|:---------|:--------|-----------:|------------:|-----------:|:-----------|----------------:|-------------:|------------:|-------------------:|-----------------:|-----------------:|
| cicids2017_corrected | binary     | dtree    | heldout |      0.350 |       0.001 |     288985 | True       |           0.186 |            1 |           1 |                  1 |          nan     |          nan     |
| cicids2017_corrected | binary     | lightgbm | heldout |      0.341 |      -0.003 |     288985 | True       |           0.079 |            1 |           1 |                  3 |            1.000 |            1.000 |
| cicids2017_corrected | binary     | logreg   | heldout |     -0.049 |       0.019 |     288985 | True       |           0.208 |            1 |           1 |                  1 |          nan     |          nan     |
| cicids2017_corrected | binary     | rf       | heldout |      0.443 |      -0.004 |     288985 | True       |           0.056 |            1 |           1 |                  1 |            1.000 |            1.000 |
| cicids2017_corrected | multiclass | dtree    | heldout |      0.378 |      -0.001 |     288985 | True       |           0.023 |            8 |           9 |                 23 |          nan     |          nan     |
| cicids2017_corrected | multiclass | lightgbm | heldout |      0.442 |      -0.007 |     288985 | True       |           0.025 |            2 |           1 |                  6 |            2.000 |           41.000 |
| cicids2017_corrected | multiclass | logreg   | heldout |      0.208 |       0.008 |     288985 | True       |           0.025 |            3 |           4 |                  9 |          nan     |          nan     |
| cicids2017_corrected | multiclass | rf       | heldout |      0.001 |      -0.005 |     288985 | False      |           0.006 |           15 |          21 |                  3 |            2.000 |            4.000 |
| cicids2017_orig      | binary     | dtree    | heldout |     -0.129 |       0.010 |     340718 | False      |           0.189 |            1 |           1 |                  1 |          nan     |          nan     |
| cicids2017_orig      | binary     | lightgbm | heldout |      0.421 |       0.009 |     340718 | True       |           0.091 |            1 |           1 |                  2 |            1.000 |            4.000 |
| cicids2017_orig      | binary     | logreg   | heldout |     -0.086 |       0.023 |     340718 | True       |           0.293 |            2 |           1 |                  1 |          nan     |          nan     |
| cicids2017_orig      | binary     | rf       | heldout |      0.428 |      -0.025 |     340718 | True       |           0.122 |            1 |           1 |                  1 |            1.000 |            2.000 |
| cicids2017_orig      | multiclass | dtree    | heldout |      0.200 |       0.042 |     340718 | True       |           0.049 |            4 |           5 |                 14 |          nan     |          nan     |
| cicids2017_orig      | multiclass | lightgbm | heldout |      0.339 |      -0.022 |     340718 | True       |           0.026 |            3 |           1 |                 18 |            2.000 |           14.000 |
| cicids2017_orig      | multiclass | logreg   | heldout |      0.080 |       0.007 |     340718 | True       |           0.030 |           32 |          30 |                 45 |          nan     |          nan     |
| cicids2017_orig      | multiclass | rf       | heldout |      0.200 |      -0.026 |     340718 | True       |           0.011 |            4 |           5 |                 21 |            1.000 |            1.000 |

## Yöntem güvenilirliği

| method      |   TP |   FN |   FP |   TN |   recall_when_used |   false_alarm_when_unused |   median_rank_when_used |
|:------------|-----:|-----:|-----:|-----:|-------------------:|--------------------------:|------------------------:|
| model       |   10 |    4 |    1 |    1 |              0.714 |                     0.500 |                   2.000 |
| shap        |    9 |    5 |    1 |    1 |              0.643 |                     0.500 |                   1.000 |
| permutation |    7 |    7 |    2 |    0 |              0.500 |                     1.000 |                   4.500 |
| lime_disc   |    7 |    0 |    1 |    0 |              1.000 |                     1.000 |                   1.000 |
| lime_cont   |    4 |    3 |    0 |    1 |              0.571 |                     0.000 |                   2.000 |

## Ortalama metrikler (no_inject, main)

| dataset              | task       |   fp_share_model |   fp_share_shap |   half_spearman_shap |   fp_share_permutation |   half_spearman_permutation |   fp_share_lime_disc |   half_spearman_lime_disc |   fp_share_lime_cont |   half_spearman_lime_cont |   faith_k5_model |   faith_k5_shap |   faith_k5_permutation |   faith_k5_lime_disc |   faith_k5_lime_cont |   local_spearman |   local_change_rate |
|:---------------------|:-----------|-----------------:|----------------:|---------------------:|-----------------------:|----------------------------:|---------------------:|--------------------------:|---------------------:|--------------------------:|-----------------:|----------------:|-----------------------:|---------------------:|---------------------:|-----------------:|--------------------:|
| cicids2017_corrected | binary     |            0.046 |           0.174 |                0.995 |                  0.287 |                       0.632 |                0.140 |                     0.797 |                0.213 |                     0.657 |            0.205 |           0.235 |                  0.240 |                0.325 |                0.210 |            0.993 |               0.015 |
| cicids2017_corrected | multiclass |            0.192 |           0.173 |                0.998 |                  0.395 |                       0.784 |                0.090 |                     0.893 |                0.113 |                     0.850 |            0.317 |           0.359 |                  0.416 |                0.244 |                0.286 |            0.990 |               0.059 |
| cicids2017_orig      | binary     |            0.176 |           0.267 |                0.998 |                  0.431 |                       0.758 |                0.175 |                     0.830 |                0.211 |                     0.772 |            0.224 |           0.272 |                  0.305 |                0.156 |                0.138 |            0.972 |               0.035 |
| cicids2017_orig      | multiclass |            0.328 |           0.297 |                0.998 |                  0.355 |                       0.907 |                0.118 |                     0.852 |                0.134 |                     0.894 |            0.422 |           0.353 |                  0.422 |                0.363 |                0.221 |            0.983 |               0.031 |

## Yöntemler arası uyum (no_inject ortalaması)

| a           | b           |   spearman |   top10_overlap |
|:------------|:------------|-----------:|----------------:|
| lime_cont   | lime_disc   |      0.505 |           0.613 |
| lime_cont   | model       |      0.603 |           0.475 |
| lime_cont   | permutation |      0.263 |           0.438 |
| lime_cont   | shap        |      0.661 |           0.525 |
| lime_disc   | model       |      0.577 |           0.487 |
| lime_disc   | permutation |      0.300 |           0.450 |
| lime_disc   | shap        |      0.615 |           0.537 |
| model       | permutation |      0.601 |           0.606 |
| model       | shap        |      0.922 |           0.781 |
| permutation | shap        |      0.626 |           0.619 |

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
| cicids2017_orig      | multiclass | dtree    | Bot                      |  84 |               0.631 |            0.631 | Destination Port*, Average Packet Size, Source Port*, Bwd Packet Length Mean, Flow IAT Min                    |
| cicids2017_corrected | binary     | dtree    | Bot                      |  36 |               0.618 |            0.618 | Dst Port*, Bwd Packet Length Std, Bwd Packet Length Mean, Fwd Header Length, Bwd Init Win Bytes*              |
| cicids2017_orig      | binary     | dtree    | SSH-Patator              |  36 |               0.601 |            0.601 | Destination Port*, Bwd Packet Length Std, Fwd Header Length, Fwd Packet Length Max, Bwd Packets/s             |
| cicids2017_corrected | multiclass | logreg   | Bot                      |  91 |               0.596 |            0.596 | Dst Port*, RST Flag Count, Subflow Bwd Bytes, Packet Length Mean, Src Port*                                   |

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
