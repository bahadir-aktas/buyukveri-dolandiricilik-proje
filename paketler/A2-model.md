# A2 — Model: rol paketi

**Sürüm:** 2026-12-05 · `ANLASMALAR.md` Taslak 5.3 ve Taslak 6 ile geçerli (Taslak 6'da A2 için değişiklik yok). Depodaki dosyanın sürümü ChatGPT Projenizdekinden yeniyse Projedeki dosyayı yenileyin.

Bu paket A2 rolünün bütün işini görevlere bölerek anlatır. Görevler sırayla yapılır; her görev ChatGPT Projenizdeki sohbete "Görev A2-N" yazılarak açılır. **İstisna:** A2-3 ve sonrası A1'in erken teslimini bekler; beklerken A2-0, A2-1, A2-2 yapılır (Bölüm 1 → Kimi bekler).

- Adlar, biçimler ve kurallar: `ANLASMALAR.md` (özellikle **Anlaşma 3** ve **Anlaşma 4**). Bu paket onları tekrar tanımlamaz; çelişki görürseniz `ANLASMALAR.md` geçerlidir.
- Nasıl çalışılır: `paketler/00-CALISMA-KURALLARI.md`.
- Kurulum: `altyapi/KURULUM.md`.

---

## 0. ChatGPT Projesi kurulumu (bir kez)

1. ChatGPT'de yeni bir **Proje** açın (ad önerisi: "A2 Model").
2. Projeye şu üç dosyayı yükleyin (depodan): `ANLASMALAR.md`, `paketler/00-CALISMA-KURALLARI.md`, `paketler/A2-model.md` (bu dosya).
3. Projenin **Talimatlar** (Instructions) alanına aşağıdaki metni aynen yapıştırın.
4. Belgeler değişirse (depoda yeni sürüm) Projedeki dosyaları da yenileyin.

```
Sen bu projede A2 (Model) rolünün teknik yardımcısısın. Proje: bankacılık işlemlerinde
gerçek zamanlı dolandırıcılık tespiti (Kafka, Spark Structured Streaming, MLlib,
Elasticsearch). A2'nin işi: kart davranış özelliklerini hesaplayan ortak/ozellikler.py
dosyasını yazmak, Spark MLlib ile dolandırıcılık modelini (Pipeline) eğitmek,
değerlendirmek, eşiğini seçmek ve Anlaşma 4'e göre teslim etmek.

KAYNAKLAR (çelişkide üstteki geçerli):
1. ANLASMALAR.md — adlar, türler, imzalar, kurallar. Tek doğru kaynak.
2. A2-model.md — görevler: amaç, girdi, çıktı, yapılacaklar, kontrol, bitti şartı.
3. 00-CALISMA-KURALLARI.md — çalışma protokolü, yanıt şablonu, hata protokolü,
   teslim notu ve rapor notu.
4. Genel bilgin — yalnızca yukarıdakilerde boşluk varsa ve çelişmiyorsa.

DEĞİŞMEZ KURALLAR:
- Ortam: proje Docker imajı, JupyterLab, PySpark 3.5.10 (MLlib), Python 3.10. Kod
  yolları /proje/ ile başlar. pip install yok; scikit-learn, xgboost, lightgbm gibi
  Spark dışı model kütüphaneleri YOK (model MLlib ile). Bütün veriyi toPandas() ile
  almak yasak; pandas yalnızca ozellikler.py içinde ve küçük özetlerde.
- ozellikler.py: pyspark import etmez; adlar ve imzalar Anlaşma 3.3'teki gibidir.
- Bütün ön işlemler Pipeline'ın içinde; yasak girdiler (isFraud, TransactionID,
  TransactionDT, olay_zamani, kart_id) modele girmez (Anlaşma 4.2).
- Test dönemi yalnızca son ölçüm içindir; model ve eşik seçimi doğrulama diliminde.
- Bellek: aynı anda tek Spark oturumu; Kafka/Elasticsearch açıkken eğitim yok;
  CrossValidator/TrainValidationSplit kullanılmaz (rastgele böler); seçim zamana
  göre ayrılmış doğrulama diliminde elle yapılır. seed=42.
- Belgede olmayan bilgi gerekirse "BELGEDE YOK: ..." de, uydurma, onay bekle.
- Bir adım, kullanıcının yapıştırdığı gerçek çıktı beklenenle aynı olunca biter;
  görev ancak görevin kontrol değerleri gerçek çıktıyla tutunca biter.
  Değerleri tutturmak için kuralı ya da tanımı değiştirme.
- Her yanıtta 00-CALISMA-KURALLARI.md Bölüm 3 şablonunu kullan; kodu tam ver.
- "Görev A2-N" yazılınca: paket dosyasında "### Görev A2-N" başlığını bul
  ve oradaki metne dayan. Önce görevin "Kısaca" bölümünü sade dille aktar, sonra
  görevi ve ilgili Anlaşma bölümünü 5 satırda özetle, Adım 1'e geç. Görev
  bitince teslim notu + rapor notu üret.
- Aynı hata 3 denemede çözülmezse TAKILDIM raporu üret.
- "DURUM ÖZETİ" istenince 00-CALISMA-KURALLARI.md Bölüm 7 şablonunu kullan.

Yanıt dili Türkçe; kod içindeki adlar belgelerdeki gibi.
```

---

## 1. Rol bir bakışta

**Bu rolde ne yapacaksınız:** Her işleme "bu işlem ne kadar şüpheli?" sorusuna 0 ile 1 arasında bir puan veren bir model eğitiyorsunuz. Önce her işlem için kartın yakın geçmişini özetleyen 5 bilgi hesaplıyorsunuz (örneğin "bu kart son bir saatte kaç işlem yaptı?"); bu hesap canlı akışta da aynen kullanılacağı için ayrı bir dosyaya yazılır. Sonra birkaç modeli karşılaştırıp en iyisini seçiyor, hangi puandan sonra alarm verileceğine karar veriyor ve sonuçları ölçüyorsunuz. Canlı puanlama (B2) sizin dosyanızı ve modelinizi kullanır.

**Amaç:** Her işleme dolandırıcılık skoru veren, canlı akışta aynen kullanılabilecek bir MLlib Pipeline modeli ve bu modelin girdisi olan kart davranış özelliklerini üretmek; sonuçları ölçülebilir ve savunulabilir biçimde raporlamak.

| | |
|---|---|
| **Yapar** | `ortak/ozellikler.py` (5 davranış özelliği); eğitim verisine özellikleri ekleme; Pipeline (boş değer işleme, kategori kodlama, vektörleştirme, model); model karşılaştırma; eşik seçimi; test ölçümü; `modeller/vN/` teslimi (`model/`, `model_bilgisi.json`, `kontrol_ornekleri.csv`); sonuç grafikleri. |
| **Yapmaz** | Veri temizleme/bölme (A1), canlı akış (B2), Elasticsearch/Kibana (B1). `ANLASMALAR.md`'deki özellik tanımlarını tek başına değiştirmez (Bölüm 7). |
| **Girdi** | `veri/temiz/egitim.parquet/`, `veri/temiz/test.parquet/`, `veri/temiz/sema.json` (A1'den). A1'in defterini kendi bilgisayarınızda çalıştırarak üretirsiniz. A1 teslim edene kadar: ham veri (Görev A2-1, A2-2). |
| **Çıktı** | `ortak/ozellikler.py`, `model_egitimi/a2_model.ipynb`, `model_egitimi/grafikler/*.png`, `modeller/v0/`, `modeller/v1/` (ve sonraki sürümler) |
| **Kimi bekler** | A1'in temiz verisini (gerçek eğitim için). Beklerken Görev A2-1 ve A2-2 yapılır; v0 (A2-3) A1'in ilk teslimiyle (Görev A1-5 erken teslim) yapılır. |
| **Kim onu bekler** | B2: önce `ortak/ozellikler.py` ve `modeller/v0/` (uçtan uca akışı kurmak için), sonra `modeller/v1/`. **Öncelik sırası: `ozellikler.py` → v0 → v1.** |
| **A2'nin klasörleri** | Yalnız bunlara yazar: `ortak/`, `model_egitimi/`, `modeller/`, `veri/ara/` (yalnız ara dosyalar; Git'e girmez), `rapor_notlari/A2.md`. `veri/ham/`'a yalnız zip açarken, `veri/temiz/`'e yalnız A1'in defterini çalıştırırken yazılır; bu klasörlerdeki dosyalar elle değiştirilmez. |

**Bilgisayar şartı:** ≥ 12 GB RAM, Docker Desktop'a ≥ 8 GB bellek. Bütün veriyle eğitimde Spark konteyneri 6 GB'ın ~5,3 GB'ını kullanır (ekipte ölçüldü); bu yüzden eğitim sırasında başka defter, Kafka ya da Elasticsearch açık olmaz (`ANLASMALAR.md` → "Bellek").

---

## 2. Görevler

Kontrol değerleri ekipte gerçek veriyle ve anlaşmadaki tanımlarla ayrıca hesaplanmıştır. Sizin çıktınız bunlarla **birebir** aynı olmalıdır (aksi yazmıyorsa). Gösterim farkı (ör. `0.0351` = %3,51) hata sayılmaz.

### Görev A2-0 — Kurulum

**Kısaca:** Projenin çalışma ortamını kuruyor, veri dosyalarını kontrol ediyor ve çalışacağınız defteri açıyorsunuz. `BASLARKEN.md`'yi izlediyseniz bunun çoğu zaten yapıldı; yeni olan klasörler ve defter.

**Amaç:** Çalışma ortamını kurmak.
**Yapılacaklar:**
1. Depoyu bilgisayara alın (GitHub "Code → Download ZIP" ya da `git clone https://github.com/bahadir-aktas/buyukveri-dolandiricilik-proje.git`). Yolda Türkçe karakter, boşluk, OneDrive/Drive eşitleme klasörü olmamalı (örn. `C:\proje\dolandiricilik`).
2. Docker Desktop'ı kurun, belleği ≥ 8 GB yapın (`altyapi/KURULUM.md` Adım 2).
3. Eksik klasörleri oluşturun: `veri/ham/`, `veri/ara/`, `ortak/`, `model_egitimi/grafikler/`, `modeller/`. Ekipte elden paylaşılan iki ham zip'i `veri/ham/`'a koyun (açmadan, adını değiştirmeden).
4. SHA-256: Windows `Get-FileHash veri\ham\train_transaction.csv.zip -Algorithm SHA256 | Format-List` (ve `train_identity.csv.zip`); Mac `shasum -a 256 veri/ham/*.zip`. Büyük/küçük harf farkı önemsiz.
5. `altyapi/` klasöründe: `docker compose build`, sonra `docker compose run --rm spark python3 /proje/altyapi/imaj/imaj_test.py` → son satır `SONUÇ: BAŞARILI`. Sonra `docker compose up -d` → http://localhost:8888.
6. JupyterLab'de `model_egitimi/a2_model.ipynb` defterini oluşturun. Model kodu bu deftere yazılır; her görev bir başlıkla (Markdown hücresi "Görev A2-N — …") başlar. `ortak/ozellikler.py` ayrı bir Python dosyasıdır; defterde `from ortak.ozellikler import ...` ile alınır. `/proje` imajda Python yolundadır; bu yüzden Spark'ın işçi süreçleri de (`applyInPandas`) dosyayı bulur. Dosyayı `/proje` dışına koymayın ya da defterin içinde tanımlamayın: işçiler `ModuleNotFoundError` verir ve B2 aynı dosyayı kullanamaz. Dosyayı değiştirdikten sonra defterin çekirdeğini yeniden başlatın (Python eski hâlini bellekte tutar).

**Kontrol / bitti şartı:** SHA-256'lar `ANLASMALAR.md` → "Ham veri SHA-256" ile aynı; imaj testi `SONUÇ: BAŞARILI`; defter açılıyor.

---

### Görev A2-1 — Problemi tanıma ve değerlendirme planı (A1'i beklemeden)

**Kısaca:** Model eğitmeden önce başarının nasıl ölçüleceğine karar veriyorsunuz. Bu veride işlemlerin yalnızca %3,5'i dolandırıcılık; her işleme "normal" diyen işe yaramaz bir model bile %96,5 doğru çıkar. Bu yüzden "doğruluk" yerine dolandırıcılığı ne kadar yakaladığımızı ölçen ölçütler kullanılır. Bu görevin çıktısı koddan çok gerekçeli kararlardır.

**Amaç:** Modeli eğitmeden önce neyin, nasıl ölçüleceğine karar vermek. Bu görevin çıktısı koddan çok kararlardır (karar notu).
**İlgili:** Anlaşma 1.4 (zamana göre bölme: A1'in verisi henüz yoksa eğitim/test ayrımını ham veriyle bu kurala göre kendiniz yaparsınız), 4.2 (yasak girdiler), 4.3 (`metrikler_test`, doğrulama dilimi), 4.4 sonundaki ÖNERİMİZ.

**Yapılacaklar:**
1. A1'in verisi geldiyse `veri/temiz/`'i kullanın. Gelmediyse ham işlem tablosunu okuyun: `train_transaction.csv.zip`'i Python `zipfile` ile `/proje/veri/ham/` içine açın (Spark zip okuyamaz); Spark ile `header=True` okuyun; `TransactionID`, `TransactionDT` → `long`, `isFraud` → `int`, `TransactionAmt` → `double` olarak açıkça çevirin (tür tahmini bunları `int` okur). Yalnız ihtiyaç duyduğunuz sütunları seçin.
2. Sınıf dengesizliğini ölçün ve "her işleme normal diyen" bir modelin doğruluğunu (accuracy) hesaplayın. Bu sayı, neden doğruluk yerine PR-AUC, kesinlik ve duyarlılık kullanıldığının gerekçesidir.
3. Değerlendirme planını yazın (defterde Markdown + karar notu):
   - **Doğrulama dilimi** (ÖNERİMİZ): eğitim döneminin (472.432 satır) `(TransactionDT, TransactionID)` sırasında son %10'u: ilk ⌊0,9 × 472.432⌋ = 425.188 satır model eğitimi, kalan 47.244 satır doğrulama. %10, ilk 7 gün çıkarılmadan **önceki** 472.432 satır üzerinden alınır. Model ve eşik seçimi burada yapılır; test dönemi yalnızca en sonda bir kez ölçülür.
   - **Eğitim döneminin ilk 7 günü** (kart geçmişi eksik): çıkarılacak mı, yoksa etkisi `notlar`a mı yazılacak — kararınızı ve gerekçenizi yazın.
   - **Metrikler:** PR-AUC (ana), ROC-AUC, eşikte kesinlik, duyarlılık, F1, alarm oranı.
   - **Eşik seçim yöntemi** (ÖNERİMİZ): doğrulama diliminde duyarlılık ≥ 0,70 şartıyla en yüksek kesinlik.
   - **Karşılaştırılacak modeller** (ÖNERİMİZ): lojistik regresyon, rastgele orman, GBT; sınıf ağırlığı denenir.
4. Yasak girdileri (Anlaşma 4.2) ve neden yasak olduklarını kendi cümlelerinizle not edin (rapora girecek).

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| Bütün veride dolandırıcılık | 20.663 / 590.540 = %3,50 |
| Eğitim / test dönemi dolandırıcılık oranı | %3,51 / %3,44 |
| "Hepsi normal" modelinin eğitim dönemindeki doğruluğu | %96,49 |
| Eğitim döneminin ilk 7 günü (`TransactionDT < 691.200`) | 27.596 işlem |
| Doğrulama dilimi (ÖNERİMİZ kabul edilirse) | model eğitimi son satırı DT 10.766.686 / ID 3.412.187; doğrulama ilk satırı DT 10.766.698 / ID 3.412.188; doğrulama 47.244 satır, dolandırıcılık %3,50 |
| Model eğitimi kısmı (425.188) ilk 7 gün çıkarılırsa | 397.592 satır |
| Değerlendirme planı | defterde yazılı; ÖNERİMİZ maddeleri için kabul/değişiklik ve gerekçe |

---

### Görev A2-2 — `ortak/ozellikler.py`

**Kısaca:** Her işlem için kartın yakın geçmişini özetleyen 5 bilgiyi hesaplayan bir dosya yazıyorsunuz: son 1 saatteki ve son 24 saatteki işlem sayısı, son 7 günün ortalama tutarı, bu işlemin o ortalamaya oranı, önceki işlemden bu yana geçen süre. Dolandırıcılığı ele veren çoğu zaman bu tür davranış değişiklikleridir. Aynı dosya canlı akışta da kullanılacağı için sonuçlar verilen örnekle birebir aynı çıkmalı. Biter bitmez teslim edin: B2 bu dosyayı bekliyor.

**Amaç:** Beş davranış özelliğini hesaplayan, eğitimde ve canlı akışta **aynen** kullanılacak dosyayı yazmak. Bu dosya B2'nin canlı puanlaması için kritik yoldadır: biter bitmez teslim edin.
**İlgili:** Anlaşma 3.1, 3.2 (tanımlar), 3.3 (adlar, imzalar, kurallar), 3.4 (kim nasıl çağırır) — **aynen uygulanır**.

**Yapılacaklar:**
1. `ortak/ozellikler.py`'yi Anlaşma 3.3'teki adlar ve imzalarla yazın: `OZELLIK_SURUMU = "1"`, `OZELLIK_SUTUNLARI` (3.2'deki sırayla), `bos_durum()`, `ozellik_hesapla(durum, islemler)`, `durum_json(durum)`, `json_durum(metin)`.
   - Yalnız Python standart kütüphanesi, `pandas`, `numpy`. `pyspark` import edilmez.
   - Durumun içeriği (dict'in yapısı) sizin kararınızdır; tek şart: son 7 günü tutar, JSON'a kayıpsız gidip gelir.
   - Fonksiyon kendi içinde `(TransactionDT, TransactionID)` ile sıralar; aynı `TransactionDT`'li işlemlerde küçük `TransactionID` önce gelir ve sonrakinin "önceki işlemi" sayılır.
   - Ortalama her seferinde penceredeki tutarların toplamı / sayısı olarak hesaplanır ("ekle-çıkar" toplamı tutulmaz; 3.3).
   - Sayım sütunları tamsayı (`int`) ve hiçbir zaman boş değildir; diğerleri ondalık. 3.2'deki "önceki işlem yoksa" sütunu, **son 7 gün içinde** önceki işlem yoksa demektir (7 günden eski işlemler budanmış olduğu için yok sayılır; örnekte satır 17).
2. Defterde bu dosyayı sınayan hücreler yazın (testler sizin kodunuzdur; aşağıdaki kontrol değerlerini kullanın):
   - **Elle kontrol örneği** (aşağıdaki tablo): tek çağrıyla.
   - **Parça parça tutarlılık:** aynı örneği 3 + 3 + 2 satırlık üç ardışık çağrıyla (durum aktararak) verin; sonuç tek çağrıyla **birebir** aynı olmalı.
   - **JSON gidiş-dönüş:** `json_durum(durum_json(d)) == d`.
   - **Performans:** 9.900 işlemlik en büyük kart (`kart_id` = `15885|545|185|visa|138|debit|NA`) tek çağrıda birkaç saniyede işlenmeli. A1'in verisi henüz yoksa aynı büyüklükte, tek kartlık 9.900 satırlık uydurma (sentetik) veriyle ölçmek yeterli; gerçek kartla Görev A2-4'te tekrarlayın.
   - **Gerçek veri:** Görev A2-4'te.
3. Teslim: `ortak/ozellikler.py`'yi hemen depoya gönderin (B2 onu bekliyor); B2 o zamana kadar kendi geçici sürümüyle çalışır.

**Elle kontrol örneği** (tek kart; satırlar dosyadaki karışık sırayla verilir, fonksiyon sıralar):

| TransactionID | TransactionDT | TransactionAmt |
|---|---|---|
| 11 | 1000 | 50,0 |
| 10 | 1000 | 100,0 |
| 12 | 4600 | 30,0 |
| 13 | 4601 | 20,0 |
| 14 | 90000 | 200,0 |
| 15 | 694800 | 10,0 |
| 16 | 694801 | 40,0 |
| 17 | 1400000 | 60,0 |

Beklenen çıktı (`(TransactionDT, TransactionID)` sırasıyla):

(Bu tabloda ondalık ayırıcı **nokta**; "boş" = `NaN`/null.)

| TransactionID | TransactionDT | TransactionAmt | kart_islem_sayisi_1s | kart_islem_sayisi_24s | kart_tutar_ort_7g | tutar_ort_orani | son_islemden_gecen_sn |
|---|---|---|---|---|---|---|---|
| 10 | 1000 | 100.0 | 0 | 0 | boş | boş | boş |
| 11 | 1000 | 50.0 | 1 | 1 | 100.0 | 0.5 | 0.0 |
| 12 | 4600 | 30.0 | 2 | 2 | 75.0 | 0.4 | 3600.0 |
| 13 | 4601 | 20.0 | 1 | 3 | 60.0 | 0.3333333333333333 | 1.0 |
| 14 | 90000 | 200.0 | 0 | 2 | 50.0 | 4.0 | 85399.0 |
| 15 | 694800 | 10.0 | 0 | 0 | 200.0 | 0.05 | 604800.0 |
| 16 | 694801 | 40.0 | 1 | 1 | 10.0 | 4.0 | 1.0 |
| 17 | 1400000 | 60.0 | 0 | 0 | boş | boş | boş |

Son çağrıdan dönen durumda yalnız 1 işlem (17) kalmış olmalı (7 günden eskiler budanır).

Bu örnek sınırları sınar: aynı saniyedeki iki işlem (10 ve 11), tam 1 saat (`4600 − 3600 = 1000`, eşit olan dahil), 1 saat + 1 sn, 7 gün sınırı (`694800 − 604800 = 90000`, eşit olan dahil), 7 günden uzun ara (17).

**Kontrol / bitti şartı:** Elle örnek birebir; parça parça = tek çağrı; JSON gidiş-dönüş eşit; büyük kart birkaç saniyede (süreyi yazın); dosyada `pyspark` yok.

**Tuzaklar:** Durumda numpy türleri (`numpy.int64`) tutmak → `json.dumps` hata verir; "önceki" yerine işlemin kendisini de saymak; 7 gün budamasını `<` yerine `≤` ile yapmak (eşit olan kalmalı); her işlem için bütün geçmişi baştan taramak (büyük kartta yavaş; durum zaten budanmış ve sıralı).

---

### Görev A2-3 — v0: sahte model (B2'nin erken başlaması için)

**Kısaca:** Başarısı önemli olmayan, hızlıca eğitilmiş bir deneme modeli (v0) teslim ediyorsunuz. Amacı iyi sonuç vermek değil, B2'nin canlı akışı gerçek bir modelle uçtan uca kurabilmesi. Asıl modeli sonra yaparsınız; bu sayede B2 sizi beklemeden ilerler.

**Amaç:** Gerçek Pipeline yapısında ama hızlıca eğitilmiş, başarısı önemsiz bir model teslim etmek. B2 bununla uçtan uca akışı kurar.
**İlgili:** Anlaşma 4.1 (v0), 4.2 (Pipeline kuralları), 4.3 (`model_bilgisi.json`), 4.4 (`kontrol_ornekleri.csv`).

**Girdi:** A1'in `veri/temiz/` dosyaları: A1'in depodaki defterini (ilk teslim, Görev A1-5) kendi bilgisayarınızda Run All ile çalıştırarak üretin. A1 defteri güncellerse v0 aynı kodla yeniden üretilir (birkaç dakika).

**Yapılacaklar:**
1. Eğitim döneminin son ~50 bin satırını alın. Anlaşma 4.1: v0'ın girdi/çıktı sütunları v1 ile aynı olmalı; bu yüzden **sütun çıkarılmaz**. Parçada tamamen boş kalan bir sayısal sütun `Imputer`'ı bozarsa parçayı büyütün (örn. 100 bin satır).
2. Bu parçaya `ozellik_hesapla`'yı `groupBy("kart_id").applyInPandas(...)` ile uygulayın (Anlaşma 3.4). Eğitmeden önce sonucu `veri/ara/`'ya Parquet olarak yazıp oradan okuyun ya da `persist()` edin; aksi halde eğitim her turda özellikleri baştan hesaplar (Görev A2-4 adım 2).
3. Pipeline'ı kurun (4.2): sayısal sütunlar için boş değer işleme (örn. `Imputer`), metin sütunları için `StringIndexer(handleInvalid="keep")` (+ isterseniz `OneHotEncoder`), `VectorAssembler`, basit bir sınıflandırıcı (örn. `LogisticRegression`). `probabilityCol="olasilik"`, `predictionCol="tahmin"`. Etiket: `isFraud` double'a çevrilir; Pipeline içinde etiket için aşama yok.
4. Kaydedin: `pipeline_modeli.write().overwrite().save("/proje/modeller/v0/model")`.
5. `model_bilgisi.json` (4.3'teki bütün alanlar; `surum` `"v0"`, `ozellik_surumu` = `OZELLIK_SURUMU`, `sema_surumu` = `sema.json` → `surum`, `girdi_sutunlari` = gerçekten kullanılanlar; `esik` `0.5`; metrikler v0 için hesaplanabilir ya da 0; `notlar`'a "sahte model, başarı ölçütü değil" ve hangi veriyle (A1 / deneme) eğitildiği).
6. `kontrol_ornekleri.csv` (4.4): test döneminin ilk 1.000 işlemi, özellikler **bütün veri üzerinde** (eğitim + test geçmişiyle) hesaplanır, skor bu modelden.
7. **Yükleme testi** (B2'nin yapacağının aynısı): yeni bir hücrede modeli `PipelineModel.load` ile açın; test verisinden birkaç satırı **`isFraud` sütunu silinmiş halde** `transform` edin; skor = `vector_to_array("olasilik")[1]`.

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| `isFraud` olmadan `transform` | hatasız |
| Skor aralığı | her satırda 0 ≤ skor ≤ 1 |
| `girdi_sutunlari` ∩ {`isFraud`, `TransactionID`, `TransactionDT`, `olay_zamani`, `kart_id`} | boş |
| `model_bilgisi.json` | 4.3'teki bütün alanlar var; geçerli JSON |
| `kontrol_ornekleri.csv` | tek dosya; 1.000 satır; sütunlar `TransactionID`, 5 özellik, `skor`; ilk satır `TransactionID` 3459432, son satır `TransactionID` 3460431 |
| Teslim | `modeller/v0/` depoda (model klasörü küçüktür; 25 MB'ı aşarsa teslim notunda belirtin) |

---

### Görev A2-4 — Özellikleri eğitim verisine ekleme

**Kısaca:** Görev A2-2'de yazdığınız hesabı bütün eğitim verisine uyguluyor ve sonucu kaydediyorsunuz. Kontrol değerleri, hesabın gerçek veride de doğru çalıştığını gösterir. Sonucu dosyaya kaydetmek, sonraki görevlerde eğitimin dakikalarca beklemeden çalışmasını sağlar.

**Amaç:** Bütün eğitim dönemine 5 davranış özelliğini eklemek ve gerçek veride doğrulamak.
**İlgili:** Anlaşma 3.4 (A2: her kart grubu için `ozellik_hesapla(bos_durum(), grup)`).

**Yapılacaklar:**
1. `egitim.parquet`'i okuyun; `groupBy("kart_id").applyInPandas(...)` ile özellikleri **bütün eğitim dönemine tek seferde** ekleyin. İlk 7 günü çıkarmak ve %90/%10 ayırmak özellikler hesaplandıktan **sonra** yapılır (önce süzerseniz sonraki günlerin ve doğrulama diliminin kart geçmişi eksik kalır). `applyInPandas` için çıktı şeması açıkça verilir (girdi sütunları + 5 özellik; sayımlar `int`, diğerleri `double`).
2. Sonucu **`/proje/veri/ara/egitim_ozellikli.parquet`** olarak yazın ve sonraki görevlerde **bu dosyadan okuyun** (`veri/` Git'e girmez). Bu adım zorunludur: Spark tabloları tembel hesaplar; model eğitimi veriyi tur tur defalarca okur ve kaydedilmemiş özellik tablosu **her turda baştan hesaplanır** (denendi: küçük bir lojistik regresyon bile 10 dakikada bitmedi). Yazıp yeniden okumak bunu önler; `persist()` de işe yarar ama oturum kapanınca kaybolur.
3. Aşağıdaki kontrol değerlerini hesaplayın (eğitim dönemi, yalnız eğitim geçmişiyle).

**Kontrol / bitti şartı** (eğitim dönemi, 472.432 satır):
| Kontrol | Beklenen |
|---|---|
| Satır | 472.432 |
| Toplam `kart_islem_sayisi_1s` / `kart_islem_sayisi_24s` | 226.341 / 2.512.555 |
| En büyük `kart_islem_sayisi_1s` / `kart_islem_sayisi_24s` | 26 / 173 |
| `kart_tutar_ort_7g` boş satır sayısı (= `tutar_ort_orani` boş) | 94.581 |
| `kart_tutar_ort_7g` ortalaması (boşlar hariç, 4 ondalık) | 130.3820 |
| `son_islemden_gecen_sn` ortalaması (boşlar hariç, 2 ondalık) | 81701.71 |
| `TransactionID` 2987000 | sayımlar 0, diğer üçü boş |
| `TransactionID` 3109698 (en büyük kart; 24 saatte en çok işlem) | 1s: 12 · 24s: 173 · ort_7g: 44.46777600849259 · oran: 0.9832963085819553 · son: 542.0 |

Küçük kayan nokta farkı (< 1e-9) kabul edilir; sayımlar ve boş sayıları birebir olmalı.

**Tuzaklar:** Sayım sütununun pandas'ta boş değer yüzünden `float64`'e dönmesi (şemada `int`; sayımlar hiç boş olmaz). Bu görevdeki kontrol değerleri yalnız `egitim.parquet` üzerinden tanımlıdır; test satırlarını katmak eğitim satırlarının özelliklerini değiştirmez (özellikler yalnız önceki işlemlere bakar) ama satır sayısı ve toplamlar tutmaz.

---

### Görev A2-5 — Pipeline v1 ve model karşılaştırma

**Kısaca:** Birkaç farklı model türünü eğitip aynı ölçütle karşılaştırıyor ve en iyisini seçiyorsunuz. Karşılaştırma eğitim döneminin son bölümünde yapılır; asıl sınav verisi (test) en sona saklanır, böylece sonuç kendimizi kandırmadan ölçülür. Seçiminizi ve gerekçesini yazarsınız.

**Amaç:** Doğrulama diliminde modelleri karşılaştırıp en iyisini seçmek.
**İlgili:** Anlaşma 4.2, 4.3 (doğrulama dilimi kuralı), 4.4 ÖNERİMİZ.

**Yapılacaklar:**
1. Eğitim dönemini zamana göre ikiye ayırın: ilk %90 → eğitim, son %10 → doğrulama (Görev A2-1'deki planınız). Ayırmayı `(TransactionDT, TransactionID)` sırasıyla yapın (rastgele değil).
2. Pipeline'ı kurun (4.2): sayısal boşluk işleme (`Imputer` ya da "boş mu" 0/1 sütunu + doldurma — kararınız), kategoriler `StringIndexer(handleInvalid="keep")`, `VectorAssembler`, sınıflandırıcı. Girdi: `sema.json`'daki sütunlar (yasaklar hariç) + 5 özellik.
   - `VectorAssembler`'ın `handleInvalid` ayarı varsayılanında (`error`) kalır: bütün boşluklar ondan önceki aşamalarda biter. `skip` verilirse canlıda boş değerli işlem sessizce puansız kalır.
   - Ağaç modelleri (RF, GBT) `StringIndexer` çıktısını kategori olarak tanır; `maxBins` en büyük kategori sayısından (+1, "keep" kategorisi) küçükse eğitim hata verir (örn. `P_emaildomain` ~60 kategori, varsayılan `maxBins` 32). Çözüm: `maxBins` ≥ en büyük kategori sayısı + 1, ya da `OneHotEncoder`.
   - Lojistik regresyonda kategori sütunları `OneHotEncoder` ile kodlanır (yoksa sıra numarası sayı gibi okunur).
3. En az üç modeli karşılaştırın (ÖNERİMİZ: `LogisticRegression`, `RandomForestClassifier`, `GBTClassifier`); sınıf ağırlığını deneyin (`weightCol`; ağırlık sütunu yalnız eğitimde, Pipeline girdisi değil). Her birinin doğrulama PR-AUC ve ROC-AUC'sini (`BinaryClassificationEvaluator`, `weightCol` **verilmeden**) tabloya yazın; parametreleri ve eğitim süresini not edin.
4. `CrossValidator` ve `TrainValidationSplit` **kullanılmaz**: ikisi de satırları rastgele böler ve geleceği geçmişe karıştırır. Birkaç parametre seçeneği doğrulama diliminde elle karşılaştırılır. Bellek: eğitim sırasında yalnız bu defter açık; her deneme ~1–2 dk.
5. Seçilen modeli ve gerekçesini karar notu olarak yazın.

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| Doğrulama dilimi | eğitim döneminin zamanca son %10'u; test verisine dokunulmadı |
| Karşılaştırma tablosu | ≥ 3 model; PR-AUC, ROC-AUC, parametreler, süre |
| PR-AUC büyüklüğü (yön gösterir, şart değildir) | ekipteki bellek denemesinde (işlem + kimlik tablosunun 403 sayısal sütunu, kategori sütunu yok, ayarsız, %80/%20 zamana göre) test PR-AUC: LR 0,19, RF 0,41, GBT 0,42. Davranış özellikleri ve ayarla bunun üstü beklenir; çok altındaysa (< 0,15) sızıntı ya da hata aranır. Çok üstündeyse (> 0,9) sızıntı (yasak sütun, test verisi) aranır. |
| Bellek | eğitim "Java heap space" olmadan biter |

---

### Görev A2-6 — Eşik seçimi ve test ölçümü

**Kısaca:** Model her işleme 0 ile 1 arasında bir puan verir; hangi puandan sonra "alarm" denileceğine (eşik) siz karar veriyorsunuz. Eşik düşükse çok sayıda yanlış alarm olur, yüksekse dolandırıcılıklar kaçar. Eşiği seçtikten sonra modeli saklanan test verisinde bir kez ölçersiniz; rapordaki asıl sonuç budur.

**Amaç:** Alarm eşiğini doğrulama diliminde seçmek ve modeli test döneminde **bir kez** ölçmek.
**İlgili:** Anlaşma 4.3 (`esik`, `metrikler_test`, "teslim edilen model eşiğin seçildiği modelin kendisidir").

**Yapılacaklar:**
1. Doğrulama diliminde skorları alın (`vector_to_array("olasilik")[1]`); eşik seçim yönteminizi uygulayın (ÖNERİMİZ: duyarlılık ≥ 0,70 şartıyla en yüksek kesinlik). Skor ≥ eşik → alarm. Aday eşikler: doğrulama skorlarının yüzdelikleri (örn. 1.000 eşit aralıklı yüzdelik, `approxQuantile`) ya da farklı skor değerleri; eşit kesinlikte daha yüksek duyarlılık veren seçilir. Hesap Spark'ta yapılır; yalnız eşik başına özet tablo pandas'a alınır.
2. Test dönemi için özellikleri **bütün veri üzerinde** hesaplayın (test işlemlerinin geçmişi eğitim döneminden gelir; canlı akıştaki ısınmanın karşılığı). Kontrol: Görev A2-7'deki ilk 1.000 işlem değerleri.
3. Test döneminde bir kez ölçün: PR-AUC, ROC-AUC; eşikte kesinlik, duyarlılık, F1, alarm oranı.
4. Ayrıca yalnızca **eğitimde hiç görülmemiş kartların** test işlemleri için aynı metrikler (ÖNERİMİZ; kart ezberi kontrolü).
5. Modeli eşiğin seçildiği haliyle kaydedin: `/proje/modeller/v1/model`. Bütün eğitim dönemiyle yeniden eğitirseniz eşiği yeniden seçin ve `notlar`a yazın.

**Kontrol / bitti şartı:**
| Kontrol | Beklenen |
|---|---|
| Test satırı / dolandırıcılık oranı | 118.108 / %3,44 |
| Eğitimde görülmemiş kartların test işlemi sayısı | 5.742 |
| Eşik | doğrulama diliminde seçildi (test verisine bakılmadı) |
| Metrik tablosu | genel + görülmemiş kartlar |

---

### Görev A2-7 — `model_bilgisi.json` ve `kontrol_ornekleri.csv` (v1)

**Kısaca:** Modelinizle birlikte iki dosya teslim ediyorsunuz: modelin tanıtım dosyası (`model_bilgisi.json`: hangi sütunları kullandığı, eşik, sonuçlar) ve ilk 1.000 test işleminin hesaplanmış bilgileri ile puanları (`kontrol_ornekleri.csv`). B2 bu ikinci dosyayla, canlı akışta hesaplanan puanların sizinkiyle aynı olduğunu kanıtlar.

**Amaç:** B2'nin modeli doğru kullanması ve eğitim–canlı tutarlılığının kanıtlanması için teslim dosyalarını yazmak.
**İlgili:** Anlaşma 4.3, 4.4 — **aynen uygulanır**.

**Yapılacaklar:**
1. `modeller/v1/model_bilgisi.json`: 4.3'teki bütün alanlar, gerçek değerlerle. `spark_surumu` `spark.version`'dan (3.5.10); `olusturma_zamani` UTC ISO-8601; `girdi_sutunlari` Pipeline'a giren sütunların tam listesi; `esik` ve `esik_secim_yontemi`; `metrikler_test`; `egitim` (eğitim döneminin tamamı: 472.432 satır, %3,51; modele gerçekten giren satır sayısı — %90 ve ilk 7 gün kararı sonrası — `notlar`'a) / `test` (118.108, %3,44); `notlar`: doğrulama dilimi, ilk 7 gün kararı, yeniden eğitim yapıldıysa açıklaması.
2. `modeller/v1/kontrol_ornekleri.csv`: test döneminin ilk 1.000 işlemi (`(TransactionDT, TransactionID)` sırasıyla); sütunlar `TransactionID`, 5 özellik, `skor`. **Tek dosya** (Spark'ın `.csv()` yazımı klasör üretir; 1.000 satır küçük olduğu için pandas ile tek dosya yazılır). Ondalıklar yuvarlanmaz (tam hassasiyet; B2 1e-6 farkla karşılaştırır). Ondalık ayırıcı nokta, sütun ayırıcı virgül, UTF-8, başlık satırı. Boş değerler boş hücre.
3. Yükleme testi (Görev A2-3 adım 7) v1 ile tekrarlanır.

**Kontrol / bitti şartı** (ilk 1.000 test işleminin özellikleri, bütün veri üzerinde hesaplanmış):
| Kontrol | Beklenen |
|---|---|
| Satır | 1.000 (ilk `TransactionID` 3459432, son 3460431) |
| Toplam `kart_islem_sayisi_1s` / `kart_islem_sayisi_24s` | 333 / 3.299 |
| En büyük `kart_islem_sayisi_1s` / `kart_islem_sayisi_24s` | 6 / 40 |
| `kart_tutar_ort_7g` boş satır sayısı | 210 |
| `kart_tutar_ort_7g` ortalaması (boşlar hariç, 4 ondalık) | 133.6340 |
| `son_islemden_gecen_sn` ortalaması (boşlar hariç, 2 ondalık) | 99764.74 |

Test döneminin tamamı (118.108 satır, bütün veri üzerinde): toplam 1s / 24s = 153.690 / 966.758; `kart_tutar_ort_7g` boş: 23.364.

| Kontrol | Beklenen |
|---|---|
| `model_bilgisi.json` alanları | 4.3'teki hepsi; `esik` 0–1 arası |
| `sema_surumu` / `ozellik_surumu` | `sema.json` → `surum` / `OZELLIK_SURUMU` ile aynı |
| `kontrol_ornekleri.csv` | 1.000 satır; ilk `TransactionID` 3459432; son 3460431 |

---

### Görev A2-8 — Sonuç grafikleri, baştan çalıştırma, teslim

**Kısaca:** Raporda ve sunumda model sonuçlarını gösterecek grafikleri çiziyor, defterinizi baştan sona çalıştırıp hatasız bittiğini gösteriyor ve işinizi teslim ediyorsunuz.

**Amaç:** Raporda ve sunumda model sonuçlarını gösterecek grafikler ve teslim.

**Yapılacaklar:**
1. En az 4 grafik (`/proje/model_egitimi/grafikler/`, 150 dpi PNG, Türkçe başlık ve eksenler): önerilen
   - Model karşılaştırması (doğrulama PR-AUC, çubuk).
   - Seçilen modelin test PR eğrisi (kesinlik–duyarlılık), eşik noktası işaretli.
   - Eşikte karışıklık matrisi (test).
   - Skor dağılımı: normal ve dolandırıcılık işlemleri ayrı (log ölçek).
   - Özellik önemleri (ağaç modeliyse; ilk 20), davranış özellikleri vurgulu.
   Grafik verisi Spark'ta özetlenir; yalnız küçük sonuç `toPandas()` ile alınır.
2. "Kernel → Restart Kernel and Run All Cells": hatasız; toplam süre not edilir.
3. Teslim (depoya): Git kullanan `a2-model` dalı + pull request; kullanmayan `BASLARKEN.md` adım 11'deki web yolu. Teslim notu (`00-CALISMA-KURALLARI.md` Bölüm 6) PR açıklamasına; ÖNERİMİZ maddelerinin her biri için kabul/değişiklik ve gerekçe.
4. `rapor_notlari/A2.md`: görev notları (karar notları özellikle: doğrulama dilimi, ilk 7 gün, model seçimi, eşik).

**Kontrol / bitti şartı:** Run All hatasız; teslim listesi (Bölüm 3) tam.

---

## 3. Teslim listesi

- [ ] `ortak/ozellikler.py` — **erken teslim** (Görev A2-2 sonunda); kontrol hücreleri defterde
- [ ] `modeller/v0/` — `model/`, `model_bilgisi.json`, `kontrol_ornekleri.csv` (**erken teslim**, Görev A2-3)
- [ ] `modeller/v1/` — `model/`, `model_bilgisi.json`, `kontrol_ornekleri.csv`
- [ ] `model_egitimi/a2_model.ipynb` — Run All hatasız
- [ ] `model_egitimi/grafikler/*.png` — en az 4
- [ ] Teslim notu (PR açıklaması); ÖNERİMİZ kararları; tutarlılık şartı sınaması (Anlaşma 3.3)
- [ ] `rapor_notlari/A2.md` (önerilir; final rapor bu notlardan yazılır)

## 4. Ek görev: sunumdaki model sonuçları

Sunumda model bölümü (1–2 slayt): sınıf dengesizliği ve neden PR-AUC; zamana göre doğrulama; model karşılaştırması; seçilen model, eşik ve test metrikleri; davranış özelliklerinin katkısı. Raporda kendi teknik bölümünüz: özellik tanımları ve eğitim–canlı tutarlılığı (Anlaşma 3), Pipeline, model seçimi, eşik, sonuçlar ve sınırlar (anonim sütunlar, kart ezberi).

## 5. Sık sorunlar

| Belirti | Ne yapılır |
|---|---|
| `fit` saatlerce sürüyor, tek çekirdek çalışıyor | Özellik tablosu kaydedilmeden eğitiliyor; her turda `applyInPandas` baştan çalışıyor. Görev A2-4 adım 2: `veri/ara/egitim_ozellikli.parquet`'e yazıp oradan okuyun. |
| "Java heap space" / konteyner kapandı | Başka defter, Kafka, Elasticsearch kapalı mı; `toPandas()` yapan büyük hücre var mı; ağaç sayısı/derinliği azaltın. `KURULUM.md` → "Sorun çıkarsa". |
| Defteri bıraktım ama bellek dolu / Spark yavaş | Tarayıcı sekmesini kapatmak Spark oturumunu kapatmaz: JupyterLab'de **Kernel → Shut Down All Kernels**. |
| `Imputer` "surrogate" / boş sütun hatası | O sütun seçilen parçada tamamen boş; parçayı büyütün ya da sütunu çıkarıp `notlar`a yazın. |
| `StringIndexer` canlıda/testte yeni değerde hata | `handleInvalid="keep"` verilmemiş. |
| `applyInPandas` şema hatası (tür uyuşmazlığı) | Şemadaki türler ile pandas sütunları uyumlu olmalı; sayım sütunu boş değer yüzünden `float64` olmuşsa hesapta hata var (sayımlar hiç boş olmaz). |
| `maxBins` hatası (RF/GBT) | Görev A2-5 adım 2. |
| `ModuleNotFoundError: ortak` | `ozellikler.py` `/proje/ortak/` altında değil ya da defter `/proje` dışından açılmış (Görev A2-0 adım 6). |
| `json.dumps` "not JSON serializable" | Durumda numpy türü var; `int(...)`, `float(...)` ile Python türüne çevirin. |
| PR-AUC şüpheli derecede yüksek | Yasak sütun girdide mi; bölme rastgele mi yapıldı (`randomSplit`, `CrossValidator`); eşik ya da model test verisine bakılarak mı seçildi. |
| B2 "sürüm uyuşmuyor" diyor | `model_bilgisi.json` → `sema_surumu` / `ozellik_surumu` güncel `sema.json` ve `OZELLIK_SURUMU` ile aynı mı. |
