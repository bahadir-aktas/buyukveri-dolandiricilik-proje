# B2 — Devir: Mac'te güncel hali kurup çalıştırma

**Sürüm:** 2026-12-13 · `ANLASMALAR.md` Taslak 6 ve `paketler/B2-canli-puanlama.md` düzeltme 2 ile geçerli.

Bu belge B2'nin (canlı puanlama) Mac'te kaldığı yerden devam etmesi içindir. B2-1, B2-2 ve B2-3 Mac'te yapıldı; kalan görevlerin kodu B1'in desteğiyle Windows'ta yazıldı, testleri geçti ve depoda. Aşağıdaki adımlar bittiğinde Mac'inizde bütün B2 işi kurulu, çalışır ve sınanmış olur; sunumda anlatılacaklar da Bölüm 8'de.

- Görev ayrıntıları: `paketler/B2-canli-puanlama.md`. Adlar ve kurallar: `ANLASMALAR.md`. Servisler: `altyapi/KURULUM.md`. Demo akışı: `altyapi/DEMO.md`.
- Yapılanların teknik kaydı (final raporun kaynağı): `rapor_notlari/B2.md`.
- Komutların hepsi Mac'te **Terminal**'de, aksi yazmadıkça depodaki `altyapi/` klasöründe çalıştırılır.
- Codex ya da ChatGPT ile çalışıyorsanız Bölüm 10'daki metni ilk mesaj olarak verin.

---

## 1. Durum: ne yapıldı, ne kaldı

