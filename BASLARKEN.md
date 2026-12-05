# Başlarken: adım adım

Bu sayfa projeye ilk kez katılan herkes için genel yol haritasıdır. Rolünüze özel bütün ayrıntılar kendi paketinizde (adım 4).

---

## 1. Depoyu açın

https://github.com/bahadir-aktas/buyukveri-dolandiricilik-proje

## 2. Depoyu bilgisayarınıza indirin

- **Git kullanmıyorsanız:** sayfadaki yeşil **Code** düğmesi → **Download ZIP** → zip'i açın.
- **Git kullanıyorsanız:** `git clone https://github.com/bahadir-aktas/buyukveri-dolandiricilik-proje.git`

Klasörü koyacağınız yer önemli: yolda **Türkçe karakter, boşluk ve OneDrive/Drive eşitleme klasörü olmasın**.
- Uygun: `C:\proje\dolandiricilik`, Mac'te `~/proje/dolandiricilik`
- Uygun değil: `C:\Users\Çağrı\OneDrive\Masaüstü\proje`

## 3. `README.md`'yi okuyun

Projenin ne yaptığını ve klasörlerin kime ait olduğunu anlatır (2 dakika).

## 4. Rolünüzün paketini bulun

| Rol | İş | Paketiniz |
|---|---|---|
| A1 | Veri hazırlama | `paketler/A1-veri.md` |
| A2 | Model | `paketler/A2-model.md` |
| B1 | Altyapı | `paketler/B1-altyapi.md` (hazırlanıyor) |
| B2 | Canlı puanlama | `paketler/B2-canli-puanlama.md` |

Paketin **1. bölümünü** ("Rol bir bakışta") okuyun: ne yaparsınız, neyi yapmazsınız, kimi beklersiniz, kim sizi bekler.

## 5. Ham veriyi yerine koyun

Ekipten iki zip dosyası alacaksınız (depoda yoktur): `train_transaction.csv.zip` ve `train_identity.csv.zip`.
- İkisini **açmadan ve adlarını değiştirmeden** proje klasöründe `veri/ham/` içine koyun (klasör yoksa oluşturun).
- Aynı dosyayı aldığınızı doğrulayın (SHA-256; beklenen değerler `ANLASMALAR.md` → "Ortak sabitler"):
  - Windows PowerShell: `Get-FileHash veri\ham\train_transaction.csv.zip -Algorithm SHA256`
  - Mac Terminal: `shasum -a 256 veri/ham/*.zip`

## 6. Docker'ı kurun

`altyapi/KURULUM.md`'yi baştan izleyin: Docker Desktop, bellek ayarı, imajı derleme (bir kez, ~5 dk, internet gerekir) ve imaj testi. Test `SONUÇ: BAŞARILI` demeden ilerlemeyin.

## 7. ChatGPT Projesini kurun

Paketinizin **0. bölümünde** tarif edilir. Kısaca:
1. ChatGPT'de yeni bir **Proje** açın.
2. Paketinizde yazan dosyaları yükleyin (en az: `ANLASMALAR.md`, `paketler/00-CALISMA-KURALLARI.md`, kendi paketiniz).
3. Paketteki talimat metnini Projenin **Talimatlar** alanına aynen yapıştırın.

## 8. Kart kart çalışın

**Kart nedir?** Rolünüzün işi, paketinizde **kart** denen küçük parçalara bölünmüştür (A1-0, A1-1, … gibi). Her kart kendi başına bitirilebilen, genellikle tek oturumluk bir iştir ve hep aynı bölümlerden oluşur:

| Bölüm | İçinde ne var |
|---|---|
| **Amaç** | Bu kartta neyi bitireceğiniz (tek cümle) |
| **İlgili** | `ANLASMALAR.md`'nin hangi bölümüne uyulacağı |
| **Yapılacaklar** | Numaralı adımlar |
| **Kontrol / bitti şartı** | Çıkması gereken değerler (örn. "eğitim 472.432 satır") ya da geçmesi gereken test. Bunlar tutmadan kart bitmez. |
| **Tuzaklar** | Bu kartta sık yapılan hatalar |

Nasıl çalışılır:
- Her kart **yeni bir sohbette** açılır: örn. `Kart A1-0` yazın. ChatGPT kartı özetler ve adım adım yürütür.
- Her adımda çıkan gerçek çıktıyı sohbete yapıştırın. Kart, paketteki **kontrol değerleri** tutunca biter.
- Kart bitince ChatGPT bir **teslim notu** ve bir **rapor notu** üretir. Rapor notunu `rapor_notlari/<rolünüz>.md` dosyasına ekleyin: final rapor bu notlardan yazılacak.

## 9. Kim kimi bekler

Herkes ilk gün başlar; kimse boş beklemez. Ama bazı kartlar başka bir rolün çıktısına ihtiyaç duyar. Bütün ekip için tablo:

