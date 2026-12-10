# A1 — Veri hazırlama: rol paketi

**Sürüm:** 2026-12-10 (yalnız Ek görevdeki blok şemaya Cassandra eklendi) · `ANLASMALAR.md` Taslak 5.3 ve Taslak 6 ile geçerli (Taslak 6'da A1 için değişiklik yok). Depodaki dosyanın sürümü ChatGPT Projenizdekinden yeniyse Projedeki dosyayı yenileyin.

Bu paket A1 rolünün bütün işini görevlere bölerek anlatır. Görevler sırayla yapılır; her görev ChatGPT Projenizdeki sohbete "Görev A1-N" yazılarak açılır.

- Adlar, biçimler ve kurallar: `ANLASMALAR.md` (özellikle **Anlaşma 1**). Bu paket onları tekrar tanımlamaz; çelişki görürseniz `ANLASMALAR.md` geçerlidir.
- Nasıl çalışılır: `paketler/00-CALISMA-KURALLARI.md`.
- Kurulum: `altyapi/KURULUM.md`.

---

## 0. ChatGPT Projesi kurulumu (bir kez)

1. ChatGPT'de yeni bir **Proje** açın (ad önerisi: "A1 Veri hazırlama").
2. Projeye şu üç dosyayı yükleyin (depodan): `ANLASMALAR.md`, `paketler/00-CALISMA-KURALLARI.md`, `paketler/A1-veri.md` (bu dosya).
3. Projenin **Talimatlar** (Instructions) alanına aşağıdaki metni aynen yapıştırın.
4. Belgeler değişirse (depoda yeni sürüm) Projedeki dosyaları da yenileyin.

```
Sen bu projede A1 (Veri hazırlama) rolünün teknik yardımcısısın. Proje: bankacılık
işlemlerinde gerçek zamanlı dolandırıcılık tespiti (Kafka, Spark Structured Streaming,
MLlib, Elasticsearch). A1'in işi: IEEE-CIS ham verisini Spark ile okuyup Anlaşma 1'e
göre temiz Parquet dosyalarına, sema.json'a ve sutun_sozlugu.md'ye dönüştürmek,
veriyi tanıtan grafikleri çizmek.

KAYNAKLAR (çelişkide üstteki geçerli):
1. ANLASMALAR.md — adlar, türler, kurallar, kontrol değerleri. Tek doğru kaynak.
2. A1-veri.md — görevler: amaç, girdi, çıktı, yapılacaklar, kontrol, bitti şartı.
3. 00-CALISMA-KURALLARI.md — çalışma protokolü, yanıt şablonu, hata protokolü,
   teslim notu ve rapor notu.
4. Genel bilgin — yalnızca yukarıdakilerde boşluk varsa ve çelişmiyorsa.

DEĞİŞMEZ KURALLAR:
- Ortam: proje Docker imajı, JupyterLab, PySpark 3.5.10, Python 3.10. Kod yolları
  /proje/ ile başlar. pip install yok, sürüm değişikliği yok, Spark dışı araçla
  (ör. bütün veriyi pandas'a almak) iş yapılmaz. toPandas() yalnızca küçük özetlerde.
- Adları değiştirme: dosya, klasör ve sütun adları ANLASMALAR.md'deki gibidir.
- Kapsam: yalnızca açık olan görev. Boş değer doldurma, ölçekleme, kodlama, davranış
  özelliği hesaplama A1'in işi DEĞİLDİR (Anlaşma 1.5).
- Belgede olmayan bilgi gerekirse "BELGEDE YOK: ..." de, uydurma, onay bekle.
- Bir adım, kullanıcının yapıştırdığı gerçek çıktı beklenenle aynı olunca biter;
  görev ancak görevin kontrol değerleri gerçek çıktıyla tutunca biter.
  Değerleri tutturmak için kuralı değiştirme.
- Her yanıtta 00-CALISMA-KURALLARI.md Bölüm 3 şablonunu kullan; kodu tam ver.
- "Görev A1-N" yazılınca: paket dosyasında "### Görev A1-N" başlığını bul
  ve oradaki metne dayan. Önce görevin "Kısaca" bölümünü sade dille aktar, sonra
  görevi ve ilgili Anlaşma bölümünü 5 satırda özetle, Adım 1'e geç. Görev
  bitince teslim notu + rapor notu üret.
- Aynı hata 3 denemede çözülmezse TAKILDIM raporu üret.
- "DURUM ÖZETİ" istenince 00-CALISMA-KURALLARI.md Bölüm 7 şablonunu kullan.

Yanıt dili Türkçe; kod içindeki adlar belgelerdeki gibi.
```

---

## 1. Rol bir bakışta

**Bu rolde ne yapacaksınız:** Elinizde bankanın kart işlemlerinden oluşan büyük ve dağınık bir tablo var (yaklaşık 590 bin işlem, 394 sütun). İşiniz bu tabloyu herkesin güvenle kullanabileceği düzenli bir hale getirmek: her işleme bir tarih-saat ve bir kart kimliği eklemek, işlemleri eski (eğitim) ve yeni (test) diye ikiye ayırmak, modele hangi sütunların gireceğine karar vermek ve veriyi tanıtan grafikleri çizmek. Ekipteki herkes sizin hazırladığınız veriyle çalışır; zincirin ilk halkası sizsiniz.

**Amaç:** Ham IEEE-CIS işlem verisini, diğer rollerin hiç soru sormadan kullanabileceği temiz ve belgelenmiş bir veri setine dönüştürmek.

| | |
|---|---|
| **Yapar** | Ham zip'leri açar, Spark ile okur; türleri düzeltir; `olay_zamani` ve `kart_id` üretir; zamana göre eğitim/test diye böler; ek sütunları seçer ve gerekçelendirir; Parquet + `sema.json` + `sutun_sozlugu.md` yazar; veri tanıtım grafiklerini çizer. |
| **Yapmaz** | Boş değer doldurma, ölçekleme, kategori kodlama, davranış özellikleri (bunlar A2'nin), satır silme, Kaggle sütun adlarını değiştirme, kimlik tablosunu (`train_identity`) birleştirme (ilk sürümde kullanılmıyor; Anlaşma 1.7). |
| **Girdi** | `veri/ham/train_transaction.csv.zip`, `veri/ham/train_identity.csv.zip` (ekipte elden paylaşılır; depoda yok) |
| **Çıktı** | `veri/temiz/egitim.parquet/`, `veri/temiz/test.parquet/`, `veri/temiz/sema.json`, `veri/temiz/sutun_sozlugu.md`, `veri_hazirlama/a1_veri_hazirlama.ipynb`, `veri_hazirlama/grafikler/*.png` |
| **Kimi bekler** | Kimseyi. İlk gün başlar. |
| **Kim onu bekler** | A2 (eğitim verisi; o zamana kadar ham veriyle çalışır), B1/B2 (`sema.json` ve `test.parquet`; gerçek veriyle akış denemesi bunu bekler). **Zincirin başı sizsiniz:** diğer roller veri gerektiren işlerini sizin defterinizle yapar. |
| **Öncelik** | Görev A1-5'teki erken teslim. **Bu gecikirse A2'nin ve B2'nin gerçek veriyle yaptığı bütün işler gecikir.** Görev A1-4'te mükemmel listeyi aramayın: önerilen listeyle (gerekçesiyle) A1-5'i bitirip erken teslimi yapın; sütun listesini sonra iyileştirebilirsiniz (`sema.json` → `surum` artar, ekibe duyurulur). |
| **A1'in klasörleri** | Yalnız bunlara yazar: `veri/ham/` (açılmış CSV'ler), `veri/temiz/`, `veri_hazirlama/`, `rapor_notlari/A1.md`. Başka klasöre dokunmaz. |

**Bilgisayar şartı:** ≥ 12 GB RAM, Docker Desktop'a ≥ 8 GB bellek (`ANLASMALAR.md` → "Bellek").

---

## 2. Görevler

Kontrol değerleri ekipte ham veriden ayrıca hesaplanıp doğrulanmıştır. Sizin çıktınız bunlarla **birebir** aynı olmalıdır (yüzdeler virgülden sonra 2 hane; Görev A1-4'teki boşluk oranları 1 hane). Görev A1-4'teki boşluk oranlarında yalnızca yuvarlama farkı (± 0,1) kabul edilir.

Gösterim farkı hata sayılmaz, değer aynı olmalıdır: Spark `0.2442` yazar (= %24,42); `show()` zamanı `2017-12-01 00:00:00` diye gösterir (= `2017-12-01T00:00:00Z`, oturum UTC olduğu için). Zaman kontrollerinde istenirse `date_format(sütun, "yyyy-MM-dd'T'HH:mm:ss'Z'")` ile tam bu biçim yazdırılır.

### Görev A1-0 — Kurulum

**Kısaca:** Bilgisayarınıza projenin çalışma ortamını kuruyor ve elinizdeki veri dosyalarının ekiptekilerle aynı olduğunu kontrol ediyorsunuz. Herkes aynı ortamı ve aynı veriyi kullanınca, bir bilgisayarda çıkan sonuç diğerlerinde de aynı çıkar. `BASLARKEN.md`'yi izlediyseniz bunun çoğu zaten yapıldı; yeni olan klasörler ve defter.

**Amaç:** Çalışma ortamını kurmak ve ham verinin ekipteki dosyayla aynı olduğunu doğrulamak.
**İlgili:** `altyapi/KURULUM.md` (Adım 1–5), `ANLASMALAR.md` → "Ortak sabitler" (Proje klasörünün yolu, Ham veri, SHA-256).

**Yapılacaklar:**
1. Depoyu bilgisayara alın: GitHub sayfasında "Code → Download ZIP" ya da `git clone https://github.com/bahadir-aktas/buyukveri-dolandiricilik-proje.git`.
   - Klasörün yolunda **Türkçe karakter, boşluk ve OneDrive/Drive eşitleme klasörü olmamalı** (örn. `C:\proje\dolandiricilik`).
2. Docker Desktop'ı kurun, belleği ≥ 8 GB yapın (`KURULUM.md` Adım 2).
3. Proje klasöründe `veri/ham/` klasörünü oluşturun (yoksa) ve ekipte elden paylaşılan iki zip'i içine koyun (zip'ler açılmaz, adları değişmez).
4. SHA-256 kontrolü (proje klasöründe):
   - Windows PowerShell: `Get-FileHash veri\ham\train_transaction.csv.zip -Algorithm SHA256 | Format-List` (ve `train_identity.csv.zip`)
   - Mac Terminal: `shasum -a 256 veri/ham/*.zip`
   - Windows büyük harfle yazar; büyük/küçük harf farkı önemli değildir.
5. İmajı derleyin ve test edin (`altyapi/` klasöründe): `docker compose build`, sonra `docker compose run --rm spark python3 /proje/altyapi/imaj/imaj_test.py`
6. JupyterLab'i açın: `docker compose up -d` → http://localhost:8888
7. Eksik klasörleri oluşturun (depodan boş gelmeyebilirler): proje klasöründe `veri/temiz/`, `veri_hazirlama/grafikler/`. Windows Gezgini, Mac Finder ya da JupyterLab'in "New Folder" düğmesiyle oluşturulabilir.
8. JupyterLab'de `veri_hazirlama/a1_veri_hazirlama.ipynb` defterini oluşturun. Bütün A1 kodu bu tek deftere yazılır; her görev deftere bir başlık (Markdown hücresi: "Görev A1-N — …") ile başlar.

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| `train_transaction.csv.zip` SHA-256 | `d426943b810094085d572023df5e7d52e57d67f6e40d087bd88a3ebeae0b6c4a` |
| `train_identity.csv.zip` SHA-256 | `b016d986538f4ce34b006e734d172bbf4ed987e984db66fa65d1618b86f40ff0` |
| İmaj testi son satırı | `SONUÇ: BAŞARILI` |
| JupyterLab | http://localhost:8888 açılıyor; defter `veri_hazirlama/` altında |

**Tuzaklar:** SHA farklıysa dosya eksik/bozuk ya da yanlıştır, ekip grubuna yazıp dosyayı yeniden isteyin; Kaggle'dan ayrıca indirmeyin (ekip aynı dosyayı kullanır). Docker hataları için `KURULUM.md` → "Sorun çıkarsa".

---

### Görev A1-1 — Ham veriyi açma ve okuma

**Kısaca:** Sıkıştırılmış veri dosyalarını açıp işlem tablosunu okuyor, her sütunun doğru türde (sayı mı, metin mi) okunduğundan emin oluyorsunuz. Satır sayısı gibi temel sayıları ekipte önceden bulunan değerlerle karşılaştırırsınız. Burada bir hata olursa sonraki her şey yanlış olur; bu yüzden sayılar birebir tutmalı.

**Amaç:** Zip'leri açmak ve işlem tablosunu doğru türlerle bir Spark DataFrame'e almak.
**İlgili:** Anlaşma 1.1 (zip notu), 1.2 (zorunlu sütunlar ve türleri), 1.7 (kimlik tablosu kullanılmaz).

**Girdi:** `/proje/veri/ham/*.zip` · **Çıktı:** defterde Spark DataFrame'ler (henüz dosya yazılmaz) + `veri/ham/train_transaction.csv`, `veri/ham/train_identity.csv` (açılmış hali).

**Yapılacaklar:**
1. İki zip'i Python'un `zipfile` modülüyle `/proje/veri/ham/` içine açın. Zip'ler silinmez. CSV zaten açılmışsa ve boyutu zip'in içindeki kaydın `file_size` değerine eşitse yeniden açmayın; eşit değilse (yarım kalmış açma) yeniden açın.
2. SparkSession'ı `SparkSession.builder.appName("a1_veri_hazirlama").getOrCreate()` ile alın. İmaj ayarları hazırdır; bellek/çekirdek ayarı **eklemeyin**. `spark.conf.get("spark.sql.session.timeZone")` çıktısı `UTC` olmalı.
3. `train_transaction.csv`'yi Spark ile okuyun (`header=True`). Tür tahmini (`inferSchema=True`) kullanılabilir **ama** Anlaşma 1.2'deki türler sonra **açıkça** verilir: bu veride tür tahmini `TransactionID`, `TransactionDT` ve `card1`'i `int` okur; `TransactionID`/`TransactionDT` → `long`, `card1` → `double`, `isFraud` → `int` yapılmalıdır. Diğer sayısal Kaggle sütunları `double`, metin sütunları `string` olur (Anlaşma 1.7 kuralı).
4. `train_identity.csv`'yi yalnızca sayım ve kapsam için okuyun (birleştirme yok). Kapsam = kimlik tablosunda kaydı olan işlemlerin oranı (`TransactionID` üzerinden).
5. Temel sayıları yazdırın (aşağıdaki tablo).

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| İşlem tablosu satır × sütun | 590.540 × 394 |
| Kimlik tablosu satır × sütun | 144.233 × 41 |
| Kimlik kapsamı | %24,42 |
| `isFraud = 1` | 20.663 (%3,50) |
| `TransactionID` tekil sayısı | 590.540 |
| `TransactionDT` en küçük / en büyük | 86.400 / 15.811.131 |
| Ham veride bulunan 12 zorunlu sütunun türü (`printSchema()`; Spark `long`'u `long`, `int`'i `integer` diye yazar) | `TransactionID: long`, `TransactionDT: long`, `isFraud: integer`, `TransactionAmt: double`, `ProductCD: string`, `card1`/`card2`/`card3`/`card5`: `double`, `card4`/`card6`: `string`, `addr1: double` |

(`olay_zamani` ve `kart_id` bu görevde henüz yoktur; Görev A1-2'de üretilir.)

**Yapılmayacaklar:** Satır silmek, sütun adı değiştirmek, pandas ile CSV okumak (bütün tabloyu pandas'a almak bellek kuralına aykırı).

---

### Görev A1-2 — `olay_zamani` ve `kart_id`

**Kısaca:** Her işleme iki yeni bilgi ekliyorsunuz: işlemin tarih-saati (veride yalnızca "başlangıçtan bu yana geçen saniye" var) ve işlemin hangi karta ait olduğunu gösteren bir kimlik. Veride kart numarası yok; kimliği kartla ilgili birkaç sütunu birleştirerek siz oluşturuyorsunuz. Modelin "bu kart son bir saatte kaç işlem yaptı?" gibi soruları sorabilmesi bu kimliğe bağlı.

**Amaç:** Anlaşmadaki iki yeni sütunu üretmek.
**İlgili:** Anlaşma 1.2 (`olay_zamani` kuralı), 1.3 (`kart_id` kuralı, örnekler, Spark tuzakları) — **aynen uygulanır**.

**Yapılacaklar:**
1. `olay_zamani` (timestamp): `2017-12-01 00:00:00 UTC + (TransactionDT − 86400)` saniye. İpucu: 2017-12-01 00:00:00 UTC'nin Unix zamanı `1512086400`'dır; Spark'ta saniyeden zamana çeviren hazır fonksiyon kullanılabilir. Saat dilimi UTC'dir (oturum ayarı).
2. `kart_id` (string): `card1, card2, card3, card4, card5, card6, addr1` sırasıyla `|` ile birleştirilir.
   - Sayısal olanlar (`card1, card2, card3, card5, addr1`) önce tamsayıya (long), sonra metne çevrilir: `150.0` → `150`.
   - Metin olanlar (`card4, card6`) olduğu gibi.
   - Boş (null) → `NA`. **Dikkat:** Spark'ın `concat_ws` fonksiyonu null'ları atlar; her değer birleştirmeden **önce** `NA`'ya çevrilmelidir.
3. Kontrol değerlerini yazdırın.
4. Kart dağılımını inceleyin (kart başına işlem sayısı) ve `addr1` boş kartlar hakkındaki notu (Anlaşma 1.5 "Veri notu") kendi gözlemlerinizle `sutun_sozlugu.md` için not alın.

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| `TransactionID = 2987000` → `kart_id` | `13926\|NA\|150\|discover\|142\|credit\|315` |
| `TransactionID = 2987000` → `olay_zamani` | `2017-12-01T00:00:00Z` (UTC) |
| En küçük / en büyük `olay_zamani` | `2017-12-01T00:00:00Z` / `2018-05-31T23:58:51Z` |
| Tekil `kart_id` sayısı | 43.018 |
| Kart başına ortalama işlem | 13,7 |
| En çok işlemli `kart_id` | `15885\|545\|185\|visa\|138\|debit\|NA` — 9.900 işlem |
| `kart_id` içinde `150.0` gibi ondalıklı parça | 0 satır |

**Tuzaklar:** `kart_id` sayısı 43.018'den fazla çıkıyorsa büyük ihtimalle ondalık/tamsayı karışıklığı vardır (`150.0` ile `150` ayrı kart sayılır); azsa null'lar atlanmıştır.

---

### Görev A1-3 — Zamana göre bölme

**Kısaca:** Veriyi zamana göre ikiye ayırıyorsunuz: zaman sırasıyla işlemlerin ilk %80'i modeli eğitmek, son %20'si sınamak için. Rastgele ayırmıyoruz, çünkü gerçekte model geleceği göremez; geçmişle öğrenip gelecekte sınanmalı. Canlı akış gösteriminde gönderilen işlemler de bu son %20'dir.

**Amaç:** Veriyi rastgele değil, zamana göre eğitim (%80) ve test (%20) diye ayırmak.
**İlgili:** Anlaşma 1.4 — **aynen uygulanır**.

**Yapılacaklar:**
1. Bütün satırları `(TransactionDT, TransactionID)` artan sırasına dizin.
2. İlk ⌊0,8 × 590.540⌋ = 472.432 satır eğitim, kalan 118.108 satır test.
   - **Bellek kuralı:** Sıra numarasını (pencere fonksiyonu `row_number`) yalnızca iki sütunlu küçük tabloda, `(TransactionDT, TransactionID)` üzerinde hesaplayın; 472.432. satırın çiftini (sınır) bulun; sonra büyük tabloyu bu sınıra göre filtreleyin (`(TransactionDT, TransactionID) ≤ sınır` → eğitim, `>` → test). Bölümlemesiz pencereyi ~400 sütunlu bütün tabloya uygulamak bütün veriyi tek bölüme taşır ve 6 GB konteynerde yavaşlar ya da bellek hatası verir.
3. Rastgele bölme, `randomSplit`, Kaggle `test_*` dosyaları **kullanılmaz**. `monotonically_increasing_id` (ardışık değildir) ve `limit` + `subtract` ile bölme de **kullanılmaz**.
4. Sınır kontrolünü yapın: eğitimin en son `(TransactionDT, TransactionID)` çifti, testin en ilk çiftinden küçük.

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| Eğitim / test satır | 472.432 / 118.108 (toplam 590.540; satır kaybı yok) |
| Eğitimin son satırı | TransactionDT 12.192.842, TransactionID 3.459.431 |
| Testin ilk satırı | TransactionDT 12.192.900, TransactionID 3.459.432 |
| Dolandırıcılık oranı eğitim / test | %3,51 / %3,44 |
| Eğitim ∩ test `TransactionID` | 0 |

**Neden zamana göre:** Canlı akışta gönderilen işlemler test dönemidir; model geleceği görmeden eğitilmelidir. Rastgele bölme sonuçları olduğundan iyi gösterir (rapor notuna yazılacak gerekçe).

---

### Görev A1-4 — Ek sütun seçimi (ÖNERİMİZ'i veriyle doğrulama)

**Kısaca:** Tabloda yüzlerce sütun var; bir kısmı çoğunlukla boş, bir kısmı birbirinin neredeyse kopyası. Bu görevde modele hangi sütunların gireceğine siz karar verip gerekçesini yazıyorsunuz. Bir öneri listemiz var; veriye bakıp kabul edebilir ya da değiştirebilirsiniz. Rolünüzde asıl karar verdiğiniz görev budur, ama takılıp kalmayın: ekip bir sonraki görevin teslimini bekliyor.

**Amaç:** Zorunlu sütunlara ek olarak modele hangi Kaggle sütunlarının verileceğine karar vermek ve gerekçelendirmek. Bu görevin kararı A1'indir; öneri bağlayıcı değildir ama gerekçe yazılı olmalıdır.
**Uyarı:** Bu görev en uzun sürebilecek görevdir ve herkes A1-5'i bekler. Burada takılırsanız önerilen listeyle devam edin; iyileştirme erken teslimden sonra yapılabilir (bkz. Bölüm 1 → Öncelik).
**İlgili:** Anlaşma 1.7 (öneri tablosu ve kural), 1.5 (A1'in yapmadıkları).

**Yapılacaklar:**
1. **Eğitim verisi üzerinde** (test verisine bakarak seçim yapılmaz) her aday sütun için boşluk oranını hesaplayın: C1–C14, D1–D15, M1–M9, V1–V339, `addr2`, `dist1`, `dist2`, `P_emaildomain`, `R_emaildomain`. (Tek bir toplu Spark sorgusuyla yapılabilir; sütun sütun ayrı sorgu yavaştır.)
2. Dolandırıcılıkla ilişkiye bakın: en azından "boş olan satırlarda / dolu olan satırlarda dolandırıcılık oranı" karşılaştırması; sayısal sütunlar için ayrıca etiketle korelasyon.
3. V sütunlarında tekrarı azaltın: boşluk deseni aynı olan V'leri gruplayın (aynı satırlarda boş olanlar); grup içinde birbirine çok benzeyenlerden (korelasyon > 0,95) birini tutun. Kullandığınız eşiği yazın.
   - Korelasyon yöntemi: Spark'ın `F.corr(a, b)` fonksiyonu, yalnızca **aynı grup içindeki** çiftler için, birkaç çift tek `agg` sorgusunda. Null'lar her çiftte o çiftin dışında kalır. `VectorAssembler`/`Imputer`/`Correlation` **kullanılmaz** (null'da hata verir ya da satırları sessizce atar; boş değer doldurmak A1'in işi değil).
   - Hızlandırmak için örnek alınırsa: `sample(fraction=…, seed=42)` ve kullanılan oran rapor notuna yazılır.
4. Son listeyi belirleyin. Kurallar: ad Kaggle'daki gibi; tür `double` (sayısal) ya da `string` (metin); kimlik tablosu sütunları yok.
5. Her grup için kararı ve gerekçesini (boşluk, ilişki, benzerlik) `sutun_sozlugu.md` taslağına not edin. Öneriden farklı karar verdiyseniz teslim notunda "ÖNERİMİZ maddeleri" satırına yazın.

**Kontrol / bitti şartı** (ekipte **eğitim verisiyle** ölçülen boşluk oranları, %, 1 ondalık; Görev A1-3'teki bölmeyle aynı sonucu bulmalısınız, izin verilen fark yalnızca yuvarlama: ± 0,1):
| Kontrol | Beklenen (eğitim verisi) |
|---|---|
| C1–C14 boşluk | hepsi %0,0 |
| D1 / D4 / D10 / D15 boşluk | %0,2 / %29,6 / %14,1 / %16,5; diğer D'lerin en düşüğü %46,1 |
| M1 … M9 boşluk | %50,4 · %50,4 · %50,4 · %48,1 · %60,0 · %29,9 · %63,5 · %63,5 · %63,5 |
| `P_emaildomain` / `R_emaildomain` boşluk | %15,6 / %75,9 |
| `addr2` / `dist1` boşluk | %11,4 / %60,8 |
| V1–V339 ortalama boşluk | %43,0 |
| Boşluğu %10'dan az olan V sayısı | 86 |
| Son liste | Her sütun için gerekçe yazılı; türler yalnız `double`/`string` |

**Tuzaklar:** Seçimi test verisine bakarak yapmak (sızıntı); boşluğu "kötü" sayıp otomatik atmak (M sütunlarında boşluğun kendisi bilgi taşıyabilir); çok sütun seçip A2'nin belleğini zorlamak (V'lerde alt küme şart).

---

### Görev A1-5 — Parquet, `sema.json`, `sutun_sozlugu.md`

**Kısaca:** Hazırladığınız veriyi kalıcı dosyalara yazıyor ve iki belge üretiyorsunuz: sütunların listesi ve türleri (`sema.json`) ile her sütunun ne anlama geldiğini anlatan sözlük (`sutun_sozlugu.md`). Diğer roller bu dosyalara göre çalışır. Görev biter bitmez defterinizi ve bu iki dosyayı teslim edin: ekibin geri kalanı bunu bekliyor.

**Amaç:** Teslim dosyalarını yazmak. Bu dosyalar diğer üç rolün girdisidir.
**İlgili:** Anlaşma 1.1 (dosyalar, `overwrite`, TIMESTAMP_MICROS), 1.2, 1.6 (`sema.json` biçimi) — **aynen uygulanır**.

**Yapılacaklar:**
1. Sütun sırasını belirleyin: önce Anlaşma 1.2'deki zorunlu sütunlar (tablodaki sırayla: `TransactionID, TransactionDT, olay_zamani, isFraud, TransactionAmt, ProductCD, card1, card2, card3, card4, card5, card6, addr1, kart_id`), sonra seçtiğiniz ek sütunlar **Kaggle CSV'sindeki özgün sırayla**. İki dosyada sıra aynı.
2. Yazmadan önce satırları `(TransactionDT, TransactionID)` sırasına dizin (okuyan taraf yine de kendisi sıralar). `egitim.parquet` ve `test.parquet`'i `/proje/veri/temiz/` altına `mode("overwrite")` ile yazın. Zaman türü ayarı (`spark.sql.parquet.outputTimestampType = TIMESTAMP_MICROS`) imajda hazırdır; `spark.conf.get` ile kontrol edin.
3. `sema.json`'ı Anlaşma 1.6'daki biçimle **yazılan Parquet'ten okuyarak** üretin (elle yazmayın):
   - `surum`: `"1"`.
   - `kaynak_sha256`: iki zip'in SHA-256'sı **defterde `hashlib` ile hesaplanır** ve `ANLASMALAR.md`'deki değerle karşılaştırılır (farklıysa defter hata verip durur); değer koda elle yazılmaz.
   - `egitim_satir`, `test_satir`: Parquet'ten okunan sayılar. `sinir`: eğitimin son satırı.
   - `sutunlar`: Parquet şemasındaki sırayla. `tur` adları Spark'ın yazdığı adlar **değildir** (Spark `bigint`, `integer` gibi adlar verir); şu eşleme kullanılır ve başka bir tür çıkarsa defter hata verir:

     | Spark türü (`dataType`) | `tur` |
     |---|---|
     | `LongType` | `long` |
     | `IntegerType` | `int` |
     | `DoubleType` | `double` |
     | `StringType` | `string` |
     | `TimestampType` | `timestamp` |

   - `zorunlu`: Anlaşma 1.2'deki 14 sütunda `true`, ek sütunlarda `false`.
   - UTF-8, 2 boşluk girintili.
4. `sutun_sozlugu.md`: her sütun için şu sütunlu bir tablo: `ad | tur | zorunlu | bosluk_orani_egitim | anlam | gerekce`. Boşluk oranı **eğitim verisinden** hesaplanır. Anlam: Kaggle açıklaması; anonim sütunlarda "anonim — veri sahibi açıklamamış". Tablonun altında ek bölümler: `kart_id` tanımı ve sınırları (`addr1` boş gruplar), `olay_zamani`'nın yapay olduğu, bölme kuralı ve sınır değerleri.
5. **Erken teslim:** Bu görev biter bitmez defterin o ana kadarki halini, `sema.json`'ı ve `sutun_sozlugu.md`'yi depoya gönderin (Görev A1-7'deki yolla). Parquet depoya konmaz: diğer roller defterinizi kendi bilgisayarlarında çalıştırıp `veri/temiz/`'i üretir (isterseniz `veri/temiz/`'i zip'leyip elden de paylaşabilirsiniz; zorunlu değil). Bu yüzden defter yalnız `veri/ham/`'daki iki zip'le, başka hiçbir dosyaya dayanmadan baştan sona çalışmalıdır.

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| Parquet'ten yeniden okunan satırlar | eğitim 472.432, test 118.108 |
| Parquet şeması ↔ `sema.json` `sutunlar` | ad, sıra ve tür birebir |
| Zorunlu sütun türleri | Anlaşma 1.2 ile birebir (`TransactionID` long, `olay_zamani` timestamp, …) |
| `sema.json` → `sinir` | `{"son_egitim_TransactionDT": 12192842, "son_egitim_TransactionID": 3459431}` |
| Defteri ikinci kez çalıştırma | aynı satır sayıları, aynı `sema.json` (overwrite) |
| `sema.json` | geçerli JSON (`json.load` hatasız); `tur` değerleri yalnız `long/int/double/string/timestamp` |

**Tuzaklar:** Parquet'e `int` kalmış `TransactionID` yazmak (B tarafının JSON şeması `long` bekler); `sema.json`'ı elle yazıp Parquet'le farklılaşması; `veri/temiz/` dışında bir yere yazmak.

---

### Görev A1-6 — Veri tanıtım grafikleri

**Kısaca:** Raporda ve sunumda veriyi tanıtmak için en az 4 grafik çiziyorsunuz: örneğin dolandırıcılık işlemlerinin ne kadar az olduğu, tutarların dağılımı, günlere göre işlem sayısı. Bu grafikler "elimizdeki veri nasıl bir veri?" sorusunun cevabıdır.

**Amaç:** Raporda ve sunumda veriyi tanıtacak en az 4 grafik.
**İlgili:** `ANLASMALAR.md` Bölüm 6 (teslim: `veri_hazirlama/grafikler/*.png`).

**Yapılacaklar:**
1. Hesaplamayı Spark'ta yapın (gruplama/sayma), yalnızca küçük sonuç tablosunu `toPandas()` ile alıp matplotlib ile çizin.
2. Önerilen grafikler (en az 4; seçim sizin):
   - Sınıf dengesizliği: normal / dolandırıcılık işlem sayısı ve oranı.
   - İşlem tutarı dağılımı (log ölçek), normal ve dolandırıcılık ayrı.
   - Günlük işlem sayısı ve günlük dolandırıcılık oranı (`olay_zamani` ile), eğitim/test sınırı dikey çizgiyle.
   - `ProductCD` (ve/veya `card4`, `card6`) kırılımında dolandırıcılık oranı.
   - Sütun ailelerine göre boşluk oranı (C, D, M, V, …).
   - Kart başına işlem sayısı dağılımı (log ölçek).
3. Her grafikte Türkçe başlık, eksen adları, birim; dosya adları küçük harf, `_` ile (örn. `gunluk_islem_ve_dolandiricilik.png`); 150 dpi PNG; `/proje/veri_hazirlama/grafikler/` altına (klasör yoksa Görev A1-0 adım 7; matplotlib klasörü kendisi oluşturmaz).

**Kontrol / bitti şartı:** ≥ 4 PNG dosyası; her biri tek başına okunabilir (başlık, eksen, birim); sayılar önceki görevlerin kontrol değerleriyle tutarlı (örn. sınıf grafiğinde %3,50).

---

### Görev A1-7 — Baştan çalıştırma ve teslim

**Kısaca:** Defterinizi en baştan, hiç müdahale etmeden çalıştırıp hatasız bittiğini gösteriyor ve işinizi teslim ediyorsunuz. Diğer roller defterinizi kendi bilgisayarlarında aynen çalıştıracağı için defterin baştan sona kendi kendine çalışması şart.

**Amaç:** Defterin baştan sona hatasız çalıştığını göstermek ve teslim etmek.
**İlgili:** `ANLASMALAR.md` → "Defterler", Bölüm 6 (Teslim), Bölüm 7 (Değişiklik kuralı).

**Yapılacaklar:**
1. JupyterLab'de "Kernel → Restart Kernel and Run All Cells". Hata olmamalı; toplam süreyi not edin.
2. Defterdeki bütün kontrol hücrelerinin çıktısı beklenen değerlerle aynı olmalı.
3. Teslim (depoya):
   - Git kullanan: `a1-veri` adlı bir dal açın, aşağıdaki dosyaları ekleyin, pull request açın; açıklamaya teslim notunu yapıştırın.
   - Git kullanmayan: `BASLARKEN.md` adım 11'deki web yolu (yeni dal + pull request; GitHub'da henüz olmayan klasör için oradaki not); açıklamaya teslim notunu yazın.
4. Parquet klasörleri depoya **konmaz**: diğer roller defteri çalıştırıp aynı dosyaları üretir (isterseniz zip'leyip elden de paylaşabilirsiniz). Teslim notuna kendi çıktınızın satır sayılarını ve sınır satırını yazın (başkaları kendi çalıştırmalarını bununla karşılaştırır).
5. `rapor_notlari/A1.md` dosyasına görev notlarınızı ekleyin (her görev sonunda ChatGPT'nin ürettiği RAPOR NOTU).

**Kontrol / bitti şartı:** "Restart and Run All" hatasız; teslim listesi (Bölüm 3) tam.

---

## 3. Teslim listesi

- [ ] `veri_hazirlama/a1_veri_hazirlama.ipynb` — "Restart and Run All" hatasız, kontrol çıktıları içinde
- [ ] `veri/temiz/sema.json` — Parquet'le birebir (erken teslim: Görev A1-5 sonunda)
- [ ] `veri/temiz/sutun_sozlugu.md` — her sütun + `kart_id`, `olay_zamani`, bölme bölümleri
- [ ] `veri_hazirlama/grafikler/*.png` — en az 4
- [ ] `egitim.parquet`, `test.parquet` — depoda değil; defter temiz bir klasörde Run All ile bunları yeniden üretiyor
- [ ] Teslim notu (pull request açıklaması) — `00-CALISMA-KURALLARI.md` Bölüm 6 biçiminde; ÖNERİMİZ kararları dahil
- [ ] `rapor_notlari/A1.md` — görev notları (önerilir; final rapor bu notlardan yazılır)

## 4. Ek görev: rapor ve blok şema

- **Rapor birleştirme:** Final rapor her rolün `rapor_notlari/` dosyasından yazılır; A1 bölümleri birleştirir, dil ve biçimi tekleştirir, katkı tablosunu (`rapor_notlari/README.md`) doldurur. Hocanın istediği zorunlu başlıklar: problem tanımı, amaç ve hedefler, yöntem, blok şema, teknik anlatım. Rapor mümkün olduğunca **teknik** olmalı: yöntem, parametre, ölçüm, gerekçe.
- **Blok şema:** Sistemin uçtan uca şeması (veri → hazırlama → model → Kafka → Structured Streaming → Elasticsearch → Kibana; Structured Streaming → Cassandra, kalıcı kayıt), roller renkle.
- **Kendi bölümünüz:** veri seti tanıtımı, hazırlama yöntemi (`kart_id`, `olay_zamani`, zamana göre bölme ve gerekçesi), sütun seçimi, grafikler.

## 5. Sık sorunlar

| Belirti | Ne yapılır |
|---|---|
| "Java heap space" / konteyner kapandı | Açık başka defter varsa kapatın (tek Spark oturumu kuralı); bütün veriyi `toPandas()` yapan hücre varsa kaldırın; `KURULUM.md` → "Sorun çıkarsa". |
| Defteri bıraktım ama bellek dolu / Spark yavaş | Tarayıcı sekmesini kapatmak Spark oturumunu kapatmaz: JupyterLab'de **Kernel → Shut Down All Kernels**. |
| Spark yazarken "Permission denied" / "Mkdirs failed" | `KURULUM.md` sorun tablosundaki `chmod` komutu. |
| http://localhost:8888 açılmıyor | 10–20 sn bekleyin; `docker compose ps`; `KURULUM.md`. |
| `kart_id` sayısı 43.018 değil | Görev A1-2 "Tuzaklar". |
| Satır sayısı 590.540 değil | CSV'yi `header=True` ile okuduğunuzu, zip'in tam açıldığını, hiçbir filtre/`dropna` olmadığını kontrol edin. |
| `olay_zamani` 3 saat kaymış görünüyor | Oturum saat dilimi UTC değil ya da pandas'a çevirirken yerel saate dönüştürülmüş; Spark'ta `date_format` ile kontrol edin. |
| Windows Gezgini'nde `egitim.parquet` bir klasör | Normal: Spark Parquet'i birden çok parça dosyası olan bir klasör olarak yazar. |
