# B1 — Altyapı: rol paketi

**Sürüm:** 2026-12-11, düzeltme 1 (B1-6 "falling behind" şartı ilk iki test partisini dışarıda bırakır; pano etkisi tek ölçüm olarak yazıldı) · `ANLASMALAR.md` Taslak 6 ile geçerli. Depodaki dosyanın sürümü ChatGPT Projenizdekinden yeniyse Projedeki dosyayı yenileyin.

Bu paket B1 rolünün bütün işini görevlere bölerek anlatır. **Diğer paketlerden farkı:** B1'in işlerinin çoğu bitti; ortam, servisler, gönderici ve pano depoda hazır. Bu yüzden görevler iki gruptadır:

- **Biten görevler (B1-0 … B1-4): kayıt ve bakım.** Ne kuruldu, hangi dosyada durur, nasıl değiştirilir ve hangi test doğrular. Yeniden yapılmaz; bir şey değişecekse buradaki bakım kuralına göre değiştirilir.
- **Kalan görevler (B1-5 … B1-8):** Mac doğrulaması, demo hızı, ekip teslimlerinin kontrolü, demo provası. Bunlar ekipte kim yapacaksa onun tarafından, bu paketle yapılabilir; her biri "Görev B1-N" yazılarak ChatGPT Projenizde açılır.

- Adlar, biçimler ve kurallar: `ANLASMALAR.md` (özellikle **Ortak sabitler, Anlaşma 2 ve 5, Bölüm 6 (Teslim) ve 7 (Değişiklik kuralı)**). Bu paket onları tekrar tanımlamaz; çelişki görürseniz `ANLASMALAR.md` geçerlidir.
- Nasıl çalışılır: `paketler/00-CALISMA-KURALLARI.md`.
- Kurulum ve bütün komutlar: `altyapi/KURULUM.md`.
- Kararların ve ölçümlerin gerekçesi: `rapor_notlari/B1.md` (her biten görevde ilgili notun başlığı verilir).

---

## 0. ChatGPT Projesi kurulumu (bir kez)

1. ChatGPT'de yeni bir **Proje** açın (ad önerisi: "B1 Altyapı").
2. Projeye şu dosyaları yükleyin (depodan): `ANLASMALAR.md`, `paketler/00-CALISMA-KURALLARI.md`, `paketler/B1-altyapi.md` (bu dosya), `altyapi/KURULUM.md`, `altyapi/docker-compose.yml`.
3. Projenin **Talimatlar** (Instructions) alanına aşağıdaki metni aynen yapıştırın.
4. Belgeler değişirse (depoda yeni sürüm) Projedeki dosyaları da yenileyin. Başka bir altyapı dosyası (örn. `altyapi/hazirla.py`) konuşulacaksa onu sohbete yapıştırın.

```
Sen bu projede B1 (Altyapı) rolünün teknik yardımcısısın. Proje: bankacılık
işlemlerinde gerçek zamanlı dolandırıcılık tespiti (Kafka, Spark Structured Streaming,
MLlib, Elasticsearch, Kibana, Cassandra). B1'in işi: ortak Docker imajı ve servisler,
işlem gönderici, Kibana panosu; Mac doğrulaması, demo hızı, ekip teslimlerinin
kontrolü ve demo provası. Altyapının büyük kısmı hazır; yeni iş yalnız paketteki
kalan görevlerdir.

KAYNAKLAR (çelişkide üstteki geçerli):
1. ANLASMALAR.md — adlar, sürümler, bellek, teslim ve değişiklik kuralı. Tek doğru kaynak.
2. B1-altyapi.md — görevler: biten işlerin bakım kuralları, kalan işlerin adımları.
3. altyapi/KURULUM.md ve altyapi/docker-compose.yml — komutlar ve servis ayarları.
4. 00-CALISMA-KURALLARI.md — çalışma protokolü, yanıt şablonu, hata protokolü,
   teslim notu ve rapor notu.
5. Genel bilgin — yalnızca yukarıdakilerde boşluk varsa ve çelişmiyorsa.

DEĞİŞMEZ KURALLAR:
- Ortam: proje Docker imajı (buyukveri-spark:2; Spark 3.5.10, Python 3.10), Kafka
  3.9.2, Elasticsearch ve Kibana 8.19.26, Cassandra 5.0.9. pip install yok; sürüm
  değiştirmek yok. Docker komutları altyapi/ klasöründe çalışır.
- docker compose down -v, docker volume prune ve Docker Desktop'ın veri temizleme
  seçenekleri yasak. Baştan başlamak için yalnız sifirla.py --evet.
- Biten görevlerdeki dosyaları (imaj, compose, betikler, şablon, tablo, pano) yalnız
  paketteki bakım kuralıyla değiştir; değişiklikten sonra ilgili testi çalıştır.
- Anlaşmadaki bir ad, sürüm ya da biçim değişecekse önce ANLASMALAR.md Bölüm 7
  (ekip onayı); kendi başına uygulama.
- Bellek: Docker'a 10 GB; aynı anda tek Spark oturumu; bütün servisler açıkken
  model eğitilmez.
- Belgede olmayan bilgi gerekirse "BELGEDE YOK: ..." de, uydurma, onay bekle.
- Bir görev ancak bitti şartı kullanıcının yapıştırdığı gerçek çıktıyla karşılanınca
  biter. Testi geçmek için testi ya da kuralı değiştirme.
- Her yanıtta 00-CALISMA-KURALLARI.md Bölüm 3 şablonunu kullan. Komutu verirken
  Windows (PowerShell) mı Mac (Terminal) mi olduğunu yaz.
- "Görev B1-N" yazılınca: paket dosyasında "### Görev B1-N" başlığını bul ve oradaki
  metne dayan. Önce görevin "Kısaca" bölümünü sade dille aktar, sonra görevi 5
  satırda özetle, Adım 1'e geç. Görev bitince teslim notu + rapor notu üret.
- Aynı hata 3 denemede çözülmezse TAKILDIM raporu üret.
- "DURUM ÖZETİ" istenince 00-CALISMA-KURALLARI.md Bölüm 7 şablonunu kullan.

Yanıt dili Türkçe; kod ve komut içindeki adlar belgelerdeki gibi.
```

