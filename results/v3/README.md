# A4, A5 ve A6 sonuçları: 6 veri seti, yeni bölme

ENS 491 · Proje #457 · Explainable AI for Network Intrusion Detection · 22 Aralık 2026

| Grup | Veri setleri | Klasör |
|---|---|---|
| A | CICIDS2017 orijinal ve düzeltilmiş | `group_a/` |
| B | NF-UNSW-NB15-v3, NF-CSE-CIC-IDS2018-v3 | `group_b/` |
| C | 5G-NIDD, TII-SSRC-23 | `group_c/` |

> **Kapsam:** 1–5. ve 7–8. bölümlerdeki sayılar ve yorumlar, üç grupta da koşulan ilk 4 modele (Log. Reg., Karar ağacı, Random Forest, LightGBM) aittir. EBM, sinir ağı (MLP) ve Isolation Forest sonuçları 9. bölümdedir; üç grupta da tamamlandı. Grafiklerin bir kısmı 7 modeli birlikte gösterir.

## Kısaca

1. **Eski %99'ların bir kısmı bölme hatasındandı.** Test, train ile aynı saldırı oturumundan geliyordu. Oturum bazlı bölmeyle bazı modeller çöktü; örneğin CICIDS2017'de Karar ağacı 0.95'ten 0.41'e düştü.
2. **Kod sızıntısı yok.** Etiketler karıştırılınca modeller yazı tura seviyesine iniyor (AUC 0.36–0.53).
3. **Modeller ortam izlerine bakıyor.** İki veri setinde (5G-NIDD, NF-UNSW-NB15) TTL tek başına saldırıyı %99 ayırıyor. TII'de LightGBM DoS'u sadece hedef porta bakarak tanıyor.
4. **Bu izler yeni ortama taşınmıyor.** Kısayollar çıkarılınca bazı saldırılar yeni oturumda daha iyi tanınıyor (5G-NIDD tarama sınıfları, CICIDS2017 PortScan).
5. **Açıklama yöntemleri kısayolu her zaman bulamıyor.** İlk 4 model ipucunu 32 durumda kullanıyor; SHAP bunların 22'sinde ipucunu gösteriyor. A6 modelleri eklenince 46'da 32. Kaçırdıkları çoğunlukla multiclass durumlar.

## Terimler

| Terim | Anlamı |
|---|---|
| Binary / multiclass | "Saldırı mı?" / "Hangi saldırı?" görevi |
| Heldout | Hiç görülmemiş bir saldırı oturumuyla test (dürüst). Ana sonuç. |
| Within | Tek oturumlu saldırılar için aynı oturumun sonuyla test (iyimser) |
| F1 / Macro-F1 | F1, yakalama oranıyla isabetin dengesi. Macro-F1 her sınıfın F1'inin ortalaması; küçük sınıflar büyüklerle eşit sayılır. |
| MCC | Bütün tahminlerin genel doğruluğu (−1 ile 1 arası); büyük sınıflar baskın. MCC yüksek ama Macro-F1 düşükse küçük bir sınıf kötü demektir. |
| FPR | Benign trafiğin yüzde kaçına yanlışlıkla "saldırı" dendiği |
| Parmak izi | Saldırgan makineyi ya da ortamı ele veren özellikler: port, TTL, TCP pencere boyutu |
| Shortcut adayları | Parmak izi ve EDA'da şüpheli bulunan diğer özellikler |
| Sahte ipucu | Train'de cevabı veren, test'te rastgele olan yapay bir sütun; cevabını bildiğimiz bir kısayol |
| Kısayol | Saldırının doğasıyla değil, verinin toplanma şekliyle ilgili olan ama etiketle örtüşen bilgi |

---

## 1. Ne değişti?

**Eski bölme:** Her sınıf zamana göre %70 / %15 / %15 bölünüyordu. Saldırıların çoğu tek oturumda kaydedildiği için test, aynı oturumun devamıydı.

