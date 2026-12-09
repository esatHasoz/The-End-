# eda-v3 / a4-v3 kılavuzu (Grup B ve Grup C için)

Bu dosya, ekip üyesinin yapay zekâ asistanına verilmek üzere yazıldı. Asistan bu dosyayı okuyup kullanıcıya adım adım hangi komutu terminale yapıştıracağını söylemeli, her adımın çıktısını isteyip kontrol etmeli. Kullanıcı Mac kullanıyor, repo `~/Desktop/ENS/The-End-` klasöründe ve `.venv` sanal ortamı var. Kişiye göre farklı olabilir, ilk adımda kontrol edin.

## 1. Ne değişti ve neden

Eski A4 sonuçları şişikti. Sebep kod sızıntısı değil, bölme (split) tasarımıydı: eda-v2 her saldırı sınıfını kendi içinde zamana göre %70/%15/%15 bölüyordu. Saldırıların çoğu tek bir oturumda kaydedildiği için test, train'in birkaç dakika sonrasındaki aynı oturumdu. CICIDS2017'de within test'teki saldırıların %21'inin train'de neredeyse aynısı vardı.

eda-v3 (episode split):

- Bir saldırı sınıfı 30 dakikadan uzun ara verirse yeni oturum (episode) başlar. 50 satırdan küçük episode'lar ayrı oturum sayılmaz.
- Oturumlar ve aradaki benign zaman dilimleri segmentlere ayrılır. Her segment bütün olarak ya train'e ya test'e gider. Sınırlarda 5 dakikalık boşluk bırakılır.
- Birden fazla oturumda görülen saldırılar için en son oturum test'e, en eskisi train'e gider. Benign'in yaklaşık %15'i test'e düşene kadar en son segmentler test'e eklenir.
- Tek oturumda görülen saldırılar dışarıda tutulamaz. Bunlar eski yöntemle oturum içinde bölünür ve `within` olarak işaretlenir.

a4-v3 test'i üç görünümle değerlendirir:

| Görünüm | İçerik |
|---|---|
| `heldout` | Ana sonuç. Modelin hiç görmediği segmentler. |
| `within` | Oturum içi test, eski bölmeye denk, iyimser. |
| `all` | Hepsi. |

Yeni araçlar:

- `eda.resplit`: mevcut `clean.parquet`'ten yeniden böler. EDA'yı CSV'lerden baştan çalıştırmaya, veriyi yeniden indirmeye gerek yok.
- `a4.diagnose`: label shuffle, tek feature ve kopya oranı kontrolleri.
- `no_shortcut` varyantı.
- Düzeltilmiş grafikler.

Grup A'nın (CICIDS2017) sonuçları `results/v3/group_a/` klasöründe, örnek olarak bakılabilir.

## 2. Kim ne çalıştıracak

| Kişi | Grup | Setler (SET1 SET2) | Çıktı klasörü |
|---|---|---|---|
| Esad | B | `nf3_unsw_nb15 nf3_cse_cic_ids2018` | `results/v3/group_b` |
| Selim | C | `5g_nidd tii_ssrc_23` | `results/v3/group_c` |

Aşağıdaki komutlarda `SET1 SET2` ve `group_x` kişinin kendi değerleriyle değiştirilmeli.

Ön koşul: kişinin bilgisayarında kendi setlerinin eski EDA çıktıları duruyor olmalı:

```
eda_repo/results/eda/<set>/clean.parquet
```

Bu dosyalar GitHub'da yok. Yoksa önce o setin EDA'sı `README` adımlarıyla çalıştırılmalı.

## 3. Adımlar

Her adımın çıktısını kontrol edin. Bir adım hata verirse sonrakine geçmeyin.

### Adım 1: Kodu çek

```bash
cd ~/Desktop/ENS/The-End-
source .venv/bin/activate
git checkout main
git pull origin main
pip install -r requirements.txt
ls eda_repo/src/eda/resplit.py eda_repo/src/eda/episode.py a4/diagnose.py
```

Beklenen: üç dosya da listelenmeli.

`git checkout main` hata verirse ("Your local changes would be overwritten"):

```bash
git stash
git checkout main
git pull origin main
```

`a4/plots.py already exists` ya da benzeri bir untracked dosya çakışması olursa, o dosyayı kenara taşıyın:

```bash
mv a4/plots.py ~/Downloads/plots_eski.py
```

Sonra pull'u tekrarlayın.

