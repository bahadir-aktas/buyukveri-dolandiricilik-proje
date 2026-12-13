# B2 — Canlı puanlama: rol paketi

**Sürüm:** 2026-12-13, düzeltme 2 (deneme modelinin `egit.py`'si artık depoya gider, eğitilmiş model gitmez; önceki, 2026-12-11 düzeltme 1: Görev B2-7: "falling behind" şartı ilk iki test partisini dışarıda bırakır; pano etkisi tek ölçüm olarak yazıldı; önceki: hazır Kibana panosu, Görev B2-5 ve B2-7'nin Tuzaklar kısmında; 2026-12-10: Görev B2-4b Cassandra'ya yazma) · `ANLASMALAR.md` Taslak 6 ile geçerli. Depodaki dosyanın sürümü ChatGPT Projenizdekinden yeniyse Projedeki dosyayı yenileyin.

> **2026-12-13 devir:** Bütün görevlerin kodu yazıldı ve testleri geçiyor. Kaldığınız yerden devam etmek için önce `paketler/B2-DEVIR.md`'yi okuyun (Mac'te kurulum, sınama, demo hızı, A2'den sonra B2-6).

> **2026-12-10'dan önce başladıysanız:** (1) depoyu güncelleyin; (2) imajı yeniden derleyip test edin (`altyapi/KURULUM.md` Adım 4; ~1 dk); (3) servisleri açıp `hazirla.py`'yi bir kez çalıştırın (KURULUM Adım 6; Cassandra tablosunu kurar); (4) ChatGPT Projenizdeki `ANLASMALAR.md`, bu dosya ve `akis/puanlama.py`'yi yenileyin. Yaptığınız işler geçerli kalır; yeni iş yalnız Görev B2-4b ve B2-5 adım 1'deki küçük ek. B2-5'i bitirdiyseniz `test_b2_5` artık Cassandra'yı da sınar: B2-4b'den sonra yeniden çalıştırın.

Bu paket B2 rolünün bütün işini görevlere bölerek anlatır. Görevler sırayla yapılır; her görev ChatGPT Projenizdeki sohbete "Görev B2-N" yazılarak açılır. **İstisna:** Görev B2-6, A1'in gerçek verisini ve A2'nin `ozellikler.py`'si ile modelini bekler; bunlar gelmediyse B2-5'ten sonra B2-7'ye geçin, B2-6'yı gelince yapın.

- Adlar, biçimler ve kurallar: `ANLASMALAR.md` (özellikle **Anlaşma 2, 3.4, 4, 5**). Bu paket onları tekrar tanımlamaz; çelişki görürseniz `ANLASMALAR.md` geçerlidir.
- Nasıl çalışılır: `paketler/00-CALISMA-KURALLARI.md`.
- Kurulum: `altyapi/KURULUM.md` (Adım 6: B tarafı).

**A tarafından farkı:** B2'ye **iskelet kod ve testler** verilir. `akis/puanlama.py` ve `akis/olcumler.py` içinde fonksiyon adları, imzaları ve ne yapacakları yazılıdır; gövdeleri `NotImplementedError` verir. B2 gövdeleri doldurur. Her görevin bir test dosyası vardır (`akis/test_b2_*.py`); görev, testi `SONUÇ: BAŞARILI` verince biter (B2-0 hariç: orada testlerin başarısız olması beklenir). **Testler ve imzalar değiştirilmez** (yanlış olduğunu düşünürseniz B1'e yazın; test hatası olabilir, birlikte düzeltilir).

---

## 0. ChatGPT Projesi kurulumu (bir kez)

1. ChatGPT'de yeni bir **Proje** açın (ad önerisi: "B2 Canlı puanlama").
2. Projeye şu dosyaları yükleyin (depodan): `ANLASMALAR.md`, `paketler/00-CALISMA-KURALLARI.md`, `paketler/B2-canli-puanlama.md` (bu dosya), `akis/puanlama.py`, `akis/olcumler.py`.
3. Projenin **Talimatlar** (Instructions) alanına aşağıdaki metni aynen yapıştırın.
4. Belgeler ya da iskelet değişirse (depoda yeni sürüm) Projedeki dosyaları da yenileyin. Test dosyalarını yüklemek gerekmez; bir test başarısız olunca o testin çıktısını ve ilgili test dosyasını sohbete yapıştırın.

```
Sen bu projede B2 (Canlı puanlama) rolünün teknik yardımcısısın. Proje: bankacılık
işlemlerinde gerçek zamanlı dolandırıcılık tespiti (Kafka, Spark Structured Streaming,
MLlib, Elasticsearch). B2'nin işi: Kafka'daki işlemleri okuyup kart davranış
özelliklerini durumlu (stateful) hesaplamak, A2'nin modeliyle puanlamak, sonucu
Elasticsearch'e yazmak; tutarlılık ve gecikmeyi ölçmek.

KAYNAKLAR (çelişkide üstteki geçerli):
1. ANLASMALAR.md — adlar, türler, imzalar, kurallar. Tek doğru kaynak.
2. akis/puanlama.py ve akis/olcumler.py — iskelet: adlar, imzalar, docstring'ler SABİT.
3. B2-canli-puanlama.md — görevler: amaç, yapılacaklar, test, bitti şartı, tuzaklar.
4. 00-CALISMA-KURALLARI.md — çalışma protokolü, yanıt şablonu, hata protokolü,
   teslim notu ve rapor notu.
5. Genel bilgin — yalnızca yukarıdakilerde boşluk varsa ve çelişmiyorsa.

DEĞİŞMEZ KURALLAR:
- Ortam: proje Docker imajı, PySpark 3.5.10 (Structured Streaming, MLlib), Python
  3.10, confluent-kafka 2.16.2, elasticsearch 8.19.3. pip install yok. Kod yolları
  /proje/ ile başlar. Program defterden değil, docker compose run ile betik olarak
  çalışır.
- Fonksiyon adlarını, imzalarını, sabitleri ve test dosyalarını değiştirme; yalnızca
  gövdeleri doldur. Gerekli importlar dosyanın başına eklenebilir; yardımcı fonksiyon
  eklenebilir (adı _ ile başlar).
- Elasticsearch'e yalnız resmi Python istemcisinin bulk yardımcısıyla yaz;
  elasticsearch-hadoop kullanılmaz (Spark 3.5 ile uyumsuz).
- Model akış DataFrame'ine değil, foreachBatch içindeki normal DataFrame'e uygulanır.
- isinma = true işlemler puanlanmaz ve yazılmaz; bozuk mesajlar sayılır, işlenmez.
- Bellek: aynı anda tek Spark oturumu; akış çalışırken defter açık olmaz;
  docker compose down -v ve docker volume prune yasak.
- Belgede olmayan bilgi gerekirse "BELGEDE YOK: ..." de, uydurma, onay bekle.
- Bir görev ancak bitti şartı (çoğunlukla testin "SONUÇ: BAŞARILI" çıktısı)
  kullanıcının yapıştırdığı gerçek çıktıyla karşılanınca biter (Görev B2-0'da
  B2 testlerinin başarısız olması beklenir; B2-0'ın "veri gelince" satırları
  görevi kapatmayı beklemez, veri gelince ayrıca yapılır). Testi geçmek için testi ya da
  kuralı değiştirme.
- Her yanıtta 00-CALISMA-KURALLARI.md Bölüm 3 şablonunu kullan; fonksiyonu tam ver.
- "Görev B2-N" yazılınca: paket dosyasında "### Görev B2-N" başlığını bul
  ve oradaki metne dayan. Önce görevin "Kısaca" bölümünü sade dille aktar, sonra
  görevi ve ilgili Anlaşma bölümünü 5 satırda özetle, Adım 1'e geç. Görev
  bitince teslim notu + rapor notu üret.
- Aynı hata 3 denemede çözülmezse TAKILDIM raporu üret.
- "DURUM ÖZETİ" istenince 00-CALISMA-KURALLARI.md Bölüm 7 şablonunu kullan.

Yanıt dili Türkçe; kod içindeki adlar belgelerdeki gibi.
```