**Yeni bölme (eda-v3):** 30 dakikalık bir ara yeni bir oturum sayılıyor. Bir saldırı birden fazla oturumda kaydedildiyse **en son oturum tamamen test'e** gidiyor.

- **Heldout:** Dürüst test, hiç görülmemiş oturum. Artık ana sonuç bu.
- **Within:** Tek oturumlu saldırılar için eski tarz test. İyimser.

| Veri seti | Heldout'taki saldırılar | Test'teki benign | Teşhis: test saldırılarının train'de neredeyse aynısı |
|---|---|---|---|
| CICIDS2017 orijinal | PortScan | 340,718 | heldout %0.5 · within %21.1 |
| CICIDS2017 düzeltilmiş | PortScan | 288,985 | heldout %4.3 · within %5.9 |
| NF-UNSW-NB15 | 9 saldırının 7'si | 1,037,516 | %12.2 |
| NF-CSE-CIC-IDS2018 | LOIC-HTTP, Infilteration | 333,788 | %61.0 |
| 5G-NIDD | 8 saldırının hepsi | 18,847 | %36.4 |
| TII-SSRC-23 | 4 saldırının hepsi | **240** | %28.3 |

CICIDS'te eski tarz testteki saldırıların %21'inin train'de kopyası vardı; dürüst testte bu oran %0.5. Bazı setlerde oran dürüst testte bile yüksek, çünkü saldırılar araçlarla otomatik üretildiği için birbirinin kopyası.

---

## 2. Eski bölme ve yeni bölme

![Grup A: eski ve yeni bölme](group_a/figures_report/old_vs_new_binary.png)

*Nasıl okunur:* Her model için üç çubuk: gri eski bölme, turuncu yeni within (iyimser), mavi yeni heldout (dürüst). Gri ile mavi arasındaki fark, eski skordaki şişmeyi gösterir. "yok" o testte saldırı olmadığı anlamına gelir.

![Grup B: eski ve yeni bölme](group_b/figures_report/old_vs_new_binary.png)

*Nasıl okunur:* Okuma aynı. NF-UNSW-NB15'te within düşük çıkıyor, çünkü within'de sadece 666 saldırı satırına karşı 1 milyon benign satırı var; çok küçük bir yanlış alarm oranı bile F1'i düşürüyor.

![Grup C: eski ve yeni bölme, multiclass](group_c/figures_report/old_vs_new_multiclass.png)

*Nasıl okunur:* Grup C'de within'de saldırı olmadığı için sadece gri (eski) ve mavi (dürüst) çubuklar var.

- **Büyük düşüşler:**
  - CICIDS2017 orijinal binary: Karar ağacı 0.95'ten 0.41'e, Log. Reg. 0.96'dan 0.44'e.
  - NF-CSE-CIC-IDS2018 binary: Karar ağacı 0.97'den 0.53'e, Random Forest 0.97'den 0.77'ye.
  - TII multiclass: Random Forest 0.98'den 0.72'ye.
- **Düşmeyenler:** NF-UNSW-NB15 ve 5G-NIDD binary ~1.00'da kalıyor. İkisinde de TTL yeni oturumda da işe yarıyor (bkz. 3. bölüm).
- **Genel desen:** Basit modeller (Log. Reg. ve tek Karar ağacı) en çok düşüyor; Random Forest en dayanıklısı.

---

## 3. Tek bir özellik yetiyor mu?

Teşhis aracı her özellikle tek başına küçük bir ağaç eğitiyor ve dürüst testte saldırıyı ne kadar ayırdığını ölçüyor:

![5G-NIDD: tek özellik](group_c/figures_report/single_feature_5g_nidd.png)

*Nasıl okunur:* Her çubuk, sadece o özellikle eğitilmiş küçük bir ağacın dürüst testteki skoru. Kesikli çizgi 0.9; çizgiyi geçen özellik saldırıyı tek başına neredeyse tamamen ayırıyor demektir. "[ortam izi]" o özelliğin parmak izi listesinde olduğunu gösterir.