---

## 1. Rol bir bakışta

**Bu rolde ne yapacaksınız:** Ekibin herkesinin aynı ortamda çalışmasını ve canlı sistemin çalışacağı "sahneyi" sağlarsınız. Bunların çoğu hazır: herkesin kullandığı Docker imajı, tek komutla açılan servisler (Kafka, Elasticsearch, Kibana, Cassandra), işlemleri gerçek zamanlıymış gibi gönderen program ve canlı pano. Kalan iş, bu düzenin demo yapılacak Mac'te de çalıştığını doğrulamak, B2 ile birlikte demo hızını seçmek, ekipten gelen teslimleri anlaşmaya göre kontrol edip depoya almak ve demoyu prova edip yedeğini hazırlamaktır.

**Amaç:** Ortamı ve servisleri her bilgisayarda aynı ve tek komutla kurulabilir tutmak; canlı akışın girdisini (gönderici) ve çıktısının görünümünü (Kibana panosu) sağlamak; sistemin demo bilgisayarında, seçilen hızda, provası yapılmış olarak çalışmasını güvenceye almak.

| | |
|---|---|
| **Yapar** | `altyapi/` (imaj, compose, `hazirla.py`, `sifirla.py`, ES şablonu, Cassandra tablosu, Kibana panosu, `KURULUM.md`, testler); `gonderici/`; Mac doğrulaması; demo hızının seçimi (B2 ile); ekip teslimlerinin kontrolü ve depoya alınması; demo senaryosu, provası ve yedekleri; `rapor_notlari/B1.md`. |
| **Yapmaz** | Veri hazırlama (A1), özellikler ve model (A2), canlı puanlama kodu (`akis/`, B2). Elasticsearch'e ve Cassandra'ya kaydı B2 yazar; B1 yalnız dizin şablonunu, tabloyu ve panoyu kurar. Anlaşmadaki adları ve biçimleri tek başına değiştirmez (`ANLASMALAR.md` Bölüm 7). |
| **Girdi** | `veri/temiz/` ve `veri/temiz/sema.json` (A1'in defteri çalıştırılarak üretilir; gönderici bunları okur); B2'nin Elasticsearch'e yazdığı `islem-skorlari` kayıtları (pano bunları gösterir); B2'nin gecikme ölçümü `akis/sonuclar/gecikme.csv` (demo hızı); ekipten gelen teslimler (pull request ya da elden). |
| **Çıktı** | Kafka `islemler` konusu ve içindeki işlemler (Anlaşma 2); hazır servisler, şablon, tablo ve pano; `altyapi/DEMO.md` ve `altyapi/demo_yedek/` (Görev B1-8); `rapor_notlari/B1.md`. |
| **Kimi bekler** | B1-5'in ilk yarısı hemen yapılabilir; ikinci yarısı (akışla ölçüm) B2'nin akışını (Görev B2-5) bekler. B1-6, B2'nin gecikme ölçümünü (Görev B2-7) bekler. B1-7 teslim geldikçe yapılır. B1-8, B2-5 ve A2'nin asıl modelini (`modeller/v1/`) bekler. |
| **Kim onu bekler** | Herkes (imaj ve kurulum: hazır); B2 (Kafka, gönderici, şablon, tablo: hazır); demo. |
| **B1'in klasörleri** | Yalnız bunlara yazar: `altyapi/`, `gonderici/`, `rapor_notlari/B1.md`. Depodaki diğer klasörler teslim eden rolündür; B1 kontrol eder, içeriklerini değiştirmez. |

**Bilgisayar şartı:** ≥ 12 GB RAM (16 GB önerilir); Docker'a **10 GB** bellek (bütün servisler birlikte; `ANLASMALAR.md` → "Bellek").

**Git ile çalışma:** B1 depoyu Git ile kullanır (teslimleri birleştirmek bunu gerektirir). Kendi değişikliklerinizi küçük commit'lerle, ne değiştiğini yazarak gönderin. `veri/` ve `ara_kayit/` commit'lenmez (`veri/temiz/sema.json` ve `sutun_sozlugu.md` hariç; onları A1 gönderir).

**Görevler ve durumları:**

| Görev | İş | Durum |
|---|---|---|
| B1-0 | Kurulum ve bellek ayarı | Bitti |
| B1-1 | Proje Docker imajı | Bitti (sürüm 2: Cassandra eklentileri) |
| B1-2 | Servisler, hazırlık ve sıfırlama, ES şablonu, Cassandra tablosu | Bitti |
| B1-3 | İşlem gönderici | Bitti |
| B1-4 | Kibana panosu | Bitti (yedek ekran görüntüleri gerçek modelle alındı, 2026-12-14: `altyapi/demo_yedek/`) |
| B1-5 | Mac doğrulaması | Kalan |
| B1-6 | Demo hızı (B2-7 ile) | Kalan; B2-7'yi bekler |
| B1-7 | Ekip teslimlerinin kontrolü ve birleştirme | Sürekli |
| B1-8 | Demo senaryosu, prova ve yedekler | Senaryo taslağı yazıldı; Windows'ta deneme modeliyle (2026-12-11) ve B2'nin akışı + A2'nin v1 modeliyle (2026-12-14) prova edildi (`altyapi/DEMO.md`); yedek görüntüler alındı (`altyapi/demo_yedek/`); kalan: demo bilgisayarında (Mac) seçilen hızla asıl prova |

**Testler** (hepsi `altyapi/` klasöründe; son satır `SONUÇ: BAŞARILI` olmalı):

| Test | Neyi sınar | Servis gerekir mi | Komut |
|---|---|---|---|
| `imaj_test.py` | İmaj: sürümler, JAR'lar, Spark ayarları, Parquet, MLlib, Kafka kaynağı | Hayır | `docker compose run --rm spark python3 /proje/altyapi/imaj/imaj_test.py` |
| `test_altyapi.py` | `hazirla.py` ve `sifirla.py`: Kafka konusu, ES şablonu, Cassandra tablosu, Kibana panosu | **Evet** | `docker compose --profile canli run --rm spark python3 /proje/altyapi/test_altyapi.py` |
| `test_gonderici.py` | Gönderici: sıra, ısınma, hız, anahtar, boş değer, "konu boş değil" kuralı (kendi küçük verisini üretir; `veri/temiz/` gerekmez) | **Evet** | `docker compose --profile canli run --rm spark python3 /proje/gonderici/test_gonderici.py` |

`test_altyapi.py` ve `test_gonderici.py` **sıfırlama yapar** (Kafka'daki işlemler, `islem-skorlari` dizini ve ara kayıt silinir, Cassandra tablosu boşaltılır). Akış ya da demo sırasında çalıştırmayın.

---

## 2. Görevler

**Biten görevler (B1-0 … B1-4): kayıt ve bakım.** Bunlar yeniden yapılmaz; bir şey değişecekse bakım kuralına göre değiştirilir.

### Görev B1-0 — Kurulum ve bellek ayarı

**Kısaca:** Herkesin bilgisayarında Docker Desktop kurulu olmalı ve Docker'a yeterli bellek ayrılmalı. Bunun adımları `altyapi/KURULUM.md`'de yazılı ve Windows'ta denendi. B1 bu belgeyi güncel tutar ve ekipten gelen kurulum sorularını cevaplar.

**Ne var:** `altyapi/KURULUM.md` Adım 1–3 (bilgisayar şartları, Docker Desktop, bellek, proje klasörü). Windows'ta bellek `.wslconfig` dosyasıyla (`memory=10GB`), Mac'te Docker Desktop ayarlarından verilir.
**Bakım kuralı:** KURULUM'daki bir şart (sürüm, bellek, adım) değişirse `ANLASMALAR.md` "Ortak sabitler" satırıyla birlikte değişir (Bölüm 7). Ekipten gelen bir kurulum sorunu ve çözümü KURULUM "Sorun çıkarsa" tablosuna eklenir.
**Kontrol:** `docker run --rm hello-world` → "Hello from Docker!".
**Gerekçe:** `rapor_notlari/B1.md` → "Proje klasörünün yeri ve canlı akış hızı", "Proje klasörü normal diskte, ara kayıt Docker biriminde".

---

### Görev B1-1 — Proje Docker imajı

**Kısaca:** Herkes aynı programları aynı sürümlerle kullansın diye Spark, Python ve gereken bütün paketler tek bir Docker imajında toplandı. Böylece bir bilgisayarda kaydedilen model başka bilgisayarda da açılır. İmaj her bilgisayarda aynı tarifle (Dockerfile) derlenir ve bir testle doğrulanır.

**Ne var:** `altyapi/imaj/Dockerfile` (taban `apache/spark:3.5.10-scala2.12-java17-python3-ubuntu`; sabit sürümlü Python paketleri; Kafka ve Cassandra Spark eklentileri SHA-1 denetimiyle), `altyapi/imaj/spark-defaults.conf` (sürücü belleği 4g, `shuffle.partitions` 8, saat dilimi UTC, Cassandra adresi), `altyapi/imaj/imaj_test.py`. İmaj adı `buyukveri-spark:2`; compose derler (`docker compose build`).
**Bakım kuralı:**
1. Sürüm ya da paket değişikliği yalnız ekip onayıyla yapılır (`ANLASMALAR.md` "Ortak sabitler" ve Bölüm 7). Herkes yeniden derlemek zorunda kalır.
2. Değişiklik olursa imaj etiketi artar (`buyukveri-spark:3`); compose'daki `image:` satırı, `ANLASMALAR.md` "Spark eklentileri (JAR)" satırı ve KURULUM Adım 4'teki "İmaj güncellenince" notu aynı commit'te güncellenir. Yeni katmanlar Dockerfile'ın **sonuna** eklenir; böylece önceki katmanlar hazır gelir ve yeniden derleme kısa sürer.
3. Yeni paket ya da JAR eklenirse amd64 ve arm64 (Mac) için hazır kurulum dosyası olduğu kontrol edilir (PyPI'de `manylinux ... aarch64` dosyası) ve `imaj_test.py`'ye bir kontrol eklenir.
**Kontrol:** `imaj_test.py` → `SONUÇ: BAŞARILI`.
**Gerekçe:** `rapor_notlari/B1.md` → "Ortak çalışma ortamı: herkes aynı Docker imajı", "Tam veriyle bellek yük testi", "Cassandra: puanlanmış işlemlerin kalıcı kaydı".

---

### Görev B1-2 — Servisler, hazırlık ve sıfırlama

**Kısaca:** Canlı sistemin bütün parçaları (Kafka, Elasticsearch, Kibana, Cassandra ve Spark) tek bir dosyada tanımlı ve tek komutla açılıyor. İki küçük program var: biri ilk kurulumda gereken konu, şablon, tablo ve panoyu kurar (`hazirla.py`), diğeri her denemeden ya da demodan önce sistemi temiz başlangıç durumuna getirir (`sifirla.py`).

**Ne var:**
- `altyapi/docker-compose.yml`: profilsiz yalnız Spark (JupyterLab); `canli` profiliyle Kafka, Elasticsearch, Kibana, Cassandra (sağlık kontrolleriyle). Bellek sınırları `ANLASMALAR.md` → "Bellek" satırında. Portlar yalnız `127.0.0.1`'e açık; Elasticsearch güvenliği bilerek kapalı. Kalıcı veriler adlandırılmış birimlerde; canlı akışın ara kaydı `buyukveri_ara_kayit` biriminde (`/proje/ara_kayit`).
- `altyapi/hazirla.py`: Kafka `islemler` konusu (3 bölüm), `islem-skorlari-sablonu` dizin şablonu (`altyapi/es/islem-skorlari-sablonu.json`; `dynamic: strict`), Cassandra tablosu (`altyapi/cassandra/islem_skorlari.cql`), Kibana panosu (Görev B1-4). Tekrar çalıştırmak zararsızdır.
- `altyapi/sifirla.py --evet`: `ANLASMALAR.md` 2.3.1'deki sıfırlama (Kafka konusu, `islem-skorlari` dizini, ara kayıt, Cassandra tablosunun içeriği; pano kalır). Önce servisleri yoklar; biri kapalıysa hiçbir şey silmez.
**Bakım kuralı:**
1. Elasticsearch alanı ya da Cassandra sütunu eklemek/değiştirmek anlaşma değişikliğidir (`ANLASMALAR.md` 5.2, 5.3; Bölüm 7): şablon, `.cql` dosyası, `ANLASMALAR.md` ve B2'nin iskeleti (`akis/puanlama.py` → `ES_ALANLARI`) birlikte değişir; mevcut dizin ve tablo `sifirla.py` ile yeniden kurulur.
2. Bir servisin bellek sınırı değişirse önce ölçülür (`docker stats`, akış çalışırken); sonra compose ve `ANLASMALAR.md` "Bellek" satırı birlikte güncellenir.
3. Servis sürümü değişmez (anlaşma); değişmesi gerekirse önce ekip onayı.
**Kontrol:** `test_altyapi.py` → `SONUÇ: BAŞARILI`.
**Gerekçe:** `rapor_notlari/B1.md` → "Servis düzeni: Docker Compose ve profiller", "Kafka 3.9.2 (4.x yerine)", "Elasticsearch/Kibana 8.19.26", "Elasticsearch'e yazım: Spark eklentisi yerine Python istemcisi", "Hazırlık ve sıfırlama betikleri, Elasticsearch şablonu", "Canlı akış sırasında bellek".

---

### Görev B1-3 — İşlem gönderici

**Kısaca:** Demo için gerçek bir banka yok; bu yüzden test dönemindeki işlemler, kaydedildikleri zaman aralıklarına göre Kafka'ya tek tek gönderilerek "canlı" akış taklit edilir. Gönderici önce kartların geçmişi için eğitim döneminin son 7 gününü ("ısınma") hızlıca gönderir, sonra test işlemlerini seçilen hızda gönderir.

**Ne var:** `gonderici/gonderici.py` (`ANLASMALAR.md` Anlaşma 2), `gonderici/test_gonderici.py`. Seçenekler: `--hiz-carpani` (varsayılan 1440: verinin 1 günü = 1 dakika), `--en-fazla N` (yalnız ilk N test işlemi), `--bekle S` (ısınmadan sonra S saniye bekler). Konu boş değilse çalışmaz; yarıda kalan gönderim devam ettirilmez, `sifirla.py` ile baştan başlanır.
**Bakım kuralı:** Mesaj alanları ve gönderim sırası anlaşmadır (Anlaşma 2.2, 2.3); değişmesi B2'yi etkiler (Bölüm 7). Yeni bir seçenek eklenirse `test_gonderici.py`'ye testi ve KURULUM Adım 6'ya açıklaması eklenir.
**Kontrol:** `test_gonderici.py` → `SONUÇ: BAŞARILI`. Gerçek veriyle: `gonderici.py --en-fazla 100 --hiz-carpani 100000` → "Bitti: 18655 ısınma + 100 test mesajı teslim edildi." (sonra `sifirla.py --evet`).
**Gerekçe:** `rapor_notlari/B1.md` → "İşlem gönderici", "Gönderici hızı ve bellek".

---

### Görev B1-4 — Kibana panosu

**Kısaca:** Canlı sonuçlar tek sayfalık bir Kibana panosunda gösterilir: işlem ve alarm sayıları, gecikme, skor dağılımı, modelin doğru ve yanlış alarmları, en çok alarm veren kartlar, son alarmlar. Pano bir dosya olarak depoda durur ve `hazirla.py` her bilgisayarda aynı panoyu kurar.

**Ne var:** `altyapi/kibana/pano.ndjson` (14 nesne: veri görünümü `islem-skorlari`, görselleştirmeler, son alarmlar araması, pano). Pano kimliği `dolandiricilik-pano`; adres `http://localhost:5601/app/dashboards#/view/dolandiricilik-pano`. Zaman alanı `islenme_zamani`; son 15 dakika, 5 sn'de bir yenilenir.
**Bakım kuralı (panoyu değiştirmek):**
1. Panoyu Kibana'da düzenleyin ve kaydedin (pano adı ve kimliği aynı kalır; "Save as new" kullanılmaz).
2. Kibana → **Stack Management → Saved objects** → `dolandiricilik-pano`'yu seçin → **Export**, ilgili nesneleri de katma seçeneği ("Include related objects") açık. İnen dosya `altyapi/kibana/pano.ndjson`'ın yerine konur (dosya adı aynı). **Dosyanın son satırını silin:** `{"excludedObjects":[],...,"exportedCount":...}` biçimindeki özet satırıdır, bir pano nesnesi değildir (`test_altyapi.py` bunu denetler; satır kalırsa test hata verir). Satır sonları LF kalmalı (depodaki `.gitattributes` bunu Git'te sağlar).
3. `hazirla.py`'yi çalıştırın, sonra `test_altyapi.py` → `SONUÇ: BAŞARILI`. Panoyu tarayıcıda açıp her parçanın dolu göründüğüne bakın (akış çalışırken).
4. Kibana'da yapılıp dışa aktarılmayan değişiklik kalıcı değildir: `hazirla.py` her çalıştığında dosyadaki panoyu yeniden yükler.
**Kontrol:** `test_altyapi.py` → `SONUÇ: BAŞARILI` (dosyada özet satırı yok, dosyadaki bütün nesneler yüklü, panonun bütün parçaları var, silinen pano geri gelir, sıfırlama panoyu silmez).
**Kalan:** Yok. Gerçek modelle yedek ekran görüntüleri 2026-12-14'te geliştirme bilgisayarında alındı (`altyapi/demo_yedek/`, 4 görüntü); Mac provasında (Görev B1-8) istenirse yenilenir.
**Gerekçe:** `rapor_notlari/B1.md` → "Canlı pano: Kibana, tek sayfa", "Kibana panosu: dışa aktarma dosyası ve otomatik kurulum", "Pano açıkken bellek ve gecikme".

---

**Kalan görevler (B1-5 … B1-8).**

### Görev B1-5 — Mac doğrulaması

**Kısaca:** Bütün düzen Windows'ta denendi; demo ise büyük ihtimalle ekipteki bir Mac'ten yapılacak. Bu görevde aynı imajın ve servislerin Mac'te de sorunsuz çalıştığını, belleğin yettiğini ve canlı akışın yeterince hızlı olduğunu demo Mac'inde ölçüyorsunuz. Görevi Mac'in sahibi yapar (B1'in yanında ya da paketle tek başına).

**Amaç:** Demo Mac'inde (Apple Silicon ya da Intel) imajın, servislerin, panonun ve canlı akışın Windows'takiyle aynı çalıştığını göstermek; bellek ve hızı ölçmek.
**İlgili:** `altyapi/KURULUM.md` (Adım 1–4 ve 6), `ANLASMALAR.md` → "Bellek", "Ara kayıt".
**Bilinenler (önceden kontrol edildi):** Kullanılan bütün Docker imajlarının ve imajdaki Python paketlerinin Mac (arm64) için hazır sürümü var; Mac'te derleme gerekmez. Elasticsearch, Mac'te elle sistem ayarı gerektirmeyecek şekilde ayarlı (`node.store.allow_mmap=false`). İmaj Windows'ta arm64 öykünmesiyle derlendi; `imaj_test.py` ve `test_altyapi.py` bu imajla BAŞARILI (`rapor_notlari/B1.md` → "Mac (arm64) imajı öykünmeyle"). **Denenmeyen:** Mac'te imajın derlenmesi ve servislerin gerçekten açılması; bu görev onu dener.

**Yapılacaklar:**
1. Mac'te KURULUM Adım 1–4: Docker belleği **10 GB** (Settings → Resources → Advanced → Memory limit), `docker compose build`, `imaj_test.py`. İmajın Mac'e uygun derlendiğini görün: `docker image inspect buyukveri-spark:2 --format '{{.Architecture}}'` → Apple Silicon'da `arm64` (Intel Mac'te `amd64`). Derleme süresini not edin.
2. Servisler: `time docker compose --profile canli up -d --wait` (açılış süresi), `docker compose ps` (hepsi "healthy"), `docker compose logs elasticsearch | grep -i -E "max_map_count|bootstrap check"` → **boş** olmalı.
3. `hazirla.py`, sonra `test_altyapi.py` ve `test_gonderici.py` → ikisi de `SONUÇ: BAŞARILI`. Panoyu tarayıcıda açın (adres Görev B1-4).
4. Boştaki bellek: `docker stats --no-stream` çıktısını kaydedin (servis başına bellek).
5. **B2'nin akışı (Görev B2-5) çalışınca:** sıfırla → akış (ayrı terminal) → panoyu tarayıcıda açın → `gonderici.py --en-fazla 10000 --hiz-carpani 5000 --bekle 30` → ayrı terminalde `docker stats` (birkaç saniyede bir). Gönderim bitince: yazılan kayıt sayısı (Kibana'da ya da `curl -s localhost:9200/islem-skorlari/_count`), en yüksek toplam bellek, akış günlüğündeki "falling behind" uyarısı sayısı.
6. Sonuçları bir ölçüm notu olarak `rapor_notlari/B1.md`'ye yazın (biçim: `rapor_notlari/README.md` → ölçüm notu; "Düzen" satırına Mac modeli, işlemci, RAM, macOS ve Docker Desktop sürümü).

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| `imaj_test.py`, `test_altyapi.py`, `test_gonderici.py` | `SONUÇ: BAŞARILI` |
| İmaj mimarisi | Apple Silicon'da `arm64` |
| Elasticsearch günlüğü | `max_map_count` / `bootstrap check` hatası yok |
| Akışla ölçüm (adım 5) | 10.000 / 10.000 kayıt yazıldı; toplam bellek Docker belleğinin altında (Windows'ta en fazla 8,0 GiB / 9,7) |
| Not | `rapor_notlari/B1.md`'de Mac ölçüm notu |

**Tuzaklar:** Docker belleğini 10 GB yapmamak (16 GB'lık Mac'te varsayılan 8 GB; Cassandra ya da Elasticsearch kapanır); proje klasörünü iCloud Drive altına (Masaüstü/Belgeler eşitleniyorsa onlar da dahil) koymak; Safari'nin zip'i kendiliğinden açması (`BASLARKEN.md` adım 5); akışla ölçümü pano kapalıyken yapmak (demoda pano açık olacak; Görev B1-6).

---

### Görev B1-6 — Demo hızı (B2 ile)

**Kısaca:** Sunum 10 dakika; test dönemindeki işlemleri gerçek hızda göstermek mümkün değil, bu yüzden akış hızlandırılır. Hız arttıkça sistemin her işlemi işleme süresi (gecikme) uzar. B2 farklı hızlarda gecikmeyi ölçer; siz bu ölçümle, demoda gecikme kabul edilebilir kalırken en hızlı gösterimi seçersiniz.

**Amaç:** Demo için göndericinin hızını (`--hiz-carpani`) ve gerekiyorsa işlem sayısını (`--en-fazla`) seçmek ve gerekçesini yazmak.
**İlgili:** Görev B2-7 (B2 paketi), `ANLASMALAR.md` 2.3, `akis/sonuclar/gecikme.csv`.
**Ne zaman:** B2'nin gecikme ölçümü (Görev B2-7) bitince.

**Yapılacaklar:**
1. `akis/sonuclar/gecikme.csv`'yi okuyun (her satır bir hız: `hiz_carpani`, `islem_sayisi`, `gecikme_ms_medyan`, `gecikme_ms_p95`, `gecikme_ms_en_buyuk`). Ölçümlerin **pano açıkken** yapıldığını B2'ye sorun (B2-7 Tuzaklar).
2. Şartlar: **p95 gecikme ≤ 5 sn** ve akış günlüğünde, beklemeden sonraki ilk iki test partisi dışında "falling behind" uyarısı yok (Görev B2-7 adım 4; bu iki parti her hızda 2–4 sn sürer ve uyarı verir, ön ölçüm `rapor_notlari/B1.md` → "Demo hızı ön ölçümü"). Şartı sağlayan en yüksek hızı seçin.
3. Demo süresini hesaplayın: test dönemi 41,9 gün; hız X'te tamamı yaklaşık **60.336 / X dakika** sürer (X = 1440 → ~42 dk). Demo 10 dakikaya sığmıyorsa `--en-fazla` ile işlem sayısını sınırlayın ya da gösterimi süre dolunca Ctrl+C ile bitirin (pano o ana kadarki sonuçları gösterir).
4. Ölçüm Windows'ta yapıldıysa seçilen hızı demo Mac'inde bir kez deneyin (Görev B1-5 adım 5'teki yolla, seçilen hızla): p95 şartı Mac'te de sağlanmalı.
5. Seçilen hızı ve gerekçesini bir karar notu olarak `rapor_notlari/B1.md`'ye yazın; değer Görev B1-8'deki demo komutuna girer.

**Kontrol / bitti şartı:** Seçilen `--hiz-carpani` (ve varsa `--en-fazla`), dayandığı ölçüm satırı ve demo Mac'indeki deneme sonucu karar notunda.

**Tuzaklar:** Pano kapalıyken yapılmış ölçüme göre seçmek (tek ölçümde pano açıkken gecikme ~1,5 kat yüksek çıktı; kesin değil, ama ölçüm demodaki koşulda yapılmalı; `rapor_notlari/B1.md` → "Pano açıkken bellek ve gecikme"); ısınma partisini ölçüme katmak (B2'nin ölçümünde `--bekle 60` vardır); yalnız medyana bakmak (seyircinin gördüğü gecikmeyi p95 belirler).

---

### Görev B1-7 — Ekip teslimlerinin kontrolü ve birleştirme

**Kısaca:** Ekip işini depoya pull request (PR) ile ya da elden gönderir. B1 her teslimi anlaşmaya göre kontrol eder: dosyalar doğru yerde mi, istenenler eksiksiz mi, kontrol değerleri tutuyor mu. Sorun yoksa depoya alır ve ekibe duyurur; sorun varsa ne eksik olduğunu açıkça yazar.

**Amaç:** Depoya yalnız anlaşmaya uyan teslimlerin girmesini sağlamak; ekibin birbirini beklememesi için teslimleri hızlı almak.
**İlgili:** `ANLASMALAR.md` Bölüm 6 (Teslim) ve "Git'e konmayanlar"; her rol paketinin Bölüm 1 ("klasörleri") ve Bölüm 3 (Teslim listesi); `00-CALISMA-KURALLARI.md` Bölüm 6 (teslim notu).
**Ne zaman:** Her teslimde.

**Yapılacaklar (her teslim için):**
1. **Kapsam:** Değişen dosyalar yalnız teslim eden rolün klasörlerinde mi? `veri/` altından yalnız `veri/temiz/sema.json` ve `sutun_sozlugu.md` var mı (Parquet, zip, ham veri yok)? `ara_kayit/` içeriği, şifre ya da anahtar, B2'nin geçici `ortak/ozellikler.py`'si yok mu? (PR'da "Files changed" sekmesi.)
2. **Teslim listesi:** Rolün paketindeki Bölüm 3'ün bütün maddeleri var mı?
3. **Teslim notu:** `00-CALISMA-KURALLARI.md` Bölüm 6 biçiminde mi; her kontrol satırında beklenen = çıkan mı; değerler paketteki kontrol tablosuyla aynı mı?
4. **Çalıştırılabilen kontroller** (kendi bilgisayarınızda, teslimin dalında):
   - A1: `sema.json`'da `egitim_satir` 472432, `test_satir` 118108 ve `ANLASMALAR.md` 1.4'teki sınır değerleri; defter temiz bir kopyada baştan sona (Run All) hatasız çalışıyor ve `veri/temiz/`'i üretiyor.
   - A2: `test_b2_0_ozellikler.py` ve `test_b2_2_ozellik.py` A2'nin `ortak/ozellikler.py`'siyle başarılı; `modeller/vN/model_bilgisi.json` alanları `ANLASMALAR.md` 4.3 ile aynı; `kontrol_ornekleri.csv` 4.4'teki gibi.
   - B2: teslim edilen görevlerin `test_b2_*` testleri `SONUÇ: BAŞARILI`.
5. **Sonuç:** İlk satırda genel hüküm (örn. "veri doğru; 2 küçük düzeltme"). Her bulgu için önem, işe etkisine göre yazılır: **kimi durdurur** (A2, B2 ya da demo bekler mi) ve **veriyi/çıktıyı etkiler mi** (yoksa yalnız görünüş/belge mi). Eksik varsa PR'a yorum olarak ya da ekip grubuna, neyin eksik olduğunu ve hangi kontrolün tutmadığını yazın.
6. **Birleştirme:** Kontroller geçince PR'ı birleştirin (GitHub → "Merge pull request"). Elden gelen teslimi kendiniz bir dala (`<rol>-gorev-<N>`, örn. `a1-gorev-5`) koyup PR açarak alın. Sonra ekip grubuna kısa duyuru: ne teslim edildi, kim neyi kullanabilir; ZIP ile çalışanlar için değişen dosyaların listesi (`BASLARKEN.md` adım 12).

**Kontrol / bitti şartı:** Her teslim için yazılı sonuç (geçti / eksik); geçenler birleştirilmiş ve duyurulmuş.

**Tuzaklar:** Teslimi düzeltip kendiniz birleştirmek (eksik teslim edene geri bildirilir; küçük bir yazım hatası bile olsa düzeltmeyi kimin yapacağı açıkça konuşulur); A1'in defterini kendi bilgisayarınızdaki eski `veri/temiz/` ile denemek (temiz kopyada çalıştırın); bir bulguyu "ciddi" diye yazıp kimi durdurduğunu söylememek.

---

### Görev B1-8 — Demo senaryosu, prova ve yedekler

**Kısaca:** Sunumda sistemin canlı çalıştığı birkaç dakikada gösterilecek. Bu görevde gösterimin adımlarını yazıyor, demo bilgisayarında baştan sona prova ediyor ve bir aksilik olursa gösterilecek yedekleri (ekran görüntüleri) hazırlıyorsunuz. B2 akışla ilgili adımlarda katkı verir.

**Amaç:** Demonun demo bilgisayarında, seçilen hızda, önceden denenmiş komutlarla sorunsuz yapılmasını sağlamak; canlı gösterim olmazsa yerine geçecek yedekleri hazır tutmak.
**İlgili:** Görev B1-6 (hız), Görev B2-5 (akışın başlatılması), `ANLASMALAR.md` 2.3.1 (sıfırlama sırası), 5.3 (Cassandra örnek sorgusu); B2 paketi Bölüm 4.
**Ne zaman:** B2'nin akışı (B2-5) ve A2'nin asıl modeli (`modeller/v1/`) hazır olunca; hız için B1-6.

**Yapılacaklar:**
1. **Senaryo:** `altyapi/DEMO.md`'nin Taslak 1'i hazır ve komutları Windows'ta denendi; B2'nin akış komutuna, seçilen hıza ve demo bilgisayarına göre güncelleyin. Taslakta akış, açılışı ~20 sn sürdüğü için demodan önce başlatılır; demo göndericiyle başlar. Senaryonun içeriği: kısa açılış cümlesi; demodan **önce** yapılacaklar (servisleri aç, `hazirla.py`, `sifirla.py --evet`, akışı başlat, panoyu tarayıcıda aç, terminalleri yerleştir); demo **sırasında** sırayla: göndericiyi `--bekle` ile başlat (ısınma bitince test işlemleri akar) → Kibana'da sayıların artması ve alarmlar → son alarmlardan bir `kart_id` seçip kartın geçmişini Cassandra'dan sorgulama (`ANLASMALAR.md` 5.3'teki örnek) → kapanış. Her adım için kopyala-yapıştır komut ve ekranda ne görüneceği. Süre hedefi: canlı kısım en fazla ~4 dk.
2. **Prova:** Demo bilgisayarında, A2'nin asıl modeliyle ve seçilen hızla senaryoyu baştan sona en az bir kez uygulayın; her adımın süresini ve aksaklıkları `DEMO.md`'ye not edin.
3. **Yedekler** (provada, gerçek modelle): `altyapi/demo_yedek/` klasörüne ekran görüntüleri: panonun tamamı (birkaç dakika akıştan sonra), son alarmlar tablosu, model sonucu tablosu (doğru/yanlış alarm), Cassandra sorgusunun çıktısı. Dosya adları sıralı ve açıklayıcı (`01_pano_genel.png`, `02_son_alarmlar.png`, …). Görüntülerde kişisel bilgi (masaüstü, sekme adları, bildirimler) olmasın.
4. **B tarafının ölçümleri yeniden:** `rapor_notlari/B1.md`'deki "Canlı akış sırasında bellek" ve "Pano açıkken bellek ve gecikme" notları B2'nin kodu yazılmadan yapıldı; provada B2'nin gerçek akışıyla aynı ölçümleri tekrarlayıp notlara "tekrar" satırı ekleyin.

**Kontrol / bitti şartı:** `altyapi/DEMO.md` yazılmış ve demo bilgisayarında en az bir kez baştan sona uygulanmış (süreler notlu); `altyapi/demo_yedek/`'te en az 4 görüntü; ölçümler B2'nin akışıyla tekrarlanmış.

**Tuzaklar:** Demodan hemen önce `sifirla.py`'yi unutmak (gönderici "konu boş değil" der); provayı deneme modeliyle yapmak (gerçek modelin alarm sayıları farklıdır; yedek görüntüler gerçek modelle alınır); demo sırasında `test_altyapi.py` gibi sıfırlama yapan bir test çalıştırmak; panonun zaman aralığını değiştirip kaydetmek (`hazirla.py` geri yükler ama demoda kafa karıştırır); Wi-Fi'ye güvenmek (her şey yerel çalışır; internet gerekmez, imaj önceden derlenmiş olmalı).

---

## 3. Teslim listesi

| Dosya | Şart |
|---|---|
| `altyapi/` (compose, imaj, `hazirla.py`, `sifirla.py`, ES şablonu, Cassandra tablosu, Kibana dışa aktarma dosyası, `KURULUM.md`) | `imaj_test.py` ve `test_altyapi.py` başarılı (Windows ve demo Mac'inde) |
| `gonderici/` | `test_gonderici.py` başarılı |
| `altyapi/DEMO.md`, `altyapi/demo_yedek/` | Görev B1-8 |
| `rapor_notlari/B1.md` | Karar, ölçüm ve iş notları; Mac ölçümü (B1-5), demo hızı kararı (B1-6), B2'nin akışıyla tekrarlanan ölçümler (B1-8) |
| Teslim notu | Test çıktıları, seçilen demo hızı, bilinen sınırlar (`00-CALISMA-KURALLARI.md` Bölüm 6) |

---

## 4. Ek görev

- Final raporun "Altyapı" bölümü (teknik dil; `rapor_notlari/B1.md`'den): ortak Docker imajı ve sürüm sabitleme, servis düzeni ve bellek bütçesi (ölçümlerle), ara kaydın Docker biriminde tutulması (hız ölçümü), Elasticsearch'e Python istemcisiyle yazım gerekçesi, Kafka ve gönderici (ısınma, hız ölçeği), Cassandra tablo tasarımı, panonun kod olarak saklanması, Mac doğrulaması.
- Kurulum notları: final rapora ek olarak kurulumun kısa özeti (şartlar, tek komutla açılış, sıfırlama).
- Sunumda altyapı ve demo kısmı (B2 ile): blok şemadaki B tarafı, demo.

---

## 5. Sık sorunlar

| Belirti | Ne yapılır |
|---|---|
| `test_gonderici.py` "islemler konusu yok" | Konu silinmiş, yeniden açılmamış: `hazirla.py`, sonra test |
| `up --wait` Cassandra'da uzun bekliyor / "unhealthy" | Cassandra ~1 dk'da açılır; `docker compose logs cassandra`; Docker belleği 10 GB mı? |
| `hazirla.py` "Kibana 120 sn içinde yanıt vermedi" / "Kibana panosu yüklenemedi" | `docker compose ps` ile `kibana` "healthy" olunca yeniden çalıştırın |
| Panoda elle yaptığım değişiklik kayboldu | `hazirla.py` dosyadaki panoyu yeniden yükler; kalıcı değişiklik için Görev B1-4 bakım kuralı |
| Panoda kayıt yok | Akış çalışıyor mu; zaman aralığı (son 15 dk, `islenme_zamani`); `curl -s localhost:9200/islem-skorlari/_count` |
| ES `strict_dynamic_mapping_exception` | Şablonda olmayan bir alan yazılıyor (B2'nin kodu ya da anlaşma dışı alan); `ANLASMALAR.md` 5.2 |
| ES `index_not_found` ya da alan türleri yanlış | `hazirla.py` çalışmadan yazılmış: `sifirla.py --evet`, sonra `hazirla.py` |
| Gönderici "konu boş değil" | Akışı durdur → `sifirla.py --evet` → akış → gönderici (`ANLASMALAR.md` 2.3.1) |
| "port is already allocated" | Aynı portu başka konteyner kullanıyor: `docker ps`, eskileri `docker compose stop` |
| Docker diski doldu | `docker system df`; kullanılmayan **imajlar** `docker image prune` ile silinebilir. `docker volume prune` ve `down -v` yasak (veriler gider) |
| Apple Silicon Mac'te imaj `amd64` derlendi | Terminalde `DOCKER_DEFAULT_PLATFORM` değişkeni tanımlı olabilir (`echo $DOCKER_DEFAULT_PLATFORM`); kaldırıp (`unset DOCKER_DEFAULT_PLATFORM`) `docker compose build --no-cache`. Düzelmezse B1'e çıktıyla yazın |
| Bütün servisler açıkken konteyner kapandı / "Java heap space" | Aynı anda ikinci Spark oturumu (defter + akış) ya da Docker belleği < 10 GB; `docker stats` ile bakın |
