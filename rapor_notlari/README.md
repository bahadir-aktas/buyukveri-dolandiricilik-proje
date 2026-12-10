# Rapor notları

Final rapor (hocaya teslim edilen teknik belge) bu notlardan yazılır: her rolün teknik bölümü ve "kim ne yaptı" katkı tablosu.

- Her rolün bir dosyası olur: `A1.md`, `A2.md`, `B1.md`, `B2.md` (yoksa ilk notunuzda oluşturun). **İsim yazılmaz** (depo herkese açık); isimler yalnızca final belgede yer alır.
- Notlar iş yapılırken yazılır, sona bırakılmaz. Her görev bitince ChatGPT "RAPOR NOTU"nu üretir (`paketler/00-CALISMA-KURALLARI.md` Bölüm 6), dosyanın sonuna yapıştırılır.
- Notlar **teknik** olur: yöntem, parametre, sayı, gerekçe. "Çok uğraştık", "çok şey öğrendik" gibi yansıtma cümleleri yazılmaz.
- Her not yeniden üretilebilir olur: hangi dosya/defter, hangi komut, hangi veri.

## Not türleri

### 1. İş notu (her görev sonunda)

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

### 2. Karar notu (bir seçim yapıldığında)

Yazılım mühendisliğindeki "mimari karar kaydı" (ADR) biçiminin kısa hali.

```
## <YYYY-AA-GG> · Karar · <başlık>
Tür: karar notu
Bağlam: (hangi sorun, hangi kısıtlar: bellek, süre, uyum, veri)
Seçenekler: (en az 2; her biri için artı / eksi)
Karar: (seçilen ve tek cümlelik gerekçe)
Sonuçlar: (olumlu ve olumsuz; neyi kolaylaştırdı, neyi zorlaştırdı)
Dayanak: (ölçüm notu, belge/kaynak bağlantısı)
Rapor paragrafı: (3–5 cümle)
```

### 3. Ölçüm notu (bir deney ya da ölçüm yapıldığında)

```
## <YYYY-AA-GG> · Ölçüm · <başlık>
Tür: ölçüm notu
Soru: (neyi öğrenmek istedik)
Düzen: (veri boyutu, sürümler, ayarlar, bellek, donanım)
Sonuç: (tablo)
Yorum: (1–2 cümle; sonuç hangi kararı etkiledi)
Yeniden üretme: (komut / dosya)
Rapor paragrafı: (3–5 cümle)
```

## Final raporda katkı tablosu

Bilimsel yayınlardaki katkı beyanı (CRediT) mantığıyla, tek tablo. Hücreye "Y" (yürüten) ya da "D" (destek) yazılır. İsimler yalnızca final belgede.

| İş | A1 | A2 | B1 | B2 |
|---|---|---|---|---|
| Veri hazırlama ve bölme | | | | |
| Veri tanıtım grafikleri | | | | |
| Davranış özellikleri (`ozellikler.py`) | | | | |
| Model eğitimi ve değerlendirme | | | | |
| Altyapı (Docker, Kafka, Elasticsearch, Kibana, Cassandra) | | | | |
| İşlem gönderici | | | | |
| Canlı puanlama (Structured Streaming) | | | | |
| Tutarlılık ve gecikme ölçümleri | | | | |
| Pano (Kibana) | | | | |
| Rapor yazımı ve birleştirme | | | | |
| Sunum ve demo videosu | | | | |

Katkılar depodaki commit ve pull request geçmişiyle de görülebilir (GitHub → Insights → Contributors).
