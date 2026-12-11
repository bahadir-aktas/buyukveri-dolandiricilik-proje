# Başlarken: adım adım

Bu sayfa projeye ilk kez katılan herkes içindir. Sırayla izleyin; her adımın sonunda ne görmeniz gerektiği yazılı. Bilmediğiniz bir kelime çıkarsa sayfanın sonundaki **Küçük sözlük**'e bakın.

**Başlamadan önce ekipten şunları almış olmalısınız:**
- **Rolünüz:** A1, A2, B1 ya da B2 (adım 4'teki tabloda ne iş olduğu yazıyor).
- **İki zip dosyası:** `train_transaction.csv.zip` ve `train_identity.csv.zip` (veri; depoda yoktur).
- **Ekip grubu:** ekibin ortak mesajlaşma grubu. Sorular, duyurular ve teslimler orada.

**İlk gün yapın:** GitHub hesabınız yoksa açın (ücretsiz), kullanıcı adınızı ekip grubuna yazın. Teslim için hesap gerekir (adım 11); ilk teslim beklediğinizden erken gelebilir. Depoya davet gelirse e-postadaki daveti kabul edin; davet gelmese de teslim yapabilirsiniz (adım 11).

---

## 1. Depoyu açın

https://github.com/bahadir-aktas/buyukveri-dolandiricilik-proje

## 2. Depoyu indirin ve proje klasörünüzü oluşturun

1. Sayfadaki yeşil **Code** düğmesi → **Download ZIP**. (Git biliyorsanız ya da öğrenmek isterseniz: `git clone https://github.com/bahadir-aktas/buyukveri-dolandiricilik-proje.git`. Zorunlu değil ama önerilir: güncellemeler tek komutla gelir, adım 12.)
2. Zip'i açın. İçinden `buyukveri-dolandiricilik-proje-main` adlı bir klasör çıkar. **İçinde `README.md` olan klasör** sizin **proje klasörünüzdür** (bazen bir klasörün içinde aynı adlı ikinci bir klasör olur; içteki doğrudur).
3. Bu klasörü şu yere taşıyıp adını değiştirin:
   - Windows: `C:\proje\dolandiricilik`
   - Mac: `~/proje/dolandiricilik` (Ana klasörünüzde `proje` klasörü)

   Yolda **Türkçe karakter, boşluk ve OneDrive/iCloud/Drive klasörü olmamalı** (örn. `C:\Users\Çağrı\OneDrive\Masaüstü\...` olmaz). Neden: Docker bu yollarda sorun çıkarır.

**Komutları nerede çalıştıracaksınız?** Bu sayfadaki komutlar terminale yazılır:
- Windows: Başlat menüsünde **PowerShell** yazıp açın, sonra `cd C:\proje\dolandiricilik`
- Mac: **Terminal**'i açın, sonra `cd ~/proje/dolandiricilik`

"Proje klasöründe çalıştırın" denince bu klasör, "`altyapi/` klasöründe" denince ayrıca `cd altyapi` yazılır.

## 3. `README.md`'yi okuyun

Projenin ne yaptığını ve hangi klasörün hangi role ait olduğunu anlatır (2 dakika).

## 4. Rolünüzün paketini bulun

| Rol | Ne iş yapar | Paketiniz |
|---|---|---|
| A1 | Ham veriyi temizler, böler, temiz veri dosyalarını üretir | `paketler/A1-veri.md` |
| A2 | Davranış özelliklerini hesaplar, modeli eğitir ve değerlendirir | `paketler/A2-model.md` |
| B1 | Docker, Kafka, Elasticsearch, Kibana, Cassandra altyapısı ve demo | `paketler/B1-altyapi.md` |
| B2 | Canlı akışta işlemleri puanlar | `paketler/B2-canli-puanlama.md` |

Paketinizin **1. bölümünü** ("Rol bir bakışta") okuyun; en üstteki **"Bu rolde ne yapacaksınız"** paragrafı işinizi sade dille anlatır. Ardından tablo: ne yaparsınız, neyi yapmazsınız, kimi beklersiniz. **0. bölümü şimdilik atlayın**; adım 7'de döneceğiz.

## 5. Ham veriyi yerine koyun

1. Proje klasörünüzde `veri` klasörü, onun içinde `ham` klasörü oluşturun (yoksa).
2. İki zip'i **açmadan ve adlarını değiştirmeden** `veri/ham/` içine koyun. (Açma işini ileride kod yapar; elle açmayın.) **Mac:** Safari indirdiği zip'i kendiliğinden açabilir; klasörde `.zip` yerine `.csv` görürseniz dosyayı yeniden alın (Safari → Ayarlar → Genel → "İndirdikten sonra güvenli dosyaları aç" seçimini kaldırın).
3. Doğru dosyayı aldığınızı kontrol edin. Proje klasöründe çalıştırın:
   - Windows: `Get-FileHash veri\ham\*.zip -Algorithm SHA256 | Format-List` (kod tam görünsün diye)
   - Mac: `shasum -a 256 veri/ham/*.zip`

   Çıkan kodlar şunlarla aynı olmalı (büyük/küçük harf farkı önemli değil):
   ```
   train_transaction.csv.zip  d426943b810094085d572023df5e7d52e57d67f6e40d087bd88a3ebeae0b6c4a
   train_identity.csv.zip     b016d986538f4ce34b006e734d172bbf4ed987e984db66fa65d1618b86f40ff0
   ```
   Farklıysa dosya bozuk ya da yanlış: ekip grubuna yazın.

## 6. Docker'ı kurun ve JupyterLab'i açın

`altyapi/KURULUM.md`'yi izleyin:
- **A1, A2:** Adım 1–5.
- **B1, B2:** Adım 1–6.

Bu sırada: Docker Desktop kurulur, belleği ayarlanır, proje imajı derlenir (bir kez, ~5 dk, internet gerekir) ve test edilir. Testin son satırı `SONUÇ: BAŞARILI` olmalı; değilse durun ve ekip grubuna yazın.

Sonunda `altyapi/` klasöründe A tarafı `docker compose up -d` (KURULUM Adım 5), B tarafı `docker compose --profile canli up -d --wait` (KURULUM Adım 6; JupyterLab'i de açar) çalıştırır. Sonra tarayıcınızı açıp adres çubuğuna **http://localhost:8888** yazın: **JupyterLab** açılır (kendiliğinden açılmaz). Kodları burada çalıştıracaksınız; bu sayfayı açık tutun. (**B2:** kodunuzu defter yerine `akis/` içindeki `.py` dosyalarına yazarsınız: JupyterLab'de dosyaya çift tıklayınca düzenleyici açılır. Testleri terminalden çalıştırırsınız; paketiniz gösterir.)

## 7. ChatGPT Projesini kurun

Şimdi paketinizin **0. bölümüne** dönün. Kısaca:
1. ChatGPT'de yeni bir **Proje** açın.
2. Paketinizin 0. bölümünde sayılan dosyaları Projeye yükleyin (bilgisayarınızdaki proje klasöründen).
3. Paketteki talimat metnini Projenin **Talimatlar** (Instructions) alanına aynen yapıştırın. Metin, paketin 0. bölümünde iki satır ` ``` ` işaretinin arasındadır (GitHub'da gri kutu içinde görünür); işaretleri almadan, aradaki metnin tamamını kopyalayın. Bu metin ChatGPT'ye projeyi ve kuralları anlatır; Projedeki her sohbette kendiliğinden geçerlidir.

## 8. Görevleri sırayla yapın

**Görev nedir?** Rolünüzün işi, paketinizde **görev** denen parçalara bölünmüştür (A1-0, A1-1, … gibi). Her görev kendi başına bitirilebilen, genellikle tek oturumluk bir iştir ve çoğunlukla şu bölümlerden oluşur:

| Bölüm | İçinde ne var |
|---|---|
| **Kısaca** | Bu görevde ne yaptığınız ve neden, sade dille (önce bunu okuyun) |
| **Amaç** | Bu görevde neyi bitireceğiniz (tek cümle) |
| **İlgili** | `ANLASMALAR.md`'nin hangi bölümüne uyulacağı |
| **Yapılacaklar** | Numaralı adımlar |
| **Kontrol / bitti şartı** | Çıkması gereken değerler (örn. "eğitim 472.432 satır") ya da geçmesi gereken test. Bunlar tutmadan görev bitmez. |
| **Tuzaklar** | Bu görevde sık yapılan hatalar |

**Bir görev nasıl yapılır (örnek: A1'in ilk görevi):**

Not: Her rolün ilk görevi (`…-0`, kurulum) bu sayfanın 2, 5 ve 6. adımlarını içerir; onları zaten yaptınız. ChatGPT'ye "BASLARKEN'deki kurulumu yaptım" deyin; isterse SHA ve imaj testi çıktısını yeniden alıp yapıştırın. Yeni olan yalnızca görevin kalan adımlarıdır (örn. A1-0'da klasörleri ve defteri oluşturmak).

1. ChatGPT'de 7. adımda kurduğunuz **Projeyi** açın ve Projenin içinde bir sohbet başlatın.
2. Sohbete yalnızca görevin adını yazıp gönderin: `Görev A1-0`
3. ChatGPT, Projeye yüklediğiniz paketten bu görevi bulur; görevin ne olduğunu birkaç satırda anlatır ve size **ilk adımı** verir (örn. "şu komutu çalıştırın" ya da "şu kodu JupyterLab'de bir hücreye yapıştırıp çalıştırın").
4. Söyleneni yapın. Ekranda ne çıktıysa (sonuç, sayı ya da hata mesajı) **olduğu gibi kopyalayıp** ChatGPT'ye yapıştırın. Kendiniz yorumlamayın, "çalıştı" demekle yetinmeyin: ChatGPT sonucu görmeden kontrol edemez.
5. ChatGPT sonucu paketteki beklenen değerlerle karşılaştırır: doğruysa sonraki adımı verir, yanlışsa birlikte düzeltirsiniz. 3 ve 4'ü görev bitene kadar tekrarlayın.
6. Görev, paketteki **"Kontrol / bitti şartı"** tablosundaki değerler sizde de aynı çıkınca biter. Örnek: A1-1'de satır sayısı 590.540 çıkmalı; 590.539 çıkarsa görev bitmemiştir.
7. Görev bitince ChatGPT iki kısa metin yazar:
   - **Teslim notu:** bu görevde ne yaptığınızın özeti. Proje klasörünüzde `teslim_notlari.txt` adlı bir dosyaya ekleyin (bu dosya depoya yüklenmez); teslim ederken (adım 11) gerekir.
   - **Rapor notu:** hocaya verilecek final rapora girecek teknik paragraf. Proje klasörünüzde `rapor_notlari/` klasöründeki **kendi rolünüzün dosyasının** (örn. `rapor_notlari/A1.md`) sonuna yapıştırın. Dosya yoksa JupyterLab'de oluşturun: sol paneldeki `rapor_notlari` klasörüne girin → **File → New → Text File** → adını `A1.md` yapın. (Not Defteri kullanırsanız "Kayıt türü: Tüm Dosyalar" seçin; yoksa `A1.md.txt` olur.)
8. Sonraki görev için aynı sohbette `Görev A1-1` yazmanız yeterli.

**Sohbet uzarsa: DURUM ÖZETİ.** ChatGPT bir sohbette ancak belli miktarda yazıyı aklında tutar; sohbet uzadıkça en eski mesajları sessizce unutur ve bunu size söylemez. Şunlardan birini görürseniz zamanı gelmiştir: daha önce verdiğiniz bir bilgiyi yeniden soruyor, dosya ya da sütun adlarını karıştırıyor, az önceki koduyla çelişen kod yazıyor, yanıtlar belirgin yavaşladı.
1. Sohbete `DURUM ÖZETİ` yazın. ChatGPT nerede kaldığınızı (görev, adım, verilen kararlar, tutan kontroller, dosyalar, sıradaki iş) kısa bir metinde toplar.
2. Projenizde **yeni bir sohbet** açın, bu metni yapıştırın ve `buradan devam` yazın. Kod kaybolmaz: kodunuz defterde, belgeler Projede durur.
3. Bir görev yeni bitmişse özet yerine o görevin teslim notunu yapıştırmanız yeterli.

İpucu: kod yazılan işlerde ChatGPT'nin **Thinking** (düşünen) modelini seçerseniz sohbet çok daha uzun süre unutmadan devam eder; daha yavaş yanıt verir.

## 9. Kim kimi bekler

**İlk gün yalnızca kendi satırınıza ve "Beklerken ne yapılır" listesine bakın**; tablonun geri kalanı ilerleyen günler için.

Herkes ilk gün başlar. Ama bazı görevler başka bir rolün çıktısına ihtiyaç duyar:

| Kim teslim eder | Ne teslim eder | Hangi görevde | Kim bekler | Onların hangi görevi |
|---|---|---|---|---|
| A1 | Defter (o ana kadarki hali) + `veri/temiz/sema.json` + `sutun_sozlugu.md` — **erken teslim** | A1-5 | A2 ve B2 | A2: A2-3 ve sonrası · B2: B2-3 adım 4, B2-5, B2-7 |
| A1 | Defterin son hali, grafikler | A1-7 | Herkes | Son çalıştırmalar, rapor |
| A2 | `ortak/ozellikler.py` | A2-2 | B2 | B2-6 (o zamana kadar kendi geçici sürümüyle çalışır) |
| A2 | `modeller/v0/` (deneme amaçlı ilk model) | A2-3 | B2 | B2-5, B2-6 |
| A2 | `modeller/v1/` (asıl model) | A2-7 | B2, demo | B2-6 son ölçüm, demo |
| B2 | Elasticsearch'e yazılan kayıtlar | B2-5 | B1 | Mac'te akışla ölçüm (B1-5), demo provası (B1-8) |
| B2 | Gecikme ölçümü (`akis/sonuclar/gecikme.csv`) | B2-7 | B1 | Demo hızının seçimi |

**Beklerken ne yapılır:**
- **A1:** kimseyi beklemez. **Önce A1-5'e kadar gidip erken teslimi yapın: bu gecikirse ekibin bütün gerçek veri işleri gecikir.** A1-4'te (sütun seçimi) takılırsanız önerilen listeyle devam edin; iyileştirme sonra yapılabilir.
- **A2:** A2-0, A2-1 (ham veriyle), A2-2.
- **B2:** B2-0, B2-1, B2-2, B2-3'ün testi, B2-4 (testler kendi küçük örnek verisini üretir).
- **B1:** altyapı ve Kibana panosu hazır; Mac doğrulamasının ilk yarısı (B1-5) hemen yapılabilir. Demo hızı (B1-6) B2'nin gecikme ölçümünü, demo provası (B1-8) B2'nin akışını ve A2'nin asıl modelini bekler.

**Erken teslim nasıl yapılır (A1):** adım 11'deki yolla. Defter `veri_hazirlama/`, `sema.json` ve `sutun_sozlugu.md` `veri/temiz/` klasörüne yüklenir; sonra ekip grubunda duyurulur.

**A1 dışındakiler temiz veriyi nasıl alır?** Temiz veri depoya konmaz; varsayılan olarak herkes kendisi üretir:
1. A1'in erken teslimi depoda birleştirilip ekip grubunda duyurulunca depodan güncel dosyaları alın (adım 12). Duyurudan önce depoda yoktur.
2. JupyterLab'de `veri_hazirlama/a1_veri_hazirlama.ipynb` defterini açın → menüden **Run → Run All Cells** (bütün hücreleri sırayla çalıştırır).
3. Bitince proje klasörünüzde `veri/temiz/` oluşur. Bunun için yalnızca `veri/ham/`'daki iki zip gerekir.

A1 temiz veriyi zip'leyip elden de paylaşabilir (zorunlu değil). Öyle alırsanız zip'i proje klasörünüzde `veri/` içine açın (`veri/temiz/egitim.parquet/` … oluşmalı). Doğru geldiğini görmek için ChatGPT'ye "temiz veriyi sema.json ile doğrula" deyin.

## 10. Takılırsanız

- Aynı hata 3 denemede çözülmezse ChatGPT bir **TAKILDIM raporu** üretir (üretmezse "TAKILDIM raporu yaz" deyin); onu ekip grubuna gönderin.
- Belgelerde bir şey eksik ya da çelişkili görünürse uydurmayın, ekip grubunda sorun. Çelişkide `ANLASMALAR.md` geçerlidir.

## 11. Teslim

Neyi teslim edeceğiniz paketinizin "Teslim listesi" bölümünde yazılıdır.

**GitHub'a yükleme izni:** GitHub hesabınızla giriş yapmış olmanız yeterli. Depoya davetli değilseniz de aşağıdaki web yolu çalışır: GitHub "bu projede yazma izniniz yok" diye bir not gösterir, dosyalarınızı kendi hesabınızda deponun bir kopyasına (**fork**) koyar ve oradan bizim depoya pull request açar. Bu normaldir; aşağıdaki adımları aynen izleyin, son düğmenin adı **Propose changes** olur.

**GitHub kullanmanızı öneriyoruz:** teslim ve güncellemeler tek yerden olur, kim neyi ne zaman gönderdi görünür.

**Git kullanmıyorsanız (web'den yükleme):**
1. GitHub'da depo sayfasında dosyanın gideceği klasöre girin (örn. `veri_hazirlama`). Klasör GitHub'da henüz yoksa (örn. `veri/temiz/`): metin dosyaları (`sema.json`, `sutun_sozlugu.md`) için depo ana sayfasında **Add file → Create new file** → ad kutusuna klasör yoluyla birlikte yazın (örn. `veri/temiz/sema.json`; `/` yazınca klasör oluşur) → dosyanın içeriğini yapıştırın → aşağıdaki 3. adımla devam edin.
2. **Add file → Upload files** → dosyaları sürükleyin (dosya başına en fazla 25 MB).
3. Altta **"Create a new branch for this commit and start a pull request"** seçeneğini seçin → **Propose changes** → **Create pull request**. (Depoya davetli değilseniz bu seçenek görünmez; doğrudan **Propose changes** → **Create pull request**.)
4. Görevlerin teslim notlarını (`teslim_notlari.txt`) pull request'in açıklama kutusuna yapıştırın; ekip grubuna da haber verin. Depo sorumlusu kontrol edip birleştirir ve ekip grubunda duyurur; diğerleri dosyaları bu duyurudan sonra alır.

**Git kullanıyorsanız:** kendi dalınızda (branch) çalışın, birleştirme isteği (pull request) açın. Depoya davetli değilseniz dalınızı doğrudan bu depoya gönderemezsiniz (`git push` yetki hatası verir): önce depo sayfasında sağ üstteki **Fork** düğmesiyle kendi hesabınızda bir kopya açın, dalınızı o kopyaya gönderin; GitHub kopyanızın sayfasında **Compare & pull request** düğmesini gösterir, pull request'i oradan bu depoya açın. Davetinizi kabul ettiyseniz fork gerekmez, dalınızı doğrudan bu depoya gönderirsiniz.

Veri dosyaları (`veri/` altındakiler; `sema.json` ve `sutun_sozlugu.md` hariç) GitHub'a **yüklenmez**.

**GitHub o an kullanılamıyorsa:** ChatGPT'ye "elden teslim zip'ini hazırla" deyin. Teslim listesindeki dosyaları depodaki klasör yollarıyla tek bir zip'e koyan kısa bir kod verir (veri dosyası koymaz). Zip'i teslim notlarıyla birlikte ekip grubuna gönderin; alan kişi zip'i kendi proje klasörüne açar, dosyalar yerine oturur. Sonra GitHub'a da eklenir.

## 12. Güncellemeleri alın

Depoda bir dosya değişince (özellikle `ANLASMALAR.md`, paketler) **ekip grubunda duyurulur**. GitHub'da depo sayfasındaki **Commits** bağlantısından da son değişiklikler görülür.

- **Git kullanıyorsanız:** proje klasöründe `git pull`.
- **ZIP ile indirdiyseniz:** yeni ZIP'i **ayrı bir yere** açın ve yalnızca değişen dosyaları (duyuruda yazar) eski proje klasörünüzün üzerine kopyalayın. **Proje klasörünüzü komple değiştirmeyin:** içinde kendi çalışmanız, `veri/` ve notlarınız var; yeni ZIP'te bunlar yok.
- ChatGPT Projesindeki değişen dosyaları da silip yenilerini yükleyin. Hangisinin eski olduğunu dosyaların başındaki **Sürüm** satırından görürsünüz.

---

## Küçük sözlük

| Terim | Anlamı |
|---|---|
| **Depo** | GitHub'daki proje dosyalarının ortak kopyası. Tek doğru kaynak. |
| **Proje klasörü** | Depoyu indirdiğiniz klasör (içinde `README.md` var; örn. `C:\proje\dolandiricilik`). |
| **Docker / Docker Desktop** | Herkesin bilgisayarında aynı yazılım ortamını çalıştıran program. Spark, Python vb. ayrıca kurulmaz. |
| **İmaj, imajı derlemek** | İmaj, projenin hazır yazılım ortamının kalıbıdır (Spark, Python ve paketler). Derlemek: bu kalıbı bir kez kendi bilgisayarınızda oluşturmak. |
| **Konteyner** | İmajdan çalıştırılan ortam. İçinde proje klasörünüz **`/proje`** adıyla görünür; ikisi aynı yerdir (birine yazılan diğerinde görünür). |
| **JupyterLab, defter (notebook)** | Tarayıcıda (http://localhost:8888) kod yazıp hücre hücre çalıştırdığınız ortam; defter `.ipynb` dosyasıdır. |
| **Spark** | Büyük veriyi işleyen kütüphane; kodlarınızda `pyspark` olarak kullanılır. |
| **Kafka, Elasticsearch, Kibana, Cassandra** | Canlı akış (B tarafı) servisleri: Kafka işlemleri taşır, Elasticsearch sonuçları saklar, Kibana panoda gösterir, Cassandra sonuçların kalıcı kaydını tutar. A tarafı bunları kullanmaz. |
| **A tarafı / B tarafı** | A: A1 ve A2 (veri ve model). B: B1 ve B2 (canlı akış ve altyapı). |
| **Parquet** | Temiz verinin dosya biçimi (CSV'den hızlı ve türlü). |
| **`sema.json`** | Temiz verinin sütun adlarını ve türlerini listeleyen dosya; herkes buna göre okur. |
| **Model v0 / v1** | v0: B2 akışı kurabilsin diye hızlıca eğitilen deneme modeli. v1: asıl model. |
| **Dal (branch), pull request** | Git'te ana kopyayı bozmadan ayrı çalışma kolu; pull request, o koldaki değişikliğin ana kopyaya eklenmesi isteği. |
| **Fork** | Deponun sizin GitHub hesabınızdaki kopyası. Depoya davetli değilken yükleme yaparsanız GitHub kendiliğinden açar; teslimin bize ulaşması için pull request oradan gelir. |
| **Commit** | Git'te yaptığınız değişiklikleri bir açıklamayla kaydetmek ("şu dosyaları şöyle değiştirdim"). Web'den yüklemede GitHub bunu sizin yerinize yapar. |
| **Isınma (B tarafı)** | Canlı akış başlamadan önce gönderilen geçmiş işlemler: kartların son 7 günlük geçmişi dolsun diye gönderilir, puanlanmaz ve panoya yazılmaz. |
| **Ara kayıt (B tarafı)** | Canlı akışın nerede kaldığını ve kartların geçmişini sakladığı klasör (`/proje/ara_kayit`). Akış durup yeniden başlayınca buradan devam eder; sıfırlamada silinir. |
| **SHA-256** | Dosyanın parmak izi gibi uzun bir kod; dosyada tek bir bayt farklıysa kod değişir. |
| **Görev, teslim notu, rapor notu** | Adım 8. |