| Kim teslim eder | Ne teslim eder | Hangi kartta | Kim bekler | Onların hangi kartı |
|---|---|---|---|---|
| A1 | Defter (`veri_hazirlama/a1_veri_hazirlama.ipynb`, o ana kadarki hali) + `veri/temiz/sema.json` + `sutun_sozlugu.md` — **erken teslim** | A1-5 | A2 | A2-3 (v0) ve sonrası |
| | | | B2 | B2-3 adım 4, B2-5, B2-7 |
| A1 | Defterin son hali, grafikler | A1-7 | Herkes | Son çalıştırmalar, rapor |
| A2 | `ortak/ozellikler.py` | A2-2 | B2 | B2-6 (o zamana kadar kendi geçici sürümüyle çalışır) |
| A2 | `modeller/v0/` (sahte model) | A2-3 | B2 | B2-5'i gerçek modelle denemek, B2-6 |
| A2 | `modeller/v1/` (asıl model) | A2-7 | B2, demo | B2-6 son ölçüm, demo |
| B2 | Elasticsearch'e yazılan kayıtlar | B2-5 | B1 | Kibana panosu |
| B2 | Gecikme ölçümü (`akis/sonuclar/gecikme.csv`) | B2-7 | B1 | Demo hızının seçimi |

Beklerken ne yapılır:
- **A1:** kimseyi beklemez. **Önce A1-5'e kadar gidip erken teslimi yapın**; ekibin geri kalanı buna bağlı.
- **A2:** A2-0, A2-1 (ham veriyle), A2-2 (`ozellikler.py`, paketteki elle kontrol tablosuyla).
- **B2:** B2-0, B2-1, B2-2, B2-3'ün testi, B2-4 (testler kendi küçük örnek verisini üretir).
- **B1:** altyapı hazır; Kibana panosu B2'nin kayıtlarını, demo hızı B2'nin ölçümünü bekler.

Temiz veri (Parquet) kimseye gönderilmez: A1'in defterini alan herkes onu kendi bilgisayarında **Run All** ile çalıştırır, `veri/temiz/` kendiliğinden oluşur (yalnızca `veri/ham/`'daki iki zip gerekir).

## 10. Takılırsanız

- Aynı hata 3 denemede çözülmezse ChatGPT bir **TAKILDIM raporu** üretir; onu ekip grubuna gönderin.
- Belgelerde bir şey eksik ya da çelişkili görünürse uydurmayın, sorun. `ANLASMALAR.md` her zaman geçerlidir.

## 11. Teslim

Neyin teslim edileceği her rol için `ANLASMALAR.md` Bölüm 6'da ve paketinizin "Teslim listesi"nde yazılıdır.

**Asıl yol: GitHub.** Bunun için depoya **yazma izni** gerekir: GitHub kullanıcı adınızı ekibe verin, sizi ekleyeceğiz.
- Git kullanmıyorsanız: GitHub'da ilgili klasöre girin → **Add file → Upload files** (dosya başına en fazla 25 MB).
- Git kullanıyorsanız: kendi dalınızda çalışın, pull request açın.
- Veri dosyaları (`veri/` altındakiler; `sema.json` ve `sutun_sozlugu.md` hariç) GitHub'a **yüklenmez**.

**GitHub o an kullanılamıyorsa: elden teslim.** Aynı dosyalar, tek bir zip olarak:
1. Zip'i elle değil defterden hazırlayın: ChatGPT'ye "elden teslim zip'ini hazırla" deyin. Paketinizdeki teslim listesindeki dosyaları **depodaki yollarıyla** (örn. `veri_hazirlama/a1_veri_hazirlama.ipynb`, `veri/temiz/sema.json`) proje klasörüne `<rol>-teslim-<YYYY-AA-GG>.zip` adıyla (örn. `A1-teslim-2026-12-09.zip`) yazan kısa bir Python hücresi verir (`zipfile` modülü).
2. Zip'e veri dosyası (Parquet, ham zip, `veri/ara/`) girmez; hücre zip'in içindekileri listelesin, kontrol edin.
3. Ekip grubuna gönderin; mesaja teslim notunu (ChatGPT'nin ürettiği) yapıştırın.
4. Alan kişi zip'i **kendi proje klasörünün içine** açar; dosyalar doğru yerlerine oturur. Aynı adlı eski dosyanın üzerine yazılır.
5. GitHub'a yazma izni olan biri bu dosyaları sonra depoya ekler; böylece depo yine tek doğru kaynak kalır.

## 12. Güncellemeleri takip edin

Depoda bir dosya değişirse (özellikle `ANLASMALAR.md`, paketler):
- Yeniden indirin (ZIP) ya da `git pull` yapın.
- ChatGPT Projesindeki eski dosyaları silip yenilerini yükleyin.
