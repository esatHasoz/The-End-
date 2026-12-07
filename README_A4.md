# A4 – Baseline models (LR, DT, RF, LightGBM), a4-v3

a4-v3, eda-v3 episode split'i ile çalışır. Ana metrik **held-out** test: modelin train'de hiç görmediği zaman segmentleri. Episode içi test (`within`) eski split'e denk gelir ve iyimserdir, ayrıca raporlanır.

## Akış (her set için, repo kökünden)

```bash
pip install -r requirements.txt
cd eda_repo && python tests/test_eda_smoke.py /tmp/smoke && cd ..
cd eda_repo/src && python -m eda.resplit --eda-out ../results/eda/<SET1> ../results/eda/<SET2> && cd ../..
python -m a4.export --config a4/config.json --eda-root eda_repo/results/eda --out data/processed --datasets <SET1> <SET2>
python -m a4.diagnose --config a4/config.json --data-root data/processed --datasets <SET1> <SET2>
python -m a4.run --config a4/config.json --data-root data/processed --out results/baseline_v3 --datasets <SET1> --quick
python -m a4.run --config a4/config.json --data-root data/processed --out results/baseline_v3 --datasets <SET1> <SET2> --policies main with_flagged
python -m a4.aggregate --root results/baseline_v3
python -m a4.plots --root results/baseline_v3
python -m a4.plots --root results/baseline_v3 --view within --no-per-run
```

## Export

EDA klasöründen `clean.parquet`, `splits.parquet` (`split`, `view`, `segment`), `sample_index.parquet`, `injected_feature.parquet`, `drop_cols.json`, `sampling_config.json`, `manifest.json` okunur.

- EDA split'ini ve train/val örneklemesini birebir uygular, test örneklenmez.
- Test satırlarına `_view` (`heldout` / `within`) ve `_segment` yazar.
- `_conflicting` satırlarını train/val'den çıkarır, test'te bırakır.
- `inject_mode: multiclass` (TII) için `inj_spurious`'u yeni split'le yeniden üretir.
- Feature listesini `drop_cols.json`'dan alır, fingerprint ve shortcut listelerini bu sete göre süzer, `features.json`'a yazar.
- `manifest.json` eda-v3 değilse ya da `splits.parquet` eski formattaysa uyarır.

## Teşhis (`a4.diagnose`)

`results/diagnostics/diagnostics.md` ve set bazında json/csv yazar:

| Kontrol | Beklenen | Uyarı eşiği |
|---|---|---|
| Label shuffle AUC (etiketler karıştırılıp eğitilir) | 0.5 civarı | > 0.6 ise koddan sızıntı olabilir |
| Tek feature'lı derinliği 3 ağaç, binary macro-F1 | | > 0.9 ise skor büyük ölçüde o feature'dan geliyor |
| Test satırlarının train'de birebir kopyası | within'de yüksek, held-out'ta düşük | within > %20: episode içi bölmenin şişirdiğinin kanıtı; held-out > %20: `--gap-minutes 120` ile resplit |

## Varyantlar

| Varyant | Ne çıkarılır / eklenir |
|---|---|
| `no_inject` | hiçbir şey (normal model) |
| `with_inj_spurious` | sahte ipucu eklenir (RQ2) |
| `no_fingerprint` | TTL/hops, port, TCP pencere |
| `no_shortcut` | fingerprint + A3 Tier 1 adayları (`shortcut_features`). Fingerprint dışında ek aday yoksa atlanır |

## Test görünümleri

| Görünüm | İçerik | Kullanım |
|---|---|---|
| `heldout` | train'de görülmemiş segmentlerin satırları | ana sonuç |
| `within` | tek segmentli sınıfların episode içi test satırları + held-out benign | eski split'e denk, iyimser |
| `all` | bütün test satırları | |

- Macro metrikler sadece o görünümde bulunan sınıflar üzerinden hesaplanır (`classes_eval`).
- `heldout_evaluable: false`: held-out test'te benign ya da saldırıdan biri yok. Bu durumda macro-F1, MCC, AUC boş bırakılır; `fpr` (sadece benign varsa) ve `detection_recall` (sadece saldırı varsa) yine anlamlıdır.
- Multiclass'ta train'de 50 satırdan (`min_train_per_class`) az olan sınıflar otomatik çıkarılır (`multiclass_dropped_small`). Train'de olmayan test sınıfları `unseen_test_classes` alanında listelenir; binary'de saldırı olarak kalırlar.

## Çıktılar

`results/baseline_v3/<set>/<task>_<variant>[__with_flagged]/<model>/`:

- `metrics.json`: held-out metrikleri, yanında `within_*` ve `all_*` özetleri, `heldout_evaluable`, `inj_spurious_rank`, `top5_features`
- `metrics_<view>.json`, `per_class_<view>.csv`, `confusion_<view>.csv`
- `feature_importance.csv`, `best_params.json`, `grid.csv`, `runtime.json`, `env.json`, `model.joblib`

`a4.aggregate` → `baseline_summary.csv/.md`. `a4.plots` → `figures/`: `variants_<set>_<task>_<view>.png`, `injection_<view>.png` (normal model ile sahte ipuçlu modelin aynı test görünümündeki farkı), `views_<set>_<task>.png` (held-out / within / all), `label_policy_<set>_<view>.png`.

## Seçenekler

- `--quick`: her modelde sadece ilk grid kombinasyonu.
- `--max-train-rows N`: bellek yetmezse train'i N satıra örnekler.
- `--no-save-models`: `model.joblib` kaydetme (varsayılan kaydeder, XAI için gerekli).
- `--policies main with_flagged`: flagged sınıfları dahil eden ek koşu.
- `--overwrite`: var olan sonuçların üzerine yazar.
