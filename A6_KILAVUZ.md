# A6 kılavuzu: yorumlanabilir modeller, held-out açıklamalar, CICIDS karşılaştırması

Bu dosya ekip üyeleri ve onların yapay zekâ asistanları için yazıldı. Asistan, kullanıcıya hangi komutu yapıştıracağını adım adım söylemeli ve her adımın çıktısını isteyip kontrol etmeli.

Ön koşul: grubun a4-v3 ve A5 koşuları bitmiş olmalı. Yani `results/v3/group_x/<dataset>/.../model.joblib` dosyaları ve `results/v3/group_x/xai/` klasörü var olmalı.

## 1. A6'da ne var

| Parça | Ne yapar | Kim çalıştırır |
|---|---|---|
| Yeni modeller (`a4.run --model-set a6_models`) | EBM (yapısı gereği yorumlanabilir), sinir ağı (MLP) ve Isolation Forest (sadece benign ile eğitilen anomali dedektörü) | herkes, kendi verisinde |
| A5 yeni modellerde (`a5.run`) | Aynı açıklama metrikleri yeni modeller için | herkes |
| Held-out açıklama (`a5.run --split test --view heldout`) | Açıklamalar dürüst testte de hesaplanır; val ile kıyaslanır | herkes |
| Sürüm karşılaştırması (`a6.compare`) | CICIDS2017 orijinal ve düzeltilmiş: başarı ve açıklama farkı | sadece Grup A |

**Alınan kararlar (değiştirmeden önce takımla konuşun):**

- Örneklem A4 ile aynı (sınıf başına en fazla 200k, nadir sınıfların hepsi, seed 42). Ek alt örnekleme yok.
- EBM ve MLP'de `class_weight=balanced` ağırlıkları `sample_weight` olarak verilir. Ama hiçbir satırın ağırlığı ortalamanın 100 katını geçmez (`max_weight_ratio: 100`, kırpılıp yeniden normalize edilir). Sebep: nadir sınıflarda balanced ağırlık 4000 kata çıkabiliyor ve mini-batch ile öğrenen MLP'de tek bir satır gradyanı patlatabilir. EBM'de de tutarlılık için aynısı uygulanır. A4'teki 4 model kırpılmamış balanced kullanır; raporda bu fark belirtilmeli.
- EBM: `interactions` 0 (etkileşimsiz, her feature tek eğri), `outer_bags` 8, `n_jobs` -3 (3 çekirdek boş kalır, bilgisayar kullanılabilir). CICIDS binary'de eski ayarla (interactions 0 ve 10, outer_bags 14) tek koşu ~3 saat sürdüğü için değiştirildi; val macro-F1 iki ayarda benzerdi. SHAP yerine EBM'nin kendi katkıları kullanılır (toplamsal, kesin). İkili etkileşim terimlerinin katkısı içindeki iki özelliğe eşit bölünür.
- MLP: LR ile aynı ön işleme. Açıklama KernelSHAP ile yapılır: 50 satırlık sabit arka plan, satır sayısı az (200), tohum sabit.
- Isolation Forest: sadece binary. Sadece benign train satırlarıyla eğitilir. Eşik, benign val satırlarında FPR %1 olacak şekilde seçilir. ROC-AUC ve PR-AUC her zaman raporlanır. TII-SSRC-23'te val'de çok az benign var (184), bu yüzden orada eşikli F1 yerine **ROC-AUC/PR-AUC ana sonuçtur**.
- Sahte ipucu (`inj_spurious`) A4'teki gibi kalır. Held-out testte ipucu etiketten bağımsız olduğu için `with_inj_spurious` koşuları held-out açıklamada atlanır.

## 2. Adımlar

Komutlar repo kök klasöründe çalıştırılır. Windows PowerShell ve Mac/Linux için aynıdır. Tek fark, sanal ortamı açma komutudur: Windows'ta `.venv\Scripts\activate`, Mac'te `source .venv/bin/activate`.

`group_x` yerine kendi klasörünü yaz (`group_a`, `group_b`, `group_c`). `SET1 SET2` yerine kendi veri setlerini yaz:

- Grup A: `cicids2017_orig cicids2017_corrected`
- Grup B: `nf3_unsw_nb15 nf3_cse_cic_ids2018`
- Grup C: `5g_nidd tii_ssrc_23`

### Adım 1: Kodu çek ve kütüphaneleri güncelle

```
git pull
pip install -r requirements.txt
python -c "import interpret, sklearn; print(interpret.__version__, sklearn.__version__)"
```

Beklenen: `0.7.8` ve `1.7` ya da daha yeni bir sürüm. scikit-learn 1.7'den eskiyse MLP sınıf ağırlığı kullanamaz ve kod bilerek hata verir.

Sonra A4 modellerinin bu kurulumda hâlâ yüklenip tahmin yaptığını kontrol et. Adım 6 eski 4 modelin `model.joblib` dosyalarını da yükleyecek; bu dosyalar başka bir scikit-learn sürümüyle kaydedilmiş olabilir:

```
python -m a6.check_models --root results/v3/group_x --data-root data/processed --models rf dtree logreg lightgbm
```

- `SONUÇ: HEPSİ ÇALIŞIYOR` görünmeli.
- "farklı scikit-learn sürümüyle eğitilmiş" yazıyor ama tahminler çalışıyorsa sorun yok. Sürüm bilgisi her `xai.json` dosyasına da yazılır (`trained_with`, `explained_with`).
- `HATA` varsa o grubun A4 koşularını bu kurulumla `--overwrite` ile yeniden koşması gerekir. Önce takıma haber ver.

### Adım 2: Kabul testi (yaklaşık 3 dakika)

```
python -m a6.smoke
```

Son satırda `SONUÇ: HEPSİ GEÇTİ` görünmeli. `KALDI` görünen satır varsa çıktının tamamını paylaş.

### Adım 3: Süre ölçümü (tek EBM)

En yavaş model EBM'dir. Önce tek bir koşunun süresini ölç:

```
python -m a4.run --config a4/config.json --data-root data/processed --out results/v3/group_x --model-set a6_models --datasets SET1 --tasks multiclass --variants no_inject --models ebm
```

Log'daki süreyi not et. Bu koşu gerçek bir sonuçtur, boşa gitmez: tam koşu bitmiş koşuları atlar.

Referans: 5G-NIDD multiclass (158k train satırı, 34 özellik, 9 sınıf) 20 çekirdekli bir dizüstünde 15 dakika sürdü. `interactions 0` 5 dakika, `interactions 10` 10,5 dakika. CICIDS multiclass'ta (çok daha fazla satır, 15 sınıf) birkaç saat sürebilir.

Tek koşu 2 saati geçerse, şu sırayla hafiflet ve neyi seçtiysen `a4/config.json` içindeki `a6_notes.ebm` satırına yaz:

1. `a6_models.ebm` içine `"outer_bags": 8` ekle (varsayılan 14).
2. Grid'de tek değer bırak: `"interactions": [10]`.
3. Gerekirse `--max-train-rows` kullan. Bu, örneklemi A4'ten farklı yapar; raporda belirtilmeli.

**Windows uyarısı:** Eğitim çalışırken PowerShell penceresine tıklama. Tıklarsan pencere "Seç" moduna girer ve program, ekrana bir sonraki satırı yazana kadar donar. Kalıcı çözüm: pencerenin üst çubuğuna sağ tıkla → Özellikler → Seçenekler → "Hızlı Düzenleme Modu" kutusunun işaretini kaldır.

### Adım 4: Yeni modelleri eğit

```
python -m a4.run --config a4/config.json --data-root data/processed --out results/v3/group_x --model-set a6_models --datasets SET1 SET2
python -m a4.aggregate --root results/v3/group_x
python -m a4.plots --root results/v3/group_x
```

- Isolation Forest için multiclass satırlarında `ATLANDI` görünmesi normaldir.
- `aggregate` ve `plots` eski 4 modelle yeni 3 modeli birlikte gösterir.
- Kesilirse aynı komutu tekrar çalıştır; biten koşular atlanır.

