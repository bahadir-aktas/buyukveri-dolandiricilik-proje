# Final rapor — "Canlı puanlama" bölümü (taslak)

> **Birleştirme notu (basılmaz):** Taslak 1, 2026-12-13: basılı rapora göre yazıldı. Bu metin bölüm için bir temeldir; final rapor birleştirilirken ekipçe düzenlenir, son hali farklı olabilir. biçimi "Altyapı" bölümü taslağıyla (`rapor_notlari/B1-rapor-taslagi.md`) aynıdır. Kaynak: `rapor_notlari/B2.md`; sayılar oradaki notlarla aynıdır. Ana metin yaklaşık 3–4 A4 sayfadır; ekler ayrıntı içindir ve sayfa sınırı çıkarsa kısaltılabilir ya da basılmayabilir. Bölüm, tablo ve şekil numaraları raporun genel numaralamasına göre değiştirilir. **[BEKLİYOR: …]** ekipten gelecek bir ölçüm ya da iş tamamlanınca doldurulacak yerdir; basımdan önce hiç [BEKLİYOR] kalmamalı. Gecikme ölçümü ve demo hızı kararı bu bölümdedir; "Altyapı" bölümü yalnız ön ölçümü verir ve buraya gönderme yapar. Kaynak [1] ve [2] "Altyapı" taslağında 2026-12-11'de doğrulandı; basımdan önce yeniden bakılması önerilir.

---

## Canlı puanlama

### 1. Amaç

Canlı puanlamanın amacı, bankaya gelen her işleme gelir gelmez bir dolandırıcılık risk skoru vermek ve skor eşiği aşarsa alarm üretmektir. Bir işlemin şüpheli olup olmadığı çoğu zaman yalnız o işleme değil, kartın yakın geçmişine bakılarak anlaşılır: kısa sürede çok sayıda işlem ya da kartın alışık olduğundan çok yüksek bir tutar gibi. Bu yüzden canlı akış her kartın son 7 günlük geçmişini kendisi tutar ve skoru, model ekibinin eğittiği modelle, eğitimde kullanılan özelliklerin aynısını hesaplayarak üretir. Bu bölüm akışın yapısını, işlemlerin okunmasını, kart geçmişinin tutulmasını, puanlamayı, sonuçların saklanmasını ve akışın hızını belirleyen ölçümleri anlatır. Servislerin kurulumu "Altyapı", özelliklerin ve modelin seçimi ilgili bölümlerdedir.

### 2. Akışın yapısı

Canlı akış, "Altyapı" bölümündeki blok şemada (Şekil 1) Spark'ın yaptığı işi oluşturur. Akış Spark Structured Streaming ile yazılmıştır [1]: Kafka kuyruğundaki işlemler her 2 saniyede bir küçük bir grup (mikro-yığın) halinde okunur. Her mikro-yığında sırasıyla şu adımlar yapılır:

1. **Okuma:** Kafka'daki mesajlar sütunlara ayrılır (Bölüm 3).
2. **Kart geçmişi:** Her işlem için kartın davranış özellikleri hesaplanır ve kart geçmişi güncellenir (Bölüm 4).
3. **Puanlama:** Model her işleme bir skor verir; skor eşiği aşarsa işlem alarm olarak işaretlenir (Bölüm 5).
4. **Yazma:** Puanlanan işlemler önce Elasticsearch'e (canlı pano için), sonra Cassandra'ya (kalıcı kayıt için) yazılır (Bölüm 6).

Akış, durduğu yeri hatırlamak için bir **ara kayıt** tutar: Kafka'da hangi mesaja kadar okunduğu ve her kartın geçmişi bu kayıtta saklanır. Akış durdurulup yeniden başlatıldığında kaldığı mikro-yığından devam eder; kart geçmişleri kaybolmaz.

### 3. Mesajların okunması

İşlem gönderici her işlemi Kafka'ya bir metin (JSON) mesajı olarak yazar. Canlı akış bu metni, veri hazırlama adımının ürettiği veri tanımından (hangi sütunun hangi türde olduğu) otomatik türetilen bir şemayla türlü sütunlara çevirir. Şema elle yazılmadığı için veri hazırlama ekibi bir sütun eklediğinde akışın kodu değişmeden çalışır.