![NF-UNSW-NB15: tek özellik](group_b/figures_report/single_feature_nf3_unsw_nb15.png)

*Nasıl okunur:* Okuma aynı. TTL ve en küçük paket boyutu tek başına 0.99.

| Veri seti | Tek başına > 0.9 ayıran özellikler |
|---|---|
| 5G-NIDD | sTtl 0.99, sHops 0.98, dTtl 0.95 |
| NF-UNSW-NB15 | MAX_TTL 0.99, MIN_TTL 0.99, MIN_IP_PKT_LEN 0.99 |
| NF-CSE-CIC-IDS2018 | Heldout'ta yok; within'de TTL ve TCP pencere 0.93 |
| CICIDS2017 düzeltilmiş | RST Flag Count 0.94 (PortScan için meşru olabilir) |
| CICIDS2017 orijinal, TII | Yok |

TTL, paketin kaç router geçtiğine bağlı bir değer. Saldırgan makine ağda farklı bir yerde durduğu için TTL'si de farklı. Model saldırıyı değil, **saldırganın konumunu** tanıyor.

---

## 4. Kısayolu çıkarınca ne oluyor?

![5G-NIDD: sınıf bazında F1](group_c/figures_report/class_heatmap_5g_nidd_heldout.png)

*Nasıl okunur:* Satırlar sınıflar (parantez içinde test satırı sayısı), sütunlar varyantlar; her blok bir model. Hücre o sınıfın F1'i: koyu iyi, açık kötü. SYNScan ve UDPScan satırlarının sağa doğru koyulaşması, kısayol çıkınca iyileşme demek.

![CICIDS2017 düzeltilmiş: varyantlar](group_a/figures/variants_cicids2017_corrected_binary_heldout.png)

*Nasıl okunur:* Üç panel var: Macro-F1 ve MCC (yüksek iyi), FPR (düşük iyi). Mavi normal model, turuncu sahte ipuçlu, yeşil parmak izi çıkarılmış. Yeşilin maviden yüksek olması, kısayolu çıkarmanın dürüst testte işe yaradığını gösterir.

- **5G-NIDD:** Şüpheli özellikler (TTL, pencere boyutu, RTT, TCPBase) çıkarılınca tarama saldırıları yeni kayıtta daha iyi tanınıyor:
  - SYNScan: Karar ağacı 0.62'den 0.96'ya, LightGBM 0.68'den 0.96'ya.
  - UDPScan: Karar ağacı 0.35'ten 0.77'ye.
- **CICIDS2017 düzeltilmiş:** Parmak izi çıkarılınca PortScan yeni günde daha iyi tanınıyor: Log. Reg. 0.46'dan 0.99'a, Karar ağacı 0.88'den 1.00'a. Orijinal veride ise bunun bir bedeli var: benign'e yanlış alarm %1–3'ten %8–10'a çıkıyor.
- **NF-UNSW-NB15:** TTL ve diğer şüpheliler çıkarılınca da binary 0.97–1.00'da kalıyor. Başka özellikler aynı bilgiyi taşıyor.
- **TII:** Port ve pencere boyutu çıkarılınca Bruteforce çöküyor (F1 ~0). Karar ağacı ve Random Forest Bruteforce'u en çok `Dst Port` ile tanıyor; SSH portu olduğu için bu meşru bir bilgi. "Parmak izi" listesi hem kısayol hem gerçek sinyal içerebiliyor.

---

## 5. Sahte ipucu testi

Train'de cevabı %99 veren yapay bir sütun ekliyoruz; test'te bu sütun rastgele. Böylece **cevabını bildiğimiz bir kısayol** oluyor.

![Grup C: sahte ipucu](group_c/figures_report/injection_f1_fpr.png)

