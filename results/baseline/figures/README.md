# A4 sonuç grafikleri: 6 veri seti

Renkler: **mavi = normal model**, **turuncu = + sahte ipucu**, **turkuaz = − parmak izi (TTL, port, TCP pencere)**. Bütün değerler test seti. Paneller: macro-F1 (yüksek iyi), MCC (yüksek iyi), normal trafiğe yanlış alarm, FPR (düşük iyi).

## Ana bulgu: parmak izi çıkarılınca yanlış alarm patlıyor

CIC2018 ve CICIDS2017 orijinalde, multi-class'ta parmak izi çıkarılınca macro-F1 neredeyse aynı kalıyor ama normal trafiğe yanlış alarm birkaç katına çıkıyor: modeller TTL/port/pencereyi normal trafiği tanımak için kullanıyor. **CICIDS2017 corrected'da (düzeltilmiş extractor) bu etki yok.**

![](variants_nf3_cse_cic_ids2018_multiclass.png)
![](variants_cicids2017_orig_multiclass.jpg)
![](variants_cicids2017_corrected_multiclass.jpg)

## Sahte ipucu testi (RQ2 hazırlığı)

Doğrulama → test düşüşü büyükse model sahte ipucunu kullanıyor; sağda ipucunun modelin kendi önem sıralamasındaki yeri.

![](groupB_injection_val_vs_test.png)
![](groupA_injection_val_vs_test.jpg)
![](groupC_injection_val_vs_test.jpg)

## Şüpheli etiketlerin etkisi

![](label_policy_nf3_cse_cic_ids2018.png)
![](label_policy_cicids2017_corrected.jpg)

## Diğer varyant grafikleri

### Group B: NF3
![](variants_nf3_cse_cic_ids2018_binary.png)
![](variants_nf3_unsw_nb15_binary.png)
![](variants_nf3_unsw_nb15_multiclass.png)

### Group A: CICIDS2017
![](variants_cicids2017_orig_binary.jpg)
![](variants_cicids2017_corrected_binary.jpg)

### Group C: 5G-NIDD, TII-SSRC-23
![](variants_5g_nidd_binary.jpg)
![](variants_5g_nidd_multiclass.jpg)
![](variants_tii_ssrc_23_binary.jpg)
![](variants_tii_ssrc_23_multiclass.jpg)

Not: Group A ve C grafikleri ekip üyelerinin koşularından alınmış ekran görüntüleri (.jpg). Tam sonuç dosyaları (`metrics.json`, `per_class.csv`) ayrıca eklenecek.