### Adım 2: Duman testi

```bash
cd eda_repo && python tests/test_eda_smoke.py /tmp/smoke_v3 | grep -E "\[5/10\]|SMOKE" && cd ..
```

Beklenen: birkaç tane `[5/10] episode split ...` satırı ve en sonda `SMOKE TEST OK`. Eğer `[5/10] time-based split per class` yazıyorsa eski kod çalışıyordur, Adım 1'e dönün.

### Adım 3: Yeniden böl (eda-v3)

```bash
cd eda_repo/src
python -m eda.resplit --eda-out ../results/eda/SET1 ../results/eda/SET2
cd ../..
```

Süre birkaç dakika ile yarım saat arası; A3 istatistikleri de yeniden hesaplanıyor. Eski dosyalar `*_v2` adıyla yedeklenir.

Kontrol edilecek dosya: `eda_repo/results/eda/<set>/split_summary.md`. Şunlara bakın:

- **`Benign share in test`:** %10–25 arası olmalı.
- **`Held-out attack classes`:** Birden fazla oturumda kaydedilmiş saldırılar. Boşsa bu sette dürüst saldırı testi yok, sadece benign held-out var. Bu bir hata değil, raporda belirtilir.
- **Kalın "No held-out segment could be formed" uyarısı:** Zaman bilgisi olmayan setlerde (5G-NIDD satır sırası) beklenebilir. Bu sette sadece within görünümü olur.
- **Segments tablosu:** Saldırıların takvimi verinin bilinen kayıt takvimiyle uyumlu mu?

### Adım 4: Export ve teşhis

```bash
python -m a4.export --config a4/config.json --eda-root eda_repo/results/eda --out data/processed --datasets SET1 SET2
python -m a4.diagnose --config a4/config.json --data-root data/processed --datasets SET1 SET2 --out results/v3/group_x/diagnostics
```

Export'ta her set için `train ... | val ... | test ... (heldout N, within M)` satırı çıkmalı. "eda-v2" ya da "splits.parquet eski formatta" uyarısı çıkarsa Adım 3 çalışmamıştır.

Teşhis dosyası: `results/v3/group_x/diagnostics/diagnostics.md`. Nasıl okunur:

- **Label shuffle AUC:** 5 tekrarın ortalaması 0.5 civarında olmalı. Uyarı sadece 5 tekrarın hepsi 0.5'ten aynı yöne uzaksa çıkar. Held-out tek bir saldırı kümesinden oluşuyorsa tekrarlar 0.35–0.65 arası dağılabilir, bu sızıntı değildir.
- **Saldırı satırlarının train'de neredeyse aynısının olma oranı:** Within'de yüksek, held-out'ta düşük olması beklenir ve eski skorların şişmesinin kanıtıdır.
- **Tek feature F1 > 0.9:** O feature tek başına ayırıyor demek. Ortam izi mi gerçek saldırı işareti mi, rapor için not edilir.

Bu noktada `split_summary.md` dosyalarını ve `diagnostics.md`'yi gruba gönderin, bölme mantıklı mı birlikte bakalım.

### Adım 5: Model koşusu

Mac'in uyumaması için ayrı bir terminal sekmesinde `caffeinate -i` açık kalsın, kapak açık ve şarjda olsun.

Önce kısa deneme (birkaç dakika):

```bash
python -m a4.run --config a4/config.json --data-root data/processed --out /tmp/v3_quick --datasets SET1 --quick --no-save-models
```

Hata yoksa tam koşu (setin büyüklüğüne göre 2–6 saat):

```bash
python -m a4.run --config a4/config.json --data-root data/processed --out results/v3/group_x --datasets SET1 SET2 --policies main with_flagged
python -m a4.aggregate --root results/v3/group_x
python -m a4.plots --root results/v3/group_x
python -m a4.plots --root results/v3/group_x --view within --no-per-run
```

Notlar:

- Koşu yarıda kesilirse aynı komutu tekrar çalıştırın, bitmiş koşular atlanır.
- `ATLANDI ... no_fingerprint` ya da `no_shortcut` satırları normaldir. O sette ilgili sütun yoksa ya da shortcut listesi fingerprint ile aynıysa varyant atlanır.
- `with_flagged` sadece flagged sınıfı olan setlerde koşar, diğerlerinde otomatik atlanır.
- `heldout: ... (tek sınıf)` yazıyorsa held-out'ta sadece benign ya da sadece saldırı var. O koşuda macro-F1 ve MCC boş kalır, FPR yine anlamlıdır.
- **TII-SSRC-23:** 8.6M satır, en az 16 GB RAM gerekir. Bellek yetmezse `--max-train-rows 1000000` ekleyin.
- **5G-NIDD:** Zaman bilgisi yok, held-out oluşmayabilir. Bu beklenen bir durum.

