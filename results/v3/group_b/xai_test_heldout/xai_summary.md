# A5 özet (a5-v1.4)

Koşu sayısı: 78. Açıklamalar `test:heldout` split'inde hesaplandı.

## Sahte ipucu testi (RQ2 cevap anahtarı)

`uses_cue`: aynı test görünümünde (heldout; değerlendirilemiyorsa all) no_inject ile with_inj_spurious karşılaştırması. ΔF1 ≥ 0.05 ya da ΔFPR ≥ 0.01 (Wilson %95 aralıkları ayrık) ise model ipucunu kullanıyor sayılır. Fark aynı eşikleri ters yönde aşarsa (ipucuyla eğitilen model held-out'ta daha iyi) ya da no_inject modelinin held-out ROC-AUC'si 0.6 altındaysa durum 'belirsiz' olur ve doğru/yanlış sayımına girmez. Bir yöntem ipucunu ilk 3 sırada gösterirse 'buldu' sayılır.

_yok_

## Yöntem güvenilirliği

_yok_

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
| nf3_cse_cic_ids2018 | binary     |            0.324 |           0.271 |                0.989 |                  0.280 |                       0.705 |                0.153 |                     0.959 |                0.184 |                     0.896 |            0.088 |           0.063 |                  0.212 |                0.061 |                0.173 |            0.976 |               0.012 |
| nf3_cse_cic_ids2018 | multiclass |            0.315 |           0.259 |                0.993 |                  0.282 |                       0.733 |                0.137 |                     0.929 |                0.184 |                     0.889 |            0.147 |           0.187 |                  0.315 |               -0.000 |                0.027 |            0.984 |               0.033 |
| nf3_unsw_nb15       | binary     |            0.649 |           0.560 |                0.984 |                  0.768 |                       0.804 |                0.337 |                     0.749 |                0.320 |                     0.750 |            0.511 |           0.474 |                  0.525 |                0.562 |                0.600 |            0.984 |               0.000 |
| nf3_unsw_nb15       | multiclass |            0.237 |           0.279 |                0.994 |                  0.298 |                       0.722 |                0.273 |                     0.922 |                0.237 |                     0.896 |            0.224 |           0.325 |                  0.183 |                0.362 |                0.414 |            0.988 |               0.034 |

## Yöntemler arası uyum (no_inject ortalaması)

| a           | b           |   spearman |   top10_overlap |
|:------------|:------------|-----------:|----------------:|
| lime_cont   | lime_disc   |      0.575 |           0.662 |
| lime_cont   | model       |      0.573 |           0.542 |
| lime_cont   | permutation |      0.406 |           0.519 |
| lime_cont   | shap        |      0.679 |           0.619 |
| lime_disc   | model       |      0.345 |           0.483 |
| lime_disc   | permutation |      0.270 |           0.431 |
| lime_disc   | shap        |      0.426 |           0.544 |
| model       | permutation |      0.561 |           0.605 |
| model       | shap        |      0.913 |           0.790 |
| permutation | shap        |      0.598 |           0.628 |

## Sınıf bazında parmak izi payı (SHAP, no_inject, en yüksek 20)

| dataset       | task       | model    | class          |   n |   fingerprint_share |   shortcut_share | top5                                                                                        |
|:--------------|:-----------|:---------|:---------------|----:|--------------------:|-----------------:|:--------------------------------------------------------------------------------------------|
| nf3_unsw_nb15 | binary     | dtree    | Benign         | 500 |               0.999 |            0.999 | MAX_TTL*, SHORTEST_FLOW_PKT, TCP_WIN_MAX_IN*, DST_TO_SRC_IAT_STDDEV, L4_SRC_PORT*           |
| nf3_unsw_nb15 | binary     | dtree    | Analysis       |  72 |               0.997 |            0.998 | MAX_TTL*, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV, NUM_PKTS_128_TO_256_BYTES, TCP_WIN_MAX_IN*   |
| nf3_unsw_nb15 | multiclass | dtree    | Benign         | 125 |               0.993 |            0.993 | MIN_TTL*, MAX_TTL*, DNS_QUERY_TYPE, TCP_WIN_MAX_IN*, RETRANSMITTED_OUT_BYTES                |
| nf3_unsw_nb15 | binary     | dtree    | DoS            |  72 |               0.986 |            0.998 | MAX_TTL*, SHORTEST_FLOW_PKT, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV, TCP_WIN_MAX_IN*           |
| nf3_unsw_nb15 | binary     | dtree    | Reconnaissance |  72 |               0.985 |            0.992 | MAX_TTL*, DNS_QUERY_TYPE, SHORTEST_FLOW_PKT, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV            |
| nf3_unsw_nb15 | binary     | dtree    | Exploits       |  72 |               0.955 |            0.996 | MAX_TTL*, SHORTEST_FLOW_PKT, NUM_PKTS_128_TO_256_BYTES, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV |
| nf3_unsw_nb15 | binary     | dtree    | Fuzzers        |  72 |               0.948 |            0.998 | MAX_TTL*, SHORTEST_FLOW_PKT, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV, TCP_WIN_MAX_IN*           |
| nf3_unsw_nb15 | binary     | lightgbm | Reconnaissance |  72 |               0.928 |            0.975 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, MAX_TTL*, L4_DST_PORT*                          |
| nf3_unsw_nb15 | multiclass | lightgbm | Benign         | 125 |               0.928 |            0.930 | MIN_TTL*, DNS_QUERY_TYPE, SERVER_TCP_FLAGS, MAX_TTL*, IN_BYTES                              |
| nf3_unsw_nb15 | binary     | lightgbm | Fuzzers        |  72 |               0.924 |            0.973 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, MAX_TTL*, SHORTEST_FLOW_PKT                     |
| nf3_unsw_nb15 | binary     | lightgbm | Shellcode      |  72 |               0.923 |            0.970 | MIN_TTL*, MIN_IP_PKT_LEN, L4_DST_PORT*, SERVER_TCP_FLAGS, MAX_TTL*                          |
| nf3_unsw_nb15 | binary     | lightgbm | DoS            |  72 |               0.920 |            0.969 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, L4_DST_PORT*, LONGEST_FLOW_PKT                  |
| nf3_unsw_nb15 | binary     | lightgbm | Exploits       |  72 |               0.916 |            0.967 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, L4_DST_PORT*, SHORTEST_FLOW_PKT                 |
| nf3_unsw_nb15 | binary     | dtree    | Shellcode      |  72 |               0.914 |            0.990 | MAX_TTL*, SHORTEST_FLOW_PKT, NUM_PKTS_128_TO_256_BYTES, L4_SRC_PORT*, DST_TO_SRC_IAT_STDDEV |
| nf3_unsw_nb15 | binary     | lightgbm | Analysis       |  72 |               0.912 |            0.966 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, LONGEST_FLOW_PKT, L4_DST_PORT*                  |
| nf3_unsw_nb15 | binary     | lightgbm | Generic        |  72 |               0.908 |            0.954 | MIN_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, DNS_QUERY_TYPE, L4_DST_PORT*                    |
| nf3_unsw_nb15 | binary     | dtree    | Generic        |  72 |               0.811 |            0.858 | MAX_TTL*, DNS_QUERY_TYPE, SHORTEST_FLOW_PKT, NUM_PKTS_128_TO_256_BYTES, L4_SRC_PORT*        |
| nf3_unsw_nb15 | binary     | lightgbm | Benign         | 500 |               0.777 |            0.809 | MIN_TTL*, SERVER_TCP_FLAGS, L4_DST_PORT*, LONGEST_FLOW_PKT, MIN_IP_PKT_LEN                  |
| nf3_unsw_nb15 | binary     | mlp      | Fuzzers        |  15 |               0.653 |            0.767 | MAX_TTL*, MIN_TTL*, MIN_IP_PKT_LEN, SHORTEST_FLOW_PKT, DST_TO_SRC_IAT_AVG                   |
| nf3_unsw_nb15 | multiclass | mlp      | Benign         |  25 |               0.621 |            0.745 | MIN_TTL*, MAX_TTL*, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, SHORTEST_FLOW_PKT                     |

`*` = fingerprint feature

## Uyarılar

- nf3_cse_cic_ids2018 | multiclass | no_fingerprint | dtree: prediction_change_rate 0.060 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: IN_BYTES 0.01, DST_TO_SRC_AVG_THROUGHPUT 0.01, OUT_BYTES 0.00, SRC_TO_DST_IAT_STDDEV 0.00
- nf3_cse_cic_ids2018 | multiclass | no_fingerprint | lightgbm: prediction_change_rate 0.100 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: IN_BYTES 0.01, SRC_TO_DST_SECOND_BYTES 0.01, DST_TO_SRC_AVG_THROUGHPUT 0.01, OUT_BYTES 0.00, DST_TO_SRC_SECOND_BYTES 0.00
- nf3_cse_cic_ids2018 | multiclass | no_fingerprint | logreg: prediction_change_rate 0.060 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: FLOW_DURATION_MILLISECONDS 0.05, IN_BYTES 0.02, OUT_PKTS 0.02, DST_TO_SRC_AVG_THROUGHPUT 0.02, OUT_BYTES 0.01
- nf3_cse_cic_ids2018 | multiclass | no_fingerprint | rf: SHAP süre sınırı (240s): 300 satırdan 280 satır açıklandı
- nf3_cse_cic_ids2018 | multiclass | no_inject | rf: SHAP süre sınırı (240s): 300 satırdan 160 satır açıklandı
- nf3_cse_cic_ids2018 | multiclass | no_shortcut | lightgbm: prediction_change_rate 0.109 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: OUT_BYTES 0.02, IN_BYTES 0.01, DST_TO_SRC_AVG_THROUGHPUT 0.01, DURATION_OUT 0.00, SRC_TO_DST_AVG_THROUGHPUT 0.00
- nf3_cse_cic_ids2018 | multiclass | no_shortcut | logreg: prediction_change_rate 0.075 > 0.05 (eps 0.0016); en çok değiştiren feature'lar: FLOW_DURATION_MILLISECONDS 0.05, OUT_PKTS 0.05, OUT_BYTES 0.02, NUM_PKTS_UP_TO_128_BYTES 0.02, SRC_TO_DST_AVG_THROUGHPUT 0.01
- nf3_cse_cic_ids2018 | multiclass | no_shortcut | rf: SHAP süre sınırı (240s): 300 satırdan 280 satır açıklandı
