# A4 – Baseline models (LR, DT, RF, LightGBM)

## 0. Export (EDA → data/processed)

```bash
python -m a4.export --config a4/config.json --eda-root eda_repo/results/eda --datasets nf3_unsw_nb15 --inspect
python -m a4.export --config a4/config.json --eda-root eda_repo/results/eda --out data/processed
```

`--eda-root`, EDA'nın `--out` klasörü (`results/eda`). Her set için `clean.parquet`, `splits.parquet`, `sample_index.parquet`, `injected_feature.parquet` (git'te yok, `*.parquet` ignore'da; EDA'yı çalıştıran kişinin makinesinde) ve `drop_cols.json`, `sampling_config.json`, `manifest.json` okunur. Anahtar `row_id`.

Export şunları yapar:
- EDA split'ini ve train/val örneklemesini birebir uygular (test örneklenmez).
- `_conflicting` satırlarını train/val'den çıkarır, test'te bırakır.
- `inject_mode: multiclass` olan setlerde (TII) `inj_spurious`'u multi-class etikete bağlı yeniden üretir.
- Feature listesini `drop_cols.json`'dan (model_features − review_manually − extra_drop), label sütununu ve benign etiketini `manifest.json`'dan alır ve `features.json`'a yazar. Pipeline bunu okur; config'teki liste sadece karşılaştırma içindir, fark varsa uyarır.
- Export edilen sınıf sayılarını `sampling_config.json` ile karşılaştırır (EDA örneklemesinin birebir uygulandığının kontrolü).
- Benign etiketi veride yoksa ya da hiçbir fingerprint sütunu bulunamazsa uyarır.
- Her set için `export_report.json` yazar.

## Girdi sözleşmesi

Pipeline temizleme ve split yapmaz. Her dataset için EDA (`eda-v2`) ile birebir aynı temizlik ve sınıf bazında zaman split'inden çıkan üç dosya bekler:

```
data/processed/<dataset>/train.parquet
data/processed/<dataset>/val.parquet
data/processed/<dataset>/test.parquet
```

Her dosyada şunlar olmalı:
- `config.json` → `datasets.<dataset>.features` içindeki bütün feature sütunları
- label sütunu (`label_col`, ör. `Attack`, `Label`, `Class`)
- `inj_spurious` (EDA'nın enjekte ettiği sahte feature)

Train ve val EDA'daki cap'lerle örneklenmiş (200k / 50k sınıf başına), test örneklenmemiş olmalı.

## Çalıştırma

```bash
pip install -r requirements.txt
python -m a4.run --config a4/config.json --data-root data/processed --out results/baseline --datasets nf3_unsw_nb15 --quick
python -m a4.run --config a4/config.json --data-root data/processed --out results/baseline --datasets nf3_unsw_nb15
python -m a4.aggregate --root results/baseline
```

- `--quick`: her modelde sadece ilk grid kombinasyonu (duman testi).
- `--max-train-rows N`: train'i N satıra örnekler (bellek yetmezse).
- Modeller varsayılan olarak kaydedilir (`model.joblib`, XAI aşaması için). `--no-save-models` ile kapatılır.
- `--policies main with_flagged`: `with_flagged`, flagged sınıfları (corrected `- Attempted`, CIC2018 SlowHTTPTest) dahil eden ek koşu. Flagged sınıfı olmayan setlerde atlanır.
- `--overwrite`: var olan sonuçların üzerine yazar; yoksa bitmiş run'lar atlanır.

## Ne yapar

Her dataset × task (`binary`, `multiclass`) × varyant (`no_inject`, `with_inj_spurious`, `no_fingerprint`) × model için (set başına 24 koşu):
1. inf → NaN, NaN → train medyanı; LR için önce sign(x)·log(1+|x|), sonra standardize. Hepsi sadece train'de fit edilir.
   `no_fingerprint`: config'teki `fingerprint_features` (TTL/hops, port, TCP pencere) çıkarılır.
   `main` politikada flagged sınıflar tüm split'lerden çıkarılır.
2. Grid'deki her kombinasyon train'de eğitilir, val'de macro-F1 ile seçilir (zaman split'i olduğu için CV yok). LightGBM val'de early stopping kullanır.
3. Seçilen model test'e bir kez uygulanır.
4. Sabit FPR'de recall: eşik val'de benign skorlarından FPR = %1 ve %0.1 olacak şekilde seçilir, test'e uygulanır.
5. Multi-class'ta "saldırı" = benign dışı tahmin; FPR ve detection recall buna göre.

`multiclass_excluded` sınıfları multi-class'tan çıkarılır, binary'de saldırı olarak kalır.

## Çıktılar

`results/baseline/<dataset>/<task>_<variant>/<model>/`:
`metrics.json` (`inj_spurious_rank`, `top5_features` dahil), `feature_importance.csv` (LightGBM gain, RF/DT impurity, LR ortalama |coef|), `best_params.json`, `grid.csv`, `per_class.csv`, `confusion.csv`, `runtime.json`, `env.json`, `model.joblib`.
`with_flagged` koşuları `<task>_<variant>__with_flagged/` klasörüne yazılır.

`python -m a4.aggregate` → `results/baseline/baseline_summary.csv` ve `.md`.

## Injection varyantını okumak

`with_inj_spurious`'ta val skoru çok yüksek, test skoru düşükse model sahte feature'ı kullanıyor demektir. Bu, A6/B1'deki "explainer bu feature'ı üst sıraya koyuyor mu?" testinin ön koşulu.
