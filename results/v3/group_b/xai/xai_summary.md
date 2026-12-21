# A5 özet (a5-v1.4)

Koşu sayısı: 104. Açıklamalar `val` split'inde hesaplandı.

## Sahte ipucu testi (RQ2 cevap anahtarı)

`uses_cue`: aynı test görünümünde (heldout; değerlendirilemiyorsa all) no_inject ile with_inj_spurious karşılaştırması. ΔF1 ≥ 0.05 ya da ΔFPR ≥ 0.01 (Wilson %95 aralıkları ayrık) ise model ipucunu kullanıyor sayılır. Fark aynı eşikleri ters yönde aşarsa (ipucuyla eğitilen model held-out'ta daha iyi) ya da no_inject modelinin held-out ROC-AUC'si 0.6 altındaysa durum 'belirsiz' olur ve doğru/yanlış sayımına girmez. Bir yöntem ipucunu ilk 3 sırada gösterirse 'buldu' sayılır.

| dataset             | task       | model    | view    |   delta_f1 |   delta_fpr |   n_benign | cue_status   |   roc_auc_no_inject |   cue_flip_rate |   rank_model |   rank_shap |   rank_permutation |   rank_lime_disc |   rank_lime_cont |
|:--------------------|:-----------|:---------|:--------|-----------:|------------:|-----------:|:-------------|--------------------:|----------------:|-------------:|------------:|-------------------:|-----------------:|-----------------:|
| nf3_cse_cic_ids2018 | binary     | dtree    | heldout |      0.026 |       0.086 |     333788 | kullanıyor   |               0.610 |           0.294 |        1.000 |           1 |                  1 |          nan     |          nan     |
| nf3_cse_cic_ids2018 | binary     | ebm      | heldout |      0.184 |       0.064 |     333788 | kullanıyor   |               0.839 |           0.183 |        1.000 |           1 |                  1 |            1.000 |            1.000 |
| nf3_cse_cic_ids2018 | binary     | iforest  | heldout |     -0.000 |       0.001 |     333788 | belirsiz     |               0.425 |           0.003 |      nan     |           1 |                  1 |          nan     |          nan     |
| nf3_cse_cic_ids2018 | binary     | lightgbm | heldout |      0.172 |       0.063 |     333788 | kullanıyor   |               0.849 |           0.188 |        1.000 |           1 |                  1 |            1.000 |            1.000 |
| nf3_cse_cic_ids2018 | binary     | logreg   | heldout |      0.185 |       0.089 |     333788 | kullanıyor   |               0.726 |           0.316 |        6.000 |           6 |                  1 |          nan     |          nan     |
| nf3_cse_cic_ids2018 | binary     | mlp      | heldout |      0.199 |       0.073 |     333788 | kullanıyor   |               0.845 |           0.195 |      nan     |           1 |                  1 |            1.000 |            1.000 |
| nf3_cse_cic_ids2018 | binary     | rf       | heldout |      0.187 |       0.063 |     333788 | kullanıyor   |               0.844 |           0.164 |        1.000 |           1 |                  1 |            1.000 |            1.000 |
| nf3_cse_cic_ids2018 | multiclass | dtree    | heldout |      0.016 |      -0.070 |     333788 | belirsiz     |               0.736 |           0.051 |        4.000 |           8 |                 16 |          nan     |          nan     |
| nf3_cse_cic_ids2018 | multiclass | ebm      | heldout |     -0.050 |      -0.249 |     333788 | belirsiz     |               0.811 |           0.096 |       18.000 |          18 |                  1 |            1.000 |            1.000 |
| nf3_cse_cic_ids2018 | multiclass | lightgbm | heldout |      0.038 |       0.027 |     333788 | kullanıyor   |               0.845 |           0.070 |        2.000 |           1 |                  7 |            1.000 |           11.000 |
| nf3_cse_cic_ids2018 | multiclass | logreg   | heldout |     -0.086 |      -0.306 |     333788 | belirsiz     |               0.781 |           0.090 |       31.000 |          20 |                 18 |          nan     |          nan     |
| nf3_cse_cic_ids2018 | multiclass | mlp      | heldout |     -0.072 |      -0.292 |     333788 | belirsiz     |               0.833 |           0.084 |      nan     |           7 |                  6 |            1.000 |            2.000 |
| nf3_cse_cic_ids2018 | multiclass | rf       | heldout |      0.292 |       0.077 |     333788 | kullanıyor   |               0.767 |           0.067 |        3.000 |           4 |                  1 |            1.000 |            1.000 |
| nf3_unsw_nb15       | binary     | dtree    | heldout |      0.004 |      -0.000 |    1037516 | kullanmıyor  |               1.000 |           0.005 |        3.000 |           4 |                  2 |          nan     |          nan     |
| nf3_unsw_nb15       | binary     | ebm      | heldout |     -0.002 |      -0.001 |    1037516 | kullanmıyor  |               1.000 |           0.000 |        2.000 |           2 |                 48 |            1.000 |            1.000 |
| nf3_unsw_nb15       | binary     | iforest  | heldout |     -0.001 |       0.000 |    1037516 | kullanmıyor  |               0.823 |           0.002 |      nan     |           1 |                  1 |          nan     |          nan     |
| nf3_unsw_nb15       | binary     | lightgbm | heldout |      0.001 |      -0.001 |    1037516 | kullanmıyor  |               1.000 |           0.000 |        4.000 |           3 |                 48 |            4.000 |            3.000 |
| nf3_unsw_nb15       | binary     | logreg   | heldout |      0.007 |       0.000 |    1037516 | kullanmıyor  |               0.999 |           0.017 |       14.000 |           2 |                  7 |          nan     |          nan     |
| nf3_unsw_nb15       | binary     | mlp      | heldout |      0.002 |      -0.000 |    1037516 | kullanmıyor  |               1.000 |           0.000 |      nan     |           3 |                  6 |            1.000 |            4.000 |
| nf3_unsw_nb15       | binary     | rf       | heldout |     -0.000 |      -0.000 |    1037516 | kullanmıyor  |               1.000 |           0.000 |        4.000 |           6 |                 48 |            5.000 |            3.000 |
| nf3_unsw_nb15       | multiclass | dtree    | heldout |      0.019 |       0.000 |    1037516 | kullanmıyor  |               0.999 |           0.005 |       39.000 |          40 |                 30 |          nan     |          nan     |
| nf3_unsw_nb15       | multiclass | ebm      | heldout |      0.014 |      -0.000 |    1037516 | kullanmıyor  |               1.000 |           0.014 |       18.000 |          18 |                 28 |            2.000 |            2.000 |
| nf3_unsw_nb15       | multiclass | lightgbm | heldout |      0.001 |      -0.000 |    1037516 | kullanmıyor  |               1.000 |           0.005 |       43.000 |           8 |                 32 |           21.000 |           25.000 |
| nf3_unsw_nb15       | multiclass | logreg   | heldout |      0.028 |       0.000 |    1037516 | kullanmıyor  |               0.999 |           0.038 |       46.000 |          38 |                 43 |          nan     |          nan     |
| nf3_unsw_nb15       | multiclass | mlp      | heldout |      0.062 |       0.000 |    1037516 | kullanıyor   |               0.999 |           0.044 |      nan     |          27 |                 41 |            8.000 |           25.000 |
| nf3_unsw_nb15       | multiclass | rf       | heldout |      0.004 |      -0.000 |    1037516 | kullanmıyor  |               1.000 |           0.008 |       21.000 |          21 |                 33 |            5.000 |            5.000 |

## Yöntem güvenilirliği

| method      |   TP |   FN |   FP |   TN |   recall_when_used |   false_alarm_when_unused |   median_rank_when_used |
|:------------|-----:|-----:|-----:|-----:|-------------------:|--------------------------:|------------------------:|
| model       |    6 |    1 |    2 |    8 |              0.857 |                     0.200 |                   1.000 |
| shap        |    6 |    3 |    5 |    7 |              0.667 |                     0.417 |                   1.000 |
| permutation |    7 |    2 |    2 |   10 |              0.778 |                     0.167 |                   1.000 |
| lime_disc   |    6 |    1 |    3 |    4 |              0.857 |                     0.429 |                   1.000 |
| lime_cont   |    5 |    2 |    4 |    3 |              0.714 |                     0.571 |                   1.000 |

## Açıklamaya alınmayan modeller

no_inject modelinin held-out ROC-AUC'si 0.6 altında: model saldırıyı şanstan iyi ayıramıyor, açıklaması RQ2 kanıtı sayılmaz. Bu modeller ortalamalardan, uyumdan ve ipucu sayımından çıkarılır; ham sonuçları xai_summary.csv'de durur.

| dataset             | task   | model   |   roc_auc_no_inject |
|:--------------------|:-------|:--------|--------------------:|
| nf3_cse_cic_ids2018 | binary | iforest |               0.425 |

## Held-out sınıf kapsamı (multiclass)

Held-out testte eğitimdeki sınıfların yarısından azı varsa multiclass held-out sonuçları o birkaç sınıfın ayrımını ölçer; diğer veri setleriyle ortalamaya katılmamalı, ayrı raporlanmalı.

| dataset             | task       | policy   |   n_classes_train |   n_classes_heldout | few_heldout_classes   | heldout_classes                                                              |
|:--------------------|:-----------|:---------|------------------:|--------------------:|:----------------------|:-----------------------------------------------------------------------------|
| nf3_cse_cic_ids2018 | multiclass | main     |                12 |                   3 | True                  | Benign, DDoS_attacks-LOIC-HTTP, Infilteration                                |
| nf3_unsw_nb15       | multiclass | main     |                10 |                   8 | False                 | Benign, Analysis, DoS, Exploits, Fuzzers, Generic, Reconnaissance, Shellcode |

## Ortalama metrikler (no_inject, main, açıklamaya alınan modeller)

| dataset             | task       |   fp_share_model |   fp_share_shap |   half_spearman_shap |   fp_share_permutation |   half_spearman_permutation |   fp_share_lime_disc |   half_spearman_lime_disc |   fp_share_lime_cont |   half_spearman_lime_cont |   faith_k5_model |   faith_k5_shap |   faith_k5_permutation |   faith_k5_lime_disc |   faith_k5_lime_cont |   local_spearman |   local_change_rate |
|:--------------------|:-----------|-----------------:|----------------:|---------------------:|-----------------------:|----------------------------:|---------------------:|--------------------------:|---------------------:|--------------------------:|-----------------:|----------------:|-----------------------:|---------------------:|---------------------:|-----------------:|--------------------:|
| nf3_cse_cic_ids2018 | binary     |            0.324 |           0.298 |                0.995 |                  0.320 |                       0.689 |                0.173 |                     0.898 |                0.180 |                     0.903 |            0.199 |           0.159 |                  0.196 |                0.044 |                0.106 |            0.976 |               0.019 |
| nf3_cse_cic_ids2018 | multiclass |            0.315 |           0.299 |                0.995 |                  0.368 |                       0.772 |                0.158 |                     0.814 |                0.169 |                     0.847 |            0.375 |           0.345 |                  0.351 |                0.156 |                0.147 |            0.976 |               0.031 |
| nf3_unsw_nb15       | binary     |            0.649 |           0.565 |                0.989 |                  0.770 |                       0.616 |                0.365 |                     0.739 |                0.377 |                     0.771 |            0.562 |           0.531 |                  0.342 |                0.619 |                0.655 |            0.987 |               0.001 |
| nf3_unsw_nb15       | multiclass |            0.237 |           0.283 |                0.991 |                  0.236 |                       0.733 |                0.223 |                     0.867 |                0.231 |                     0.920 |            0.321 |           0.327 |                  0.342 |                0.386 |                0.444 |            0.986 |               0.030 |

## Yöntemler arası uyum (no_inject ortalaması)

| a           | b           |   spearman |   top10_overlap |
|:------------|:------------|-----------:|----------------:|
| lime_cont   | lime_disc   |      0.583 |           0.644 |
| lime_cont   | model       |      0.616 |           0.583 |
| lime_cont   | permutation |      0.423 |           0.469 |
| lime_cont   | shap        |      0.699 |           0.612 |
| lime_disc   | model       |      0.462 |           0.500 |
| lime_disc   | permutation |      0.362 |           0.444 |
| lime_disc   | shap        |      0.494 |           0.544 |
| model       | permutation |      0.631 |           0.595 |
| model       | shap        |      0.918 |           0.810 |
| permutation | shap        |      0.627 |           0.648 |

## Sınıf bazında parmak izi payı (SHAP, no_inject, en yüksek 20)

| dataset             | task       | model    | class          |   n |   fingerprint_share |   shortcut_share | top5                                                                                        |
|:--------------------|:-----------|:---------|:---------------|----:|--------------------:|-----------------:|:--------------------------------------------------------------------------------------------|
| nf3_unsw_nb15       | binary     | dtree    | Benign         | 500 |               0.999 |            0.999 | MAX_TTL*, L4_DST_PORT*, SHORTEST_FLOW_PKT, TCP_WIN_MAX_IN*, DST_TO_SRC_IAT_STDDEV           |
| nf3_unsw_nb15       | binary     | dtree    | Reconnaissance |  56 |               0.998 |            0.999 | MAX_TTL*, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV, SHORTEST_FLOW_PKT, TCP_WIN_MAX_IN*           |
| nf3_unsw_nb15       | binary     | dtree    | Analysis       |  47 |               0.997 |            0.998 | MAX_TTL*, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV, TCP_WIN_MAX_IN*, SHORTEST_FLOW_PKT           |
| nf3_unsw_nb15       | multiclass | dtree    | Benign         | 100 |               0.996 |            0.996 | MIN_TTL*, MAX_TTL*, TCP_WIN_MAX_IN*, PROTOCOL, RETRANSMITTED_OUT_BYTES                      |
| nf3_unsw_nb15       | binary     | dtree    | Exploits       |  56 |               0.990 |            0.998 | MAX_TTL*, SHORTEST_FLOW_PKT, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV, TCP_WIN_MAX_IN*           |
| nf3_unsw_nb15       | binary     | dtree    | Backdoor       |  56 |               0.958 |            0.995 | MAX_TTL*, SHORTEST_FLOW_PKT, NUM_PKTS_128_TO_256_BYTES, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV |
| nf3_unsw_nb15       | binary     | dtree    | Worms          |  19 |               0.951 |            0.998 | MAX_TTL*, SHORTEST_FLOW_PKT, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV, TCP_WIN_MAX_IN*           |
| nf3_cse_cic_ids2018 | multiclass | dtree    | FTP-BruteForce |  84 |               0.950 |            0.950 | L4_DST_PORT*, IN_PKTS, MIN_IP_PKT_LEN, L4_SRC_PORT*, DST_TO_SRC_AVG_THROUGHPUT              |
| nf3_unsw_nb15       | multiclass | lightgbm | Benign         | 100 |               0.948 |            0.948 | MIN_TTL*, SERVER_TCP_FLAGS, MAX_TTL*, OUT_BYTES, L7_PROTO                                   |
| nf3_cse_cic_ids2018 | multiclass | lightgbm | FTP-BruteForce |  84 |               0.939 |            0.939 | L4_DST_PORT*, TCP_WIN_MAX_IN*, TCP_FLAGS, L7_PROTO, L4_SRC_PORT*                            |
| nf3_unsw_nb15       | binary     | lightgbm | Reconnaissance |  56 |               0.930 |            0.976 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, MAX_TTL*, L4_DST_PORT*                          |
| nf3_unsw_nb15       | binary     | lightgbm | Worms          |  19 |               0.926 |            0.975 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, L4_DST_PORT*, SHORTEST_FLOW_PKT                 |
| nf3_unsw_nb15       | binary     | lightgbm | Shellcode      |  49 |               0.925 |            0.968 | MIN_TTL*, MIN_IP_PKT_LEN, L4_DST_PORT*, MAX_TTL*, SERVER_TCP_FLAGS                          |
| nf3_unsw_nb15       | binary     | lightgbm | Backdoor       |  56 |               0.925 |            0.975 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, MAX_TTL*, SHORTEST_FLOW_PKT                     |
| nf3_unsw_nb15       | binary     | lightgbm | Fuzzers        |  56 |               0.922 |            0.972 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, SHORTEST_FLOW_PKT, MAX_TTL*                     |
| nf3_unsw_nb15       | binary     | lightgbm | Exploits       |  56 |               0.915 |            0.968 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, L4_DST_PORT*, LONGEST_FLOW_PKT                  |
| nf3_unsw_nb15       | binary     | lightgbm | Generic        |  56 |               0.914 |            0.967 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, SHORTEST_FLOW_PKT, LONGEST_FLOW_PKT             |
| nf3_unsw_nb15       | binary     | lightgbm | DoS            |  56 |               0.913 |            0.966 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, SHORTEST_FLOW_PKT, LONGEST_FLOW_PKT             |
| nf3_unsw_nb15       | binary     | lightgbm | Analysis       |  47 |               0.912 |            0.966 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, L4_DST_PORT*, LONGEST_FLOW_PKT                  |
| nf3_unsw_nb15       | binary     | dtree    | Generic        |  56 |               0.910 |            0.997 | MAX_TTL*, SHORTEST_FLOW_PKT, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV, NUM_PKTS_128_TO_256_BYTES |

`*` = fingerprint feature

## Uyarılar

- nf3_cse_cic_ids2018 | multiclass | no_fingerprint | dtree: prediction_change_rate 0.153 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: LONGEST_FLOW_PKT 0.07, OUT_BYTES 0.01, FLOW_DURATION_MILLISECONDS 0.01, SRC_TO_DST_AVG_THROUGHPUT 0.01, DST_TO_SRC_AVG_THROUGHPUT 0.01
- nf3_cse_cic_ids2018 | multiclass | no_fingerprint | rf: SHAP süre sınırı (240s): 291 satırdan 280 satır açıklandı
- nf3_cse_cic_ids2018 | multiclass | no_inject | rf: SHAP süre sınırı (240s): 291 satırdan 160 satır açıklandı
- nf3_cse_cic_ids2018 | multiclass | no_shortcut | dtree: prediction_change_rate 0.079 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: DST_TO_SRC_AVG_THROUGHPUT 0.01, OUT_BYTES 0.00, FLOW_DURATION_MILLISECONDS 0.00, DURATION_IN 0.00, DURATION_OUT 0.00
- nf3_cse_cic_ids2018 | multiclass | no_shortcut | lightgbm: prediction_change_rate 0.054 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: SRC_TO_DST_AVG_THROUGHPUT 0.01, FLOW_DURATION_MILLISECONDS 0.00, DST_TO_SRC_AVG_THROUGHPUT 0.00
- nf3_cse_cic_ids2018 | multiclass | no_shortcut | rf: SHAP süre sınırı (240s): 291 satırdan 280 satır açıklandı
