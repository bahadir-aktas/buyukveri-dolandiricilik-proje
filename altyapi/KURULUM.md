# Kurulum (Taslak 3, 2026-12-11: Kibana panosu)

Bu belge, proje ortamını kendi bilgisayarınızda kurmayı anlatır. Herkes aynı Docker imajını kullanır; Spark, Java ya da Python'u bilgisayarınıza ayrıca kurmayın (sürüm farkı modeli açılmaz yapar).

- **A1, A2:** Adım 1–5 yeter (yalnız Spark + JupyterLab).
- **B1, B2 ve demo bilgisayarı:** Adım 1–6.

Komutlar terminalde çalıştırılır: Windows'ta PowerShell, Mac'te Terminal.

## 1. Bilgisayar şartları

| Şart | Değer |
|---|---|
| Bellek (RAM) | En az 12 GB (16 GB önerilir) |
| Boş disk | En az 30 GB |
| Windows | Windows 11 sürüm 23H2 (derleme 22631) ya da sonrası; Home olur. Windows 10 ise sürüm 22H2 (derleme 19045) olmalı; Docker yalnızca Microsoft'un hâlâ desteklediği Windows sürümlerini destekler, sorun çıkarsa ekip grubuna yazın. Sürümü görmek için: `winver`. Görev Yöneticisi → Performans → CPU'da "Sanallaştırma: Etkin" yazmalı; yazmıyorsa BIOS'tan açılır. |
| Mac | Apple Silicon (M1 ve sonrası) ya da Intel; macOS güncel |

## 2. Docker Desktop

1. https://www.docker.com/products/docker-desktop/ adresinden indirip kurun. Windows'ta kurulumda **"Use WSL 2"** seçili olsun.
2. Docker'a ayrılan bellek:
   - **Windows:** Bellek Docker Desktop ekranından değil, dosyayla ayarlanır. `C:\Users\<kullanıcı adınız>\.wslconfig` dosyasını oluşturun ve şunu yazın (A tarafı en az `8GB`, B tarafı `10GB`). Dosyanın uzantısı **olmamalı**: Not Defteri'nde Farklı Kaydet → "Kayıt türü: Tüm Dosyalar" → ad olarak `".wslconfig"` (tırnaklarla) yazın; yoksa `.wslconfig.txt` olur ve ayar sessizce çalışmaz.
     ```
     [wsl2]
     memory=8GB
     ```
     (Bu A tarafı içindir. B tarafı `memory=10GB` yazar.)
     Sonra PowerShell'de `wsl --shutdown` çalıştırın ve Docker Desktop'ı yeniden açın.
   - **Mac:** Docker Desktop → Settings → Resources → Advanced → **Memory limit**: A tarafı en az 8 GB, B tarafı 10 GB → "Apply & restart". (Varsayılan, bilgisayar belleğinin yarısıdır; 16 GB'lık Mac'te 8 GB → B tarafı için yetmez.)
3. Kontrol: `docker run --rm hello-world` → "Hello from Docker!" yazmalı. (Windows'ta Docker en az WSL 2.1.5 ister; WSL ile ilgili bir hata verirse PowerShell'de `wsl --update` çalıştırıp bilgisayarı yeniden başlatın.)

## 3. Proje klasörü

- Depoyu (proje klasörünü) normal diskinize koyun. Yolda **Türkçe karakter, boşluk ve OneDrive/iCloud/Drive klasörü olmasın** (örn. Windows `C:\proje\dolandiricilik`, Mac `~/proje/dolandiricilik`). `BASLARKEN.md`'yi izlediyseniz bu bölüm zaten yapıldı.
- Ekipte elden paylaşılan iki ham zip'i (`train_transaction.csv.zip`, `train_identity.csv.zip`) açmadan `veri/ham/` klasörüne koyun ve SHA-256'larını `BASLARKEN.md` adım 5'teki (aynı değerler `ANLASMALAR.md`'de) değerlerle karşılaştırın (Windows: `Get-FileHash <dosya> -Algorithm SHA256 | Format-List`, Mac: `shasum -a 256 <dosya>`). Temiz veri (`veri/temiz/`) A1'in defteri çalıştırılarak üretilir.
- Konteynerin içinde proje klasörü her zaman `/proje` olarak görünür.

