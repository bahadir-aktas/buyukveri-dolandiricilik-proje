# Final rapor — "Altyapı" bölümü (taslak)

> **Birleştirme notu (basılmaz):** Taslak 3, 2026-12-14 (Taslak 2, 2026-12-11: basılı rapora göre düzenlendi; Taslak 3: nihai modelle ölçümler ve blok şema). Kaynak: `rapor_notlari/B1.md`; sayılar oradaki notlarla aynıdır. Ana metin yaklaşık 3–4 A4 sayfadır; ekler ayrıntı içindir ve sayfa sınırı çıkarsa kısaltılabilir ya da basılmayabilir. Bölüm, tablo ve şekil numaraları raporun genel numaralamasına göre değiştirilir. **[BEKLİYOR: …]** ekipten gelecek bir ölçüm ya da iş tamamlanınca doldurulacak yerdir; basımdan önce hiç [BEKLİYOR] kalmamalı. Kaynaklardaki bağlantılar 2026-12-11'de açılıp doğrulandı; basımdan önce yeniden bakılması önerilir.

---

## Altyapı

### 1. Amaç

Altyapının iki amacı vardır. Birincisi, dört kişilik ekibin farklı bilgisayarlarda (Windows ve Mac) aynı yazılım sürümleriyle çalışabilmesidir. İkincisi, canlı dolandırıcılık tespiti akışının tamamının (işlemlerin gelmesi, puanlanması, saklanması ve panoda gösterilmesi) tek bir dizüstü bilgisayarda çalışabilmesidir. Bu bölüm bu iki amaç için kurulan ortamı, servisleri, tasarım kararlarını ve kararları belirleyen ölçümleri anlatır. Veri hazırlama, model eğitimi ve canlı puanlama yöntemi ilgili bölümlerdedir.

### 2. Mimari

Canlı akışta işlemler şu yolu izler (Şekil 1):

1. **İşlem gönderici**, test dönemindeki işlemleri gerçek zaman aralıklarına orantılı olarak, hızlandırılmış biçimde gönderir. Böylece kayıtlı veri canlı bir işlem akışı gibi oynatılır.
2. **Apache Kafka**, gelen işlemleri sırayla tutan bir mesaj kuyruğudur. Aynı kartın işlemleri her zaman aynı bölüme ve sırasıyla yazılır.
3. **Spark Structured Streaming**, kuyruktaki işlemleri birkaç saniyelik küçük gruplar (mikro-yığınlar) halinde okur, kart davranışı özelliklerini hesaplar ve eğitilmiş modelle her işleme bir risk skoru verir.
4. Puanlanan işlemler iki yere yazılır: **Elasticsearch** (anlık arama ve pano için) ve **Apache Cassandra** (kalıcı kayıt ve bir kartın geçmiş işlemlerini sorgulamak için).
5. **Kibana panosu**, Elasticsearch'teki sonuçları birkaç saniyede bir güncelleyerek gösterir.

![Şekil 1](gorseller/blok_sema.png)

**Şekil 1.** Sistemin blok şeması: üstte bir kez yapılan model hazırlama, altta canlı akış. Kesikli oklar iki taraf arasındaki bağlantıyı gösterir.

> **Not (basılmaz):** Şekil `rapor_notlari/gorseller/blok_sema.png`'dir (1600×900, sunum slaytına da uyar); düzenlenebilir kaynağı `blok_sema.svg`. Siyah-beyaz baskıya göre çizildi (renk kullanılmadı). Sunumda aynı şema kullanılır.

Bütün servisler **Docker** konteynerlerinde çalışır. Konteyner, bir programı gerektirdiği her şeyle birlikte paketleyip her bilgisayarda aynı biçimde çalıştıran yalıtılmış bir ortamdır. Kullanılan bileşenler Tablo 1'dedir.

**Tablo 1.** Altyapı bileşenleri.

| Bileşen | Sürüm | Görevi | Bellek sınırı |
|---|---|---|---|
| Proje imajı (Spark, Python, JupyterLab) | Spark 3.5.10, Python 3.10 | Veri hazırlama, model eğitimi, canlı puanlama | 6 GB |
| Apache Kafka | 3.9.2 | İşlem kuyruğu | 1 GB |
| Elasticsearch | 8.19.26 | Puanlanmış işlemler, arama | 2 GB |
| Kibana | 8.19.26 | Canlı pano | 1,5 GB |
| Apache Cassandra | 5.0.9 | Kalıcı kayıt, kart geçmişi | 1,5 GB |

### 3. Tasarım kararları

