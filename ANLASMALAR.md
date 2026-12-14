# ANLAŞMALAR — Taslak 6

Proje: Bankacılık işlemlerinde gerçek zamanlı dolandırıcılık tespiti.
Bu dosya parçalar arasındaki **dikiş yerlerini** tanımlar: bir rolün çıktısının adı, yeri ve biçimi, onu kullanan rolün girdisiyle birebir aynı olsun diye.

> **ChatGPT için not:** Bu dosya projedeki **tek doğru kaynaktır**. Burada yazan dosya, klasör, sütun, alan, fonksiyon ve konu (topic) adları **harfi harfine** kullanılır; değiştirilmez, çevrilmez, büyük/küçük harfi değiştirilmez. Burada olmayan bir ad ya da biçim gerekiyorsa uydurma: "BELGEDE YOK" de ve kullanıcıya sor.

## 0. Nasıl okunur?

- **SABİT** işaretli her şey bütün rolleri bağlar. Değişmesi için Bölüm 7'deki değişiklik kuralı uygulanır.
- **ÖNERİMİZ** işaretli maddeler içerik önerisidir. İlgili rol veriyle doğrular, kabul ya da gerekçeli değişiklik yapar ve sonucu kendi teslim notuna yazar. Önerinin değişmesi SABİT kısımları değiştirmez.
- Roller: **A1** Veri hazırlama · **A2** Model · **B1** Altyapı ve işlem gönderici · **B2** Canlı puanlama.

| # | Anlaşma | Üreten → Kullanan |
|---|---|---|
| 1 | Temiz veri | A1 → A2, B1, B2 |
| 2 | Kafka mesajı | B1 → B2 |
| 3 | Davranış özellikleri (`ozellikler.py`) | A2 → A2 (eğitim), B2 (canlı) |
| 4 | Model teslimi | A2 → B2 |
| 5 | Sonuç kaydı (Elasticsearch; kalıcı kayıt Cassandra, 5.3) | B2 → B1 (pano), demo |

---

## Ortak sabitler (SABİT)