---

## 1. Rol bir bakışta

**Bu rolde ne yapacaksınız:** Gösterim sırasında işlemler tek tek, gerçek zamanlıymış gibi sisteme akar. Yazacağınız program her gelen işlemi alır, kartın son 7 günlük davranışını hatırlayarak 5 davranış bilgisini hesaplar, A2'nin modeline puanlatır ve sonucu birkaç saniye içinde panoya (Kibana) yazar; aynı sonucu kalıcı kayıt için Cassandra'ya da yazar. Ayrıca bu hesabın eğitimdekiyle birebir aynı olduğunu ve ne kadar hızlı çalıştığını ölçüp gösterirsiniz. Programın iskeleti ve her parçanın testi hazır; siz parçaların içini doldurursunuz.

**Amaç:** Kafka'dan gelen her işlemi, kartın son 7 günlük davranışıyla birlikte, eğitimdekiyle **birebir aynı** özelliklerle puanlamak ve sonucu birkaç saniye içinde Elasticsearch'e (Kibana panosuna) ve Cassandra'ya (kalıcı kayıt) yazmak; bunun doğru (tutarlılık) ve hızlı (gecikme) olduğunu ölçerek göstermek.

| | |
|---|---|
| **Yapar** | `akis/puanlama.py` (mesaj çözme, durumlu özellikler, puanlama, ES'e ve Cassandra'ya yazma, akış); `akis/olcumler.py` (tutarlılık ve gecikme ölçümü); `akis/sonuclar/tutarlilik.csv`, `akis/sonuclar/gecikme.csv`; A2'ninki gelene kadar **geçici** `ortak/ozellikler.py` (yalnız kendi bilgisayarında). |
| **Yapmaz** | Veri hazırlama (A1), model eğitimi ve kalıcı `ortak/ozellikler.py` (A2), servisler (Cassandra tablosu dahil), gönderici, Kibana panosu (B1). Özellik tanımlarını, mesaj ve ES alanlarını tek başına değiştirmez (`ANLASMALAR.md` Bölüm 7). |
| **Girdi** | Kafka `islemler` konusu (B1'in göndericisi, Anlaşma 2); `veri/temiz/` (A1'in defterini çalıştırarak siz üretirsiniz); `ortak/ozellikler.py` (A2; gelene kadar kendi geçici sürümünüz); `modeller/vN/` (A2; v0 gelene kadar kendi deneme modeliniz, Görev B2-3). |
| **Çıktı** | `islem-skorlari` dizinine yazılan kayıtlar (Anlaşma 5.2) ve aynı kayıtlar Cassandra'da `dolandiricilik.islem_skorlari` tablosunda (Anlaşma 5.3); `akis/puanlama.py`, `akis/olcumler.py`; `akis/sonuclar/*.csv`; `rapor_notlari/B2.md` (önerilir). |
| **Kimi bekler** | Veri gerektirmeyen görevlerle hemen başlar: B2-0 (kurulum), B2-1, B2-2 (geçici özellikler kendinden), B2-3'ün test kısmı, B2-4, B2-4b — bunların testleri kendi küçük örnek verisini üretir. Gerçek veri gerektirenler (B2-3 adım 4 deneme modeli, B2-5, B2-7) A1'in ilk teslimini (defter + `sema.json`) bekler; B2-6 ayrıca A2'nin `ozellikler.py`'si ve modelini. |
| **Kim onu bekler** | B1 (Kibana panosu gerçek kayıtlarla), demo. |
| **B2'nin klasörleri** | Yalnız bunlara yazar: `akis/`, `rapor_notlari/B2.md`. `ortak/` A2'nindir: geçici `ozellikler.py` depoya **gönderilmez**. |

**Bilgisayar şartı:** ≥ 12 GB RAM (16 GB önerilir); Docker'a **10 GB** bellek (bütün servisler birlikte; `ANLASMALAR.md` → "Bellek"). Akış çalışırken başka defter ya da Spark oturumu açık olmaz.

**Git ile çalışma (önerilir, zorunlu değil):** Git kullanıyorsanız kendi dalınızda (örn. `b2-gorev-2`) çalışın, iş bitince pull request açın; güncellemeler tek komutla (`git pull`) gelir. Kullanmıyorsanız teslim ve güncelleme `BASLARKEN.md` adım 11–12'deki web yoluyla yapılır. Her iki yolda da teslimden önce ilgili testler çalıştırılır ve sonuç teslim notuna yapıştırılır. `veri/`, `ara_kayit/` ve geçici `ortak/ozellikler.py` commit'lenmez.

**Testlerin çalıştırılması:** Hepsi `altyapi/` klasöründe, servisler açıkken ya da kapalıyken (tabloda):