| Görev | Ne | Yürüten | Durum |
|---|---|---|---|
| B2-0 | Kurulum (Mac) | B2 | Bitti; Docker belleği 10 GB'a çıkarılacak (Bölüm 2) |
| B2-1 | Kafka mesajını çözme | B2 | Bitti (`test_b2_1` BAŞARILI) |
| B2-2 | Durumlu kart özellikleri + geçici `ortak/ozellikler.py` | B2 | Bitti (`test_b2_0`, `test_b2_2` BAŞARILI) |
| B2-3 | Model yükleme ve puanlama | B2 | Bitti (`test_b2_3` BAŞARILI) |
| B2-3 adım 4 | Deneme modeli betiği `akis/deneme_modeli/egit.py` | B1 (destek) | Bitti; model her bilgisayarda bir kez eğitilir (Bölüm 4) |
| B2-4 | Elasticsearch'e yazma | B1 (destek) | Bitti (`test_b2_4_es` BAŞARILI) |
| B2-4b | Cassandra'ya yazma | B1 (destek) | Bitti (`test_b2_4b_cassandra` BAŞARILI) |
| B2-5 | Uçtan uca akış | B1 (destek) | Bitti (`test_b2_5_akis` BAŞARILI) |
| B2-6 | Eğitim–canlı tutarlılık | B1 (kod) · B2 (ölçüm) | Kod ve testi bitti; **ölçüm A2'nin `ozellikler.py`'si ve modeli gelince** (Bölüm 7) |
| B2-7 | Gecikme ve demo hızı | B1 (destek) · B2 + B1 (Mac'te karar) | Windows ölçümü bitti (`akis/sonuclar/gecikme.csv`); **demo hızı Mac'te tek ölçümle kesinleşir** (Bölüm 6) |

Sizde kalanlar: Bölüm 2–6 (Mac'te kurulum, sınama, demo hızı), A2'den sonra Bölüm 7, sunum için Bölüm 8. Final raporun "Canlı puanlama" bölümü için taslak `rapor_notlari/` altında ayrıca hazırlanır.

---

## 2. Mac'te hazırlık (bir kez, ~10 dk)

1. **Docker belleği 10 GB:** Docker Desktop → Settings (dişli) → Resources → Advanced → **Memory limit: 10 GB** → Apply & restart. Kontrol:
   ```
   docker info --format 'Docker bellek: {{.MemTotal}} bayt'
   ```
   → yaklaşık **10,7 milyar** bayt. (8 GB ile akış sırasında Cassandra ya da Elasticsearch kapanır.)
2. **Proje klasörünün yeri:** yolda **boşluk** olmamalı ve klasör **iCloud ile eşitlenen** bir yerde (Masaüstü, Belgeler) olmamalı; iCloud dosyaları buluta taşıyıp Mac'ten silebilir, Docker o dosyaları göremez. Önerilen yer: `~/proje/dolandiricilik`.
   - Klasör şu an `~/Documents/...` altındaysa taşıyın (önce servisleri durdurun):
     ```
     cd <eski proje klasörü>/altyapi && docker compose --profile canli stop
     mkdir -p ~/proje
     mv "<eski proje klasörü>" ~/proje/dolandiricilik
     ```
     Codex kullanıyorsanız projeyi Codex'te yeni yoldan açın. İmaj ve Docker'daki veriler (Kafka, Elasticsearch, Cassandra, ara kayıt) taşınmadan kalır; yeniden derleme gerekmez.
3. **Ham veri:** `veri/ham/` içinde iki zip **açılmamış** olarak durmalı: `train_transaction.csv.zip`, `train_identity.csv.zip`. Kontrol (proje klasöründe):
   ```
   shasum -a 256 veri/ham/*.zip
   ```
   Değerler `BASLARKEN.md` adım 5'tekiyle aynı olmalı. Zip'ler yoksa ekipten elden alın.

## 3. Güncel kodu alma

Proje klasöründe:
```
git status
git checkout main
git pull
```
- `git status`'ta `ortak/ozellikler.py` "untracked" görünür: bu sizin geçici dosyanız, **silmeyin ve commit'lemeyin** (A2'nin sürümü gelene kadar testler ve akış onu kullanır).
- `git pull`'dan sonra şunlar gelmiş olmalı: `veri/temiz/sema.json`, `veri_hazirlama/a1_veri_hazirlama.ipynb` (A1'in teslimi), `akis/puanlama.py` ve `akis/olcumler.py` (bütün fonksiyonlar dolu), `akis/deneme_modeli/egit.py`, `akis/sonuclar/gecikme.csv`, `rapor_notlari/B2.md`.
- Eski `b2-gorev` dalınız ana dala birleştirildi. `main`'e doğrudan gönderim kapalıdır: yeni iş için güncel `main`'den yeni bir dal açın (`git checkout -b b2-mac`), commit'leri o dala gönderin (`git push -u origin b2-mac`), iş bitince GitHub'da pull request açın; birleştirmeyi B1 yapar.

## 4. Veri ve deneme modeli (~15 dk)

1. **A1'in temiz verisi** (`veri/temiz/` yoksa ya da A1 defteri güncellendiyse):
   ```
   docker compose up -d
   ```
   Tarayıcı: `http://localhost:8888` → `veri_hazirlama/a1_veri_hazirlama.ipynb` → **Run → Run All Cells** (~7 dk). Defterin sonlarına doğru eski bir SHA-256 hücresi `AssertionError` verip durabilir (A1'in bilinen hatası, GitHub Issue #2); veri dosyaları o hücreden **önce** yazılır, sorun değil. Bitince **Kernel → Shut Down All Kernels** (sekmeyi kapatmak yetmez).
   Kontrol: `veri/temiz/` altında `egitim.parquet/`, `test.parquet/`, `sema.json`; `sema.json` içinde `"egitim_satir": 472432`, `"test_satir": 118108`.
2. **Deneme modeli** (A2'nin modeli gelene kadar akış bununla çalışır; servisler KAPALI olmalı):
   ```
   docker compose --profile canli stop
   docker compose run --rm spark python3 /proje/akis/deneme_modeli/egit.py
   ```
   → `Deneme modeli kaydedildi: ... (50000 satır, ...)` (~2–3 dk). Açılış kontrolü:
   ```
   docker compose run --rm spark python3 -c "from akis.puanlama import model_yukle; print(model_yukle('/proje/akis/deneme_modeli')[1]['surum'])"
   ```
   → `v0-deneme`. Model klasörü (`akis/deneme_modeli/model/`) depoya gitmez.

## 5. Bütün testler (~10 dk)

Önce servisler ve hazırlık:
```
docker compose --profile canli up -d --wait
docker compose --profile canli run --rm spark python3 /proje/altyapi/hazirla.py
```
Sonra sırayla; her birinin son satırı **`SONUÇ: BAŞARILI`** olmalı:

| Test | Komut |
|---|---|
| B2-1 | `docker compose run --rm spark python3 /proje/akis/test_b2_1_okuma.py` |
| B2-2 (geçici dosya) | `docker compose run --rm spark python3 /proje/akis/test_b2_0_ozellikler.py` |
| B2-2 (akış) | `docker compose run --rm spark python3 /proje/akis/test_b2_2_ozellik.py` |
| B2-3 | `docker compose run --rm spark python3 /proje/akis/test_b2_3_puanlama.py` |
| B2-4 | `docker compose --profile canli run --rm spark python3 /proje/akis/test_b2_4_es.py` |
| B2-4b | `docker compose --profile canli run --rm spark python3 /proje/akis/test_b2_4b_cassandra.py` |
| B2-5 | `docker compose --profile canli run --rm -e MODEL_KLASORU=/proje/akis/deneme_modeli spark python3 /proje/akis/test_b2_5_akis.py` (~2 dk) |
| B2-6/7 | `docker compose run --rm spark python3 /proje/akis/test_b2_6_7_olcumler.py` |

`test_b2_4`, `test_b2_4b` ve `test_b2_5` sıfırlama yapar (önceki kayıtlar silinir); normaldir. Bir test başarısız olursa çıktının son 20 satırını B1'e iletin; testi ya da `ANLASMALAR.md`'yi değiştirmeyin.

**Elle deneme (akışı gözle görmek, ~5 dk):** üç terminal açın, hepsinde `altyapi/` klasörü.
1. Terminal 1: `docker compose --profile canli run --rm spark python3 /proje/altyapi/sifirla.py --evet`, sonra akış:
   ```
   docker compose --profile canli run --rm -e MODEL_KLASORU=/proje/akis/deneme_modeli spark python3 /proje/akis/puanlama.py
   ```
   `Akış başladı` yazınca bırakın.
2. Tarayıcı: `http://localhost:5601/app/dashboards#/view/dolandiricilik-pano`. İlk kayıt yazılana kadar panellerde "Field islenme_zamani was not found" hatası görünür: dizin henüz yok, normaldir.
3. Terminal 2: `docker compose --profile canli run --rm spark python3 /proje/gonderici/gonderici.py --hiz-carpani 1440 --en-fazla 1000 --bekle 30`. Panoda sayılar artar; Terminal 1'de her partide `parti N: X işlem, Y alarm, 0 bozuk` satırı görünür.
4. Terminal 3: panodaki "Son alarmlar" tablosundan bir `kart_id` kopyalayıp:
   ```
   docker compose exec cassandra cqlsh -e "SELECT olay_zamani, transactionid, skor, alarm FROM dolandiricilik.islem_skorlari WHERE kart_id='<kart_id>' LIMIT 10;"
   ```
5. Terminal 1'de Ctrl+C (kapanışta `py4j` uyarıları zararsızdır).

## 6. Demo hızı (Mac'te, B1 ile; ~10 dk)

Windows'ta ölçülen (pano açık, 3.000 işlem; `akis/sonuclar/gecikme.csv`): hız 1440'ta gecikme p95 **3,8 sn**, 2880'de 6,2 sn, 5760'ta 11,6 sn, 11520'de 13,4 sn. Şart: **p95 ≤ 5 sn** (işlemlerin %95'i en geç 5 saniyede panoya düşer) ve beklemeden sonraki ilk iki test partisi dışında Spark'ın "falling behind" uyarısı (gelen işlemlere yetişemiyor) yok. Ön öneri **1440**; gecikme bilgisayara bağlı olduğu için demo hızı demo bilgisayarında kesinleşir. Windows'ta "falling behind" şartı hiçbir hızda sağlanmadı (1440'ta ilk iki test partisi dışında 13 uyarı; nedeni belirsiz); Mac'te bu uyarıyı görmek beklenmedik değildir, sayımı B1 yapar.

Ölçüm (Kibana panosu tarayıcıda **açık ve önde**; akış ayrı terminalde, günlüğü dosyaya yazılarak):
```
docker compose --profile canli run --rm spark python3 /proje/altyapi/sifirla.py --evet
docker compose --profile canli run --rm -e MODEL_KLASORU=/proje/akis/deneme_modeli spark python3 /proje/akis/puanlama.py 2>&1 | tee ~/akis_1440.log
```
Başka bir terminalde:
```
docker compose --profile canli run --rm spark python3 /proje/gonderici/gonderici.py --hiz-carpani 1440 --en-fazla 3000 --bekle 60
```
Gönderici bitince birkaç saniye bekleyin, akışı Ctrl+C ile durdurun, sonra:
```
docker compose --profile canli run --rm spark python3 /proje/akis/olcumler.py gecikme --hiz-carpani 1440
```
Gönderim sürerken bir kez `docker stats --no-stream` alın (bellek; B1'in Mac doğrulaması için). B1'e iletin: olcumler'in yazdığı satır, `docker stats` çıktısı ve `~/akis_1440.log` dosyasının kendisi (şarttaki "falling behind" sayımı ısınmayı ve ilk iki test partisini dışarıda bırakır; sayımı B1 günlükten yapar). p95 5 sn'nin altında kalırsa 2880 de aynı yolla denenir. `akis/sonuclar/gecikme.csv`'ye eklenen Mac satırı kendi dalınıza commit'lenir (commit mesajına "Mac" yazın; dal ve pull request: Bölüm 3).

## 7. A2'nin dosyaları gelince: Görev B2-6 ölçümü

A2 `ortak/ozellikler.py` ve `modeller/v0/` (ya da `v1/`) teslim edince — paket Görev B2-6 adım 3:
1. Geçici `ortak/ozellikler.py`'nin bir kopyasını proje klasörünün dışına alın (ör. `cp ortak/ozellikler.py ~/ozellikler_yedek.py`), sonra dosyayı silin ve `git pull` ile A2'ninkini alın. `test_b2_0` ve `test_b2_2`'yi yeniden çalıştırın.
2. A1 defteri güncellendiyse Bölüm 4.1'i yeniden yapın.
3. `sifirla.py --evet` → akış (`-e MODEL_KLASORU=/proje/modeller/v1`; yoksa `v0`) → `gonderici.py --en-fazla 1000 --hiz-carpani 100000` → bitince:
   ```
   docker compose --profile canli run --rm -e MODEL_KLASORU=/proje/modeller/v1 spark python3 /proje/akis/olcumler.py tutarlilik
   ```
   Beklenen satır: `Tutarlılık: 1000 ortak işlem × 6 sütun karşılaştırıldı; uyuşmayan satır: 0 → ...` (sonuç `akis/sonuclar/tutarlilik.csv`). İki sayıya da bakın: ortak işlem 1000 değilse (ör. akış bitmeden çalıştırıldıysa) "0 uyuşmayan" kanıt sayılmaz; akışın bitmesini bekleyip yeniden çalıştırın. Uyuşmazlık varsa hangi sütun ve işlem olduğuna bakın; kök nedeni A2 ile birlikte bulun (çoğunlukla sıralama, 7 gün sınırı ya da tür).
4. `test_b2_5`'i A2'nin modeliyle yeniden çalıştırın (komuttaki `-e MODEL_KLASORU=...` yerine A2'nin klasörü).
5. `rapor_notlari/B2.md`'ye ölçüm notu (biçim: `rapor_notlari/README.md`), kendi dalınıza commit + push, pull request (Bölüm 3).

## 8. Sunumda B2'yi anlatırken

Ayrıntı ve sayılar `rapor_notlari/B2.md`'deki "Rapor paragrafı" satırlarında. Beş ana fikir:

1. **Akış:** Kafka → Spark Structured Streaming → her 2 saniyede bir mikro-parti → puan → Elasticsearch (canlı pano) ve Cassandra (kalıcı kayıt).
2. **Durumlu özellikler:** Her kartın son 7 günlük geçmişi Spark'ın durum deposunda (`applyInPandasWithState`) tutulur; yeni işlem gelince "son 1 saatte kaç işlem", "7 günlük ortalamaya göre tutar" gibi 5 bilgi bu geçmişten hesaplanır. Gösterim başında gönderilen **ısınma** işlemleri bu geçmişi doldurur ama puanlanmaz.
3. **Puanlama:** Model akışa değil, her partinin normal DataFrame'ine `foreachBatch` içinde uygulanır; eşik ve sürüm `model_bilgisi.json`'dan okunur; sürümler uyuşmazsa akış başlamaz.
4. **Kopyasızlık ve dayanıklılık:** Ara kayıt (checkpoint) Kafka konumunu ve kart geçmişlerini tutar; akış durup yeniden başlayınca kaldığı yerden devam eder. Elasticsearch'te belge kimliği, Cassandra'da birincil anahtar işlem kimliğine bağlı olduğu için aynı işlem iki kez yazılsa kopya oluşmaz (testte gösterildi).
5. **Ölçümler:** Gecikme (Bölüm 6'daki sayılar) ve eğitim–canlı tutarlılık (Bölüm 7; "aynı işlem eğitimde ve canlıda aynı puanı alıyor" kanıtı).

Kendi kendinize sınamak için Codex'e ya da ChatGPT'ye `rapor_notlari/B2.md`'yi verip "bu beş maddeyi bana sorarak sına" diyebilirsiniz.

## 9. Sık sorunlar (Mac)

| Belirti | Ne yapılır |
|---|---|
| `ModuleNotFoundError: pandas` ya da Spark sürümü 3.5.10 değil | Proje imajı yerine başka bir Spark imajı kullanılıyor; komutlar `altyapi/` klasöründe `docker compose ...` ile çalıştırılmalı |
| Akış sırasında bir konteyner kapanıyor / "Java heap space" | Docker belleği 10 GB mı (Bölüm 2.1)? Defter açık mı (Kernel → Shut Down All Kernels)? |
| `test_b2_5`'te "model var" HATA | Deneme modeli eğitilmedi (Bölüm 4.2) ya da `-e MODEL_KLASORU=...` yazılmadı |
| `ModuleNotFoundError: ortak.ozellikler` | Geçici `ortak/ozellikler.py` silinmiş; A2'ninki gelmediyse yedeğinizden (`~/ozellikler_yedek.py`, Bölüm 7.1) geri koyun |
| `veri/temiz/` içine yazılamıyor ya da dosyalar kayboluyor | Klasör iCloud'da (Bölüm 2.2) |
| Diğerleri | Paketin "Sık sorunlar" tablosu (`paketler/B2-canli-puanlama.md` Bölüm 5) |

## 10. Codex ya da ChatGPT ile devam ediyorsanız (ilk mesaj)

Codex depodaki dosyaları kendisi okur. ChatGPT'nin web arayüzünde asistan depoyu göremez: bu belgeyi (`paketler/B2-DEVIR.md`) ve `paketler/B2-canli-puanlama.md`'yi sohbete dosya olarak yükleyip aşağıdaki metni öyle gönderin; başka bir dosya isterse onu da yükleyin.

```
Bu depoda B2 (Canlı puanlama) rolünün yardımcısısın. Önce paketler/B2-DEVIR.md'yi oku;
bütün görevlerin kodu yazıldı ve testleri geçiyor. Kaynak sırası: ANLASMALAR.md >
akis/*.py iskeletleri (ad, imza, docstring SABİT) > paketler/B2-canli-puanlama.md >
paketler/B2-DEVIR.md > paketler/00-CALISMA-KURALLARI.md.
Kurallar: test dosyalarını, ANLASMALAR.md'yi ve altyapi/ dosyalarını değiştirme; pip install
yok; komutlar altyapi/ klasöründe docker compose ile (proje imajı buyukveri-spark:2);
ortak/ozellikler.py, veri/, akis/deneme_modeli/model/ ve ara_kayit/ commit'lenmez.
Bir iş ancak testin gerçek "SONUÇ: BAŞARILI" çıktısıyla biter.
Sıradaki iş: B2-DEVIR.md Bölüm 2'den başlayarak adım adım ilerle; her adımda çalıştırdığın
komutu ve çıktısının son satırlarını göster.
```
