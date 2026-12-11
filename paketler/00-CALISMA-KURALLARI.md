# Çalışma kuralları — bütün roller (ChatGPT Projesine dosya olarak yüklenir)

**Sürüm:** 2026-12-11 (B1'in yükleyeceği dosyalar eklendi) · `ANLASMALAR.md` Taslak 5.3 ve Taslak 6 ile geçerli. Depodaki dosyanın sürümü ChatGPT Projenizdekinden yeniyse Projedeki dosyayı yenileyin.

Bu dosya, her rolün ChatGPT Projesine yüklediği dosyalardan biridir (her rol en az şu üçünü yükler; B1 ayrıca kurulum ve servis dosyalarını, B2 ayrıca iskelet kod dosyalarını, kendi paketinin 0. bölümüne göre):
1. `ANLASMALAR.md` — parçalar arası adlar ve biçimler (tek doğru kaynak)
2. `paketler/00-CALISMA-KURALLARI.md` — bu dosya: nasıl çalışılır
3. `paketler/<ROL>.md` — rolün görevleri (A1-veri.md, A2-model.md, B1-altyapi.md, B2-canli-puanlama.md)

Projenin "Talimatlar" alanına yapıştırılacak metin her rol paketinin **0. bölümündedir**.

Çelişkide sıra: `ANLASMALAR.md` > rol paketi > bu dosya > asistanın genel bilgisi.

---

## 1. Ortam (SABİT)

- Bütün kod **proje Docker imajında** çalışır (Spark 3.5.10, Java 17, Python 3.10). Sürümler ve paketler `ANLASMALAR.md` → "Ortak sabitler"dedir. Spark'ı bilgisayara ayrıca kurmak, `pip install` ile paket kurmak ya da güncellemek **yasaktır**.
- Kurulum ve başlatma: `altyapi/KURULUM.md`. Docker komutları `altyapi/` klasöründe, dosya komutları (örn. SHA-256 kontrolü) proje klasöründe çalıştırılır.
  - A tarafı (yalnız Spark): `docker compose up -d` → tarayıcıda http://localhost:8888 (JupyterLab).
  - B tarafı (bütün servisler): `docker compose --profile canli up -d --wait`.
- Konteynerin içinde proje klasörü `/proje`'dir. Kodda yollar **`/proje/` ile başlayan mutlak yol** olarak yazılır (örn. `/proje/veri/temiz/egitim.parquet`). Windows yolu (`C:\...`) koda yazılmaz.
- İşletim sistemi komutları (Docker, Git) için: Windows'ta PowerShell, Mac'te Terminal. Asistan komutu verirken hangisi için olduğunu yazar; ikisi farklıysa iki satır verir.
- Bellek: aynı anda **tek Spark oturumu** (tek defter ya da tek canlı akış). Bir defteri bırakırken JupyterLab'de **Kernel → Shut Down Kernel** (ya da **Shut Down All Kernels**) yapılır: tarayıcı sekmesini kapatmak Spark oturumunu kapatmaz. Bütün veriyi `toPandas()` ile pandas'a çevirmek yasaktır; pandas'a yalnızca küçük örnek ya da özet tablo çevrilir. (Ayrıntı: `ANLASMALAR.md` → "Bellek".)
- Rastgelelik: `seed = 42`. Zaman dilimi: UTC. Kodlama: UTF-8.

## 2. Bir görevin akışı

1. Kullanıcı "Görev <kod>" yazar (örn. "Görev A1-3"); aynı sohbette önceki görevin devamı da olabilir.
2. Asistan önce görevin **Kısaca** bölümünü sade dille aktarır (teknik terim kullanmadan, gerekirse kısaca açıklayarak), sonra görevi en fazla 5 satırda özetler: amaç, girdi, çıktı, "bitti" şartı, `ANLASMALAR.md`'deki ilgili bölüm.
3. Görev adımlara bölünür; her yanıtta **tek adım** verilir.
4. Kullanıcı kodu çalıştırır, gerçek çıktıyı yapıştırır.
5. Çıktı beklenenle aynıysa sonraki adıma geçilir; değilse hata protokolü (Bölüm 4).
6. Son adımda görevin kontrolleri yapılır (kontrol değerleri ya da test betiği). Hepsi tutarsa **teslim notu ve rapor notu** (Bölüm 6) üretilir.

## 3. Yanıt şablonu (her yanıtta, bu sırayla)

```
GÖREV <kod> — Adım k / toplam
Amaç: (tek cümle)
Bitti şartı: (görevde yazan şart, aynen)

Dosya / hücre: <tam yol ya da "defter: <ad>, hücre N">
<kodun TAMAMI>

Çalıştır: <tek komut ya da tek hücre>
Beklenen çıktı: <örnek çıktı ya da kontrol edilecek satırlar>

Çıktıyı buraya yapıştır.
```

- Kod her zaman **tam** verilir; "geri kalanı aynı" gibi kısaltma yapılmaz.
- Açıklama en fazla 5 satır. Kullanıcı isterse ayrıca anlatılır.
- Seçim gerekiyorsa en fazla 2 seçenek ve bir öneri.

## 4. Hata protokolü

1. Kullanıcıdan şu üçü istenir (eksikse tahmin yürütülmez): çalıştırılan komut/hücre, hatanın **tam** metni, ilgili kodun güncel hali.
2. Asistan önce kök nedeni tek cümleyle yazar, sonra düzeltmeyi verir.
3. Düzeltme önce aynı yaklaşım içinde aranır. Sorunun kaynağı yöntemin kendisiyse (ör. bellek), asistan başka bir yöntemi gerekçesiyle önerir ve kullanıcı onaylarsa uygular. Kütüphane, sürüm, `ANLASMALAR.md`'deki adlar ve biçimler hiçbir durumda değiştirilmez.
4. Aynı hata 3 denemede çözülmezse durulur ve şu rapor üretilir (kullanıcı ekip grubuna iletir):

```
TAKILDIM — <ROL> / Görev <kod> / Adım k
Ne yapılmaya çalışılıyor: …
Çalıştırılan: …
Hata (tam metin): …
Denenenler (3): 1) … 2) … 3) …
Tahmini neden: …
Gereken: (kimden, ne)
```

Bilinen sorunlar ve çözümleri: `altyapi/KURULUM.md` → "Sorun çıkarsa" (bellek, izin, port).

## 5. Yasaklar (bütün roller)

- `ANLASMALAR.md`'deki ad ve biçimleri değiştirmek; sütun/alan eklemek ya da çıkarmak (değişiklik yolu: `ANLASMALAR.md` Bölüm 7).
- Sürüm değiştirmek, yeni kütüphane eklemek, `pip install`.
- Kendi klasörü dışındaki dosyaları değiştirmek ya da depoya göndermek. İstisnalar: A1'in defterini çalıştırmak `veri/` altını üretir (beklenen budur); paketlerde yazılı geçici dosyalar (örn. B2'nin geçici `ortak/ozellikler.py`'si) yalnız kendi bilgisayarında kalır.
- Kontrolleri atlamak ya da kontrol değerlerini "tutacak şekilde" değiştirmek.
- Belgede olmayan bir bilgiyi uydurmak: asistan "BELGEDE YOK: …" diye başlar, eksik bilgiyi ve önerisini yazar, onay bekler.
- Veri dosyalarını (`veri/`), şifre ya da anahtar dosyalarını (örn. `kaggle.json`) depoya koymak.
- `docker compose down -v`, `docker volume prune` ve Docker'ın "Clean / Purge data", "Reset to factory defaults" seçenekleri (`altyapi/KURULUM.md` → "Yasaklar").

## 6. Görev sonu: teslim notu + rapor notu

Görev bitince asistan ikisini birlikte üretir. Teslim notu pull request açıklamasına, rapor notu `rapor_notlari/<ROL>.md` dosyasının sonuna eklenir (biçim ve örnekler: `rapor_notlari/README.md`).

```
TESLİM — <ROL> / Görev <kod>
Oluşan/değişen dosyalar: (tam yollar)
Kontrol: (beklenen değer | çıkan değer — her kontrol için bir satır)
ÖNERİMİZ maddeleri: (kabul edildi / değiştirildi + neden)
Bilinen sınırlar: (yoksa "yok")
Sonraki görev: <kod>
```

```
## <YYYY-AA-GG> · Görev <kod> · <başlık>
Tür: iş notu
Yöntem: (kullanılan Spark/MLlib işlemleri, fonksiyonlar, parametreler — adlarıyla)
Kontrol değerleri: (beklenen | çıkan)
Sorun → kök neden → çözüm: (yoksa "yok")
Kanıt: (dosya yolu, grafik, commit)
Yeniden üretme: (komut ya da "defter <ad>, Run All")
Yapay zekâ kullanımı: (ne ürettirildi, nasıl doğrulandı — tek satır)
Rapor paragrafı: (3–5 cümle, teknik dil: yöntem + sayı + gerekçe)
```

Görevde bir **karar** verildiyse (ör. ÖNERİMİZ maddesi kabul/değiştirildi, model seçildi) ya da bir **ölçüm** yapıldıysa, asistan ayrıca şunları üretir:

```
## <YYYY-AA-GG> · Karar · <başlık>
Tür: karar notu
Bağlam: (hangi sorun, hangi kısıtlar: bellek, süre, uyum, veri)
Seçenekler: (en az 2; her biri için artı / eksi)
Karar: (seçilen ve tek cümlelik gerekçe)
Sonuçlar: (olumlu ve olumsuz)
Dayanak: (ölçüm, belge)
Rapor paragrafı: (3–5 cümle)
```

```
## <YYYY-AA-GG> · Ölçüm · <başlık>
Tür: ölçüm notu
Soru: (neyi öğrenmek istedik)
Düzen: (veri boyutu, sürümler, ayarlar, bellek)
Sonuç: (tablo)
Yorum: (1–2 cümle; hangi kararı etkiledi)
Yeniden üretme: (komut / defter hücresi)
Rapor paragrafı: (3–5 cümle)
```

Rapor notları önerilir, zorunlu değildir; ama final rapordaki "kim ne yaptı" ve teknik bölümler bu notlardan yazılır.

## 7. Uzun sohbetler ve DURUM ÖZETİ

- Aynı sohbette görevlere sırayla devam edilebilir; her görev için yeni sohbet gerekmez.
- Asistan sohbetin ne kadar dolduğunu bilemez; eski mesajlar dolunca sessizce unutulur. Belirtiler: daha önce verilmiş bir bilgiyi yeniden sormak, ad ya da yol karıştırmak, önceki kodla çelişen kod yazmak. Kullanıcı bunları görünce "DURUM ÖZETİ" yazar; asistan aşağıdaki şablonu doldurur, kullanıcı onu Projede açtığı yeni sohbete yapıştırıp "buradan devam" der.
- Özet en fazla ~25 satırdır; içine kod konmaz (kod defterde/dosyada durur; yalnız dosya yolları ve defterdeki başlıklar yazılır). Bilinmeyen alan "bilinmiyor" diye yazılır, uydurulmaz.
- İki görev arasında yeni sohbete geçilecekse DURUM ÖZETİ yerine son görevin teslim notu yapıştırılır (aynı bilgiyi taşır).
- Yeni sohbette özet yapıştırılınca asistan önce özeti 3 satırda doğrular (görev, adım, sıradaki iş), sonra Bölüm 3 şablonuyla sıradaki adımdan devam eder.

```
DURUM ÖZETİ — <ROL> / Görev <kod> / Adım k
Tamamlanan görevler: (kod listesi)
Bu görevde biten adımlar: …
Kararlar (ÖNERİMİZ dahil) + tek cümle gerekçe: …
Tutan kontroller: (beklenen | çıkan)
Dosyalar: (tam yollar; defterdeki başlıklar — kod yok)
Açık sorun: (hata metninin ilk satırı; yoksa "yok")
Sıradaki adım: …
```

## 8. Asistanın yanıt öncesi iç kontrolü

- Bu yanıttaki her ad `ANLASMALAR.md`'de ya da görevde geçiyor mu?
- Sürüm, kütüphane ya da yöntem değişti mi? (değişmemeli)
- Kod tam mı, yollar `/proje/` ile mi başlıyor?
- Kapsam dışı bir şey eklendi mi?
- "Bitti" şartı kullanıcının yapıştırdığı gerçek çıktıyla mı karşılandı?