| Test | Görev | Servis gerekir mi | Komut |
|---|---|---|---|
| `test_b2_0_ozellikler.py` | B2-2 | Hayır | `docker compose run --rm spark python3 /proje/akis/test_b2_0_ozellikler.py` |
| `test_b2_1_okuma.py` | B2-1 | Hayır | `docker compose run --rm spark python3 /proje/akis/test_b2_1_okuma.py` |
| `test_b2_2_ozellik.py` | B2-2 | Hayır | `docker compose run --rm spark python3 /proje/akis/test_b2_2_ozellik.py` |
| `test_b2_3_puanlama.py` | B2-3 | Hayır | `docker compose run --rm spark python3 /proje/akis/test_b2_3_puanlama.py` |
| `test_b2_4_es.py` | B2-4 | **Evet** | `docker compose --profile canli run --rm spark python3 /proje/akis/test_b2_4_es.py` |
| `test_b2_4b_cassandra.py` | B2-4b | **Evet** | `docker compose --profile canli run --rm spark python3 /proje/akis/test_b2_4b_cassandra.py` |
| `test_b2_5_akis.py` | B2-5 | **Evet** | `docker compose --profile canli run --rm -e MODEL_KLASORU=/proje/akis/deneme_modeli spark python3 /proje/akis/test_b2_5_akis.py` (A2'nin v0'ı gelince `-e ...` kısmı çıkarılır) |
| `test_b2_6_7_olcumler.py` | B2-6, B2-7 | Hayır | `docker compose run --rm spark python3 /proje/akis/test_b2_6_7_olcumler.py` |

