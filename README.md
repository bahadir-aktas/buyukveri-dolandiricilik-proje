# Bankacılık işlemlerinde gerçek zamanlı dolandırıcılık tespiti

Ders projesi (Bilgi Mühendisliği ve Büyük Veriye Giriş). Veri: IEEE-CIS Fraud Detection (Kaggle).

İşlemler Kafka'ya canlı akış gibi gönderilir, Spark Structured Streaming ile MLlib modeli her işleme risk skoru verir, sonuçlar Elasticsearch'e yazılır ve Kibana panosunda alarm olarak görünür; puanlanmış işlemlerin kalıcı kaydı Cassandra'da tutulur.

## Nereden başlanır

**İlk kez mi geldiniz? → [`BASLARKEN.md`](BASLARKEN.md)** sayfasını açın ve sırayla izleyin: indirme, kurulum, ChatGPT Projesi, görevler ve teslim adım adım anlatılır.

**Sizin okumanız gerekenler yalnızca şunlar:** `BASLARKEN.md` ve kendi rol paketinizin (`paketler/`) **0. bölümü** (ChatGPT kurulumu) ile **1. bölümü**. Görevlerin ayrıntısını ChatGPT size adım adım anlatır.

Depodaki diğer belgeler çoğunlukla ChatGPT içindir (siz onları ChatGPT Projenize yüklersiniz, okumanız gerekmez):
- **`ANLASMALAR.md`** — parçalar arasındaki bütün adlar ve biçimler (tek doğru kaynak; çelişkide bu geçerlidir).
- **`paketler/`** — her rolün görevleri (`00-CALISMA-KURALLARI.md`: ChatGPT'nin çalışma kuralları).
- **`altyapi/KURULUM.md`** — Docker kurulumu; `BASLARKEN.md` adım 6 sizi buraya yönlendirir.
- **`rapor_notlari/`** — final rapor için teknik notlar (her rol kendi dosyasına; biçim `rapor_notlari/README.md`).

## Klasörler

| Klasör | Rol | İçerik |
|---|---|---|
| `veri_hazirlama/` | A1 | Veri hazırlama defteri ve grafikleri |
| `ortak/` | A2 | `ozellikler.py` (davranış özellikleri; B2 de kullanır) |
| `model_egitimi/` | A2 | Model eğitim defteri ve grafikleri |
| `modeller/` | A2 | Kaydedilen modeller (`v0/`, `v1/`, ...) |
| `altyapi/` | B1 | Docker compose, Spark imajı, kurulum/sıfırlama betikleri, Elasticsearch şablonu, Cassandra tablosu, Kibana panosu, demo senaryosu (`DEMO.md`) |
| `gonderici/` | B1 | İşlemleri Kafka'ya gönderen program |
| `akis/` | B2 | Canlı puanlama programı |
| `rapor_notlari/` | Herkes | Teknik rapor notları (iş, karar, ölçüm) |
| `veri/` | — | Veri dosyaları depoya konmaz: ham zip'ler ekipte elden paylaşılır, temiz veri A1'in defteri çalıştırılarak üretilir; depoda yalnızca `veri/temiz/sema.json` ve `veri/temiz/sutun_sozlugu.md` olur (A1'in erken teslimiyle eklenir; o zamana kadar `veri/` klasörü depoda yoktur) |

## Çalışma kuralları

- Herkes yalnızca kendi klasöründe çalışır. `ANLASMALAR.md` ve `ortak/` değişiklikleri `ANLASMALAR.md` Bölüm 7'ye göre yapılır.
- Teslim bu depoya yapılır: kendi dalınızdan pull request ya da GitHub web arayüzünden dosya yükleme.