*Nasıl okunur:* Sol panel Macro-F1, sağ panel benign'e yanlış alarm. Mavi nokta normal model, turuncu nokta sahte ipuçlu model; aradaki çizgi ipucuna güvenmenin bedeli. En sağdaki "sıra", ipucunun modelin kendi önem sıralamasındaki yeri.

![Grup B: sahte ipucu](group_b/figures_report/injection_f1_fpr.png)

*Nasıl okunur:* Okuma aynı. NF-UNSW-NB15 satırlarında iki nokta üst üste: modeller ipucunu kullanmıyor.

- **TII:** Benign'e yanlış alarm patlıyor. Karar ağacında %1.7'den %75'e çıkıyor.
- **CICIDS2017:** Ağaç modellerinde F1 0.34–0.44 düşüyor, çünkü PortScan kaçırılıyor; yanlış alarm neredeyse değişmiyor.
- **NF-CSE-CIC-IDS2018:** F1 0.17–0.19 düşüyor, yanlış alarm 6–9 puan artıyor.
- **NF-UNSW-NB15:** İlk 4 modelin hiçbiri ipucunu kullanmıyor; TTL gibi özellikler zaten yetiyor. (A6'da tek istisna: multiclass MLP.)

**Mekanizma:** Test'teki rastgele ipucu genelde train'de çoğunlukta olan sınıfı gösteriyor. Benign azsa (TII) yanlış alarm artıyor; benign çoksa saldırılar kaçırılıyor.

---

## 6. A5: açıklama yöntemleri ne kadar güvenilir?

Eğitilmiş modeller yeniden eğitilmeden açıklanıyor. Üç grubun özeti de aynı kuralla (a5-v1.4) toplandı.

| Yöntem | Basitçe |
|---|---|
| Modelin kendi önemi | Model hangi özelliği ne kadar kullandığını kendisi söylüyor |
| SHAP | Her özelliğin tahmine katkısı |
| Permutation | Bir sütun karıştırılınca skor ne kadar düşüyor? ("Model buna muhtaç mı?") |
| LIME (2 ayar) | Tahminin etrafında basit bir model kurup ağırlıklarına bakıyor |

**Sahte ipucu testi:** Yöntem ipucunu ilk 3 sıraya koyarsa "buldu" sayılıyor. İpucuyla eğitilen model dürüst testte daha iyi çıkarsa ya da ipuçsuz modelin ROC-AUC'si 0.6'nın altındaysa durum "belirsiz" oluyor ve sayıma girmiyor.

| Modeller | Kullanıyor | Kullanmıyor | Belirsiz |
|---|---|---|---|
| İlk 4 model (Grup A, B, C) | 32 | 13 | 3 |
| Tüm modeller (Grup A, B, C) | 46 | 24 | 8 |

İlk 4 model, üç grup:

| Yöntem | Model kullanırken buldu | Model kullanmazken yine üstte gösterdi |
|---|---|---|
| Modelin kendi önemi | 24/32 (%75) | 3/13 |
| SHAP | 22/32 (%69) | 3/13 |
| Permutation | 20/32 (%62) | 2/13 |
| LIME dilimli* | 17/17 (%100) | 2/7 |
| LIME sürekli* | 12/17 (%71) | 3/7 |

Tüm modeller, üç grup:

| Yöntem | Model kullanırken buldu | Model kullanmazken yine üstte gösterdi |
|---|---|---|
| Modelin kendi önemi** | 28/38 (%74) | 6/18 |
| SHAP | 32/46 (%70) | 10/24 |
| Permutation | 31/46 (%67) | 6/24 |
| LIME dilimli* | 28/30 (%93) | 8/15 |
| LIME sürekli* | 24/30 (%80) | 8/15 |

\* LIME sadece Random Forest, LightGBM, EBM ve MLP'de çalıştırılıyor; Log. Reg. gibi zor durumları içermiyor.
\*\* MLP ve Isolation Forest'ın kendi önem sıralaması yok.

"Kullanmıyor" kararı, ipucunun bozulmasının performansı düşürmediği anlamına gelir. Model ipucuna bakıp ona muhtaç olmayabilir; bu yüzden sağ sütundaki her durum kesin bir yanlış alarm değildir.

Kaynak: `group_x/xai/cue_table.csv` ve `group_x/xai/explainer_reliability.csv`.

![Grup C: ipucunun sırası, multiclass](group_c/xai/figures/cue_rank_multiclass.png)

*Nasıl okunur:* Satırlar modeller; köşeli parantez, modelin ipucunu A4'e göre kullanıp kullanmadığını gösterir. Sütunlar açıklama yöntemleri, sayı ipucunun sırası. Yeşil ilk 3'te (buldu), kırmızı bulamadı, "–" o yöntemin bu modelde çalıştırılmadığı anlamına gelir. Asıl bakılacak yer: [kullanıyor] yazan satırlardaki kırmızı hücreler.

**Nerede kaçırıyorlar?** (İlk 4 model) SHAP'ın kaçırdığı 10 durumun 8'i multiclass, 6'sı Log. Reg. Bunların 7'sinde ipucu tahminlerin sadece %1–5'ini değiştiriyor. Model ipucunu az sayıda tahmin için kullanıyor; genel önem sıralaması da bunu gizliyor.

**LIME ayara çok duyarlı:** Aynı modelde iki LIME ayarı ipucunu 2. ve 41. sıraya koyabiliyor (CICIDS2017 düzeltilmiş).

---

## 7. Sınıf bazında: model neye bakıyor?

![TII LightGBM: sınıf bazında SHAP](group_c/xai/figures/per_class_shap_tii_ssrc_23_multiclass.png)

*Nasıl okunur:* Satırlar sınıflar (yanında o sınıfın toplam parmak izi payı), sütunlar en önemli özellikler. Hücre, o özelliğin o sınıfın kararındaki payı. Bir satırda tek bir koyu hücre varsa model o sınıfı tek bir özellikle tanıyor demektir.

![NF-UNSW-NB15: sınıf bazında SHAP, binary](group_b/xai/figures/per_class_shap_nf3_unsw_nb15_binary.png)

*Nasıl okunur:* Okuma aynı. Neredeyse her sınıfta en koyu hücre TTL sütununda.

Kırmızı yazılı sütunlar parmak izi özellikleri (port, TTL, pencere boyutu).

- **TII, LightGBM:** DoS kararının %99.6'sı parmak izinden geliyor, neredeyse tamamı `Dst Port`. Information Gathering'de `Src Port` 0.70.
- **NF-UNSW-NB15, Karar ağacı:** Sınıflara göre önemin %85–99.9'u parmak izinden geliyor, başta TTL.
- **Her yüksek pay kısayol değil:** SSH-Patator, FTP-Patator ve FTP-BruteForce'un hedef porta (22 ve 21) bakması saldırının doğası gereği.
- **Pay modelden modele çok değişiyor:** TII DoS'ta LightGBM %99.6, Random Forest %34, Log. Reg. %23.

---

## 8. Açıklamaların kalitesi

![Grup C: yöntemler arası uyum](group_c/xai/figures/agreement_multiclass.png)

*Nasıl okunur:* Sol harita iki yöntemin sıralamalarının benzerliği (Spearman), sağ harita ilk 10 özellikten kaçının ortak olduğu. 1 aynı, 0 alakasız demek; koyu mavi uyumlu.

- **Sadakat:** Yöntemin "en önemli 5" dediği özellikler bozulunca model, rastgele 5 özelliğe göre daha çok bozuluyor. Yöntemlere göre ortalama fark 0.32–0.38; birkaç koşuda sıfır ya da altında.
- **Kararlılık:** SHAP çok kararlı (iki yarı 0.99+). Permutation ve LIME bazı koşularda çok oynak (0.24'e kadar iniyor).
- **Uyum:** SHAP ile modelin kendi önemi aynı şeyi söylüyor (0.91). Permutation ile LIME ise neredeyse uyuşmuyor (0.31). Hangi yöntemi seçtiğin sonucu değiştiriyor.

---

## 9. A6: yeni modeller ve CICIDS karşılaştırması

**Durum:** Üç grupta da tamam.

Binary görev, heldout Macro-F1:

| Veri seti | Varyant | EBM | MLP | Isolation Forest |
|---|---|---|---|---|
| CICIDS2017 orijinal | normal | 0.972 | 0.967 | 0.396 |
| | sahte ipuçlu | 0.943 | 0.581 | 0.393 |
| CICIDS2017 düzeltilmiş | normal | 0.996 | 0.995 | 0.389 |
| | sahte ipuçlu | 0.980 | 0.638 | 0.388 |
| NF-CSE-CIC-IDS2018 | normal | 0.734 | 0.770 | 0.493 |
| | sahte ipuçlu | 0.550 | 0.572 | 0.493 |
| NF-UNSW-NB15 | normal | 0.994 | 0.993 | 0.499 |
| | sahte ipuçlu | 0.996 | 0.991 | 0.501 |
| 5G-NIDD | normal | 0.996 | 0.988 | 0.106 |
| | sahte ipuçlu | 0.993 | 0.980 | 0.111 |
| TII-SSRC-23 | normal | 0.616 | 0.737 | 0.094 |
| | sahte ipuçlu | 0.947 | 0.736 | 0.100 |

- **EBM ve MLP** normal varyantta güçlü modellerle aynı seviyede. Sahte ipucu MLP'yi CICIDS2017'de de NF-CSE-CIC-IDS2018'de de düşürüyor; EBM CICIDS2017'de çok daha az etkileniyor.
- **Isolation Forest** sadece benign ile eğitiliyor ve bu setlerde saldırıları iyi ayıramıyor. NF-CSE-CIC-IDS2018'de ROC-AUC'si 0.42 olduğu için açıklaması sayıma alınmadı.
- **Grup C:** 5G-NIDD'de EBM ve MLP güçlü modellere yakın. TII'de ise geride kalıyorlar (Random Forest 0.949). TII'de sahte ipucu F1'de değil yanlış alarmda görülüyor: EBM'de %0'dan %4.6'ya, MLP'de %1.7'den %7.9'a çıkıyor. Test'te sadece 240 benign olduğu için TII'de F1 tek başına yorumlanmamalı. Isolation Forest'ın ROC-AUC'si 5G-NIDD'de 0.38 (açıklaması sayıma alınmadı), TII'de 0.60. İki EBM koşusu (5G-NIDD binary `no_shortcut`, TII multiclass `with_inj_spurious`) çok geç durduğu ya da hiç durmadığı için 10.000 turla sınırlandı.
- **CICIDS2017 orijinal ve düzeltilmiş:** Aynı model iki sürümde farklı özelliklere bakıyor. SHAP'ın ilk 10 özelliğinin örtüşmesi (Jaccard) ortalama 0.24. İki sürümün test bölmeleri ayrı yapıldığı için bu, satır satır eşli bir karşılaştırma değil. Ayrıntı: `group_a/a6_compare/cicids2017_orig__vs__cicids2017_corrected/summary.md`.
- **Held-out açıklamalar:** `group_a/xai_test_heldout/`, `group_b/xai_test_heldout/` ve `group_c/xai_test_heldout/`.

---

## 10. Sınırlılıklar

- Dürüst test CICIDS2017'de sadece PortScan'i, NF-CSE-CIC-IDS2018'de sadece LOIC-HTTP ve Infilteration'ı kapsıyor. Diğer saldırılar tek oturumlu; onlar için sadece iyimser (within) ölçüm var. Bu setlerin multiclass heldout sonuçları 2–3 sınıf içeriyor ve diğer setlerle ortalamaya katılmamalı.
- TII'de test'te sadece 240 benign satır var; her yanlış alarm FPR'yi %0.4 değiştiriyor.
- 5G-NIDD'de zaman sütunu yok; satır sırası kullanıldı. Bölme muhtemelen "1. baz istasyonu train, 2. baz istasyonu test" anlamına geliyor, ama bu doğrulanmadı.
- Grup C'de within testinde saldırı yok; within sonuçları orada anlamsız.
- 6–8. bölümlerdeki açıklamalar doğrulama setinde hesaplanıyor; bu set train ile aynı oturumlardan geliyor. Held-out açıklamalar üç grupta da ayrıca var.
- Bazı Karar ağacı koşularında küçük gürültü tahminlerin %5'ten fazlasını değiştirdi (en fazla %16). Bazı Random Forest koşularında SHAP süre sınırına takıldı.

## 11. Sonraki adımlar

- **A7:** Progress Report-I.
- **ENS 492:** Dataset'ler arası test (B2). Aynı laboratuvarın izlerini ayırt etmenin en güçlü yolu bu. Sınıf bazında analiz (B3).

---

## Ek: Yöntem ayrıntıları (soru gelirse)

**Yeni bölmede de neden 1.00 çıkan modeller var?**

1.00'lar çoğunlukla üç durumda: 5G-NIDD ve NF-UNSW-NB15 binary, CICIDS2017 binary'de Random Forest ve LightGBM, ve sadece PortScan'i içeren CICIDS heldout testi.

- **Aynı laboratuvar, aynı makine:** Dürüst test görülmemiş bir *oturum*, ama aynı laboratuvardan. TTL gibi ortam izleri oturumdan oturuma değişmiyor; dürüst testte bile tek başına %99 ayırıyor (5G-NIDD `sTtl`, NF-UNSW `MAX_TTL`). Bu sızıntıyı ancak başka bir veri setiyle test etmek (B2) kapatabilir.
- **Araçla üretilen saldırılar birbirinin kopyası:** Dürüst testteki saldırıların train'de neredeyse aynısı olan kısmı: CICIDS2017 orijinalde %0.5, NF-UNSW'de %12, 5G-NIDD'de %36, NF-CSE-CIC-IDS2018'de %61.
- **Bazı testler kolay:** CICIDS heldout sadece PortScan'i içeriyor; `RST Flag Count` onu tek başına %94 ayırıyor. Flood saldırıları da doğası gereği belirgin.

Oturumlar gerçekten farklı olduğunda skorlar düştü: NF-CSE-CIC-IDS2018'de 0.97'den 0.53'e, CICIDS2017'de 0.95'ten 0.41'e, TII'de 0.98'den 0.72'ye. 5G-NIDD'de kısayollar çıkarılınca tarama saldırılarının daha iyi tanınması da 1.00'ın bir kısmının kısayoldan geldiğini gösteriyor. 1.00'ları başarı olarak değil, araştırılacak bulgu olarak raporluyoruz.


**Neden ilk aşamada bu 4 model?**

- **Log. Reg.:** En basit doğrusal referans.
- **Karar ağacı:** Kuralları okunabilen tek ağaç.
- **Random Forest ve LightGBM:** Saldırı tespiti literatüründe en çok kullanılan güçlü modeller.

Proposal'daki A4 adımı "ağaç ve doğrusal temel modeller" diyor. EBM, sinir ağı ve Isolation Forest A6'da eklendi (bkz. 9. bölüm).

**Verinin tamamı mı kullanıldı?**

- Train'de sınıf başına en fazla 200 bin, val'de en fazla 50 bin satır alınıyor. Küçük sınıfların hepsi kullanılıyor; örneğin TII'de DoS 4.5 milyondan 200 bine indi, benign'in 832 satırının hepsi alındı. Amaç, büyük sınıfların küçükleri ezmesini önlemek.
- Test örneklenmiyor; gerçek oranlarıyla kullanılıyor.
- Aynı özelliklere sahip ama farklı etiketli (çelişkili) satırlar train ve val'den çıkarılıp test'te bırakılıyor.

**Model ayarları nasıl seçildi?**

- Her model için küçük bir ayar ızgarası denendi. Örneğin ağaç derinliği {6, 10, 16, sınırsız}, LightGBM yaprak sayısı {31, 63, 127}.
- En iyi ayar doğrulama setindeki Macro-F1'e göre seçildi. LightGBM'de erken durdurma kullanıldı.
- Test bir kez değerlendirildi.
- Sınıf dengesizliğine karşı sınıf ağırlıkları kullanıldı. Log. Reg.'de veriye log dönüşümü ve standartlaştırma uygulandı.
- Not: Doğrulama seti train ile aynı oturumlardan geliyor. Bu yüzden ayar seçimi biraz iyimser olabilir.

**Sahte ipucu nasıl üretildi?**

- Train ve val'de satırların %99'unda doğru sınıfı gösteren bir sayı, üstüne küçük bir gürültü ekleniyor.
- Test'te bu sayı train'deki sınıf oranlarına göre rastgele seçiliyor.
- Grup A, Grup B ve 5G-NIDD'de binary etikete göre, TII'de multiclass etikete göre üretildi.

**"Model ipucunu kullanıyor" kararı nasıl verildi?**

- Normal ve ipuçlu model aynı heldout testte karşılaştırılıyor. F1 en az 0.05 düşüyorsa, ya da FPR en az 1 puan artıyor ve %95 güven aralıkları ayrışıyorsa, model ipucunu kullanıyor sayılıyor.
- Ayrıca ipucu sütunu karıştırılınca tahminlerin ne kadarının değiştiği doğrudan ölçülüyor.
- Açıklama yöntemi ipucunu ilk 3 sıraya koyduysa "buldu" sayılıyor.

**Parmak izi listeleri**

| Veri seti | Parmak izi | Shortcut adaylarına ek olarak |
|---|---|---|
| CICIDS2017 (iki sürüm), TII | Kaynak ve hedef port, iki yöndeki ilk TCP pencere boyutu | — |
| NF-UNSW-NB15, NF-CSE-CIC-IDS2018 | L4 kaynak ve hedef port, MIN_TTL, MAX_TTL, TCP_WIN_MAX_IN/OUT | UNSW: MIN_IP_PKT_LEN, SHORTEST_FLOW_PKT · CIC2018: LONGEST_FLOW_PKT |
| 5G-NIDD | sTtl, dTtl, sHops, dHops, SrcWin, DstWin | AckDat, SynAck, TcpRtt, SrcTCPBase, DstTCPBase |

**A5 nasıl hesaplandı?**

- Açıklamalar doğrulama setinde hesaplanıyor. Test'te ipucu rastgele olduğu için, test'te hesaplanırsa ipucu önemsiz görünür.
- Örneklem: sınıf dengeli 1000 satır, her sınıftan en az 200 satır ya da sınıfın tamamı. Binary'de yarı benign, yarı saldırı.
- SHAP 300–1000 satırla, LIME 100 satırla hesaplanıyor; permutation 3 tekrarla.

**Teşhis aracı neyi ölçüyor?**

- **Etiket karıştırma:** Etiketler rastgele dağıtılınca AUC 0.5'e yakın olmalı. Olmazsa kodda sızıntı var demektir.
- **Kopya oranı:** Test saldırılarının ne kadarının train'de neredeyse aynısı var? Özellikler log ölçekte yuvarlanıp karşılaştırılıyor.
- **Tek özellik testi:** Her özellikle derinliği 3 olan küçük bir ağaç eğitiliyor ve dürüst testteki skoru ölçülüyor.

---

Ayrıntılar: `group_x/baseline_summary.md` (A4), `group_x/diagnostics/diagnostics.md` (teşhis), `group_x/xai/xai_summary.md` (A5), `../../eda_repo/results/eda/<set>/split_summary.md` (bölme).