### Adım 5: Yeni modelleri açıkla (val)

```
python -m a5.run --root results/v3/group_x --data-root data/processed --models ebm mlp iforest
python -m a5.aggregate --root results/v3/group_x
python -m a5.plots --root results/v3/group_x
```

Eski modellerin açıklamaları zaten bittiği için atlanır. `aggregate` ve `plots` 7 modeli birlikte toplar.

### Adım 6: Held-out testte açıkla

```
python -m a5.run --root results/v3/group_x --data-root data/processed --split test --view heldout
python -m a5.aggregate --root results/v3/group_x --xai results/v3/group_x/xai_test_heldout
python -m a5.plots --root results/v3/group_x --xai results/v3/group_x/xai_test_heldout
```

Çıktılar `results/v3/group_x/xai_test_heldout/` klasörüne yazılır. Her `xai.json` dosyasında `"explain_split": "test:heldout"` yazar. Val açıklamalarıyla (`xai/`) karşılaştırma bu iki klasörden yapılır.

### Adım 7 (sadece Grup A): Orijinal ve düzeltilmiş CICIDS karşılaştırması

```
python -m a6.compare --root results/v3/group_a --xai results/v3/group_a/xai --xai results/v3/group_a/xai_test_heldout
```

Çıktılar `results/v3/group_a/a6_compare/cicids2017_orig__vs__cicids2017_corrected/` klasörüne yazılır: `summary.md`, csv tabloları ve `figures/`.

- İki sürümde aynı özelliğin adı farklı (ör. `Destination Port` / `Dst Port`). Eşleme `a6/cicids2017_map.json` dosyasında; betik bu dosyayı otomatik kullanır. Betik `UYARI` yazarsa eşlemede yazım hatası vardır.
- Bir özellik sadece bir sürümde varsa açıklama örtüşmesi ortak özellikler üzerinden hesaplanır. Tek tarafta kalan payı ayrıca yazılır.
- İki sürümün test bölmeleri ayrı yapıldı, yani satır satır eşli bir karşılaştırma değil. Sınıflar sadece iki tarafta da en az 20 test satırı varsa karşılaştırılır.

### Adım 8: GitHub'a gönder

Sadece kendi grup klasörünü ekle. `model.joblib` dosyaları zaten `.gitignore`'da.

```
git add results/v3/group_x
git status
git commit -m "group_x: A6 modelleri (EBM, MLP, IF) + held-out açıklamalar"
git pull --rebase origin main
git push origin main
```

Üç kişi aynı main'e gönderdiği için `git pull --rebase` adımı şart; atlanırsa push reddedilebilir. Her grup sadece kendi klasörünü değiştirdiği için çakışma beklenmez.

## 3. Ne değişti (kod)

- `a4/models.py`: `ebm`, `mlp`, `iforest` modelleri ve `IForestDetector` (eşik val benign'den).
- `a4/run.py`: `--model-set`. Model `tasks` listesinde olmayan görevi atlar. env.json'a interpret sürümünü ve modelin ayarlarını (`model_cfg`) yazar.
- `a4/config.json`: `a6_models` (EBM ve MLP'de `max_weight_ratio: 100`) ve `a6_notes`. Eski `models` bölümü değişmedi.
- `a4/importance.py`, `a4/plots.py`: yeni modellerin önemi ve etiketleri.
- `a5/explain.py`, `a5/run.py`, `a5/config.json` (v1.3): EBM katkıları, MLP KernelSHAP, IF TreeSHAP; `--split test --view heldout`. `xai.json` dosyasına modelin hangi kütüphane sürümleriyle eğitildiği (`trained_with`) ve açıklandığı (`explained_with`) yazılır, yükleme uyarıları da (`load_warnings`).
- `a6/`: `compare.py`, `cicids2017_map.json`, `check_models.py`, `smoke.py`.
- `requirements.txt`: `scikit-learn>=1.7`, `interpret-core==0.7.8`.

Eski 4 model (LR, DT, RF, LightGBM) aynı veride eski kodla aynı sonuçları verir; bu, kontrol edildi.
