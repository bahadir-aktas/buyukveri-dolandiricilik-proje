# Bankacılık işlemlerinde gerçek zamanlı dolandırıcılık tespiti

Ders projesi (Bilgi Mühendisliği ve Büyük Veriye Giriş). Veri: IEEE-CIS Fraud Detection (Kaggle).

İşlemler Kafka'ya canlı akış gibi gönderilir, Spark Structured Streaming ile MLlib modeli her işleme risk skoru verir, sonuçlar Elasticsearch'e yazılır ve Kibana panosunda alarm olarak görünür.

## Nereden başlanır

1. **`ANLASMALAR.md`** — parçalar arasındaki bütün adlar ve biçimler (tek doğru kaynak). Önce bunu okuyun.
2. **`paketler/`** — her rolün ayrıntılı iş paketi.
3. **`altyapi/KURULUM.md`** — Docker kurulumu ve servislerin başlatılması.

## Klasörler

| Klasör | Rol | İçerik |
|---|---|---|
| `veri_hazirlama/` | A1 | Veri hazırlama defteri ve grafikleri |
| `ortak/` | A2 | `ozellikler.py` (davranış özellikleri; B2 de kullanır) |
| `model_egitimi/` | A2 | Model eğitim defteri ve grafikleri |
| `modeller/` | A2 | Kaydedilen modeller (`v0/`, `v1/`, ...) |
| `altyapi/` | B1 | Docker compose, Spark imajı, kurulum/sıfırlama betikleri, Elasticsearch şablonu |
| `gonderici/` | B1 | İşlemleri Kafka'ya gönderen program |
| `akis/` | B2 | Canlı puanlama programı |
| `veri/` | — | Veri dosyaları depoya konmaz (ekip Drive'ı); yalnızca `veri/temiz/sema.json` ve `veri/temiz/sutun_sozlugu.md` |

## Çalışma kuralları

- Herkes yalnızca kendi klasöründe çalışır. `ANLASMALAR.md` ve `ortak/` değişiklikleri `ANLASMALAR.md` Bölüm 7'ye göre yapılır.
- Teslim bu depoya yapılır: kendi dalınızdan pull request ya da GitHub web arayüzünden dosya yükleme.