**3.1 Herkes için tek ortam.** Bütün ekip aynı Docker imajını kullanır. Bir imaj, bir konteynerin içinde çalışacak işletim sistemini, programları ve paketleri tanımlayan hazır kalıptır. Bu yol, herkesin Spark'ı kendi bilgisayarına kurması yerine seçildi; çünkü Spark'ın bir sürümünde kaydedilen bir model başka bir sürümde açılamayabilir ve Python paketlerinin Spark 3.5 ile uyumu belirli sürümleri gerektirir. İmajdaki bütün paketlerin sürümü sabitlenmiştir ve imajın doğruluğu bir test betiğiyle sınanır. Bedeli, her bilgisayarda Docker kurulumu ve en az 12 GB bellek şartıdır.

**3.2 Servislerin birlikte açılması.** Bütün servisler tek bir yapılandırma dosyasında (Docker Compose) tanımlıdır. Model üzerinde çalışan ekip üyeleri yalnız Spark'ı açar; canlı akış için bütün servisler tek komutla, birbirini bekleyerek sırayla açılır (yaklaşık 73 saniye). Servisler yalnız yerel bilgisayardan erişilebilir olduğundan kimlik doğrulama bilerek kapalıdır.

**3.3 Kafka sürümü.** Kafka'nın daha yeni 4.x serisi yerine 3.9 serisinin son sürümü seçildi. Spark 3.5'in Kafka bağlantısı eski bir istemci sürümü kullanır; 4.x serisi bazı eski iletişim biçimlerini kaldırdığı için bu istemciyle uyumu ayrıca sınanmak zorunda kalınırdı. Seçilen sürüm Spark'ın ve göndericinin istemcileriyle 2.000 mesajlık bir denemede sorunsuz çalıştı.

**3.4 Elasticsearch'e yazım.** Elasticsearch'in Spark için resmi eklentisi Spark 3.5'i ancak 9.6 sürümüyle desteklemeye başlamıştır; projede kullanılan 8.19 serisinin eklentisi Spark 3.5'i desteklemez ve bu sürümde akış yazımı hata verir [1]. Bu nedenle her mikro-yığın tamamlandığında sonuçlar Elasticsearch'in resmi Python istemcisiyle toplu olarak (tek istekte çok kayıt) yazılır. Bu yol Spark sürümünden bağımsızdır. Elasticsearch'te sonuçların alanları önceden sabit bir şablonla tanımlıdır; tanımsız bir alan yazılmaya çalışılırsa hata hemen görülür.

**3.5 Cassandra ile kalıcı kayıt.** Elasticsearch anlık izleme için, Cassandra kalıcı kayıt için kullanılır. Cassandra tablosu kart kimliğine göre bölümlenmiştir ve her kartın işlemleri en yeniden eskiye sıralı tutulur. Böylece bir kartın geçmişi tek bir okuma işlemiyle, ek sıralama gerekmeden getirilir. Kayıt anahtarı işlem kimliğini de içerdiği için akış yeniden başlatıldığında aynı işlem iki kez kaydedilmez.

**3.6 Ara kaydın yeri.** Spark'ın canlı akışı, kaldığı yeri hatırlamak için her mikro-yığında çok sayıda küçük dosya yazar (ara kayıt). Windows'ta konteynere bağlanan klasörler bir paylaşım katmanından geçtiği için bu yazım yavaştır: ölçümde 2 saniyelik bir mikro-yığının işlenmesi 0,9–1,4 saniye sürdü. Ara kayıt Docker'ın kendi depolama alanına taşındığında süre 0,19–0,23 saniyeye indi (Ek A, Tablo A.1). Kod ve veri ise herkesin erişebildiği normal klasörde kaldı. Akış yeniden başlatıldığında kaldığı mikro-yığından devam eder.

**3.7 Panonun dosya olarak saklanması.** Kibana panosu elle kurulmaz; panonun bütün parçaları bir dosyada saklanır ve kurulum betiği bunu her bilgisayarda aynı şekilde yükler. Pano tek sayfadır: işlem ve alarm sayıları, alarm oranı, gecikme, skor dağılımı, modelin doğru ve yanlış alarmları, en çok alarm üreten kartlar ve son alarmlar (Şekil 2). Gerçek etiket (işlemin gerçekten dolandırıcılık olup olmadığı) yalnız panoda modelin başarısını göstermek için kullanılır; modele girdi olarak verilmez.