Zaman alanları milisaniyeli ve UTC olarak, açık bir biçim tanımıyla okunur; Spark'ın varsayılan biçimine güvenilmez. Bu, gecikme ölçümünün (Bölüm 7) doğruluğu için gereklidir. Bozuk bir mesaj akışı durdurmaz: bozuk metin boş alanlı bir satıra dönüşür, işlem kimliği boş olan satırlar işaretlenir, sayılır ve puanlanmaz.

### 4. Kart davranış özellikleri

Model, işlemin kendi bilgilerinin (tutar, ürün türü, kart türü gibi) yanında kartın geçmişinden hesaplanan beş özelliği kullanır (Tablo 1). Bir kart, veri setindeki anonimleştirilmiş kart bilgileri ve fatura adresi bölgesinden oluşan bir kimlikle tanınır; bu kimlik veri hazırlama bölümünde tanımlanmıştır.

**Tablo 1.** Kart davranış özellikleri (yalnız aynı kartın bu işlemden önceki işlemlerinden hesaplanır).

| Özellik | Anlamı |
|---|---|
| Son 1 saatteki işlem sayısı | Kısa sürede çok işlem |
| Son 24 saatteki işlem sayısı | Günlük yoğunluk |
| Son 7 günün ortalama tutarı | Kartın alışık olduğu tutar |
| Tutarın 7 günlük ortalamaya oranı | Alışılmadık büyüklükte işlem |
| Son işlemden bu yana geçen süre | Arka arkaya işlemler |

Canlı akış her kartın son 7 günlük işlemlerini (zaman ve tutar) Spark'ın durumlu işleme arayüzüyle (`applyInPandasWithState`) kart başına saklar. Yeni işlem gelince 7 günden eski işlemler geçmişten atılır ve beş özellik kalan geçmişten hesaplanır. Bir kartın aynı mikro-yığına düşen işlemleri tek seferde, zaman sırasıyla hesaplanır; böylece aynı yığındaki işlemler de birbirini görür.

Gösterim başında, test işlemlerinden önce eğitim döneminin son 7 gününe ait işlemler "ısınma" olarak gönderilir. Isınma işlemleri kart geçmişini doldurur ama puanlanmaz ve hiçbir yere yazılmaz; böylece ilk test işlemleri de kart geçmişiyle puanlanır.

Özelliklerin hesap kodu model ekibiyle ortaktır: eğitimde ve canlı akışta aynı fonksiyon kullanılır. Bu, iki tarafın aynı işleme aynı değeri vermesinin ön şartıdır (Bölüm 7.2).

### 5. Puanlama

Canlı akış, model ekibinin kaydettiği Spark ML modelini ve modeli tanımlayan bilgi dosyasını birlikte yükler. Bilgi dosyasında modelin sürümü, eğitildiği veri şemasının sürümü, özellik hesabının sürümü ve alarm eşiği bulunur. Akış başlamadan önce şema ve özellik sürümleri canlı taraftakilerle karşılaştırılır; uyuşmazsa akış hiç başlamaz. Böylece model yanlış özelliklerle sessizce puanlama yapamaz.