| Konu | Değer |
|---|---|
| Spark | `3.5.10` (Scala 2.12) — proje Docker imajındaki sürüm (taban: `apache/spark:3.5.10-scala2.12-java17-python3-ubuntu`) |
| Java | 17 (imajın içinde) |
| Python | `3.10` (imajda 3.10.12; Ubuntu 22.04) |
| Çalışma ortamı | Herkes proje Docker imajını kullanır. Spark'ı Windows'a ya da Mac'e ayrıca kurmak **yasak** (sürüm farkı modeli açılmaz yapar). |
| Python paketleri | İmajda sabit sürümlerle kurulu gelir: numpy 1.26.4, pandas 2.3.3, pyarrow 12.0.1, matplotlib 3.10.9, jupyterlab 4.6.7, confluent-kafka 2.16.2, elasticsearch 8.19.3, cassandra-driver 3.30.1 (yalnız B1'in hazırlık/sıfırlama betikleri ve testler kullanır) (bunların bağımlılıkları da imajda). PySpark ayrı paket değildir; imajdaki Spark'tan gelir (`import pyspark` doğrudan çalışır). **İmajın içinde ya da dışında `pip install` ile paket kurmak/güncellemek yasak.** Neden: Spark 3.5, numpy 2.x ile uyumsuz; pandas/pyarrow'un yeni sürümleri de Spark 3.5'te doğruluğu garanti edilmeyen sürümler. ChatGPT bir paket kurmayı önerirse uygulanmaz; "BELGEDE YOK" kuralı işletilir. |
| Bellek | Bilgisayarda en az 12 GB RAM (16 GB önerilir). Docker'a ayrılan bellek: yalnızca Spark kullanan (A1, A2) en az 8 GB; bütün servisleri birlikte çalıştıran (B1, B2, demo bilgisayarı) 10 GB. Windows'ta bu bellek Docker Desktop ekranından değil, kullanıcı klasöründeki `.wslconfig` dosyasıyla ayarlanır. Her servisin belleği compose dosyasında (`altyapi/docker-compose.yml`) sınırlıdır: Spark konteyneri 6 GB, Kafka 1 GB (yığın 512 MB), Elasticsearch 2 GB (yığın 1 GB: `ES_JAVA_OPTS=-Xms1g -Xmx1g`), Kibana 1,5 GB, Cassandra 1,5 GB (yığın 512 MB). Neden 6 GB: tam veriyle ölçümde Spark konteyneri hazırlıkta (birleştirme + pandas özellikleri) 4,9 GiB, model eğitiminde (403 sütun, GBT/RandomForest) 5,2 GiB kullandı; 5 GB sınırda takasa düştü, sürücü belleği 3 GB'a inince eğitim "Java heap space" verdi. Sınırların toplamı (12 GB) Docker belleğini aşar ama ölçülen gerçek kullanım sığar (ölçümler `docker stats` / cgroup, birim GiB; Docker'a verilen 10 GB, Docker'da 9,7 GiB görünür): Spark dışındaki dört servis ~4,4 GiB (Cassandra dahil), Spark eğitimde 5,2 GiB, canlı akışta deneme modeliyle 2,7 GiB, A2'nin v1 modeliyle 3,5–4,2 GiB (akış sırasında toplam en fazla: deneme modeliyle 7,1 GiB, 2026-12-10; Kibana panosu açıkken 8,0 GiB, 2026-12-11; B2'nin akışı ve v1 ile 8,5 GiB, 2026-12-14); bu yüzden B tarafında bütün servisler açıkken model eğitilmez. Aynı Spark konteynerinde aynı anda yalnız **bir** Spark oturumu açık olur (iki oturum sınırı aşar, konteyner kapanır). Mac'te bellek Docker Desktop → Settings → Resources → Advanced → Memory limit'ten ayarlanır. Spark sürücü belleği imajda `spark.driver.memory = 4g` olarak ayarlıdır; Spark'ın varsayılanı (1 GB) bu veri için yetmez. |
| Proje klasörü | Konteynerin içinde proje kök klasörü her zaman `/proje` olarak görünür. Bu belgedeki yollar `/proje`'ye göredir; **kodda yollar `/proje/` ile başlayan mutlak yol olarak yazılır** (örn. `/proje/modeller/v1/model`). Neden: Jupyter defterin bulunduğu klasörde çalışır; göreli yol yanlış yere kayıt yaptırır. `/proje` imajda `PYTHONPATH`'e eklidir; ortak kod `from ortak import ozellikler` biçiminde içe aktarılır (`ortak/__init__.py` boş dosya olarak bulunur). Proje klasörü bilgisayarın normal diskinde durur (Windows'ta örn. `C:\...`, Mac'te kullanıcı klasörü altında); WSL/Ubuntu gerekmez. Denendi: Windows diskinde yazma/izin sorunu yok; toplu işler Ubuntu içine göre ~1,5–2 kat yavaş ama yeterli. |
| Ara kayıt (checkpoint) | Canlı akışın ara kaydı **yalnızca** `/proje/ara_kayit/` altına yazılır (B2'nin sorgusu için `/proje/ara_kayit/puanlama`). Bu klasör proje klasöründen değil, adlandırılmış bir Docker biriminden (named volume) gelir; birimin adı ve bağlanması B1'in compose dosyasındadır. Neden: paylaşılan klasörde ara kayıt yazımı her 2 sn'lik turun yarısından fazlasını alıyor; birimde ~0,2 sn (ölçüm). Bilgisayardaki `ara_kayit` klasörü boş görünür; bu normaldir, içerik JupyterLab'de görünür. `docker compose down -v`, `docker volume prune -a` ve Docker Desktop'ın veri temizleme/sıfırlama seçenekleri birimi siler → kullanılmaz; kullanılırsa tam sıfırlama (2.3.1) yapılır. `akis/` klasörü B2'nin kodu içindir, ara kayıt oraya yazılmaz. |
| Servisler | `altyapi/docker-compose.yml`. Profil verilmeden yalnız Spark (JupyterLab) açılır: `docker compose up -d` (A tarafı). `canli` profiliyle Spark + Kafka `apache/kafka:3.9.2` (KRaft, tek sunucu) + Elasticsearch ve Kibana `8.19.26` + Cassandra `5.0.9` (tek düğüm; açılışı ~1 dk) açılır: `docker compose --profile canli up -d --wait` (B tarafı, demo). Kurulum adımları: `altyapi/KURULUM.md`. |
| Spark eklentileri (JAR) | Kafka bağlantı eklentisi (`spark-sql-kafka-0-10_2.12`, Spark ile aynı sürüm) ve Cassandra bağlantı eklentisi (`spark-cassandra-connector-assembly_2.12` `3.5.1`; Cassandra adresi imajın Spark ayarında: `spark.cassandra.connection.host = cassandra`) imajın içinde gelir. Cassandra eklentisi imajın **sürüm 2**'siyle geldi (`buyukveri-spark:2`, 2026-12-10); güncelleme `altyapi/KURULUM.md` Adım 4'te. A tarafı Cassandra'yı kullanmaz. Çalışma anında `spark.jars.packages` ya da `--packages` ile internetten eklenti indirmek **yasak** (farklı sürüm gelir). |
| Spark ayarları | `spark.sql.shuffle.partitions` imajda `8` olarak ayarlıdır (varsayılan 200 bu bilgisayarlar için çok fazla). Canlı akışta bu değer ilk başlatmada ara kayda (checkpoint) yazılır ve sonradan değiştirilemez; değiştirmek tam sıfırlama (2.3.1) ister. |
| Saat dilimi | Bütün Spark oturumlarında `spark.sql.session.timeZone = UTC`. Bütün zamanlar UTC. |
| Dosya yolları | Bu belgede yollar proje kök klasörüne göre, `/` ile yazılır (örn. `veri/temiz/egitim.parquet`). Kodda başına `/proje/` eklenir (örn. `/proje/veri/temiz/egitim.parquet`; yukarıdaki "Proje klasörü" satırı). |
| Karakter kodlaması | UTF-8. |
| Ad yazımı | Yeni üretilen bütün adlar küçük harf, Türkçe karakter yok, kelimeler `_` ile (örn. `kart_islem_sayisi_1s`). Kaggle'dan gelen sütun adları **olduğu gibi** kalır (örn. `TransactionAmt`, `card1`). |
| Kod deposu | https://github.com/bahadir-aktas/buyukveri-dolandiricilik-proje — herkes kodu, anlaşmaları ve rol paketlerini buradan alır; teslimi buraya yapar (kendi dalından pull request ya da GitHub web arayüzünden dosya yükleme). Veri dosyaları depoya konmaz ("Git'e konmayanlar"). |
| Ham veri | `veri/ham/train_transaction.csv.zip` ve `veri/ham/train_identity.csv.zip`. Ekipte elden paylaşılır (depoya konmaz: Kaggle yarışma verisi); Kaggle'dan ayrıca indirilmez. Herkes aynı dosyayı aldığını SHA-256 ile doğrular (değerler aşağıda). Temiz veri (`veri/temiz/*.parquet`) depoya konmaz: herkes A1'in depodaki defterini (`veri_hazirlama/a1_veri_hazirlama.ipynb`) kendi bilgisayarında baştan sona (Run All) çalıştırıp üretir. A1 isterse `veri/temiz/` klasörünü zip'leyip ham zip'ler gibi elden de paylaşabilir (zorunlu değil); alan kişi `sema.json`'daki satır sayılarını ve sınırı kendi klasöründekiyle karşılaştırır. |
| Git'e konmayanlar | `veri/` klasörü (iki istisna: `veri/temiz/sema.json` ve `veri/temiz/sutun_sozlugu.md` Git'e konur, çünkü B1 ve B2 bunlarla çalışır), `ara_kayit/` klasörü (Docker biriminin boş bağlanma noktası), kişisel ayar ve anahtar dosyaları. |
| Proje klasörünün yolu | Yolda **Türkçe karakter, boşluk ve OneDrive klasörü olmaz** (örn. `C:\proje\dolandiricilik` uygun; `C:\Users\Çağrı\OneDrive\Masaüstü\proje` uygun değil). Neden: Docker/Spark Türkçe karakterli ve boşluklu yollarda hata verebilir; OneDrive dosyaları eşitlerken kilitler. |
| Satır sonları | Bütün metin dosyaları (`.py`, `.sh`, `.json`, `.md`) LF satır sonuyla saklanır (depoda `.gitattributes` ile zorunlu). Neden: Windows'ta yazılan CRLF'li bir `.sh` dosyası Linux konteynerinde çalışmaz. |
| Tekrarlanabilirlik | Rastgelelik içeren her işlemde tohum sabit: `seed = 42`. Aynı kod aynı veriyle aynı sonucu verir. |
| Defterler (notebook) | Jupyter defteri teslim ediliyorsa "Restart Kernel and Run All Cells" ile baştan sona **hatasız** çalışmalıdır; elle sırası değiştirilmiş hücrelerle çalışan defter teslim sayılmaz. |

Ham veri SHA-256 (dosyanın aynı olduğunu kontrol etmek için):

```
train_transaction.csv.zip  d426943b810094085d572023df5e7d52e57d67f6e40d087bd88a3ebeae0b6c4a
train_identity.csv.zip     b016d986538f4ce34b006e734d172bbf4ed987e984db66fa65d1618b86f40ff0
```

---

## Anlaşma 1 — Temiz veri (A1 → A2, B1)

### 1.1 Dosyalar (SABİT)

| Yol | Biçim | İçerik |
|---|---|---|
| `veri/temiz/egitim.parquet/` | Spark Parquet klasörü | Eğitim dönemi (ilk %80) |
| `veri/temiz/test.parquet/` | Spark Parquet klasörü | Test dönemi (son %20). Canlı akışta gönderilen işlemler bunlardır. |
| `veri/temiz/sema.json` | JSON | Sütun listesi, türler, satır sayıları, bölme sınırı (biçimi 1.6'da) |
| `veri/temiz/sutun_sozlugu.md` | Markdown | Her sütunun anlamı ve neden seçildiği (A1'in gerekçeleri) |

Parquet klasörleri `mode("overwrite")` ile yazılır; aynı betik iki kez çalışınca aynı sonuç çıkar. Zaman sütunu Parquet'e standart türle yazılır: `spark.sql.parquet.outputTimestampType = TIMESTAMP_MICROS` (Spark'ın varsayılanı olan eski INT96 türü yerine; gönderici programı dosyayı pandas/pyarrow ile okur).

Not: Spark `.zip` dosyasını doğrudan okuyamaz. Ham zip dosyaları önce `veri/ham/` içine açılır (`train_transaction.csv`, `train_identity.csv`); zip dosyaları silinmez.

### 1.2 Zorunlu sütunlar (SABİT)

Bu sütunlar her iki dosyada da, bu ad ve türle bulunur:

| Sütun | Spark türü | Kaynak / kural |
|---|---|---|
| `TransactionID` | long | Ham veri. Tekil. |
| `TransactionDT` | long | Ham veri (saniye; gerçek tarih değil). |
| `olay_zamani` | timestamp | **Üretilir:** `2017-12-01 00:00:00 UTC + (TransactionDT − 86400) saniye`. İlk işlem 2017-12-01T00:00:00Z olur. (Veride gerçek tarih yok; bu bir proje kuralıdır.) |
| `isFraud` | int | Ham veri (0/1). **Modelin girdisi olamaz**; yalnızca etiket. |
| `TransactionAmt` | double | Ham veri. |
| `ProductCD` | string | Ham veri. |
| `card1` … `card6` | card4, card6: string; diğerleri: double | Ham veri. |
| `addr1` | double | Ham veri. |
| `kart_id` | string | **Üretilir** (1.3). |

### 1.3 `kart_id` kuralı (SABİT)

`kart_id` = şu 7 değerin `|` ile birleştirilmesi, bu sırayla: `card1, card2, card3, card4, card5, card6, addr1`

- Sayısal değerler (`card1, card2, card3, card5, addr1`) **tamsayıya çevrilip** yazılır: `150.0` → `150`.
- Metin değerler (`card4, card6`) olduğu gibi yazılır: `visa`, `debit`.
- Boş (null) değer → `NA`.
- Spark'ta dikkat: `concat_ws` boş değerleri `NA` yazmaz, **atlar**; double değeri doğrudan metne çevirmek `150.0` verir. Bu yüzden her değer önce tamsayıya (long) sonra metne çevrilir ve boşsa `NA` konur (`coalesce`), birleştirme ondan sonra yapılır. Ham veride bu 5 sayısal sütunda tamsayı olmayan değer yoktur (ölçüldü).
- CSV okurken Spark'ın tür tahmini (`inferSchema`) `card1` gibi sütunları tamsayı yapabilir; 1.2'deki türlere (double) açıkça çevrilir.

Örnekler:
```
card1=13926, card2=null, card3=150.0, card4=discover, card5=142.0, card6=credit, addr1=315.0
→ "13926|NA|150|discover|142|credit|315"
```

> ÖNERİMİZ: Kart kimliği için bu 7 sütun. Veri keşfimizde ~43 bin "kart", kart başına ortalama ~14 işlem çıktı. A1 bunu veriyle doğrular ve sonucunu `sutun_sozlugu.md`'ye yazar. Farklı bir tanım önerirse Bölüm 7 uygulanır (B2 de etkilenir).

### 1.4 Bölme kuralı (SABİT)

1. Bütün satırlar `(TransactionDT, TransactionID)` sırasına dizilir (artan).
2. İlk ⌊0,8 × toplam satır⌋ satır → `egitim.parquet`; kalanlar → `test.parquet`.
   Ham veride toplam 590.540 satır: eğitim **472.432**, test **118.108**.
3. Rastgele bölme **yapılmaz**. Kaggle'ın `test_*` dosyaları **kullanılmaz** (içlerinde etiket yok).
4. Eğitimdeki en son `(TransactionDT, TransactionID)` < testteki en ilk `(TransactionDT, TransactionID)`.

Kontrol değerleri (doğru yapıldıysa bunlar çıkar; teslimde karşılaştırılır):

| Değer | Beklenen |
|---|---|
| Eğitimin son satırı | TransactionDT = 12192842, TransactionID = 3459431 |
| Testin ilk satırı | TransactionDT = 12192900, TransactionID = 3459432 |
| Ham verinin ilk satırının `kart_id`'si (TransactionID 2987000) | `13926\|NA\|150\|discover\|142\|credit\|315` |
| Ham verinin ilk satırının `olay_zamani` | 2017-12-01T00:00:00Z |

### 1.5 A1'in yapmadığı işler (SABİT)

Bu kurallar canlı akışla tutarlılık için konmuştur:

- **Boş değer doldurma, ölçekleme, kategori kodlama yapılmaz.** Boşluklar null olarak kalır. Bu işler modelin Pipeline'ına aittir (Anlaşma 4), çünkü canlı akışta da aynı şekilde uygulanmaları gerekir.
- Kaggle sütunlarının adı değiştirilmez; yeni sütun yalnızca `olay_zamani` ve `kart_id`.
- Davranış özellikleri (Anlaşma 3) burada hesaplanmaz; onları A2 hesaplar.
- Satır silinmez (590.540 satırın hepsi iki dosyaya dağılır).

Veri notu (A1'in değerlendirmesi için): `addr1` boş olan kartlar `…|NA` ile biter ve farklı gerçek kartlar aynı `kart_id`'de birleşebilir. En büyük grup (9.900 işlem) böyle bir gruptur. A1 bunu `sutun_sozlugu.md`'de yorumlar; kural değişmesi gerekiyorsa Bölüm 7.

### 1.6 `sema.json` biçimi (SABİT)

Kısaltılmış örnek (gerçek dosyada Parquet'teki bütün sütunlar bulunur):

```json
{
  "surum": "1",
  "kaynak_sha256": {
    "train_transaction.csv.zip": "d426943b…",
    "train_identity.csv.zip": "b016d986…"
  },
  "egitim_satir": 472432,
  "test_satir": 118108,
  "sinir": {"son_egitim_TransactionDT": 0, "son_egitim_TransactionID": 0},
  "sutunlar": [
    {"ad": "TransactionID", "tur": "long",   "zorunlu": true},
    {"ad": "TransactionAmt", "tur": "double", "zorunlu": true},
    {"ad": "C1",            "tur": "double", "zorunlu": false}
  ]
}
```

- `sutunlar`, Parquet dosyalarındaki **bütün** sütunları, dosyadaki sırayla listeler. `tur` yalnızca şunlardan biri olabilir: `long`, `int`, `double`, `string`, `timestamp`. Bunlar Spark'ın kendi yazdığı adlar değildir (Spark `bigint`, `integer` gibi adlar verir); eşleme: `LongType`→`long`, `IntegerType`→`int`, `DoubleType`→`double`, `StringType`→`string`, `TimestampType`→`timestamp`. `zorunlu`: 1.2'deki 14 sütunda `true`, ek sütunlarda `false`.
- B1 ve B2 bu dosyayı okuyarak çalışır (Kafka mesajının alanları ve Spark'ın JSON şeması buradan üretilir). Bu yüzden `sema.json` ile Parquet birebir aynı olmalıdır.
- `sinir` alanındaki sıfırlar örnektir; gerçek değerler yazılır.

### 1.7 Ek sütunlar (ÖNERİMİZ — A1 doğrular)

Aşağıdaki boşluk oranları **bütün veriden** (590.540 satır, keşif aşaması) yaklaşık değerlerdir. A1'in karşılaştıracağı kesin kontrol değerleri eğitim verisinden hesaplanmıştır (A1 paketi, Görev A1-4); ikisinin farklı olması normaldir.

Zorunlu sütunlara ek olarak modelin kullanabileceği sütunlar. Kural: ek sütunun türü `double` (sayısal) ya da `string` (metin) olur; adı Kaggle'daki gibi kalır.

| Grup | Önerimiz | Gerekçe (keşif) |
|---|---|---|
| C1–C14 | hepsi | Hiç boşluk yok. |
| D sütunları | D1, D4, D10, D15 | Boşluk %0,2–%28,6; diğer D'ler %44+ boş. |
| M sütunları | M1–M9 | Metin ("T"/"F"; M4 "M0/M1/M2"); boşluk %29–%59 ama boşluğun kendisi bilgi taşıyabilir. |
| E-posta | P_emaildomain | %16 boş. R_emaildomain %77 boş → önerilmez. |
| addr2, dist1 | addr2 evet; dist1 değerlendir | addr2 %11 boş; dist1 %60 boş. |
| V sütunları | Boşluğu %10'dan az olan 86 sütun (V95–V137, V279–V321) içinden, birbirine çok benzeyenler elenerek seçilmiş bir alt küme | 339 V sütununun ortalama boşluğu %43. Birbirinin kopyası gibi davranan V grupları var; hepsini almak modeli büyütür, katkısı azdır. |
| Kimlik tablosu (`train_identity`) | **İlk sürümde kullanılmaz** | Yalnızca işlemlerin %24,4'ünde kayıt var. |

A1, son seçimini ve her grubun gerekçesini (boşluk oranı, dolandırıcılıkla ilişki, benzerlik) `sutun_sozlugu.md`'ye yazar. Seçim ne olursa olsun `sema.json` hepsini doğru listeler; diğer roller ona göre çalışır.

Not: C, D, M ve V sütunlarının anlamı veri sahibi tarafından açıklanmamıştır (anonimleştirilmiş). Bu sütunların işlem anında bilinip bilinmediği kesin değildir; raporda "sınırlılık" olarak belirtilir.

---

## Anlaşma 2 — Kafka mesajı (B1 → B2)

### 2.1 Bağlantı ve konu (SABİT)

| Konu | Değer |
|---|---|
| Kafka adresi (bilgisayardan) | `localhost:9092` |
| Kafka adresi (Docker ağı içinden, örn. Spark konteyneri) | `kafka:29092` |
| Konu (topic) | `islemler` |
| Bölüm (partition) sayısı | 3 |
| Mesaj anahtarı (key) | `kart_id`, UTF-8 metin |
| Mesaj değeri (value) | Tek bir JSON nesnesi, UTF-8 |

Aynı `kart_id`'nin bütün mesajları aynı bölüme düşer ve gönderildiği sırada kalır.

### 2.2 Mesaj alanları (SABİT)

Değer, `sema.json`'daki **bütün sütunları** aynı adlarla içerir (bunlara `olay_zamani` da dahildir); ek olarak iki alan (`gonderim_zamani`, `isinma`):

| Alan | JSON türü | Anlamı |
|---|---|---|
| `sema.json`'daki her sütun | sayı / metin / null | Test (ya da ısınma) satırının değeri, aynen. Boş değer `null`. |
| `olay_zamani` (sema.json'daki sütun; yazım biçimi) | metin | ISO-8601 UTC, milisaniyeli: `2018-04-20T02:55:00.000Z` |
| `gonderim_zamani` | metin | Mesajın gönderildiği gerçek an, ISO-8601 UTC, milisaniyeli. Gecikme ölçümü için. |
| `isinma` | true/false | `true` ise B2 bu işlemi yalnızca kart geçmişini doldurmak için kullanır, **puanlamaz ve kaydetmez** (2.4). |

Kurallar:
- `isFraud` mesajda bulunur (demo sırasında modelin başarısını göstermek için); B2 bunu modele **vermez** (model zaten kullanmaz, Anlaşma 4).
- Sayılar JSON sayısı olarak yazılır (tırnaksız); NaN yazılmaz, `null` yazılır.
- Alan sırası önemli değildir; adlar önemlidir.

Örnek (test döneminin ilk işlemi, gerçek değerlerle; kısaltılmış, gerçek mesajda sema.json'daki bütün sütunlar bulunur):
```json
{"TransactionID": 3459432, "TransactionDT": 12192900, "olay_zamani": "2018-04-20T02:55:00.000Z",
 "isFraud": 1, "TransactionAmt": 33.261, "ProductCD": "C", "card1": 9300.0, "card2": 103.0,
 "card3": 185.0, "card4": "visa", "card5": 138.0, "card6": "debit", "addr1": null,
 "kart_id": "9300|103|185|visa|138|debit|NA", "C1": 1.0,
 "gonderim_zamani": "2026-12-20T14:03:11.482Z", "isinma": false}
```

### 2.3 Gönderim sırası ve hız (SABİT)

- Satırlar `(TransactionDT, TransactionID)` sırasıyla gönderilir.
- Hız çarpanı ayarlanabilir: `hiz_carpani = 1440` → verinin 1 günü gerçekte 1 dakikada gönderilir (saniyede ~50 işlem). Varsayılan 1440.
- Gönderici, mesajları gönderdikten sonra Kafka'ya "teslim edildi" onayını bekler (gönderilmeyen mesaj sessizce kaybolmaz).
- Gönderici Python `confluent-kafka` kütüphanesiyle yazılır (imajda sabit: 2.16.2) ve şu ayarlarla çalışır: `acks=all`, `enable.idempotence=true` (bununla birlikte `max.in.flight.requests.per.connection` en fazla 5). Böylece **aynı gönderici oturumu içindeki** yeniden denemelerde sıra bozulmaz ve kopya oluşmaz.
- **Gönderici yarıda kalırsa (çökme, durdurma) kaldığı yerden devam ettirilmez; tam sıfırlama (2.3.1) yapılır.** Neden: aynı işlemler ikinci kez gelirse kart geçmişi onları iki kez sayar, özellikler ve skorlar yanlış çıkar (ES'de kopya oluşmasa bile).
- pandas'tan gelen değerler JSON'a yazılmadan önce Python türlerine çevrilir (numpy int64/float64 → int/float) ve NaN → `null` yapılır; aksi halde `json.dumps` hata verir.
- JSON üretilirken NaN/Infinity yazılmaz (`allow_nan=False`); boş değerler `null`.
- Gönderici: `gonderici/gonderici.py`. Çalıştırma (altyapi/ klasöründe): `docker compose --profile canli run --rm spark python3 /proje/gonderici/gonderici.py`; seçenekler `--hiz-carpani` (varsayılan 1440), `--en-fazla N` (yalnız ilk N test satırı, deneme için) ve `--bekle SN` (ısınmadan sonra test satırlarından önce SN saniye bekler; B2 ısınma partisini bitirsin diye; gecikme ölçümü ve demoda kullanılır, varsayılan 0). `islemler` konusu boş değilse çalışmaz (yarıda kalan gönderim devam ettirilmez, 2.3.1).
- Gönderici de Docker ağı içinde çalışır (Spark ile aynı saat kaynağı). Böylece `gonderim_zamani` ile B2'nin ölçtüğü zaman aynı saate göre olur ve gecikme doğru ölçülür.

### 2.3.1 Her deneme/demo öncesi sıfırlama (SABİT)

Canlı akış sıfırdan başlatılacaksa sıra şöyledir: (1) B2 akışı durdurulur, (2) `islemler` konusu silinip yeniden oluşturulur (B1'in betiği `altyapi/sifirla.py --evet`, adım 2 ve 3'ü birlikte yapar; silme tamamlanana kadar bekler, "silinmek üzere işaretli" hatasında kısa aralıklarla yeniden dener), (3) B2'nin ara kaydı (`/proje/ara_kayit/puanlama`, Docker biriminde; B1'in sıfırlama betiği temizler) ve `islem-skorlari` dizini silinir, Cassandra'daki `dolandiricilik.islem_skorlari` tablosu boşaltılır (tablo kalır), (4) B2 başlatılır, (5) gönderici başlatılır (önce ısınma). B2 Kafka'yı `startingOffsets = earliest` ile okur. Ara kayıt silinip ısınma yeniden gönderilmezse kart geçmişleri boş başlar ve özellikler yanlış olur.

### 2.4 Isınma (SABİT)

Davranış özellikleri kartın son 7 günlük geçmişine bakar (Anlaşma 3). Canlı akış boş geçmişle başlarsa ilk günlerin özellikleri eğitimdekinden farklı olur. Bu yüzden:

1. Gönderici önce **eğitim dosyasının son 7 gününü** gönderir: `TransactionDT ≥ (son_egitim_TransactionDT − 604800)` olan eğitim satırları, `isinma = true`, en yüksek hızda. (Beklenen: 18.655 satır.)
2. Sonra test satırlarını `isinma = false` ve ayarlı hızda gönderir.

### 2.5 B2'nin okuma kuralı (SABİT)

- B2 JSON şemasını `sema.json`'dan üretir (`olay_zamani` sema.json'da `timestamp` olarak zaten var) ve iki alanı ekler: `gonderim_zamani` timestamp, `isinma` boolean.
- `from_json` tarih biçimi açıkça verilir: `timestampFormat = "yyyy-MM-dd'T'HH:mm:ss.SSSXXX"` (varsayılana güvenilmez).
- Bozuk mesaj tanımı: `from_json` sonrası `TransactionID` boş (null) olan satır (Spark bozuk JSON'da hata vermez, alanları boş bir satır üretir). B2 bu satırları işlemez; sayar ve günlüğe yazar.

---

## Anlaşma 3 — Davranış özellikleri: `ozellikler.py` (A2 → A2, B2)

### 3.1 Neden tek dosya? (SABİT)

Model eğitilirken ve canlı akışta puanlanırken davranış bilgileri **aynı kodla** hesaplanmalı; aksi halde model canlıda yanlış puan verir. Bu yüzden hesap tek bir dosyada, **saf Python + pandas** ile (Spark'a bağımlı olmadan) yazılır:

- Eğitimde (A2): `df.groupBy("kart_id").applyInPandas(...)` içinden çağrılır.
- Canlıda (B2): `df.groupBy("kart_id").applyInPandasWithState(...)` içinden çağrılır.

Dosyanın yeri: `ortak/ozellikler.py`. Yazan: A2. B2 bu dosyayı **değiştirmez**, olduğu gibi kullanır.

### 3.2 Özellikler (SABİT tanımlar)

Tanımlarda: `t` = işlemin `TransactionDT` değeri. **Önceki işlemler** = aynı `kart_id`'ye ait ve `(TransactionDT, TransactionID)` sırasında bu işlemden **önce gelen** işlemler. İşlemin kendisi hiçbir özelliğe dahil değildir. Hesap `olay_zamani` ile değil, `TransactionDT` (saniye) ile yapılır.

| Ad | Tür | Tanım | Önceki işlem yoksa |
|---|---|---|---|
| `kart_islem_sayisi_1s` | int | `TransactionDT ≥ t − 3600` olan önceki işlem sayısı | 0 |
| `kart_islem_sayisi_24s` | int | `TransactionDT ≥ t − 86400` olan önceki işlem sayısı | 0 |
| `kart_tutar_ort_7g` | double | `TransactionDT ≥ t − 604800` olan önceki işlemlerin `TransactionAmt` ortalaması | null |
| `tutar_ort_orani` | double | `TransactionAmt / kart_tutar_ort_7g` | null |
| `son_islemden_gecen_sn` | double | `t −` (7 gün içindeki en son önceki işlemin `TransactionDT`'si) | null |

7 günden eski işlemler hiçbir özelliği etkilemez; bu yüzden kart geçmişi (durum) yalnızca son 7 günü tutar. "Önceki işlem yoksa" sütunu, **son 7 gün içinde** önceki işlem yoksa demektir.

### 3.3 Dosyanın arayüzü (SABİT adlar ve imzalar; içini A2 yazar)

```
OZELLIK_SURUMU: str
    Tanımlar değişirse artar ("1", "2"…). model_bilgisi.json'a yazılır.

OZELLIK_SUTUNLARI: list[str]
    3.2'deki 5 adın listesi, tablodaki sırayla.

bos_durum() -> dict
    Hiç işlemi görülmemiş bir kartın durumu.

ozellik_hesapla(durum: dict, islemler: pandas.DataFrame) -> tuple[pandas.DataFrame, dict]
    durum    : kartın şimdiye kadarki durumu (bos_durum() ya da önceki çağrının döndürdüğü).
    islemler : TEK bir karta ait yeni işlemler; en az TransactionID, TransactionDT,
               TransactionAmt sütunları; sırası garanti değil.
    Döndürür : (islemler'in bütün sütunları + OZELLIK_SUTUNLARI eklenmiş tablo,
                (TransactionDT, TransactionID) sırasıyla; güncellenmiş durum).
    Fonksiyon kendi içinde (TransactionDT, TransactionID) ile sıralar.
    Durum yalnızca son 7 günü tutacak şekilde budanır: bir işlem (t) işlenmeden önce
    durumdan TransactionDT < t − 604800 olan kayıtlar silinir (eşit olan kalır;
    3.2'deki "≥" ile aynı sınır).
    Ortalama, penceredeki tutarların toplamı / sayısı olarak her seferinde baştan
    hesaplanır; "ekle-çıkar" ile tutulan bir toplam kayan nokta hatası biriktirir ve
    tek çağrı ile parça parça çağrının sonuçlarını ayırabilir.

durum_json(durum: dict) -> str
json_durum(metin: str) -> dict
    Durumun metne çevrilmesi ve geri okunması (canlı akışta Spark durumu metin olarak saklar).
    Durumdaki sayılar Python int/float olarak saklanır (numpy türleri json'a yazılamaz);
    json_durum(durum_json(d)) == d olmalıdır (kayıpsız gidiş-dönüş).
```

Kurallar:
- Dosya `pyspark` **import etmez**; yalnızca Python standart kütüphanesi, `pandas` ve `numpy`.
- Aynı girdiler her zaman aynı çıktıyı verir (rastgelelik yok, saat okunmaz).
- **Tutarlılık şartı:** Bir kartın işlemleri tek çağrıda da verilse, parça parça (ardışık çağrılarla, durum aktarılarak) da verilse sonuç birebir aynı çıkar. Canlı akış parça parça çalıştığı için bu şart zorunludur; A2 bunu bir örnekle sınar ve teslim notuna yazar. (Varsayım: sonraki parçadaki işlemler sıralamada öncekilerden sonra gelir; Anlaşma 2.3'teki gönderim sırası bunu sağlar.)

### 3.4 Kim nasıl çağırır (bilgi)

- A2 (eğitim): her kart grubu için `ozellik_hesapla(bos_durum(), grup)` → bütün geçmiş tek çağrıda.
- B2 (canlı): her mikro-partide her kart için `ozellik_hesapla(json_durum(eski), yeni_islemler)`; dönen durum `durum_json` ile saklanır. Durum şeması: tek alan, `durum_json STRING`. Zaman aşımı yok (kart sayısı ~43 bin, durum küçük). `applyInPandasWithState` bir kartın yeni işlemlerini birden çok pandas parçası halinde verebilir; B2 parçaları birleştirip tek çağrı yapar.
- `applyInPandasWithState` ayarları: `outputMode="append"`, `timeoutConf=GroupStateTimeout.NoTimeout`.
- Model, akış DataFrame'ine değil `foreachBatch` içindeki normal DataFrame'e uygulanır (eğitimdekiyle aynı kod yolu; akışta desteklenmeyen bir Pipeline aşaması riski olmaz). `foreachBatch` içinde parti DataFrame'i birden çok kez kullanılacaksa önce `persist()` edilir, sonunda `unpersist()` (aksi halde aynı parti baştan hesaplanır).
- B2 başlarken `model_bilgisi.json`'daki `sema_surumu` ve `ozellik_surumu`nu `sema.json` → `surum` ve `OZELLIK_SURUMU` ile karşılaştırır; uyuşmazsa akışı başlatmaz ve nedenini yazar.

Performans şartı: Verideki en büyük kart grubu 9.900 işlem; 7 günlük pencerede bir kartta en fazla 975 işlem var. `ozellik_hesapla`, 9.900 işlemlik tek bir kartı birkaç saniyede işlemeli (her işlem için bütün geçmişi baştan taramak yerine sıralı ve budanmış durumla çalışmalı).

> ÖNERİMİZ: Başlangıç için bu 5 özellik. A2 ek davranış özelliği isterse Bölüm 7 uygulanır (B2'yi etkiler). Davranış dışı her şey (ham sütunların dönüşümleri) A2'nin serbest alanıdır ve Pipeline'a girer (Anlaşma 4).

---

## Anlaşma 4 — Model teslimi (A2 → B2)

### 4.1 Klasör yapısı (SABİT)

```
modeller/
  v0/                      ← sahte model (ilk teslim; B2'nin erken başlaması için)
    model/                 ← PipelineModel.save(...) çıktısı
    model_bilgisi.json
  v1/
    model/
    model_bilgisi.json
  ...
```

- Kaydetme: `pipeline_modeli.write().overwrite().save("/proje/modeller/vN/model")`. Açma (B2): `PipelineModel.load("/proje/modeller/vN/model")`.
- Eski sürümler silinmez.
- **v0**: Gerçek Pipeline yapısıyla ama verinin küçük bir parçasıyla, hızlıca eğitilmiş model. Amacı yalnızca B2'nin uçtan uca akışı kurabilmesi; başarısı önemli değil. Girdi ve çıktı sütunları v1 ile aynı olmalı ve aynı `sema.json` sürümüyle eğitilir. Küçük parçada tamamen boş kalan bir sayısal sütun olursa `Imputer` dolduracak değer bulamayıp hata verebilir; parça buna göre seçilir (örn. eğitim döneminin son ~50 bin satırı).

### 4.2 Pipeline kuralları (SABİT)

- Pipeline'ın girdisi: `sema.json`'daki sütunlar + `OZELLIK_SUTUNLARI`. Başka bir sütun beklemez.
- **Bütün ön işlemler Pipeline'ın içindedir:** boş değer işleme, kategori kodlama (`StringIndexer` vb.), vektörleştirme (`VectorAssembler`). B2 Pipeline'dan önce hiçbir dönüşüm yapmaz (davranış özellikleri hariç).
- Kategori kodlayıcılar, eğitimde görülmemiş değerlerde hata vermemeli (`handleInvalid="keep"` ya da eşdeğeri); canlıda yeni değerler gelebilir.
- Pipeline'ın `transform` aşaması `isFraud`'a **ihtiyaç duymaz**: etiket için `StringIndexer` gibi bir aşama Pipeline'a konmaz; `isFraud` doğrudan (double'a çevrilerek) etiket sütunu olarak kullanılır. Ağırlık sütunu (sınıf ağırlığı) da yalnızca eğitimde kullanılır.
- Çıktı sütunu adları: olasılık `olasilik` (`probabilityCol="olasilik"`), tahmin `tahmin` (`predictionCol="tahmin"`). Dolandırıcılık skoru = `olasilik` vektörünün **1. indisi** (0'dan sayarak) — B2 bunu `pyspark.ml.functions.vector_to_array` ile alır.
- Model MLlib ile eğitilir (Spark dışı kütüphane yok).
- **Modelin girdisi olamayacak sütunlar:** `isFraud` (etiket), `TransactionID` (sıra numarası; anlamı yok), `TransactionDT` ve `olay_zamani` (zaman; model "tarih ilerledikçe" öğrenir, canlıda işe yaramaz), `kart_id` (kimlik; ezber). Bunlar `girdi_sutunlari`nda bulunmaz.
- Boş değerler: `StringIndexer`, `handleInvalid="keep"` ile null değerleri de "bilinmeyen" kategoriye koyar. Sayısal sütunlardaki null'lar ise `VectorAssembler`'dan önce ele alınmalıdır (örn. `Imputer`; ya da boşluğu gösteren ayrı bir 0/1 sütunu + doldurma). Hangi yöntemin seçildiği A2'nin kararıdır ama Pipeline'ın içinde olmalıdır.

### 4.3 `model_bilgisi.json` (SABİT alanlar)

```json
{
  "surum": "v1",
  "olusturma_zamani": "2026-12-15T18:00:00Z",
  "spark_surumu": "3.5.?",
  "model_turu": "GBTClassifier",
  "ozellik_surumu": "1",
  "sema_surumu": "1",
  "girdi_sutunlari": ["TransactionAmt", "ProductCD", "...", "kart_islem_sayisi_1s", "..."],
  "esik": 0.42,
  "esik_secim_yontemi": "Doğrulama diliminde duyarlılık ≥ 0,70 şartıyla en yüksek kesinlik",
  "metrikler_test": {
    "pr_auc": 0.0, "roc_auc": 0.0,
    "esikte": {"kesinlik": 0.0, "duyarlilik": 0.0, "f1": 0.0, "alarm_orani": 0.0}
  },
  "egitim": {"satir": 472432, "dolandiricilik_orani": 0.0351},
  "test":   {"satir": 118108, "dolandiricilik_orani": 0.0344},
  "notlar": "…"
}
```

- `esik`: skor bu değere **eşit ya da büyükse** alarm. B2 eşiği yalnızca buradan okur; koda yazmaz.
- Sayılar örnektir; gerçek değerler yazılır. `metrikler_test` zamana göre ayrılmış test dönemi üzerinde hesaplanır.
- **Teslim edilen model, eşiğin seçildiği modelin kendisidir** (eğitim dönemi eksi doğrulama dilimiyle eğitilmiş model). Model bütün eğitim dönemiyle yeniden eğitilirse skor dağılımı değişir ve eşik geçersiz olur; bu yüzden yeniden eğitim yapılırsa eşik de yeniden seçilir ve bu `notlar`a yazılır.
- **Test dönemi yalnızca son ölçüm içindir.** Model seçimi ve eşik seçimi test verisine bakılarak yapılmaz; eğitim döneminin içinden zamana göre ayrılmış bir **doğrulama dilimi** kullanılır (aksi halde test sonuçları olduğundan iyi görünür). Kullanılan dilim `notlar`a yazılır.

### 4.4 Eğitim–canlı tutarlılık kontrol dosyası (SABİT)

Her model sürümünün yanında: `modeller/vN/kontrol_ornekleri.csv`

- İçerik: test dönemindeki **ilk 1.000 işlem** (`(TransactionDT, TransactionID)` sırasıyla), sütunlar: `TransactionID`, `OZELLIK_SUTUNLARI`'ndaki 5 sütun, `skor`.
- A2 bunu toplu (batch) yolla üretir: bütün veri üzerinde `ozellik_hesapla` + kaydedilen model.
- B2, canlı akışın aynı işlemler için ürettiği özellik ve skorları bu dosyayla karşılaştırır. Şart: sayım özellikleri birebir aynı; ondalıklı özellikler ve `skor` için fark < 1e-6 (boş değerler iki tarafta da boş). Uyuşmayan her satır (TransactionID, sütun, iki değer) karşılaştırma sonucuna yazılır; uyuşmazlık varsa önce özellikler incelenir (skor farkı çoğunlukla özellik farkından gelir). Bu, "aynı işlem eğitimde ve canlıda aynı puanı alıyor" şartının kanıtıdır ve raporda gösterilir.
- Ondalık ayırıcı nokta, sütun ayırıcı virgül, UTF-8, başlık satırı var.

> ÖNERİMİZ: Model türü, eşik seçim yöntemi ve hangi metriklerin raporlanacağı A2'nin kararıdır. Önerimiz: doğrulama dilimi olarak eğitim döneminin son %10'u; lojistik regresyon, rastgele orman ve GBT karşılaştırılır; nadir sınıf nedeniyle "doğruluk" (accuracy) yerine PR-AUC, kesinlik, duyarlılık raporlanır; sınıf ağırlığı denenir. Eğitim döneminin ilk 7 günü (27.596 işlem) kart geçmişi eksik olduğu için eğitimden çıkarılır ya da etkisi `notlar`a yazılır (canlıda ısınma sayesinde geçmiş her zaman doludur). `card1`–`card6` ve `addr1` girdi olarak serbesttir ama model bunlarla kartı ezberleyebilir; bu yüzden test sonuçları ayrıca "eğitimde hiç görülmemiş kartlar" (5.742 test işlemi) için de raporlanır.

---

## Anlaşma 5 — Sonuç kaydı: Elasticsearch (B2 → B1)

### 5.1 Yazım yöntemi (SABİT)

- Elasticsearch'ün Spark bağlantı eklentisi (elasticsearch-hadoop) Spark 3.5 ile **uyumsuz** olduğu için kullanılmaz.
- B2, `foreachBatch` içinde resmi Python `elasticsearch` istemcisinin toplu yazma (bulk) yardımcısıyla yazar. İstemcinin ana sürümü sunucununkiyle aynıdır: sunucu ve Kibana `8.19.26`, Python istemcisi `elasticsearch==8.19.3` (proje imajında kurulu). 9.x istemci ya da sunucu kullanılmaz.
- Elasticsearch adresi: bilgisayardan `http://localhost:9200`, Docker ağı içinden `http://elasticsearch:9200`. Yerel kurulumda güvenlik kapalıdır: `xpack.security.enabled=false` (Elasticsearch 8'de varsayılan olarak açıktır; kapatılmazsa bağlantılar hata verir). Kullanıcı adı/şifre yok; yalnızca kendi bilgisayarımızda.
- Belge kimliği (`_id`) = `TransactionID` (metin olarak). Böylece akış yeniden başlatılıp aynı işlem tekrar yazılsa kopya oluşmaz.
- `isinma = true` olan işlemler yazılmaz.
- Toplu yazmada bir belge bile hata verirse parti hata verir ve akış durur (hatalar sessizce geçilmez); hata mesajı günlüğe yazılır.
- Yazılan değerler JSON'a uygun Python türlerine çevrilir (numpy sayı türleri, NaN yerine `null`).

### 5.2 Dizin ve alanlar (SABİT)

Dizin adı: `islem-skorlari`. Alan eşlemesi (mapping) B1 tarafından, akış başlamadan önce `islem-skorlari-sablonu` adlı bir dizin şablonuyla (`index_patterns: ["islem-skorlari"]`) kurulur; `"dynamic": "strict"` → listede olmayan alan yazılırsa hata verir (yanlış adlar hemen fark edilir).

| Alan | ES türü | Kaynak |
|---|---|---|
| `TransactionID` | long | mesaj |
| `kart_id` | keyword | mesaj |
| `olay_zamani` | date | mesaj |
| `gonderim_zamani` | date | mesaj |
| `islenme_zamani` | date | B2: kaydın yazılmaya hazırlandığı an (UTC) |
| `gecikme_ms` | long | B2: `islenme_zamani − gonderim_zamani` (milisaniye) |
| `TransactionAmt` | double | mesaj |
| `ProductCD` | keyword | mesaj |
| `card4` | keyword | mesaj |
| `card6` | keyword | mesaj |
| `P_emaildomain` | keyword | mesaj (sütun seçilmediyse yazılmaz) |
| `kart_islem_sayisi_1s` | integer | özellik |
| `kart_islem_sayisi_24s` | integer | özellik |
| `kart_tutar_ort_7g` | double | özellik |
| `tutar_ort_orani` | double | özellik |
| `son_islemden_gecen_sn` | double | özellik |
| `skor` | double | model (0–1) |
| `esik` | double | `model_bilgisi.json` |
| `alarm` | boolean | `skor >= esik` |
| `model_surumu` | keyword | `model_bilgisi.json` → `surum` |
| `gercek_etiket` | integer | mesajdaki `isFraud` (yalnızca demo değerlendirmesi için) |

Tarih alanları ISO-8601 UTC olarak yazılır. Kibana'daki zaman alanı: `islenme_zamani` (canlı panoda "son 15 dakika" gibi görünümler için).

### 5.3 Cassandra: kalıcı kayıt (SABİT)

Elasticsearch canlı pano ve arama içindir; Cassandra, puanlanmış işlemlerin **kalıcı kaydıdır** ve bir kartın geçmiş işlemlerini tek sorguyla verir. İki yere aynı kayıtlar yazılır.

- **Kim:** B1 servisi (`altyapi/docker-compose.yml`, `canli` profili), tabloyu (`altyapi/cassandra/islem_skorlari.cql`; `altyapi/hazirla.py` kurar) ve sıfırlamayı (`altyapi/sifirla.py` tabloyu boşaltır) sağlar. B2 yazar.
- **Yazım yöntemi:** B2, `foreachBatch` içinde, Elasticsearch'e yazdığı **aynı puanlanmış partiyi** Spark'ın Cassandra veri kaynağıyla (`org.apache.spark.sql.cassandra`, kip `append`) yazar. Bağlantı eklentisi ve adres imajdadır ("Ortak sabitler" → Spark eklentileri); çalışma anında ayar ya da paket eklenmez. Python `cassandra-driver` B2 tarafından kullanılmaz.
- **Adres:** Docker ağı içinden `cassandra:9042`, bilgisayardan `localhost:9042`. Kullanıcı adı/şifre yok; yalnız kendi bilgisayarımızda.
- **Keyspace ve tablo:** keyspace (Cassandra'da tabloları bir arada tutan ad; veritabanı adı gibi) `dolandiricilik`, tablo `islem_skorlari`. Tek bilgisayar için ayarlıdır (veri tek nüsha tutulur).
- **Sütunlar:** 5.2'deki alanların **aynısı, adları küçük harfle** (`TransactionID` → `transactionid`, `TransactionAmt` → `transactionamt`, `ProductCD` → `productcd`, `P_emaildomain` → `p_emaildomain`; diğerleri zaten küçük harf). Neden: Cassandra tırnaksız adları küçültür ve Spark bağlantısı büyük harfli DataFrame sütununu küçük harfli Cassandra sütununa eşleyemez (denendi: "missing" hatası). B2 yazmadan önce sütun adlarını küçültür. Türler: `transactionid`, `gecikme_ms` → bigint; sayımlar ve `gercek_etiket` → int; `kart_id`, `productcd`, `card4`, `card6`, `p_emaildomain`, `model_surumu` → text; tarihler → timestamp; `alarm` → boolean; diğerleri → double.
- **Anahtar:** `PRIMARY KEY ((kart_id), olay_zamani, transactionid)`, sıralama `olay_zamani DESC, transactionid DESC`. Anlamı: her kartın işlemleri bir arada durur ve en yeni işlem en üsttedir; bir kartın geçmişi tek sorguyla gelir. Aynı anahtarla yeniden yazılan satır eskisinin üzerine yazılır → akış yeniden başlatılıp aynı işlem tekrar yazılsa çift kayıt oluşmaz.
- **Değerler:** Elasticsearch'teki kayıtla aynı: `islenme_zamani` aynı parti için ES'ye verilen **aynı an**; `gecikme_ms` aynı hesap (aşağı yuvarlanmış milisaniye). `isinma = true` olan işlemler yazılmaz. Boş değerler boş (null) yazılır.
- **Hata:** Yazım hata verirse parti hata verir ve akış durur (hata yutulmaz; 5.1 ile aynı kural).
- **Örnek sorgu (demo):** `docker compose exec cassandra cqlsh -e "SELECT olay_zamani, transactionid, skor, alarm FROM dolandiricilik.islem_skorlari WHERE kart_id='<kart_id>' LIMIT 10;"`

---

## 6. Teslim (SABİT)

Her rol işini aşağıdaki dosyalarla, ekip deposuna (GitHub, "Ortak sabitler" → Kod deposu) teslim eder. Veri dosyaları Git'e konmaz. Temiz veri (`veri/temiz/*.parquet`) depoya konmaz: herkes A1'in depodaki defterini (`veri_hazirlama/a1_veri_hazirlama.ipynb`) kendi bilgisayarında baştan sona (Run All) çalıştırıp üretir. A1 isterse `veri/temiz/` klasörünü zip'leyip ham zip'ler gibi elden de paylaşabilir (zorunlu değil); alan kişi `sema.json`'daki satır sayılarını ve sınırı kendi klasöründekiyle karşılaştırır. Teslim alınınca kontrol değerleri ve şartlar (bu dosyadaki) ekipte kontrol edilir; eksik varsa ne eksik olduğu yazılı olarak geri bildirilir.

| Rol | Teslim edilenler |
|---|---|
| A1 | `veri_hazirlama/a1_veri_hazirlama.ipynb` (baştan sona çalışan defter; ham zip'ten `veri/temiz/` çıktılarını üretir) · `veri/temiz/sema.json` · `veri/temiz/sutun_sozlugu.md` · veri tanıtım grafikleri (`veri_hazirlama/grafikler/*.png`) · `veri/temiz/*.parquet` Git'e konmaz; diğerleri defteri çalıştırıp üretir |
| A2 | `ortak/ozellikler.py` · `model_egitimi/a2_model.ipynb` · `modeller/vN/` (model, `model_bilgisi.json`, `kontrol_ornekleri.csv`) · sonuç grafikleri (`model_egitimi/grafikler/*.png`) |
| B1 | `altyapi/` (docker-compose dosyası, imaj dosyası, kurulum/sıfırlama betikleri, ES şablonu, Cassandra tablo dosyası, Kibana dışa aktarma dosyası, demo senaryosu `altyapi/DEMO.md` ve yedek ekran görüntüleri `altyapi/demo_yedek/`) · `gonderici/` (işlem gönderen program) |
| B2 | `akis/` (canlı puanlama programı) · `akis/sonuclar/tutarlilik.csv` (4.4 karşılaştırması: `TransactionID`, `sutun`, `toplu_deger`, `canli_deger`, `fark`) · `akis/sonuclar/gecikme.csv` (ölçüm başına: `hiz_carpani`, `islem_sayisi`, `gecikme_ms_medyan`, `gecikme_ms_p95`, `gecikme_ms_en_buyuk`) |

Not: `model_egitimi/` (A2'nin kodu) ile `modeller/` (kaydedilen modeller) ayrı klasörlerdir; karıştırılmaz.

Her teslimle birlikte kısa bir teslim notu: ne yapıldı, ÖNERİMİZ maddelerinde ne kabul edildi/değiştirildi ve neden, bilinen sınırlar.

---

## 7. Değişiklik kuralı (SABİT)

1. Bir anlaşmayı değiştirmek isteyen, değişikliği ve gerekçesini ekip grubuna yazar; kendi başına uygulamaz.
2. Etkilenen roller onay verince bu dosyada değişiklik yapılır, ilgili `surum` alanı artar (`sema.json` → `surum`, `OZELLIK_SURUMU`, model `surum`) ve aşağıdaki tabloya satır eklenir.
3. Değişiklik, etkilenen herkes onaylamadan kullanılmaz.

| Tarih | Anlaşma | Değişiklik | Etkilenen |
|---|---|---|---|
| — | — | Taslak 1 | — |
| 2026-12-04 | Ortak, 1, 2, 3, 4, 5 | Taslak 2: paket sürümleri/pip yasağı, bellek, proje klasörü, zip notu, sıfırlama sırası, idempotent gönderici, yasak model girdileri, boş değer kuralı, performans şartı | Hepsi |
| 2026-12-04 | Ortak, 1, 2, 4, Teslim | Taslak 3: yol kuralı (Türkçe karakter/boşluk/OneDrive yok), LF satır sonu, seed=42, defter "Run All" şartı, Parquet zaman türü, açık tarih biçimi, tutarlılık kontrol dosyası (4.4), teslim bölümü | Hepsi |
| 2026-12-04 | Ortak, 1, 2, 3, 4, 5, 6 | Taslak 4 (bağımsız inceleme + son tarama): mutlak `/proje` yolları ve içe aktarma, JAR ve shuffle ayarı, bellek bütçesi/.wslconfig, kart_id Spark tuzakları, gerçek örnek mesaj, gönderici kütüphane/ayarlar/yeniden başlatma kuralı, tür dönüşümü, bozuk mesaj tanımı, akış ayarları, sürüm uyum kontrolü, eşik–son model kuralı, tolerans, ilk 7 gün ve görülmemiş kartlar önerisi, ES güvenlik/hata/şablon adı, B2 sonuç dosyaları, bölüm numaraları | Hepsi |
| 2026-12-04 | Ortak, 4 | Taslak 4 son okuma: "Dosya yolları" satırı mutlak yol kuralıyla uyumlu hale getirildi; sema.json ve sutun_sozlugu.md Git istisnası; 4.1 kaydetme örneği mutlak yol; v0 için boş sütun notu | Hepsi |
| 2026-12-05 | Ortak, 2, 5 | Taslak 5 (altyapı kurulumu ve ölçümler): Spark 3.5.10/Python 3.10 ve paket sürümleri, ES/Kibana 8.19.26 (istemci 8.19.3), Kafka 3.9.2, proje klasörü normal diskte (WSL gerekmez), ara kayıt `/proje/ara_kayit/` Docker biriminde, bellek (Spark konteyneri 6 GB; A tarafı Docker ≥ 8 GB, bilgisayar ≥ 12 GB; servisler açıkken eğitim yok; tek Spark oturumu), servisler/profiller, gönderici ve sıfırlama betiği adları | Hepsi |
| 2026-12-05 | 1, 3, 6 | Taslak 5.1 (açıklama; anlam değişmedi): `sema.json` tür adı eşlemesi ve `zorunlu` değeri (1.6); "önceki işlem yoksa" = son 7 gün içinde (3.2); göndericiye `--bekle` seçeneği (2.3); ham veri elden, temiz veri A1'in defteri çalıştırılarak (Drive yok; Ortak sabitler, 6); teslim GitHub deposuna, veri elden (6); "Kod deposu" satırı | A1, A2, B1, B2 |
| 2026-12-05 | Ortak, 6 | Taslak 5.2: A1 temiz veriyi isterse elden de paylaşabilir (zorunlu değil; varsayılan yine defteri çalıştırmak). | Hepsi |
| 2026-12-05 | 1, 5, 6 | Taslak 5.3: temiz veri tüketicilerine B2 eklendi; 1.7 boşluk oranlarının bütün veriden olduğu yazıldı; Bölüm 6 sonuç sütun adları tam yazıldı; 5.3 Cassandra kullanılacak, ayrıntı sonra. | Hepsi |
| 2026-12-10 | Ortak, 2.3.1, 5.3, 6 | Taslak 6 (Cassandra): servis `cassandra:5.0.9` (`canli` profili, 1,5 GB), imaj sürüm 2 (Cassandra Spark eklentisi 3.5.1 + `cassandra-driver` 3.30.1), tablo/anahtar/küçük harf sütunlar, B2 aynı partiyi ES'ye ek olarak Cassandra'ya yazar (yeni Görev B2-4b), sıfırlama tabloyu boşaltır | B1, B2 (A tarafında içerik değişmedi) |
| 2026-12-10 | Ortak (Bellek) | Canlı akış sırasında bellek ölçüldü (akış 2,7 GiB, toplam en fazla 7,1 GiB); sınırlar değişmedi | Bilgi (kimse bir şey yapmaz) |
| 2026-12-11 | Ortak (Bellek), 6 | Kibana panosu açıkken bellek ölçüldü (toplam en fazla 8,0 GiB); sınırlar değişmedi. B1'in teslim listesine demo senaryosu ve yedek görüntüler eklendi | Bilgi (kimse bir şey yapmaz) |
| 2026-12-11 | Ortak (Bellek) | Bellek ölçümlerinin birimi GiB olarak düzeltildi; tam veri ölçümleri MiB'den yeniden çevrildi (hazırlık 4,9, eğitim 5,2 GiB). Sınırlar ve ayarlar değişmedi | Bilgi (kimse bir şey yapmaz) |
| 2026-12-14 | Ortak (Bellek) | Asıl akış ve A2'nin v1 modeliyle bellek ölçüldü (akış 3,5–4,2 GiB, toplam en fazla 8,5 GiB); sınırlar değişmedi | Bilgi (kimse bir şey yapmaz) |