**Şekil 2.** Canlı pano.
[BEKLİYOR: asıl provadan pano ekran görüntüsü. Geçici olarak `altyapi/demo_yedek/01_pano_genel.png` kullanılabilir (14 Aralık, geliştirme bilgisayarı, nihai model, 6.000 işlem). Siyah-beyaz baskı denendi (gri tona çevrilerek): sayılar, tablolar ve çubuklar okunuyor, ama iki çizgili grafiklerde (işlem/alarm, gecikme p95/medyan) çizgiler ayırt edilemiyor; ya bu sayfa renkli basılır ya da şekil altına "üstteki çizgi işlem, alttaki alarm" gibi bir açıklama eklenir.]

### 4. İşlem gönderici

Gönderici, test dönemindeki 118.108 işlemi kayıt zamanlarına orantılı aralıklarla Kafka'ya gönderir. Hız bir çarpanla ayarlanır: varsayılan çarpan 1440'tır, yani verinin bir günü bir dakikada oynatılır. Modelin kullandığı özellikler kartın geçmiş işlemlerine dayandığı için, test işlemlerinden önce eğitim döneminin son 7 günü (18.655 işlem) "ısınma" olarak en yüksek hızda gönderilir; böylece canlı puanlama kart geçmişiyle başlar. Gönderici saniyede 6.000'den fazla mesaj üretebildiğinden akışta darboğaz oluşturmaz.

### 5. Ölçümler

Bütün ölçümler aynı geliştirme bilgisayarında yapıldı: 6 çekirdekli işlemci, 16 GB bellek, SSD, Windows 11; Docker'a 10 GB bellek ayrıldı.

**5.1 Bellek.** Bellek ihtiyacını belirlemek için bütün veriyle (590.540 işlem) hazırlık ve üç farklı modelle eğitim denendi (Tablo 2).

**Tablo 2.** Spark konteynerinin bellek sınırına göre model eğitimi.