Çıktılar:

- `results/v3/group_x/baseline_summary.md`: bütün koşuların tablosu.
- `results/v3/group_x/figures/`: grafikler.
  - `variants_<set>_<task>_heldout.png` ve `_within.png`: normal, sahte ipucu ve ortam izi çıkarılmış modeller.
  - `views_<set>_<task>.png`: held-out ile within farkı, eski skorların şişme payı.
  - `injection_heldout.png`: sahte ipucu testi.
  - `label_policy_<set>_*.png`: flagged sınıflar çıkarılmış ve dahil.
- Her koşunun klasöründe `metrics.json`, `per_class_<view>.csv`, `confusion_<view>.csv`, `feature_importance.csv` ve `model.joblib`. Model dosyası XAI aşaması için gerekli, GitHub'a gitmez.

### Adım 5b: Rapor grafikleri (model koşusu gerekmez)

`a4/report_figs.py` mevcut sonuç dosyalarını okuyup ek grafikler çizer. Mevcut grafiklere dokunmaz. Birkaç saniye sürer.

```bash
python -m a4.report_figs --root results/v3/group_x --old ESKI_SONUC/baseline_summary.csv
```

`--old`: eski (eda-v2) A4 koşusunun `baseline_summary.csv` dosyası. Kişide nerede olduğu farklı olabilir (ör. `results/baseline/baseline_summary.csv` ya da `results/baseline_v2_eski/baseline_summary.csv`). Bulmak için:

```bash
find . -name baseline_summary.csv -not -path "./results/v3/*"
```

Bulunamazsa `--old` vermeden çalıştırın, sadece o grafik çizilmez.

Çıktılar `results/v3/group_x/figures_report/` klasörüne gider:

| Dosya | Ne gösterir |
|---|---|
| `class_heatmap_<set>_heldout.png` ve `_within.png` | Satırlarda sınıflar, sütunlarda varyantlar, hücrelerde F1. Her model ayrı panel. Sınıf adının yanında test satır sayısı yazar. |
| `old_vs_new_<task>.png` | Aynı normal modelin eski bölmede, yeni within'de ve yeni held-out'ta macro-F1'i. "Neden her şey 1.00 çıkıyordu?" sorusunun cevabı. |
| `fpr_ci_<set>.png` | Binary held-out FPR, %95 güven aralığı ve benign satır sayısıyla. Benign 1.000'den azsa başlıkta uyarı çıkar. |
| `injection_f1_fpr.png` | Sahte ipucu testi, F1 ve FPR yan yana. |
| `single_feature_<set>.png` | Tek başına saldırıyı ayıran feature'lar. Ortam izi ve shortcut adayları kırmızı. |

Çizilemeyen grafikler ve sebebi (ör. "within görünümünde saldırı yok") `figures_report/README.md` dosyasına yazılır. Bu bir hata değil.

### Adım 6: GitHub'a gönder (main)

Herkes kendi grup klasörüne ve kendi setlerinin EDA klasörlerine yazdığı için çakışma olmaz. Sadece bu yolları ekleyin, `git add -A` kullanmayın.

```bash
cd ~/Desktop/ENS/The-End-
git add results/v3/group_x eda_repo/results/eda/SET1 eda_repo/results/eda/SET2
git commit -m "group_x: eda-v3 resplit + a4-v3 results (SET1, SET2)"
git pull origin main --no-edit
git push origin main
```

Parquet ve joblib dosyaları `.gitignore` sayesinde gitmez. `git status` çıktısında başka dosyalar (zip, log, eski `results/baseline`) görünürse onları eklemeyin.

Push reddedilirse ("rejected, fetch first"), `git pull origin main --no-edit` ve `git push origin main` komutlarını tekrar çalıştırın.

## 4. Kod kuralı

`eda_repo/src/eda` ve `a4` kodu kişisel olarak değiştirilmez. Bir hata bulunursa gruba yazılır, düzeltme tek seferde main'e girer ve herkes Adım 1'den itibaren tekrar eder.