## 4. İmajı derleme (bir kez; ~5 dk, internet gerekir)

Proje klasöründeki `altyapi/` klasörüne geçip:

```
docker compose build
```

Kontrol (her satır `OK`, son satır `SONUÇ: BAŞARILI` olmalı):

```
docker compose run --rm spark python3 /proje/altyapi/imaj/imaj_test.py
```

`HATA` ya da `Traceback` görürseniz durun ve çıktının tamamını ekip grubuna yazın.

**İmaj güncellenince (örn. 2026-12-10, sürüm 2: Cassandra eklentileri):** depoyu güncelledikten sonra aynı iki komutu yeniden çalıştırın. Önceden derlediyseniz ~1 dk sürer (değişmeyen kısımlar hazır gelir). Unutursanız `docker compose up` eksik imajı kendisi derler. Eski imaj (`buyukveri-spark:1`) kullanılmaz; yer açmak isterseniz `docker image rm buyukveri-spark:1`.

## 5. A tarafı: Spark + JupyterLab

```
docker compose up -d
```

Tarayıcınızı açıp adres çubuğuna http://localhost:8888 yazın (kendiliğinden açılmaz; parola yok). Defterleriniz proje klasörünüze kaydedilir.
Durdurmak için: `docker compose stop`. Tekrar başlatmak için: `docker compose up -d`.

## 6. B tarafı ve demo: bütün servisler

```
docker compose --profile canli up -d --wait
```

