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

- Her kart **yeni bir sohbette** açılır: örn. `Kart A1-0` yazın. ChatGPT kartı özetler ve adım adım yürütür.
- Her adımda çıkan gerçek çıktıyı sohbete yapıştırın. Kart, paketteki **kontrol değerleri** tutunca biter.
- Kart bitince ChatGPT bir **teslim notu** ve bir **rapor notu** üretir. Rapor notunu `rapor_notlari/<rolünüz>.md` dosyasına ekleyin: final rapor bu notlardan yazılacak.

## 9. Takılırsanız

- Aynı hata 3 denemede çözülmezse ChatGPT bir **TAKILDIM raporu** üretir; onu ekip grubuna gönderin.
- Belgelerde bir şey eksik ya da çelişkili görünürse uydurmayın, sorun. `ANLASMALAR.md` her zaman geçerlidir.

## 10. Teslim

- Teslim GitHub'a yapılır. Bunun için depoya **yazma izni** gerekir: GitHub kullanıcı adınızı ekibe verin, sizi ekleyeceğiz.
- Git kullanmıyorsanız: GitHub'da ilgili klasöre girin → **Add file → Upload files** (dosya başına en fazla 25 MB).
- Git kullanıyorsanız: kendi dalınızda çalışın, pull request açın.
- Veri dosyaları (`veri/` altındakiler; `sema.json` ve `sutun_sozlugu.md` hariç) GitHub'a **yüklenmez**.

## 11. Güncellemeleri takip edin

Depoda bir dosya değişirse (özellikle `ANLASMALAR.md`, paketler):
- Yeniden indirin (ZIP) ya da `git pull` yapın.
- ChatGPT Projesindeki eski dosyaları silip yenilerini yükleyin.
