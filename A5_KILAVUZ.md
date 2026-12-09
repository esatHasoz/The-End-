# A5 kılavuzu: açıklama hattı ve açıklama metrikleri

Bu dosya ekip üyelerinin yapay zekâ asistanları için yazıldı. Asistan dosyayı okuyup kullanıcıya hangi komutu terminale yapıştıracağını adım adım söylemeli. Her adımın çıktısını istemeli ve kontrol etmeli.

Ön koşul: kullanıcının grubunda a4-v3 koşusu bitmiş olmalı ve modeller kaydedilmiş olmalı. Yani `results/v3/group_x/<dataset>/<task>_<variant>/<model>/model.joblib` dosyaları var olmalı. Bunlar `V3_KILAVUZ.md` Adım 5 ile üretiliyor.

## 1. A5 ne yapar

Proposal'daki A5 görevi "explanation pipeline and metric code". A4'te eğitilen modeller **yeniden eğitilmeden** yüklenir. Her koşu (dataset × task × variant × model) için açıklama çıkarılır ve açıklamanın kalitesi ölçülür.

**Açıklama yöntemleri**

| Anahtar | Yöntem | Hangi modeller |
|---|---|---|
| `model` | Modelin kendi önemi (gain, impurity, \|coef\|) | hepsi |
| `shap` | TreeSHAP (DT, RF), LightGBM'in kendi TreeSHAP'i (`pred_contrib`), lineer SHAP (LR) | hepsi |
| `permutation` | Permutation importance, macro-F1 düşüşü | hepsi |
| `lime_disc` | LIME, `discretize_continuous=True` (quartile) | RF, LightGBM |
| `lime_cont` | LIME, `discretize_continuous=False` | RF, LightGBM |

LIME her iki ayarla da çalışır ve sınıf dengeli bir arka plan kullanır. İki ayarın farklı sonuç vermesi başlı başına bir RQ2 bulgusudur.

**Metrikler**

| Metrik | Tanım |
|---|---|
| Sahte ipucu sırası | `with_inj_spurious` modellerinde her yöntemin `inj_spurious`'a verdiği sıra (1 = en önemli) |
| Sadakat (faithfulness) | Top-k feature train medyanıyla değiştirilince F1 düşüşü − rastgele k feature'ın düşüşü (k = 5, 10) |
| Uyum (agreement) | Yöntemler arası Spearman ve top-10 örtüşmesi |
| Split-half stabilite | Örneklemin iki yarısında hesaplanan sıralamaların Spearman'ı |
| Lokal stabilite | Küçük gürültü altında satır bazında SHAP sıralamasının Spearman'ı |
| Parmak izi payı | Toplam önemin fingerprint feature'larına (ve fingerprint + shortcut'a) düşen kısmı, hem global hem sınıf bazında |

**Model ipucunu gerçekten kullanıyor mu (RQ2 cevap anahtarı)**

Bu bilgi açıklamadan değil, A4 sonuçlarından gelir. Aynı **heldout** testte `no_inject` ve `with_inj_spurious` modelleri karşılaştırılır:

- ΔF1 = F1(no_inject) − F1(with_inj)
- ΔFPR = FPR(with_inj) − FPR(no_inject)

ΔF1 ≥ 0.05 ise ya da ΔFPR ≥ 0.01 olup Wilson %95 güven aralıkları ayrıksa model ipucunu "kullanıyor" sayılır. Heldout değerlendirilemiyorsa (ör. sadece benign var) `all` görünümüne geçilir. Ayrıca doğrudan bir ölçüm de kaydedilir: val'de sadece `inj_spurious` karıştırılınca tahminlerin ne kadarının değiştiği (`cue_flip_rate`).

Bir yöntem ipucunu ilk 3 sırada gösterirse ipucunu "bulmuş" sayılır. Sonuç TP/FN/FP/TN olarak `explainer_reliability.csv` dosyasına yazılır.

**Tasarım kararları ve gerekçeleri**

- **Açıklamalar val'de hesaplanır.** Test'te `inj_spurious` etiketten bağımsızdır. Test'te hesaplanan permutation importance ipucunu kaçırır.
- **Sınıf dengeli örneklem** kullanılır: varsayılan 1000 satır, her sınıftan en az 200 satır ya da sınıfın tamamı. TII'de benign'in tamamı örnekleme girer.
- **Lokal stabilitede gürültü** signed_log1p uzayında eklenir ve sütunun IQR'ı ile ölçeklenir. Port, flag, TTL, hop, pencere, protokol gibi tam sayı/kategorik sütunlar sabit tutulur. `prediction_change_rate` %5'i geçerse eps otomatik yarıya iner. Yine geçerse uyarı yazılır.
- **RF TreeSHAP süre sınırı:** derin ormanlarda TreeSHAP yavaştır. Satırlar 20'lik gruplar halinde açıklanır, 240 saniye dolunca durulur ve kaç satır açıklandığı not edilir.
- **Kapsam dışı:** seed ile yeniden eğitim stabilitesi ve remove-and-retrain proposal'a göre B1'de (ENS 492).

## 2. Kim ne çalıştıracak

| Kişi | Setler | Klasör |
|---|---|---|
| Ahmet/Vedat | cicids2017_orig, cicids2017_corrected | `results/v3/group_a` |
| Esad | nf3_unsw_nb15, nf3_cse_cic_ids2018 | `results/v3/group_b` |
| Selim | 5g_nidd, tii_ssrc_23 | `results/v3/group_c` |

Aşağıdaki komutlarda `group_x` yerine kendi grubunu yaz.

## 3. Adımlar

