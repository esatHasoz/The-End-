# A5 özet (a5-v1.4)

Koşu sayısı: 52. Açıklamalar `test:heldout` split'inde hesaplandı.

## Sahte ipucu testi (RQ2 cevap anahtarı)

`uses_cue`: aynı test görünümünde (heldout; değerlendirilemiyorsa all) no_inject ile with_inj_spurious karşılaştırması. ΔF1 ≥ 0.05 ya da ΔFPR ≥ 0.01 (Wilson %95 aralıkları ayrık) ise model ipucunu kullanıyor sayılır. Fark aynı eşikleri ters yönde aşarsa (ipucuyla eğitilen model held-out'ta daha iyi) ya da no_inject modelinin held-out ROC-AUC'si 0.6 altındaysa durum 'belirsiz' olur ve doğru/yanlış sayımına girmez. Bir yöntem ipucunu ilk 3 sırada gösterirse 'buldu' sayılır.

_yok_

## Yöntem güvenilirliği

_yok_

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
| cicids2017_corrected | binary     |            0.069 |           0.128 |                0.980 |                  0.115 |                       0.672 |                0.081 |                     0.946 |                0.160 |                     0.796 |           -0.191 |           0.118 |                  0.203 |                0.060 |                0.222 |            0.986 |               0.003 |
| cicids2017_corrected | multiclass |            0.188 |           0.213 |                0.994 |                  0.080 |                       0.494 |                0.078 |                     0.939 |                0.112 |                     0.869 |            0.169 |           0.273 |                  0.251 |                0.076 |                0.079 |            0.987 |               0.003 |
| cicids2017_orig      | binary     |            0.177 |           0.223 |                0.981 |                  0.196 |                       0.626 |                0.095 |                     0.930 |                0.141 |                     0.837 |           -0.070 |           0.165 |                  0.197 |                0.191 |                0.310 |            0.982 |               0.009 |
| cicids2017_orig      | multiclass |            0.324 |           0.323 |                0.991 |                  0.203 |                       0.758 |                0.104 |                     0.907 |                0.131 |                     0.844 |            0.084 |          -0.097 |                  0.383 |                0.302 |                0.339 |            0.987 |               0.007 |

## Yöntemler arası uyum (no_inject ortalaması)

| a           | b           |   spearman |   top10_overlap |
|:------------|:------------|-----------:|----------------:|
| lime_cont   | lime_disc   |      0.491 |           0.556 |
| lime_cont   | model       |      0.478 |           0.425 |
| lime_cont   | permutation |      0.185 |           0.450 |
| lime_cont   | shap        |      0.605 |           0.525 |
| lime_disc   | model       |      0.415 |           0.408 |
| lime_disc   | permutation |      0.152 |           0.388 |
| lime_disc   | shap        |      0.480 |           0.463 |
| model       | permutation |      0.216 |           0.400 |
| model       | shap        |      0.877 |           0.670 |
| permutation | shap        |      0.274 |           0.473 |

## Sınıf bazında parmak izi payı (SHAP, no_inject, en yüksek 20)

| dataset              | task       | model    | class    |   n |   fingerprint_share |   shortcut_share | top5                                                                                                                    |
|:---------------------|:-----------|:---------|:---------|----:|--------------------:|-----------------:|:------------------------------------------------------------------------------------------------------------------------|
| cicids2017_orig      | multiclass | mlp      | PortScan | 100 |               0.557 |            0.557 | Destination Port*, Init_Win_bytes_forward*, min_seg_size_forward, PSH Flag Count, Protocol                              |
| cicids2017_orig      | binary     | dtree    | PortScan | 500 |               0.460 |            0.460 | Destination Port*, Fwd Packet Length Max, Bwd Packet Length Mean, Init_Win_bytes_backward*, Fwd Header Length           |
| cicids2017_orig      | multiclass | lightgbm | BENIGN   | 500 |               0.444 |            0.444 | Destination Port*, Bwd Packet Length Std, Init_Win_bytes_forward*, Bwd Packet Length Min, Init_Win_bytes_backward*      |
| cicids2017_orig      | binary     | dtree    | BENIGN   | 500 |               0.415 |            0.415 | Init_Win_bytes_backward*, Destination Port*, Bwd Packet Length Std, Bwd Packets/s, Bwd Packet Length Mean               |
| cicids2017_corrected | multiclass | mlp      | PortScan | 100 |               0.409 |            0.409 | Dst Port*, Fwd Packet Length Mean, Fwd Seg Size Min, Subflow Fwd Bytes, Total Length of Fwd Packet                      |
| cicids2017_orig      | multiclass | dtree    | PortScan | 500 |               0.399 |            0.399 | Destination Port*, Subflow Bwd Bytes, Bwd Packet Length Mean, min_seg_size_forward, Flow IAT Max                        |
| cicids2017_orig      | multiclass | dtree    | BENIGN   | 500 |               0.359 |            0.359 | Destination Port*, Bwd Packet Length Std, Fwd Packet Length Max, Source Port*, Bwd Packet Length Mean                   |
| cicids2017_orig      | binary     | lightgbm | PortScan | 500 |               0.351 |            0.351 | Bwd Packet Length Mean, Destination Port*, Source Port*, PSH Flag Count, Init_Win_bytes_backward*                       |
| cicids2017_orig      | binary     | lightgbm | BENIGN   | 500 |               0.330 |            0.330 | Bwd Packet Length Std, Destination Port*, Init_Win_bytes_backward*, Bwd Packet Length Mean, Average Packet Size         |
| cicids2017_orig      | multiclass | ebm      | BENIGN   | 500 |               0.322 |            0.322 | Destination Port*, Source Port*, Init_Win_bytes_forward*, min_seg_size_forward, Protocol                                |
| cicids2017_corrected | binary     | lightgbm | PortScan | 500 |               0.293 |            0.293 | Flow Duration, Dst Port*, Fwd Seg Size Min, Bwd Packet Length Std, Bwd Init Win Bytes*                                  |
| cicids2017_corrected | binary     | lightgbm | BENIGN   | 500 |               0.293 |            0.293 | Bwd Packet Length Std, Bwd Init Win Bytes*, Dst Port*, Bwd Packet Length Mean, Flow Packets/s                           |
| cicids2017_orig      | multiclass | mlp      | BENIGN   | 100 |               0.276 |            0.276 | Protocol, Destination Port*, PSH Flag Count, Source Port*, Init_Win_bytes_forward*                                      |
| cicids2017_corrected | multiclass | lightgbm | BENIGN   | 500 |               0.258 |            0.258 | ACK Flag Count, Dst Port*, Fwd Header Length, Bwd Init Win Bytes*, FWD Init Win Bytes*                                  |
| cicids2017_orig      | multiclass | rf       | BENIGN   | 150 |               0.233 |            0.233 | Destination Port*, Init_Win_bytes_forward*, Init_Win_bytes_backward*, min_seg_size_forward, Source Port*                |
| cicids2017_orig      | binary     | rf       | PortScan | 150 |               0.228 |            0.228 | Destination Port*, PSH Flag Count, Source Port*, Fwd Packet Length Max, Fwd Packet Length Mean                          |
| cicids2017_orig      | binary     | rf       | BENIGN   | 150 |               0.216 |            0.216 | Destination Port*, Bwd Packet Length Std, Bwd Packet Length Mean, Total Length of Bwd Packets, Init_Win_bytes_backward* |
| cicids2017_corrected | multiclass | dtree    | PortScan | 500 |               0.208 |            0.208 | Fwd Packet Length Mean, Fwd Packet Length Max, Dst Port*, Down/Up Ratio, Fwd IAT Min                                    |
| cicids2017_corrected | multiclass | ebm      | BENIGN   | 500 |               0.208 |            0.208 | Bwd Init Win Bytes*, Fwd Seg Size Min, Protocol, FWD Init Win Bytes*, RST Flag Count                                    |
| cicids2017_corrected | multiclass | dtree    | BENIGN   | 500 |               0.204 |            0.204 | Total Length of Bwd Packet, Dst Port*, Bwd Packet Length Mean, Total Length of Fwd Packet, Bwd Header Length            |

`*` = fingerprint feature

## Uyarılar

- yok
