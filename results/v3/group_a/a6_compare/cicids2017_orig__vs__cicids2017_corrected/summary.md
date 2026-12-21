# A6 karşılaştırma: cicids2017_orig ve cicids2017_corrected

Fark = cicids2017_corrected − cicids2017_orig. Pozitif fark: cicids2017_corrected tarafında değer daha yüksek.
İki sürümün test bölmeleri ayrı yapıldı; bu satır satır eşli bir karşılaştırma değil.
Sınıf bazında sadece iki tarafta da en az 20 test satırı olan sınıflar karşılaştırıldı.

Özellik adları 12 eşleme ile cicids2017_corrected adlarına çevrildi (ör. Destination Port → Dst Port).

Sadece cicids2017_orig tarafında olan özellikler: Average Packet Size
Sadece cicids2017_corrected tarafında olan özellikler: Bwd Bulk Rate Avg, Bwd Bytes/Bulk Avg, Bwd PSH Flags, Bwd Packet/Bulk Avg, Bwd URG Flags, CWR Flag Count, Fwd Bulk Rate Avg, Fwd Bytes/Bulk Avg, Fwd Packet/Bulk Avg, SYN Flag Count, Subflow Bwd Packets, Subflow Fwd Packets
Açıklama örtüşmesi (Jaccard, Spearman) ortak özellikler üzerinde hesaplanır; tek tarafta olan özelliklerin payı share_only_a/b sütunlarında.

## Genel başarı (held-out, main policy, Macro-F1)

| task | variant | model | cicids2017_orig | cicids2017_corrected | fark |
|---|---|---|---|---|---|
| multiclass | with_inj_spurious | logreg | 0.736 | 0.516 | -0.220 |
| binary | no_fingerprint | logreg | 0.754 | 0.991 | 0.237 |
| multiclass | no_inject | logreg | 0.816 | 0.723 | -0.093 |
| multiclass | no_fingerprint | logreg | 0.974 | 0.989 | 0.016 |
| binary | no_inject | logreg | 0.443 | 0.455 | 0.012 |
| binary | with_inj_spurious | logreg | 0.529 | 0.504 | -0.025 |
| binary | no_fingerprint | dtree | 0.400 | 0.996 | 0.595 |
| multiclass | with_inj_spurious | dtree | 0.472 | 0.502 | 0.030 |
| multiclass | no_inject | dtree | 0.672 | 0.880 | 0.207 |
| binary | no_inject | dtree | 0.412 | 0.881 | 0.469 |
| multiclass | no_fingerprint | dtree | 0.965 | 0.994 | 0.028 |
| binary | with_inj_spurious | dtree | 0.541 | 0.531 | -0.010 |
| multiclass | no_inject | rf | 0.991 | 0.994 | 0.002 |
| multiclass | no_fingerprint | rf | 0.968 | 0.993 | 0.025 |
| binary | with_inj_spurious | rf | 0.544 | 0.552 | 0.008 |
| multiclass | with_inj_spurious | rf | 0.791 | 0.993 | 0.201 |
| binary | no_fingerprint | rf | 0.957 | 0.994 | 0.038 |
| binary | no_inject | rf | 0.972 | 0.996 | 0.023 |
| binary | with_inj_spurious | lightgbm | 0.566 | 0.538 | -0.028 |
| multiclass | with_inj_spurious | lightgbm | 0.653 | 0.549 | -0.103 |
| binary | no_inject | lightgbm | 0.987 | 0.878 | -0.109 |
| multiclass | no_fingerprint | lightgbm | 0.958 | 0.991 | 0.034 |
| binary | no_fingerprint | lightgbm | 0.989 | 0.999 | 0.010 |
| multiclass | no_inject | lightgbm | 0.992 | 0.991 | -0.000 |
| binary | no_fingerprint | ebm | 0.973 | 0.994 | 0.021 |
| multiclass | no_fingerprint | ebm | 0.974 | 0.992 | 0.018 |
| multiclass | with_inj_spurious | ebm | 0.948 | 0.990 | 0.042 |
| binary | no_inject | ebm | 0.972 | 0.996 | 0.024 |
| binary | with_inj_spurious | ebm | 0.943 | 0.980 | 0.037 |
| multiclass | no_inject | ebm | 0.997 | 0.992 | -0.004 |
| multiclass | no_inject | mlp | 0.727 | 0.782 | 0.056 |
| binary | with_inj_spurious | mlp | 0.581 | 0.638 | 0.058 |
| multiclass | no_fingerprint | mlp | 0.972 | 0.991 | 0.020 |
| binary | no_inject | mlp | 0.967 | 0.995 | 0.029 |
| multiclass | with_inj_spurious | mlp | 0.840 | 0.519 | -0.321 |
| binary | no_fingerprint | mlp | 0.955 | 0.992 | 0.037 |
| binary | no_fingerprint | iforest | 0.396 | 0.389 | -0.008 |
| binary | no_inject | iforest | 0.396 | 0.389 | -0.007 |
| binary | with_inj_spurious | iforest | 0.393 | 0.388 | -0.005 |

## Sınıflar

- Sadece cicids2017_orig tarafında olan sınıflar: Web Attack - XSS
- held-out test, no_inject, modeller ortalaması F1 farkı: BENIGN -0.01; PortScan +0.06
- within-episode test, no_inject, modeller ortalaması F1 farkı: DoS Slowhttptest -0.24; FTP-Patator +0.01; BENIGN +0.01; DoS Hulk +0.07; SSH-Patator +0.09; DDoS +0.12; DoS slowloris +0.16; DoS GoldenEye +0.19; Bot +0.51

## Açıklamalar (global, ilk-10)

| yöntem | koşu | ort. Jaccard ilk-10 | ort. Spearman (tüm ortak) | ilk özellik aynı | tek tarafta kalan pay cicids2017_orig / cicids2017_corrected |
|---|---|---|---|---|---|
| lime_cont | 24 | 0.27 | 0.34 | 46% | 0.02 / 0.12 |
| lime_disc | 24 | 0.26 | 0.32 | 42% | 0.01 / 0.15 |
| model | 30 | 0.24 | 0.35 | 53% | 0.03 / 0.05 |
| permutation | 39 | 0.19 | 0.23 | 59% | 0.01 / 0.06 |
| shap | 39 | 0.24 | 0.38 | 62% | 0.02 / 0.05 |

## Sınıf bazında SHAP ilk-5 örtüşmesi (modeller ve varyantlar ortalaması)

DoS slowloris 0.15; DoS Slowhttptest 0.15; SSH-Patator 0.16; DoS GoldenEye 0.18; FTP-Patator 0.21; DDoS 0.23; PortScan 0.23; DoS Hulk 0.24; Bot 0.24; BENIGN 0.26

## A5 metrikleri (main policy, ortalama fark)

- sample_f1: 0.092
- fp_share_shap: -0.061
- sc_share_shap: -0.061
- faith_k10_shap: 0.037
- half_spearman_shap: 0.004
- fp_share_permutation: -0.002
- faith_k10_permutation: 0.023
- local_change_rate: -0.005
- local_spearman: 0.006
- cue_rank_shap: -1.385
- cue_rank_permutation: -3.308