Model, akışın kendisine değil her mikro-yığının normal (durağan) tablosuna uygulanır (Spark'ın `foreachBatch` yöntemi). Skor, modelin işlemin dolandırıcılık olma olasılığı için verdiği değerdir; skor eşiğe eşit ya da büyükse işlem alarm olur. Eşik koda yazılmaz, bilgi dosyasından okunur. İşlemin gerçek etiketi (dolandırıcılık olup olmadığı) modele girmez; yalnız panoda modelin doğru ve yanlış alarmlarını göstermek için ayrı bir alanda saklanır.

Model ekibinin ilk modeli gelmeden akışı uçtan uca sınamak için eğitim döneminin son 50.000 işlemiyle basit bir lojistik regresyon modeli (deneme modeli) eğitildi. Bu model asıl modelle aynı kurallara uyar (bütün ön işlemler modelin içindedir, eğitimde görülmemiş bir kategori hata vermez, eşik bilgi dosyasındadır), ama başarısı ölçülmemiştir; yalnız akışın çalıştığını göstermek içindir. Bu bölümdeki ölçümler deneme modeliyle yapıldı.

Model ekibinin nihai modeli (v1: ağırlıklı GBT, 124 girdi, alarm eşiği 0,566) geldikten sonra akış onunla çalıştırıldı ve uçtan uca test bu modelle de başarılı oldu. Akış kullanacağı modelin klasörünü bir ortam değişkeninden okur; demo v1 ile yapılır.

### 6. Sonuçların saklanması

Her puanlanmış mikro-yığın iki yere yazılır:

- **Elasticsearch:** Panonun okuduğu yerdir. Yazım, Spark eklentisi yerine Elasticsearch'in resmi Python istemcisiyle toplu olarak yapılır; projede kullanılan Elasticsearch sürümünün Spark eklentisi Spark 3.5'i desteklemez [2]. Sonuçların alanları önceden sabit bir şablonla tanımlıdır; tanımsız bir alan yazılamaz ve toplu yazımdaki tek bir hata bile akışı durdurur, hatalar sessizce kaybolmaz.
- **Cassandra:** Kalıcı kayıttır. Tablo kart kimliğine göre bölümlenmiştir ve her kartın işlemleri en yeniden eskiye sıralıdır; alarm veren bir kartın geçmişi tek sorguyla getirilir.

**Kopya oluşmaması.** Akış yeniden başlatıldığında son mikro-yığın yeniden işlenebilir. Elasticsearch'te kaydın kimliği, Cassandra'da kayıt anahtarı işlem kimliğine bağlı olduğu için aynı işlem ikinci kez yazılırsa eski kaydın üzerine yazılır; kopya oluşmaz. Uçtan uca testte akış durdurulup aynı ara kayıttan yeniden başlatıldı ve iki depoda da kopya görülmedi.

**İki deponun tutarlılığı.** İşlenme anı her mikro-yığında bir kez alınır ve iki depoya aynı değerle yazılır; gecikme de iki tarafta aynı formülle hesaplanır. Böylece aynı işlem için iki depodaki kayıt birebir aynıdır.

### 7. Ölçümler

**7.1 Gecikme ve demo hızı.** Gecikme, işlemin göndericiden çıktığı an ile canlı akışın kaydı yazmaya hazırladığı an arasındaki süredir ve her kayıtta saklanır. Sunum 10 dakika olduğu için akış hızlandırılarak gösterilir; hız arttıkça her mikro-yığına düşen işlem sayısı ve dolayısıyla gecikme artar. Demo hızı için şart, işlemlerin %95'inin 5 saniye içinde işlenmesi (p95 ≤ 5 sn) ve Spark'ın gelen işlemlere yetişemediğini bildiren uyarının ("falling behind") başlangıçtaki ilk iki yığından sonra görülmemesidir.

Ölçüm, bütün servisler açık ve pano tarayıcıda açıkken, dört hızda 3.000'er işlemle yapıldı (Tablo 2; ayrıntı Ek A).

**Tablo 2.** Gönderim hızına göre gecikme (Windows geliştirme bilgisayarı, deneme modeli, pano açık, her hızda 3.000 işlem).

| Hız çarpanı | Gecikme medyanı | Gecikme p95 | p95 şartı |
|---|---|---|---|
| 1440 (bir gün bir dakikada) | 2,8 sn | 3,8 sn | Sağlanıyor |
| 2880 | 4,3 sn | 6,2 sn | Sağlanmıyor |
| 5760 | 8,4 sn | 11,6 sn | Sağlanmıyor |
| 11520 | 9,5 sn | 13,4 sn | Sağlanmıyor |

Bu bilgisayarda p95 şartını yalnız 1440 hızı sağladı. "Falling behind" şartı ise hiçbir hızda tam sağlanmadı (1440'ta 13 uyarı; Ek A); bunun nedeni bulunamadı. Gecikme bilgisayara bağlı olduğu için demo hızı, demonun yapılacağı Mac'te aynı yöntemle yapılan tek bir ölçümle kesinleşir.

Tablo 2 basit deneme modeliyle ölçüldü. Nihai model (100 ağaçlı GBT) daha ağır olduğundan ölçüm onunla aynı yöntemle tekrarlandı; bu kez her hız birden çok kez ölçüldü (Tablo 3).

**Tablo 3.** Nihai modelle gecikme (aynı bilgisayar, pano açık, her koşuda 3.000 işlem; 14 Aralık).

| Hız çarpanı | Koşu | Gecikme medyanı | Gecikme p95 | p95 şartı |
|---|---|---|---|---|
| 720 | 2 | 2,7–2,8 sn | 3,8–4,1 sn | İki koşuda da sağlanıyor |
| 1440 | 2 | 3,3–4,1 sn | 4,7–7,2 sn | Bir koşuda sağlanıyor, birinde sağlanmıyor |
| 2000 | 1 | 3,8 sn | 5,5 sn | Sağlanmıyor |

Nihai modelle bu bilgisayarda şartı güvenle sağlayan hız 720'dir; 1440 sınırdadır ve koşudan koşuya değişmektedir. Mac'te önce 1440 iki kez ölçülür, ikisinde de şart sağlanmazsa 720 ölçülür.

[BEKLİYOR: Mac'teki ölçüm (gecikme medyanı, p95, uyarı sayısı, bellek) ve seçilen demo hızı.]

**Mikro-yığında yalnız gerekli alanlar.** İlk ölçümde 1440 hızında p95 4,7 saniye çıktı. İnceleme, her mikro-yığının iki depoya yazılmadan önce yüzden fazla sütunla (bütün veri sütunları ve modelin ara hesapları) birlikte belleğe alındığını gösterdi; oysa yazılan yalnız 21 alandır. Puanlamadan hemen sonra yalnız yazılacak alanlar seçilerek her yığındaki iş azaltıldı; p95 4,7 saniyeden 3,8 saniyeye, uyarı sayısı 19'dan 13'e indi.

**7.2 Eğitim ile canlı akışın tutarlılığı.** Canlı akışın aynı işleme eğitimdekiyle aynı özellikleri ve aynı skoru verdiği, test döneminin ilk 1.000 işlemi üzerinde gösterilir. Model ekibinin toplu hesabı ile canlı akışın Elasticsearch'e yazdığı değerler işlem işlem eşlenir: sayım özellikleri birebir, ondalıklı özellikler ve skor milyonda bir duyarlılıkla aynı olmalıdır. Karşılaştırma kodu yazıldı ve testlerle sınandı; ölçüm, model ekibinin özellik kodu ve modeli tamamlanınca yapılacaktır.

[BEKLİYOR: tutarlılık ölçümünün sonucu: karşılaştırılan işlem sayısı, uyuşmayan satır sayısı ve (varsa) uyuşmazlığın nedeni.]

### 8. Doğrulama

Canlı akışın her parçası, kod yazılmadan önce hazırlanmış otomatik testlerle sınanır (Tablo 4). Testler parçaları ayrı ayrı, son test ise bütün akışı uçtan uca sınar. Bütün testler Windows geliştirme bilgisayarında başarılı oldu; ilk üç parça (okuma, kart özellikleri, puanlama) ayrıca demo Mac'inde yazılıp sınandı. Mac'te kurulum sırasında iki ders çıktı: testler yalnız projenin kendi imajıyla çalıştırılmalıdır (başka bir Spark imajında paket eksikliği görüldü) ve Docker'a ayrılan bellek Mac'in varsayılanı olan 8 GB'tan 10 GB'a çıkarılmalıdır.

**Tablo 4.** Canlı puanlama testleri.

| Parça | Neyi sınar | Sonuç |
|---|---|---|
| Okuma | Şema, UTC zaman ve milisaniye, bozuk mesajın işaretlenmesi | 13/13 kontrol |
| Kart özellikleri | Canlı hesabın toplu hesapla aynı olması (180 işlem, 5 mikro-yığın), yeniden başlatmada geçmişin korunması | Başarılı |
| Puanlama | Model ve bilgi dosyasının yüklenmesi, sürüm kontrolü, eşik, gerçek etiketin modele girmemesi | 11/11 kontrol |
| Elasticsearch'e yazma | Alanlar, tarih biçimi, gecikme, boş değerler, yeniden yazmada kopya olmaması, tanımsız alanın reddedilmesi | 15/15 kontrol |
| Cassandra'ya yazma | Sütunlar ve türler, Elasticsearch ile aynı değerler, yeniden yazmada kopya olmaması | 11/11 kontrol |
| Uçtan uca akış | 300 test işleminin iki depoya aynı değerlerle yazılması, ısınmanın yazılmaması, yeniden başlatmada kopya olmaması | 16/16 kontrol |
| Ölçüm araçları | Tutarlılık karşılaştırması ve gecikme özeti | Başarılı |

[BEKLİYOR: bütün testlerin demo Mac'inde çalıştırılması; asıl modelle uçtan uca testin tekrarı.]

### 9. Sınırlar

- Ölçümler deneme modeliyle yapıldı; asıl model daha büyükse puanlama süresi ve gecikme değişebilir.
- Windows'ta "falling behind" uyarısının nedeni bulunamadı; demo hızı kararı Mac ölçümüne bırakıldı.
- Kart geçmişi yalnız son 7 günü tutar; daha uzun dönemli davranış (ör. aylık alışkanlık) özelliklere girmez.
- Akış tek bilgisayarda çalışır; çok sayıda kartla bellekteki kart geçmişinin büyümesi ve akışın birden çok makineye dağıtılması sınanmadı.
- Her hız için tek ölçüm yapıldı; tekrarlarda değerler bir miktar değişebilir.
- [BEKLİYOR: asıl model ve Mac ölçümlerinden çıkacak ek sınırlar.]

### Kaynaklar

[1] Apache Spark 3.5, "Structured Streaming Programming Guide", https://spark.apache.org/docs/3.5.0/structured-streaming-programming-guide.html
[2] Elastic, "elasticsearch-hadoop", 2210 numaralı kayıt "ES-hadoop is not compatible with spark 3.5.1" (9.6.0 sürümünde giderildi), https://github.com/elastic/elasticsearch-hadoop/issues/2210

---

## Ek A. Ayrıntılı gecikme ölçümü

Düzen: Windows 11, 6 çekirdekli işlemci, 16 GB bellek, Docker'a 10 GB; bütün servisler açık; deneme modeli; pano tarayıcıda açık ve önde. Her hızda sistem sıfırlandı, akış başlatıldı, ısınma işlemlerinden sonra 60 saniye beklenip 3.000 test işlemi gönderildi. "Falling behind" uyarıları akış günlüğünden, test işlemleri başladıktan sonra ve ilk iki mikro-yığın dışarıda bırakılarak sayıldı.

**Tablo A.1.** Gönderim hızına göre gecikme (alanlar seçildikten sonra).

| Hız çarpanı | Kayıt | Medyan | p95 | En büyük | "Falling behind" uyarısı | 3.000 işlemin gönderimi |
|---|---|---|---|---|---|---|
| 1440 | 3.000 | 2,8 sn | 3,8 sn | 4,8 sn | 13 | 61 sn |
| 2880 | 3.000 | 4,3 sn | 6,2 sn | 6,8 sn | 5 | 31 sn |
| 5760 | 3.000 | 8,4 sn | 11,6 sn | 12,1 sn | 3 | 16 sn |
| 11520 | 3.000 | 9,5 sn | 13,4 sn | 13,6 sn | 1 | 9 sn |

Uyarı sayısı hız arttıkça azalmaktadır; tahminen yüksek hızda gönderim kısa sürdüğü için daha az mikro-yığın oluşur. "Altyapı" bölümündeki ön ölçüm (1440'ta p95 3,3 sn) canlı puanlama kodu yazılmadan önce bir deneme akışıyla yapılmıştı; aradaki fark tam açıklanamadı.

[BEKLİYOR: Mac ölçümünün satırı bu tabloya ya da ayrı bir tabloya eklenecek.]