Bütün servisler hazır olunca komut biter (~75 sn; en geç açılan Cassandra'dır). Adresler:

| Servis | Bilgisayardan | Docker ağı içinden (Spark konteyneri) |
|---|---|---|
| JupyterLab | http://localhost:8888 | — |
| Kafka | `localhost:9092` | `kafka:29092` |
| Elasticsearch | http://localhost:9200 | `http://elasticsearch:9200` |
| Kibana | http://localhost:5601 | — |
| Cassandra | `localhost:9042` | `cassandra:9042` (Spark'ta ayarlı) |

Cassandra'daki kayıtlara bakmak için: `docker compose exec cassandra cqlsh` (çıkmak: `exit`).

Durdurmak için: `docker compose --profile canli stop` (veriler kalır).

İlk kurulumda bir kez (tekrar çalıştırmak zararsız; imaj sürüm 2'ye geçince ve pano güncellenince de bir kez): Kafka'da `islemler` konusunu (3 bölüm), Elasticsearch'te `islem-skorlari-sablonu` dizin şablonunu, Cassandra'da `dolandiricilik.islem_skorlari` tablosunu ve Kibana'da canlı panoyu (`altyapi/kibana/pano.ndjson`) kurar. Panoda Kibana'dan elle yaptığınız değişiklikler bu komutla silinir.

```
docker compose --profile canli run --rm spark python3 /proje/altyapi/hazirla.py
```

Canlı akışı sıfırdan başlatmak için (önce B2'nin akışı durdurulur; Kafka'daki işlemler, `islem-skorlari` dizini ve ara kayıt silinir, Cassandra tablosu boşaltılır):

```
docker compose --profile canli run --rm spark python3 /proje/altyapi/sifirla.py --evet
```

Sonra B2 başlatılır, ardından gönderici. Gönderici önce ısınmayı (eğitimin son 7 günü) gönderir, sonra test işlemlerini (varsayılan hız: verinin 1 günü = 1 dakika). A1'in dosyaları (`veri/temiz/`) gerekir; konu boş değilse çalışmaz:

```
docker compose --profile canli run --rm spark python3 /proje/gonderici/gonderici.py
```

Canlı pano: http://localhost:5601/app/dashboards#/view/dolandiricilik-pano (son 15 dakikayı gösterir, 5 sn'de bir yenilenir; kayıt görünmüyorsa sağ üstten zaman aralığını genişletin).

Kısa deneme için: `... gonderici.py --en-fazla 500` (yalnız ilk 500 test işlemi). Durdurmak: Ctrl+C; yarıda kalan gönderim devam ettirilmez, sıfırlamayla baştan başlanır. Göndericinin testi (sıfırlama yapar!): `docker compose --profile canli run --rm spark python3 /proje/gonderici/test_gonderici.py`. Altyapının doğru kurulduğunu sınamak için (sıfırlama yapar!): `docker compose --profile canli run --rm spark python3 /proje/altyapi/test_altyapi.py` → son satır `SONUÇ: BAŞARILI`.

## Yasaklar ve uyarılar

- **`docker compose down -v`, `docker volume prune -a` ve Docker Desktop'ın "Clean / Purge data" ya da "Reset to factory defaults" seçenekleri yasak:** Kafka, Elasticsearch, Cassandra ve canlı akışın ara kayıt verilerini siler. Canlı akışı baştan başlatmak gerekiyorsa sıfırlama betiği kullanılır (B1).
- `pip install` ile paket kurmak/güncellemek yasak; bütün paketler imajda sabit sürümlerle gelir.
- Proje klasöründeki `ara_kayit/` klasörü boş görünür; bu normaldir (içerik Docker biriminde durur, JupyterLab'de görünür).
- Aynı anda yalnız **bir** Spark oturumu (defter ya da canlı akış) açık olsun; Spark kullanan ve `docker compose run` ile çalıştırılan betikler (örn. `imaj_test.py`) de ayrı bir Spark oturumu sayılır; `hazirla.py`, `sifirla.py` ve gönderici Spark kullanmaz: iki oturum Spark konteynerinin bellek sınırını aşar ve konteyner (Jupyter dahil) kapanır. Bütün servisler açıkken (`--profile canli`) model eğitilmez; eğitim yalnız Spark açıkken yapılır.

## Sorun çıkarsa

| Belirti | Neden / çözüm |
|---|---|
| `docker: command not found` / bağlanamıyor | Docker Desktop açık değil; açıp tekrar deneyin. Windows'ta kurulumdan sonra yeni terminal açın. |
| localhost:8888 açılmıyor | Konteyner yeni başladıysa 10–20 sn bekleyin; `docker compose ps` ile `spark` servisinin çalıştığına bakın. |
| "port is already allocated" | Aynı porttan başka bir program/konteyner kullanıyor; önceki konteynerleri `docker compose stop` ile durdurun. |
| Spark yazarken "Mkdirs failed" / "Permission denied" (Windows) | Klasörü Docker oluşturmuş (örn. compose'a iç içe ek bağlama eklenince); Docker'ın oluşturduğu klasörlere konteyner yazamaz. Klasörleri Gezgin'den ya da JupyterLab'den oluşturun. Düzeltme: `docker compose run --rm -u root spark chmod 777 /proje/<klasör>` |
| `up --wait` Cassandra'da uzun bekliyor ya da "unhealthy" | Cassandra ~1 dk'da açılır; bellek azsa daha geç. `docker compose logs cassandra` son satırlarına bakın; Docker belleği 10 GB mı (Adım 2)? |
| `hazirla.py` "Cassandra 120 sn içinde yanıt vermedi" | Cassandra henüz açılmadı: `docker compose --profile canli up -d --wait` bitince yeniden çalıştırın. |
| `hazirla.py` "Kibana 120 sn içinde yanıt vermedi" ya da "Kibana panosu yüklenemedi" | Kibana henüz açılmadı ya da bellek yetmedi: `docker compose ps` ile `kibana` servisinin "healthy" olduğuna bakın, sonra yeniden çalıştırın. |
| Spark "Java heap space" ya da konteyner kendiliğinden kapanıyor | Bellek yetmiyor: Docker'a ayrılan belleği kontrol edin (Adım 2), açık Spark oturumlarını kapatın. Konteyner kapandıysa yeniden başlatın: `docker compose up -d` (B tarafı: `docker compose --profile canli up -d --wait`). |