| Konteyner sınırı | En yüksek kullanım | Sonuç |
|---|---|---|
| 5 GB | sınıra dayandı | Tamamlandı ama çok yavaş |
| 5 GB (Spark'a daha az bellek) | — | Eğitim bellek yetersizliğiyle durdu |
| 6 GB | 5,2 GiB | Sorunsuz |

Bu ölçüm ekip için asgari donanım şartını belirledi: 12 GB bellek ve Docker'a 10 GB. Bütün servisler ve canlı akış birlikte çalışırken (saniyede yaklaşık 170 işlem) sistemin toplam bellek kullanımı, pano açıkken en fazla yaklaşık 8 GiB oldu ve ayrılan belleğin içinde kaldı; gönderilen 10.000 işlemin tamamı puanlanıp iki depoya yazıldı (servis bazında değerler Ek A, Tablo A.2).

Bu ilk ölçüm canlı puanlama kodu ve nihai model hazır olmadan, aynı girdi ve çıktıya sahip bir deneme akışıyla yapılmıştı; ikisi tamamlanınca aynı yükle üç kez tekrarlandı. Nihai modelle (100 ağaçlı GBT) canlı akışı yürüten Spark konteyneri en fazla 3,5–4,2 GiB, sistemin tamamı en fazla 8,1–8,5 GiB bellek kullandı; sınırların içinde kalındı ve 10.000 işlemin tamamı Elasticsearch'e yazıldı. Aynı gün daha yavaş hızlarla yapılan gecikme ölçümlerinde de akış en fazla 4,5 GiB, sistemin tamamı en fazla 8,5 GiB kullandı. Aynı akış basit deneme modeliyle 2,8 GiB kullandığından artışın kaynağı daha büyük modeldir; bellek payı yaklaşık 1,2–1,6 GiB'a indiği için demo sırasında Spark'ta başka bir oturum açık tutulmaz.

**5.2 Demo hızı.** Sunum 10 dakika olduğu için akış hızlandırılarak gösterilir. Hız arttıkça her mikro-yığına düşen işlem sayısı ve dolayısıyla gecikme (işlemin gönderilmesiyle panoya düşmesi arasındaki süre) artar. Demo hızı için şart, işlemlerin %95'inin 5 saniye içinde işlenmesi (p95 ≤ 5 sn) ve akışın sürekli geride kalmamasıdır. Ön ölçüm Tablo 3'tedir.

**Tablo 3.** Gönderim hızına göre uçtan uca gecikme (deneme akışı ve deneme modeli, pano açık, her hızda 3.000 işlem).

| Hız çarpanı | Gecikme medyanı | Gecikme p95 | Şart |
|---|---|---|---|
| 1440 | 2,3 sn | 3,3 sn | Sağlanıyor |
| 2880 | 3,3 sn | 4,7 sn | p95 sağlanıyor; akış zaman zaman geride kalıyor |
| 5760 | 4,8 sn | 7,7 sn | Sağlanmıyor |
| 11520 | 7,7 sn | 9,7 sn | Sağlanmıyor |

Pano açıkken gecikme daha yüksek ölçüldü (aynı yükte medyan 6,8 sn'ye karşı 4,1 sn; tek ölçüm). Olası nedeni, panonun sorgularıyla sonuçların yazımının aynı Elasticsearch sunucusunu paylaşmasıdır; bu yüzden demo hızı pano açıkken ölçülerek seçilir. Bu ön ölçüm deneme modeliyle yapıldı; ölçüme göre uygun hız 1440–2000 aralığındaydı. Nihai modelle yapılan ölçüm ve demo hızı kararı "Canlı puanlama" bölümündedir (Bölüm 7.1).

Canlı puanlama kodu yazıldıktan sonra yapılan asıl gecikme ölçümü ve demo hızı kararı "Canlı puanlama" bölümündedir (Bölüm 7.1).

**5.3 Mac uyumu.** Demo bir Apple Silicon Mac'ten yapılacağı için imaj Windows'ta Mac'in işlemci mimarisi (arm64) için de öykünmeyle derlendi. Bütün paketler bu mimari için hazır sürümle kuruldu ve imaj testi ile altyapı testi bu imajda da başarılı oldu. Bu nedenle Mac'te paket uyumsuzluğu beklenmemektedir.

[BEKLİYOR: demo Mac'inde doğrudan deneme: derleme, testler, servislerin açılması ve bellek. Mac'teki gecikme ve seçilen demo hızı "Canlı puanlama" bölümü 7.1'de.]

### 6. Doğrulama

Altyapının her parçası otomatik testlerle sınanır: imaj testi (paket sürümleri, Spark'ın temel işlevleri, model kaydetme ve yükleme), altyapı testi (39 kontrol: Kafka, Elasticsearch, Cassandra, pano, kurulum ve sıfırlama betikleri) ve gönderici testi (23 kontrol: sıra, ısınma, hız, eksik değerler). Testler önce başarısız görülüp sonra düzeltilerek yazılmıştır. Her deneme ve demo öncesinde sistem bir sıfırlama betiğiyle aynı başlangıç durumuna getirilir; betik yarım kalmayı önlemek için önce bütün servislerin çalıştığını doğrular.

### 7. Demo

Canlı gösterim için adım adım bir senaryo yazıldı ve prova edildi. Servisler, akış ve pano önceden açılır; gönderici başlatılınca izleyici panoda işlem ve alarm sayılarının arttığını, gecikmeyi ve modelin yakaladığı dolandırıcılıkları canlı görür; sonra alarm veren bir kartın geçmişi Cassandra'dan tek sorguyla getirilir. Hedef süre yaklaşık 4 dakikadır. Deneme modeliyle yapılan ilk provada 12.000 işlemin tamamı iki depoya da yazıldı ve gecikmenin p95 değeri 3,7 saniye oldu.

[BEKLİYOR: demo bilgisayarında asıl kod, asıl model ve seçilen hızla yapılan prova: adım süreleri, işlem ve alarm sayıları, gecikme, karşılaşılan sorunlar.]

Canlı gösterim aksarsa kullanılmak üzere nihai modelle çalışan akıştan yedek ekran görüntüleri alındı: panonun tamamı, son alarmlar tablosu, modelin canlıdaki sonucu ve bir kartın Cassandra'daki geçmişi. Geliştirme bilgisayarındaki bu provada 6.000 işlemin tamamı iki depoya da yazıldı ve 528 alarm üretildi.

### 8. Sınırlar

- Bütün servisler tek bilgisayarda ve tek kopya olarak çalışır; yük arttığında ölçekleme ve bir servis çöktüğünde devam etme (yedeklilik) kapsam dışıdır.
- Kimlik doğrulama ve şifreleme kapalıdır; gerçek bir bankacılık sisteminde zorunludur.
- Canlı akış, kayıtlı verinin hızlandırılarak yeniden oynatılmasıdır; gerçek işlem trafiğinin düzensizliği sınanmamıştır.
- Ölçümlerin çoğu her durum için tek denemedir; özellikle pano açık ve kapalıyken ölçülen gecikme farkı kesin değildir.
- [BEKLİYOR: asıl akış ve Mac ölçümlerinden çıkacak ek sınırlar.]

### Kaynaklar

[1] Elastic, "elasticsearch-hadoop", 2210 numaralı kayıt "ES-hadoop is not compatible with spark 3.5.1" (9.6.0 sürümünde giderildi), https://github.com/elastic/elasticsearch-hadoop/issues/2210
[2] Docker belgeleri, "Volumes" (adlandırılmış depolama birimleri), https://docs.docker.com/engine/storage/volumes/
[3] Apache Spark 3.5, "Structured Streaming Programming Guide", https://spark.apache.org/docs/3.5.0/structured-streaming-programming-guide.html
[4] Apache Kafka belgeleri (KRaft kipi), https://kafka.apache.org/documentation/
> **Not (basılmaz, 2026-12-14):** Proje deposunun GitHub adresi şimdilik kaynaklara konmuyor; final rapor birleştirilirken yeniden düşünülecek. Konursa buraya "[5] Proje kaynak kodu ve kurulum belgesi: <adres>" satırı eklenir.

---

## Ek A. Ayrıntılı ölçümler

**Tablo A.1.** Proje klasörünün yerine göre işlem süreleri (590.540 satırlık işlem tablosu).

| İşlem | Windows klasörü | Linux (WSL) içi | Windows klasörü, ara kayıt Docker biriminde |
|---|---|---|---|
| CSV'den Parquet'e dönüştürme | 20,5–21,0 sn | 14,5 sn | — |
| 2.000 küçük dosya yazma, okuma, silme | ~12 sn | 0,2 sn | — |
| Canlı akış, 2 sn'lik mikro-yığının işlenme süresi | 0,94–1,37 sn | 0,19–0,21 sn | 0,19–0,23 sn |
| Model eğitme, kaydetme, yükleme | 9,2 sn | 4,6 sn | — |

**Tablo A.2.** Canlı akış sırasında en yüksek bellek kullanımı (GiB; saniyede ~145–170 işlem, 10.000 test işlemi). İlk iki sütun deneme akışıyla (10–11 Aralık), son sütun canlı puanlama kodu ve nihai modelle (14 Aralık, üç koşunun en düşük–en yüksek değeri).

| Servis | Deneme akışı, pano açılmadan | Deneme akışı, pano açık | Asıl akış, nihai model |
|---|---|---|---|
| Canlı akış (Spark) | 2,71 | 3,41 | 3,50–4,21 |
| Elasticsearch | 1,62 | 1,72 | 1,65 |
| Cassandra | 1,20 | 1,23 | 1,21–1,22 |
| Kibana | 0,99 | 1,06 | 0,80–0,83 |
| Kafka | 0,56 | 0,63 | 0,59–0,66 |
| Toplam (aynı anda) | 7,13 | 7,97 | 8,09–8,53 |

**Tablo A.3.** Gönderici ve Cassandra.

| Ölçüm | Sonuç |
|---|---|
| Gönderici, en yüksek hızda tam gönderim (136.763 mesaj) | ~22 sn (saniyede 6.000'den fazla), bellek ~0,7 GB |
| Gönderici, varsayılan hız | saniyede ~50 işlem; test döneminin tamamı ~42 dk |
| Cassandra, 100 işlemlik mikro-yığının yazılması | ortalama 0,16 sn, en fazla 0,28 sn |
| Uçtan uca 300 işlem | Cassandra ve Elasticsearch kayıtları birebir aynı; yeniden başlatmada kopya yok |

## Ek B. Kurulum özeti

1. **Şartlar:** Windows 11 (23H2 ve sonrası) ya da Windows 10 22H2 ve BIOS'ta sanallaştırma açık, ya da Mac (Apple Silicon veya Intel); en az 12 GB bellek (16 GB önerilir); en az 30 GB boş disk; Docker Desktop ve Docker'a 10 GB bellek.
2. **İmajın derlenmesi:** bir kez, yaklaşık 5 dakika, internet gerekir; ardından imaj testi çalıştırılır.
3. **Yalnız veri ve model çalışması:** tek komutla Spark ve JupyterLab açılır; tarayıcıdan kullanılır.
4. **Canlı akış ve demo:** tek komutla bütün servisler açılır; hazırlık betiği Kafka kuyruğunu, Elasticsearch şablonunu, Cassandra tablosunu ve Kibana panosunu kurar.
5. **Sıfırlama:** sıfırlama betiği kuyruktaki işlemleri, sonuçları ve ara kaydı siler; pano korunur.

Komutların tamamı proje deposundaki kurulum belgesindedir.

[BEKLİYOR: Mac denemesinden sonra Mac'e özgü bir adım çıkarsa buraya eklenecek.]