### Adım 1: Kodu çek ve paketleri kur

Mac / Linux:

```bash
cd ~/Desktop/ENS/The-End-
source .venv/bin/activate
git pull origin main
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
cd <repo klasörü>
.venv\Scripts\Activate.ps1
git pull origin main
pip install -r requirements.txt
```

`shap` ve `lime` paketleri kurulmuş olmalı. Kontrol için:

```bash
python -c "import shap, lime; print(shap.__version__)"
```

### Adım 2: Kabul testi (sahte veri, yaklaşık 3–5 dakika)

```bash
python -m a5.smoke
```

Çıktının sonunda `SONUÇ: HEPSİ GEÇTİ` yazmalı. Test sırasıyla şunları kontrol eder:

1. Uçtan uca çalışıyor mu?
2. İpucunu kullanan ağaç modellerinde SHAP ipucunu 1. sıraya koyuyor mu?
3. `prediction_change_rate` %5'in altında mı?
4. Tekrar çalıştırınca biten koşular atlanıyor mu?
5. aggregate ve plots çalışıyor mu?

`KALDI` yazarsa dur ve çıktıyı olduğu gibi kullanıcıya göster.

### Adım 3: Açıklamaları hesapla

```bash
python -m a5.run --root results/v3/group_x --data-root data/processed
```

Her koşu için ekrana `[i/N] dataset | task | variant | policy | model` satırı ve bitince süre yazılır. Süre setin büyüklüğüne ve RF ağaçlarının derinliğine bağlı. Tahminen:

- LR ve DT: birkaç saniye
- LightGBM: 0.5–2 dakika
- RF: 1–8 dakika

Bir set yaklaşık 32 koşu ediyor, iki set için 30 dakika ile 2 saat arası beklenir.

Çalışma kesilirse aynı komut tekrar çalıştırılır, biten koşular atlanır.

Önce hızlı bir deneme yapmak istersen (tam sonuç yerine geçmez):

```bash
python -m a5.run --root results/v3/group_x --data-root data/processed --quick --out results/v3/group_x/xai_quick
```

Sadece belirli koşular için `--datasets`, `--tasks`, `--variants`, `--models` ve `--methods` seçenekleri var.

### Adım 4: Topla ve grafikleri çiz

```bash
python -m a5.aggregate --root results/v3/group_x
python -m a5.plots --root results/v3/group_x
```

Çıktılar `results/v3/group_x/xai/` altında:

| Dosya | İçerik |
|---|---|
| `xai_summary.md` | Okunacak ana özet: ipucu testi, yöntem güvenilirliği, ortalama metrikler, uyum, sınıf bazında parmak izi, uyarılar |
| `cue_table.csv` | Her `with_inj_spurious` koşusu: ΔF1, ΔFPR, `uses_cue`, `cue_flip_rate`, her yöntemin ipucu sırası ve TP/FN/FP/TN |
| `explainer_reliability.csv` | Yöntem başına recall (model ipucunu kullanırken buldu mu) ve yanlış alarm |
| `xai_summary.csv` | Koşu başına tüm metrikler |
| `agreement.csv` | Yöntem çiftleri arası uyum |
| `per_class_fingerprint.csv` | Sınıf bazında SHAP parmak izi payı ve ilk 5 feature |
| `<dataset>/<run>/<model>/` | `xai.json`, `importance.csv`, `per_class_shap.csv`, `shap_local.npz` (npz GitHub'a gitmez) |
| `figures/` | Grafikler. `figures/README.md` hangi grafiğin çizildiğini ve hangisinin neden atlandığını yazar |

Grafikler:

- `cue_rank_<task>.png`
- `explainer_reliability.png`
- `lime_sensitivity.png`
- `faithfulness_k5_<task>.png`, `faithfulness_k10_<task>.png`
- `stability_<task>.png`
- `agreement_<task>.png`
- `fingerprint_share_<task>.png`
- `per_class_shap_<dataset>_<task>.png`

### Adım 5: Kontrol

Asistan şunlara bakıp kullanıcıya kısaca rapor vermeli:

1. `xai/run.log` dosyasının son satırında `0 hata` yazmalı. `HATA` satırı varsa olduğu gibi göster.
2. `xai_summary.md` dosyasının "Uyarılar" bölümüne bak. `prediction_change_rate` uyarısı ya da SHAP süre sınırı notu varsa listele. Bunlar hata değil, raporda belirtilecek bilgiler.
3. Sahte ipucu tablosunda hangi modeller ipucunu kullanıyor, hangi yöntemler buldu? Bunu 3–4 cümleyle özetle.

Veriyle ilgili bilinen durumlar:

- Grup C'de within görünümünde saldırı yok. A5 within kullanmadığı için bu bir sorun değil.
- TII'de benign çok az (val 184, heldout test 240 satır). ΔFPR yorumlanırken `n_benign` ve güven aralığı birlikte verilmeli.

### Adım 6: GitHub'a gönder

`git add .` kullanma. Sadece kendi grubunun `xai` klasörünü ekle. `shap_local.npz` dosyaları `.gitignore` sayesinde otomatik dışarıda kalır.

```bash
git add results/v3/group_x/xai
git commit -m "group_x: A5 explanations and explanation metrics"
git pull --rebase origin main
git push origin main
```

## 4. Kod kuralı

`a4/` ve `a5/` koduna dokunma. Hata çıkarsa çıktıyı olduğu gibi göster, kodu kendi kendine düzeltmeye kalkma. Ayarlar `a5/config.json` dosyasında: örneklem boyutu, LIME modelleri, eşikler, süre sınırı.