`test_b2_4`, `test_b2_4b` ve `test_b2_5` **sıfırlama yapar** (Kafka'daki işlemler, ara kayıt ve `islem-skorlari` silinir; Cassandra tablosu boşaltılır). Her test "OK / HATA" satırları ve en sonda `SONUÇ:` yazar.

---

## 2. Görevler

### Görev B2-0 — Kurulum

**Kısaca:** Bütün servisleri (Kafka, Elasticsearch, Kibana, Cassandra) kendi bilgisayarınızda çalıştırıyor ve hazır testleri bir kez çalıştırıyorsunuz. Altyapı testleri başarılı olmalı; B2 testlerinin (`test_b2_*`) ise şimdilik başarısız olması normal: içlerini siz dolduracaksınız. Her görev, o görevin testi başarılı olunca biter.

**Amaç:** Bütün servisleri kendi bilgisayarınızda çalıştırmak ve testlerin (henüz) başarısız olduğunu görmek.
**İlgili:** `altyapi/KURULUM.md` (Adım 1–4 ve 6), `ANLASMALAR.md` → "Ortak sabitler".

**Yapılacaklar:**
1. Depoyu bilgisayara alın: `git clone https://github.com/bahadir-aktas/buyukveri-dolandiricilik-proje.git` (önerilir) ya da GitHub sayfasında "Code → Download ZIP". Yol kuralı: Türkçe karakter, boşluk, OneDrive yok (örn. `C:\proje\dolandiricilik`, Mac'te `~/proje/dolandiricilik`).
2. `altyapi/KURULUM.md`'yi Adım 1–4 ve 6'ya göre uygulayın: Docker belleği 10 GB, imajı derleme, `imaj_test.py`, `docker compose --profile canli up -d --wait`, `docker compose --profile canli run --rm spark python3 /proje/altyapi/hazirla.py`, `test_altyapi.py` (komutların hepsi `altyapi/` klasöründe; KURULUM Bölüm 6).
3. **Veri (A1'in ilk teslimi gelince; beklerken adım 4'e ve Görev B2-1'e geçin):** iki ham zip'i `BASLARKEN.md` adım 5'te `veri/ham/`'a zaten koydunuz; A1'in teslimini bekleyen kısım yalnızca şu: A1'in defterini depodan alın (`git pull` ya da `BASLARKEN.md` adım 12) ve JupyterLab'de (`docker compose up -d`, `http://localhost:8888`) `veri_hazirlama/a1_veri_hazirlama.ipynb`'yi Run All ile çalıştırın; `veri/temiz/` oluşur. Sonra defterin Spark oturumunu kapatın: JupyterLab'de **Kernel → Shut Down All Kernels** (sekmeyi kapatmak yetmez; akış sırasında başka Spark oturumu olmaz). Göndericiyi deneyin: `docker compose --profile canli run --rm spark python3 /proje/gonderici/gonderici.py --en-fazla 100 --hiz-carpani 100000`, sonra `docker compose --profile canli run --rm spark python3 /proje/altyapi/sifirla.py --evet`.
4. `veri/temiz/sema.json` depoda izlenen bir dosyadır (A1 gönderir): siz değiştirmeyin, commit'lemeyin.
5. Bütün B2 testlerini bir kez çalıştırın; hepsi başarısız olmalı (doğru; gövdeler boş). Beklenen mesajlar: `test_b2_1`, `test_b2_3`, `test_b2_6_7` → `HATA ... henüz yazılmadı`; `test_b2_0` ve `test_b2_2` → `HATA ortak/ozellikler.py içe aktarılabilir` (geçici dosya Görev B2-2'de yazılır); `test_b2_4` → `henüz yazılmadı` ve `es_yaz ... atlandı`; `test_b2_4b` → `henüz yazılmadı` ve `cassandra_yaz ... atlandı`; `test_b2_5` → `HATA model var` (deneme modeli Görev B2-3'te).

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| `imaj_test.py`, `test_altyapi.py` | `SONUÇ: BAŞARILI` |
| Veri (A1 teslim edince; **görevi kapatmayı beklemez**) | `sema.json` → `egitim_satir` 472432, `test_satir` 118108 |
| Gönderici `--en-fazla 100` (veri gelince; **görevi kapatmayı beklemez**) | "Bitti: 18655 ısınma + 100 test mesajı teslim edildi." |
| B2 testleri | Hepsi başarısız, adım 5'teki mesajlarla |

**Tuzaklar:** İmajın eski sürümü (`buyukveri-spark:1`; Cassandra eklentisi yok): imaj 2026-12-10'da sürüm 2 oldu, depoyu güncelleyince KURULUM Adım 4'ü yeniden yapın; Docker'a 10 GB'tan az bellek (Elasticsearch, Cassandra ya da Spark kapanır); `veri/temiz/`'i Docker'ın oluşturması (içine yazılamaz; KURULUM "Sorun çıkarsa"); `docker compose down -v` (bütün verileri siler; yasak).

---

### Görev B2-1 — Kafka mesajını çözme

**Kısaca:** İşlemler sisteme düz metin (JSON) olarak gelir. Bu görevde gelen metni, her alanı doğru türde (sayı, tarih, metin) olan tablo satırlarına çeviriyorsunuz. Bozuk gelen bir mesaj programı durdurmamalı; işaretlenip ayrılmalı.

**Amaç:** Kafka'nın ham mesajını (`value`: JSON metni) `sema.json`'a göre türlü sütunlara çevirmek; bozuk mesajları işaretlemek.
**İlgili:** Anlaşma 2.2 (alanlar), 2.5 (okuma kuralı), 1.6 (`sema.json` tür adları).
**Fonksiyonlar:** `sema_oku`, `json_semasi`, `mesajlari_coz` (`akis/puanlama.py`).
**Test:** `test_b2_1_okuma.py`.

**Yapılacaklar:**
1. `sema_oku`: `sema.json`'ı UTF-8 okuyup sözlük döndürür.
2. `json_semasi`: `sema["sutunlar"]` sırasıyla `StructType`; tür eşlemesi docstring'de. Sona `gonderim_zamani` (timestamp) ve `isinma` (boolean). Bilinmeyen tür → `ValueError`. **Şema elle yazılmaz**, her zaman `sema.json`'dan üretilir (A1 ek sütun eklerse kod değişmeden çalışır).
3. `mesajlari_coz`: `value` binary de gelebilir, metin de: önce `.cast("string")`. `F.from_json(..., sema, {"timestampFormat": ZAMAN_BICIMI})`; `select("m.*")` ile sütunlara açın; `bozuk = TransactionID boş`. Satır silinmez.

**Kontrol / bitti şartı:** `test_b2_1_okuma.py` → `SONUÇ: BAŞARILI` (şema adları/türleri, UTC zaman, milisaniye, null, eksik alan, bozuk JSON, metin `value`).

**Tuzaklar:** `timestampFormat` verilmezse milisaniye ve `Z` yanlış okunabilir (Anlaşma 2.5: varsayılana güvenilmez); bozuk JSON Spark'ta hata **vermez**, bütün alanları boş bir satır üretir (bu yüzden `bozuk` sütunu); `inferSchema`/`schema_of_json` kullanmak (türler mesajdan mesaja değişir).

---

### Görev B2-2 — Geçici `ozellikler.py` ve durumlu özellikler

**Kısaca:** Program her kartın son 7 günlük geçmişini hafızasında tutmalı ki yeni bir işlem geldiğinde "bu kart son bir saatte kaç işlem yaptı?" gibi soruları cevaplayabilsin. Bu görevde bu hafızayı ve 5 davranış bilgisinin hesabını kuruyorsunuz. A2'nin hesap dosyası gelene kadar kendi geçici sürümünüzü yazarsınız; sonuçlar eğitimdekiyle birebir aynı olmalı, yoksa model yanlış puan verir.

**Amaç:** Her kartın son 7 günlük geçmişini akış boyunca saklayıp 5 davranış özelliğini **eğitimdekiyle birebir aynı** hesaplamak.
**İlgili:** Anlaşma 3 (tamamı; özellikle 3.2 tanımlar, 3.3 imzalar, 3.4 B2'nin çağırma biçimi).
**Fonksiyonlar:** `durum_fonksiyonu`, `ozellik_ekle`.
**Testler:** `test_b2_0_ozellikler.py` (geçici dosya), `test_b2_2_ozellik.py` (durumlu akış).

**Yapılacaklar:**
1. **Geçici `ortak/ozellikler.py`** (A2'ninki gelene kadar; karar: B2 kendi yazar). Anlaşma 3.3'teki adlar ve imzalarla: `OZELLIK_SURUMU = "1"`, `OZELLIK_SUTUNLARI`, `bos_durum()`, `ozellik_hesapla(durum, islemler)`, `durum_json(durum)`, `json_durum(metin)`. Yalnız standart kütüphane, `pandas`, `numpy`; `pyspark` yok. Dosyanın başına `# GEÇİCİ (B2) — A2'nin sürümü gelince silinir` yazın. **Depoya gönderilmez** (`ortak/` A2'nindir).
   - Elle kontrol örneği (test bunu sınar; tek kart, satırlar karışık sırayla verilir, fonksiyon `(TransactionDT, TransactionID)` ile sıralar):

     | TransactionID | TransactionDT | TransactionAmt | 1s | 24s | ort_7g | oran | son_sn |
     |---|---|---|---|---|---|---|---|
     | 10 | 1000 | 100.0 | 0 | 0 | boş | boş | boş |
     | 11 | 1000 | 50.0 | 1 | 1 | 100.0 | 0.5 | 0.0 |
     | 12 | 4600 | 30.0 | 2 | 2 | 75.0 | 0.4 | 3600.0 |
     | 13 | 4601 | 20.0 | 1 | 3 | 60.0 | 0.3333… | 1.0 |
     | 14 | 90000 | 200.0 | 0 | 2 | 50.0 | 4.0 | 85399.0 |
     | 15 | 694800 | 10.0 | 0 | 0 | 200.0 | 0.05 | 604800.0 |
     | 16 | 694801 | 40.0 | 1 | 1 | 10.0 | 4.0 | 1.0 |
     | 17 | 1400000 | 60.0 | 0 | 0 | boş | boş | boş |

     Sınırlar: aynı saniyede küçük `TransactionID` önce gelir ve sonrakinin "önceki işlemi"dir; pencereye eşit olan dahil (`≥ t − X`); 7 günden eskiler budanır ("önceki işlem yoksa" = son 7 gün içinde yoksa). Sayımlar `int` ve hiç boş değil.
   - `test_b2_0_ozellikler.py` → `SONUÇ: BAŞARILI`.
2. **`durum_fonksiyonu`** (`applyInPandasWithState` için): docstring'deki kurallar. Bir kartın bu mikro-partideki parçalarını **birleştirip tek** `ozellik_hesapla` çağrısı; eski durum `durum.exists` ise `json_durum(durum.get[0])`, değilse `bos_durum()`; sonunda `durum.update((durum_json(yeni),))`. Bozuk satırlar (`bozuk` sütunu true) durumu değiştirmez, özellikleri boş döner; bunları grup içinde `bozuk` sütunuyla ayırın (bozuk bir satır dolu bir kartın grubuna da düşebilir). Çıktı sütunları: girdi sütunları (aynı sırayla) + 5 özellik.
3. **`ozellik_ekle`**: `groupBy("kart_id").applyInPandasWithState(...)`; çıktı şeması = girdi şeması + 5 özellik (sayımlar `IntegerType`, diğerleri `DoubleType`); durum şeması `"durum_json STRING"`; `outputMode="append"`, `GroupStateTimeout.NoTimeout`.

**Kontrol / bitti şartı:** `test_b2_0_ozellikler.py` ve `test_b2_2_ozellik.py` → `SONUÇ: BAŞARILI`. İkincisi 4 kart × 45 işlemi 5 mikro-partide işler, akışı durdurup aynı ara kayıttan yeniden başlatır ve her işlemin özelliklerini tek çağrılık toplu hesapla karşılaştırır (sapma 1e-9'dan küçük).

**Tuzaklar:**
- Parçaları birleştirmeden her parça için ayrı çağrı yapmak: aynı partideki işlemler birbirini "görmez" ya da durum üzerine yazılır.
- `durum.get` bir **demet** döndürür (`durum.get[0]` metindir).
- Durumda numpy türleri (`numpy.int64`) tutmak → `json.dumps` hata verir.
- Çıktı DataFrame'inin sütun sırası ya da türü şemayla uyuşmazsa Spark hata verir ya da değerleri karıştırır.
- Bozuk satırların `kart_id`'si boş olabilir; boş anahtar bir grup oluşturur, durumu güncellemeyin.
- Konteynerin çalışma klasörü `/proje`'dir; `ortak.ozellikler` Spark'ın işçi süreçlerinde de bu yoldan bulunur (dosya `/proje/ortak/` dışındaysa işçilerde `ModuleNotFoundError`).

---

### Görev B2-3 — Model ve puan

**Kısaca:** A2'nin eğittiği modeli yükleyip her işleme puan veriyorsunuz; puan eşiği geçerse işlem "alarm" olur. Modelin sizin veri ve hesap sürümünüzle uyumlu olduğunu da kontrol edersiniz. A2'nin modeli gelene kadar kendi küçük deneme modelinizi eğitirsiniz.

**Amaç:** A2'nin modelini yükleyip sürümleri doğrulamak ve bir partiyi puanlamak.
**İlgili:** Anlaşma 4.1–4.3, 3.4 (sürüm kontrolü).
**Fonksiyonlar:** `model_yukle`, `surum_kontrol`, `puanla`.
**Test:** `test_b2_3_puanlama.py` (kendi küçük modelini eğitir; A2'yi beklemez).

**Yapılacaklar:**
1. `model_yukle`: `PipelineModel.load(<klasor>/model)` ve `model_bilgisi.json`.
2. `surum_kontrol`: `sema_surumu` ↔ `sema["surum"]`, `ozellik_surumu` ↔ `OZELLIK_SURUMU`; uyuşmazsa iki değeri de yazan `ValueError` (akış başlamaz).
3. `puanla`: yalnız `isinma = false` ve `bozuk = false`; `isFraud` → `gercek_etiket` (int) olarak ayrılır, modele verilmez; `skor = vector_to_array("olasilik")[1]`; `esik`, `alarm = skor >= esik`, `model_surumu` `model_bilgisi`'nden.
4. **Uçtan uca test için deneme modeli** (A2'nin v0'ı gelene kadar; başarısı önemsiz, yalnız akış için):
   - Betik: `akis/deneme_modeli/egit.py`; çıktı `akis/deneme_modeli/model/` ve `akis/deneme_modeli/model_bilgisi.json`. Betik depoya gider (başka bilgisayarda yeniden eğitilebilsin); eğitilmiş model ve `model_bilgisi.json` `.gitignore`'da (depoya gitmez).
   - Veri (A1'in verisi gerekir, Görev B2-0 adım 3): eğitim döneminin **son ~50 bin satırı** (Anlaşma 4.1'deki v0 önerisi); geçici `ozellik_hesapla` ile `groupBy("kart_id").applyInPandas(...)`.
   - Girdi sütunları (öneri): `ProductCD`, `card4`, `card6` (kategorik) ve `TransactionAmt`, `C1`, `C13`, `D1` + 5 özellik (sayısal). Bunlardan biri `sema.json`'da yoksa (A1 seçmediyse) atlayın. Yasak girdiler Anlaşma 4.2.
   - Pipeline: `StringIndexer(handleInvalid="keep")` → `OneHotEncoder(handleInvalid="keep")` → `Imputer` → `VectorAssembler` → `LogisticRegression(labelCol=..., probabilityCol="olasilik", predictionCol="tahmin")`; etiket `isFraud`'un double hali.
   - `model_bilgisi.json`: `surum: "v0-deneme"`, `sema_surumu` = `sema.json` → `surum`, `ozellik_surumu: "1"`, `esik: 0.1` ve Anlaşma 4.3'teki diğer alanlar (değerler önemsiz).
   - Eğitmeden önce özellikli tabloyu `persist()` edin ya da Parquet'e yazıp okuyun: yoksa eğitim her turda özellikleri baştan hesaplar ve dakikalarca sürer (denendi).
   - Eğitim sırasında servisler kapalı (`docker compose --profile canli stop`); çalıştırma: `docker compose run --rm spark python3 /proje/akis/deneme_modeli/egit.py`.
   - Açılış kontrolü: `docker compose run --rm spark python3 -c "from akis.puanlama import model_yukle; print(model_yukle('/proje/akis/deneme_modeli')[1]['surum'])"` → `v0-deneme`.

**Kontrol / bitti şartı:** `test_b2_3_puanlama.py` → `SONUÇ: BAŞARILI`; deneme modeli `model_yukle` ile açılıyor.

**Tuzaklar:** Eşiği koda yazmak (yalnız `model_bilgisi.json`); `isFraud`'u modele vermek; `olasilik[1]` yerine `tahmin` kullanmak; Pipeline'dan önce kendi dönüşümünüzü eklemek (Anlaşma 4.2: davranış özellikleri dışında yasak).

---

### Görev B2-4 — Elasticsearch'e yazma

**Kısaca:** Puanlanmış işlemleri, panonun okuduğu veri deposuna (Elasticsearch) yazıyorsunuz. Her alan anlaşmadaki ad ve biçimle yazılmalı; aynı işlem iki kez yazılmamalı ve hiçbir hata sessizce kaybolmamalı.

**Amaç:** Puanlanmış satırları Anlaşma 5.2'deki alanlarla, kopyasız ve sessiz hata olmadan yazmak.
**İlgili:** Anlaşma 5.1, 5.2.
**Fonksiyonlar:** `es_belgeleri`, `es_yaz`.
**Test:** `test_b2_4_es.py` (servisler açık; `hazirla.py` yapılmış).

**Yapılacaklar:**
1. `es_belgeleri`: her satır → `{"_index": DIZIN, "_id": str(TransactionID), "_source": {...}}`. `_source` yalnız `ES_ALANLARI` (P_emaildomain yalnız tabloda varsa). `islenme_zamani` verilen an; `gecikme_ms = islenme − gonderim` (milisaniye, tamsayı). Tarihler `"2018-04-20T02:55:00.000Z"` biçiminde (Spark'tan gelen zamanlar saat dilimsizdir ve UTC'dir). Değerler Python türü; NaN/NaT → `None`.
2. `es_yaz`: `elasticsearch.helpers.bulk`; bir belge bile hata verirse istisna yükselir. Yazılan sayıyı döndürür.

**Kontrol / bitti şartı:** `test_b2_4_es.py` → `SONUÇ: BAŞARILI` (alanlar, tarih biçimi, gecikme, NaN, türler, P_emaildomain, yazma, `_id` ile kopyasızlık, şablonda olmayan alan hatası).

**Tuzaklar:** `numpy.int64`/`numpy.bool_` değerleri (istemci hata verir ya da yanlış tür yazar); NaN'ı `null` yerine yazmak; `raise_on_error=False` (hatalar sessizce kaybolur); `_id`'yi sayı vermek (metin olmalı); tarihleri yerel saatle yazmak.

---

### Görev B2-4b — Cassandra'ya yazma

**Kısaca:** Elasticsearch panoyu besler. Cassandra ise puanlanmış işlemlerin kalıcı kaydıdır: bir kartın geçmiş işlemleri tek sorguyla gelir. Bu görevde aynı puanlanmış işlemleri, Spark'ın Cassandra bağlantısıyla Cassandra tablosuna da yazıyorsunuz. Tabloyu ve servisi B1 hazırlar; sizin işiniz satırları doğru biçime getirip yazmak.

**Amaç:** Puanlanmış partiyi Anlaşma 5.3'teki sütunlarla (küçük harf), Elasticsearch'teki kayıtla aynı değerlerle ve kopyasız yazmak.
**İlgili:** Anlaşma 5.3 (tamamı), 5.2 (alanlar).
**Fonksiyonlar:** `cassandra_satirlari`, `cassandra_yaz`.
**Test:** `test_b2_4b_cassandra.py` (servisler açık; `hazirla.py` yapılmış).

**Yapılacaklar:**
1. `cassandra_satirlari`: Spark DataFrame üzerinde çalışır (pandas'a çevrilmez). `islenme_zamani` = verilen an (timestamp sütunu); `gecikme_ms` = `islenme_zamani − gonderim_zamani`, aşağı yuvarlanmış milisaniye, long (B2-4'teki hesabın aynısı; ipucu: `F.unix_micros`). Yalnız `ES_ALANLARI` seçilir (`P_emaildomain` tabloda yoksa hariç) ve her sütunun adı **küçük harfe** çevrilir (Anlaşma 5.3).
2. `cassandra_yaz`: Spark'ın Cassandra veri kaynağıyla (`org.apache.spark.sql.cassandra`; seçenekler `KEYSPACE`, `TABLO`; kip `append`) yazar. Bağlantı ve adres imajda hazır; `spark.jars.packages` ya da başka ayar eklenmez.

**Kontrol / bitti şartı:** `test_b2_4b_cassandra.py` → `SONUÇ: BAŞARILI` (sütun adları ve türleri, `islenme_zamani`, `gecikme_ms` = ES ile aynı hesap, boş değerler, `P_emaildomain`, yazma, aynı satırla kopyasızlık, tabloda olmayan sütun hatası). Kayıtlara elle bakmak için: `docker compose exec cassandra cqlsh -e "SELECT * FROM dolandiricilik.islem_skorlari LIMIT 5;"`.

**Tuzaklar:** Büyük harfli sütun adları (`TransactionID`): Spark bağlantısı eşleyemez, "missing" hatası verir; `toPandas()` sonrasını yazmaya çalışmak (Cassandra'ya Spark DataFrame yazılır); ES ve Cassandra için anı ayrı ayrı almak (aynı işlemin iki kaydında `islenme_zamani` farklı çıkar; an partide bir kez alınır, Görev B2-5); `mode("overwrite")` (tabloyu boşaltmaya çalışır; yalnız `append`); hatayı `try/except` ile yutmak.

---

### Görev B2-5 — Akış: uçtan uca

**Kısaca:** Önceki görevlerdeki parçaları birleştirip çalışan canlı akışı kuruyorsunuz: işlem gelir → çözülür → davranış bilgileri hesaplanır → puanlanır → panoya ve Cassandra'ya yazılır. Program durdurulup yeniden başlatılınca kaldığı yerden devam etmeli ve hiçbir işlemi ikinci kez kaydetmemeli (kopya olmamalı). Bu görev bitince sistem uçtan uca çalışır.

**Amaç:** Kafka → çözme → durumlu özellikler → (her mikro-partide) puan → Elasticsearch + Cassandra akışını kurup çalıştırmak; durdurup yeniden başlatınca kaldığı yerden kopyasız devam etmesini göstermek.
**İlgili:** Anlaşma 2.3.1 (sıfırlama sırası), 2.4 (ısınma), 2.5, 3.4, 5.1, 5.3.
**Fonksiyonlar:** `parti_isleyici`, `akisi_baslat` (`main` hazır).
**Test:** `test_b2_5_akis.py` (servisler açık; model gerekir: A2'nin v0'ı gelene kadar `-e MODEL_KLASORU=/proje/akis/deneme_modeli`, bölüm 1'deki tablo).

**Yapılacaklar:**
1. `parti_isleyici`: docstring'deki sıra. `persist()` → bozuk sayısı → `puanla` (sonucu da `persist()`: iki kez kullanılır) → an = şimdi (UTC), **bir kez** → `toPandas()` → `es_belgeleri(pdf, an)` → `es_yaz` → `cassandra_satirlari(<puanlanmış parti>, an)` → `cassandra_yaz` → `unpersist()` (ikisi de); her partide tek satırlık özet yazın (`parti 12: 140 işlem, 3 alarm, 0 bozuk`).
2. `akisi_baslat`: önce `sema_oku`, `model_yukle`, `surum_kontrol`; sonra `spark.readStream.format("kafka")` (`kafka.bootstrap.servers` = `KAFKA_ADRESI`, `subscribe` = `KONU`, `startingOffsets` = `earliest`) → `mesajlari_coz` → `ozellik_ekle` → `writeStream.foreachBatch(...)` (`checkpointLocation` = `ARA_KAYIT`, `trigger(processingTime=TETIK)`).
3. Elle deneme (sıra Anlaşma 2.3.1): `sifirla.py --evet` → akışı başlatın (`docker compose --profile canli run --rm -e MODEL_KLASORU=/proje/akis/deneme_modeli spark python3 /proje/akis/puanlama.py`, ayrı terminal; A2'nin v0'ı gelince `-e ...` çıkarılır) → göndericiyi başlatın → Kibana'da (`http://localhost:5601`) `islem-skorlari` kayıtlarını görün → Ctrl+C ile durdurun, yeniden başlatın.

**Kontrol / bitti şartı:** `test_b2_5_akis.py` → `SONUÇ: BAŞARILI`: ES'de tam 300 kayıt (ısınma yazılmadı), kayıtlar test döneminin ilk 300 işlemi, bütün alanlar var, `alarm = skor ≥ eşik`, ilk işlemlerde de kart geçmişi var (ısınma kullanıldı), `gecikme_ms ≥ 0`, Cassandra'da da tam 300 satır ve ES ile aynı işlemler ve değerler (skor, alarm, `gecikme_ms`, `islenme_zamani`), durdurup yeniden başlatınca iki yerde de kopya yok, akış günlüğünde hata yok. Süre: birkaç dakika.

**Tuzaklar:**
- Elasticsearch istemcisini her partide yeniden oluşturmak (yavaş) — bir kez oluşturup `parti_isleyici`'ye verin.
- `persist` etmeden partiyi birden çok kez kullanmak: aynı parti baştan hesaplanır, durumlu aşama iki kez çalışabilir. Puanlanmış parti de iki kez kullanılır (ES ve Cassandra): onu da `persist` edin, yoksa model iki kez çalışır.
- Akışı ara kaydı silmeden ama Kafka'yı sıfırlayarak başlatmak (ya da tersi): geçmiş yanlış olur. Her zaman `sifirla.py` (ikisini birlikte yapar).
- İlk parti büyüktür (18.655 ısınma işlemi): birkaç on saniye sürer ve Spark "falling behind" uyarısı yazar; normaldir.
- Ctrl+C sonrası günlükte `py4j` / `reentrant call` uyarıları görülebilir; kapanış gürültüsüdür, zararsızdır.
- Kibana'da kendi panonuzu kurmanıza gerek yok: `hazirla.py` hazır canlı panoyu kurar (adres: `altyapi/KURULUM.md` Adım 6). Pano son 15 dakikayı gösterir, 5 sn'de bir yenilenir. Panoda Kibana'dan elle yaptığınız değişiklikler `hazirla.py` yeniden çalışınca silinir; pano B1'in işidir, değişiklik isteğini B1'e iletin.

---

### Görev B2-6 — Eğitim–canlı tutarlılık

**Kısaca:** Canlı akışta hesaplanan bilgilerin ve puanların, A2'nin eğitimde hesapladıklarıyla birebir aynı olduğunu kanıtlıyorsunuz. Bu, projenin en önemli doğruluk kanıtıdır: model eğitimde başka, canlıda başka bilgi görürse puanları anlamsız olur. A1'in verisi ile A2'nin dosyası ve modeli gelince yapılır.

**Amaç:** Canlıda hesaplanan özelliklerin ve skorun, A2'nin toplu (eğitim) hesabıyla aynı olduğunu göstermek.
**İlgili:** Anlaşma 4.4.
**Fonksiyon:** `olcumler.karsilastir` ve `olcumler.main(["tutarlilik"])` (komut satırında `olcumler.py tutarlilik`).
**Test:** `test_b2_6_7_olcumler.py`.
**Ne zaman:** A1'in gerçek verisi, A2'nin `ortak/ozellikler.py`'si ve bir modeli (`modeller/v0/` ya da `v1/`, `kontrol_ornekleri.csv` ile) gelince. (A2'nin kontrol dosyası A1'in verisine göredir.)

**Yapılacaklar:**
1. `karsilastir`: docstring'deki kurallar (sayımlar birebir; ondalıklar ve skor `TOLERANS`; iki taraf boşsa uyuşur).
2. `main` (`tutarlilik`): `MODEL_KLASORU/kontrol_ornekleri.csv` ile ES'deki aynı `TransactionID`'li kayıtları karşılaştırıp `akis/sonuclar/tutarlilik.csv`'ye yazar; uyuşmayan satır sayısını basar.
3. Ölçüm: geçici `ozellikler.py`'yi silin, A2'ninkini depodan alın (`git pull` ya da `BASLARKEN.md` adım 12); `test_b2_0` ve `test_b2_2`'yi yeniden çalıştırın; A1'in defterinin son halini çalıştırıp `veri/temiz/`'i yeniden üretin; `sifirla.py --evet` → akış (A2'nin modeliyle: `-e MODEL_KLASORU=/proje/modeller/v1`, v1 yoksa `v0`) → `gonderici.py --en-fazla 1000 --hiz-carpani 100000` → bitince `olcumler.py tutarlilik` (aynı `-e MODEL_KLASORU=...` ile; verilmezse `v0`'ın kontrol dosyası kullanılır).

**Kontrol / bitti şartı:** `test_b2_6_7_olcumler.py` (karşılaştırma kısmı) başarılı; `tutarlilik.csv`'de **0 uyuşmayan satır** (1.000 işlem × 6 sütun karşılaştırıldı). Uyuşmazlık varsa: hangi sütun, hangi işlem → A2 ile birlikte kök neden (çoğunlukla sıralama, 7 gün sınırı ya da tür).

---

### Görev B2-7 — Gecikme ve demo hızı

**Kısaca:** Bir işlemin gönderildiği andan panoya yazılmaya hazır olduğu ana kadar geçen süreyi farklı hızlarda ölçüyorsunuz. Sunum 10 dakika; test dönemindeki işlemleri göstermek için akışı hızlandırmak gerekir. Bu ölçümle, gecikme kabul edilebilir kalırken gösterimin ne kadar hızlandırılabileceğini B1 ile birlikte seçersiniz.

**Amaç:** Bir işlemin gönderilmesinden Elasticsearch'e yazılmaya hazırlandığı ana kadar geçen süreyi (`gecikme_ms`, Anlaşma 5.2; toplu yazmanın kendi süresi dahil değil) farklı hızlarda ölçmek; demo için hızı B1 ile birlikte seçmek.
**Fonksiyon:** `olcumler.gecikme_ozeti` ve `olcumler.main(["gecikme", "--hiz-carpani", "X"])` (komut satırında `olcumler.py gecikme --hiz-carpani X`).
**Test:** `test_b2_6_7_olcumler.py`.

**Yapılacaklar:**
1. `gecikme_ozeti`: docstring'deki gibi (medyan, p95, en büyük; boş → `ValueError`).
2. `main` (`gecikme --hiz-carpani X`): ES'deki bütün `gecikme_ms` → `akis/sonuclar/gecikme.csv`'ye bir satır **ekler**.
3. Ölçüm (her hız için ayrı): `sifirla.py --evet` → akış → `gonderici.py --hiz-carpani X --en-fazla 3000 --bekle 60` (`--bekle`: ısınmadan sonra 60 sn bekler; ilk büyük parti bitsin, ölçüm onu içermesin) → bitince `olcumler.py gecikme --hiz-carpani X`. Hızlar: 1440, 2880, 5760, 11520 (gerekirse daha yüksek).
4. Sonuç tablosunu B1 ile paylaşın: demo için en yüksek hız, **p95 gecikme ≤ 5 sn** ve akış günlüğünde, beklemeden sonraki ilk iki test partisi dışında Spark "falling behind" uyarısı yok şartıyla seçilir (bu iki parti her hızda 2–4 sn sürer ve uyarı verir; B1'in ön ölçümü, `rapor_notlari/B1.md` → "Demo hızı ön ölçümü"; varsayılan 1440 hızda test döneminin tamamı ~42 dk sürer; sunum 10 dk).

**Kontrol / bitti şartı:** Test başarılı; `gecikme.csv`'de en az 4 hız; seçilen demo hızı ve gerekçesi teslim notunda.

**Tuzaklar:**
- Gecikmeyi Kibana panosu kapalıyken ölçmek: demoda pano açık olacak ve pano açıkken gecikme daha yüksek çıkabiliyor (B1'in tek ölçümü, hız 5000'de p95: pano kapalı 7,3 sn, açık 11,4 sn; kesin değil; `rapor_notlari/B1.md`). Ölçümleri pano bir tarayıcı sekmesinde açıkken yapın.

---

## 3. Teslim listesi

| Dosya | Şart |
|---|---|
| `akis/puanlama.py` | Bütün fonksiyonlar dolu; `test_b2_1` … `test_b2_5` (`test_b2_4b` dahil) başarılı (A2'nin `ozellikler.py`'si ve modeliyle yeniden) |
| `akis/olcumler.py` | `test_b2_6_7` başarılı |
| `akis/sonuclar/tutarlilik.csv` | 0 uyuşmayan satır (Görev B2-6) |
| `akis/sonuclar/gecikme.csv` | ≥ 4 hız (Görev B2-7) |
| `rapor_notlari/B2.md` | (önerilir; final rapor bu notlardan yazılır) her görev için iş notu; karar ve ölçüm notları |
| Teslim notu | Test çıktıları, seçilen demo hızı, bilinen sınırlar (`00-CALISMA-KURALLARI.md` Bölüm 6) |

Gönderilmeyenler: geçici `ortak/ozellikler.py`, `akis/deneme_modeli/` içindeki eğitilmiş model (`egit.py` hariç; o gönderilir), `veri/`, `ara_kayit/`.

---

## 4. Ek görev

- Final raporun "Canlı puanlama" bölümü (teknik dil; `rapor_notlari/B2.md`'den): durumlu özellik hesabı (neden `applyInPandasWithState`, durum boyutu, ısınma), puanlamanın neden `foreachBatch`'te yapıldığı, kopyasızlık (ES `_id` + Cassandra anahtarı + ara kayıt), Cassandra tablo tasarımı (kart başına bölüm, en yeni üstte), tutarlılık sonucu, gecikme tablosu.
- Demo senaryosu (B1 ile): sıfırlama → akış → gönderici (`--bekle`) → Kibana'da alarmlar → alarm veren bir kartın geçmişi Cassandra'dan (Anlaşma 5.3'teki örnek sorgu); olası aksaklıkta yedek (önceden kaydedilmiş ekran görüntüleri).

---

## 5. Sık sorunlar

| Belirti | Ne yapılır |
|---|---|
| `NotImplementedError: B2: Görev ...` | O görevin fonksiyonu henüz dolu değil; doğru görevde mısınız? |
| Testte `ModuleNotFoundError: ortak.ozellikler` | Geçici `ozellikler.py` yok ya da `/proje/ortak/` dışında (Görev B2-2 adım 1) |
| Akış başlarken ara kayıtla (checkpoint) ilgili hata: durum şeması uyuşmazlığı, "does not support recovering from checkpoint" vb. | Ara kayıt eski ya da başka bir sorgunun (kod/şema değişti); `sifirla.py --evet` |
| Akış başlamıyor: `sema_surumu uyuşmuyor` | Model `sema.json`'ın başka bir sürümüyle eğitilmiş (A1 defteri güncelledi); modeli yeniden eğitin ya da doğru modeli `MODEL_KLASORU` ile verin |
| ES `strict_dynamic_mapping_exception` | Şablonda olmayan bir alan yazılıyor; `_source` yalnız `ES_ALANLARI` |
| ES `index_not_found` / alanlar yanlış türde | `hazirla.py` çalıştırılmadan yazılmış; `sifirla.py --evet` sonra `hazirla.py` |
| Gönderici "konu boş değil" | Yarım gönderim devam ettirilmez: akışı durdur → `sifirla.py --evet` → akış → gönderici |
| `gecikme_ms` çok büyük (on saniyeler) | İlk parti ısınmayı işliyor; ölçümde `--bekle 60` |
| "Java heap space" / konteyner kapandı | Başka defter ya da Spark oturumu açık mı; Docker'a 10 GB verildi mi |
| Defteri bıraktım ama bellek dolu / Spark yavaş | Tarayıcı sekmesini kapatmak Spark oturumunu kapatmaz: JupyterLab'de **Kernel → Shut Down All Kernels**. |
| `[DATA_SOURCE_NOT_FOUND] Failed to find the data source: org.apache.spark.sql.cassandra` | İmaj eski (sürüm 1): KURULUM Adım 4'ü yeniden yapın (`docker compose build`) |
| Cassandra "Attempting to write to C* Table but missing …" | Sütun adları küçük harf değil ya da tabloda olmayan bir sütun yazılıyor (Görev B2-4b adım 1) |
| Cassandra `Couldn't find dolandiricilik.islem_skorlari or any similarly named keyspace and table pairs` | `hazirla.py` çalıştırılmadı (imaj sürüm 2'ye geçince bir kez) |
| Kibana'da kayıt görünmüyor | Zaman aralığı (`islenme_zamani`, "Last 15 minutes"); dizin deseni `islem-skorlari` |
