# Demo senaryosu

**Durum:** Taslak 1 (2026-12-11). Windows'ta deneme modeliyle (2026-12-11) ve B2'nin akışı + A2'nin asıl modeli v1 ile (2026-12-14) prova edildi (Bölüm 6). Son hali seçilen hızla (Görev B1-6) demo bilgisayarında yeniden prova edilip güncellenir.
**Sahibi:** B1 (akış adımlarında B2 katkı verir). Görev: `paketler/B1-altyapi.md` → Görev B1-8.
**Süre hedefi:** Canlı kısım en fazla ~4 dakika (sunumun tamamı 10 dakika).

Bütün komutlar `altyapi/` klasöründe, bir terminalde çalıştırılır (Mac: Terminal; Windows: PowerShell). Komutlar iki sistemde aynıdır.

---

## 1. Bir gün önce

- [ ] İmaj demo bilgisayarında derlenmiş: `docker image ls buyukveri-spark` → `buyukveri-spark:2` var. Demo günü internet gerekmez; derlemeyi demo günü yapmayın.
- [ ] Docker belleği **10 GB** (Docker Desktop → Settings → Resources → Advanced → Memory limit).
- [ ] `veri/temiz/` A1'in son dosyaları; `modeller/v1/` altında A2'nin asıl modeli (A2 daha sonraki bir sürüm verdiyse onun klasörü). Akış komutu modeli `-e MODEL_KLASORU=/proje/modeller/v1` ile yükler (Bölüm 2 adım 3); verilmezse v0 yüklenir.
- [ ] Bilgisayarın uyku/ekran koruyucu ayarı kapalı; bildirimler kapalı (Rahatsız Etme).
- [ ] Bölüm 2 ve 3 baştan sona bir kez prova edildi (süreler Bölüm 6'ya yazıldı).

## 2. Demodan önce (sunum başlamadan ~5 dk)

1. Servisleri açın (kapalıyken ~75 sn; açıksa hemen biter):
   ```
   docker compose --profile canli up -d --wait
   ```
2. Hazırlık ve sıfırlama (birkaç saniye; sıfırlama önceki provanın kayıtlarını siler):
   ```
   docker compose --profile canli run --rm spark python3 /proje/altyapi/hazirla.py
   docker compose --profile canli run --rm spark python3 /proje/altyapi/sifirla.py --evet
   ```
   Son satırlar: `Hazır.` ve `Sıfırlandı.`
3. **Terminal 1 — akış.** B2'nin akışını A2'nin asıl modeliyle başlatın (~20 sn'de `Akış başladı` yazar; konu boş olduğu için sonra bekler; model klasörü Bölüm 1'deki klasör):
   ```
   docker compose --profile canli run --rm -e MODEL_KLASORU=/proje/modeller/v1 spark python3 /proje/akis/puanlama.py
   ```
4. **Tarayıcı — pano.** Açın ve tam ekran yapın (pano boş görünür; normal):
   http://localhost:5601/app/dashboards#/view/dolandiricilik-pano
5. **Terminal 2 — gönderici.** Komutu yazın ama **Enter'a basmayın** (Bölüm 3 adım 2).
6. **Terminal 3 — Cassandra.** Bölüm 3 adım 4'teki sorguyu yazın, `<kart_id>` yerine demoda seçilecek kart gelecek.
7. Ekran düzeni: solda tarayıcı (pano), sağda üst üste Terminal 2 ve 3. Terminal yazısını büyütün (Cmd/Ctrl +).

## 3. Demo sırasında (~4 dk)

| # | Ne yapılır | Ne söylenir / ekranda ne görünür | Süre |
|---|---|---|---|
| 1 | Panoyu gösterin | "Bankanın işlemleri canlı geliyormuş gibi Kafka'ya gönderilecek; Spark her işlemi puanlayıp buraya ve Cassandra'ya yazacak." Pano şu an boş. | 15 sn |
| 2 | Terminal 2'de Enter | Gönderici önce ısınmayı (eğitimin son 7 günü) gönderir, sonra 40 sn bekler: akış bu sürede kartların geçmişini öğrenir. Bu sırada blok şemayı anlatın. | ~50 sn |
| 3 | Panoyu izleyin | "Puanlanan işlem" ve "Alarm" sayıları artar, "Skor dağılımı" ve zaman serisi dolar, "Son alarmlar" tablosuna kayıtlar düşer; "Gecikme medyanı" ve "Gecikme p95" kutuları uçtan uca süreyi gösterir; "Model canlıda" tablosu yakalanan ve kaçırılan dolandırıcılıkları gösterir. | ~2 dk |
| 4 | Terminal 3'te kartın geçmişi | "Son alarmlar" tablosundan bir `kart_id` kopyalayın, sorguya yapıştırıp Enter: o kartın işlemleri en yeni üstte, skor ve alarm bilgisiyle gelir. | ~30 sn |
| 5 | Kapanış | Terminal 2'de gönderim sürüyorsa Ctrl+C. "Sistem işlem başına birkaç saniyede risk skoru ve alarm üretiyor." | 10 sn |

**Adım 2 — gönderici** (hız ve işlem sayısı Görev B1-6'da kesinleşir; aşağıdaki değerler provadaki değerlerdir):
```
docker compose --profile canli run --rm spark python3 /proje/gonderici/gonderici.py --hiz-carpani 2000 --en-fazla 9000 --bekle 40
```
Provada hız 2000'de dakikada ~3.500 işlem geldi; `--en-fazla 9000` ≈ 2,5 dk akış. Asıl modelle (v1) bu bilgisayarda 2000'de p95 5 sn'yi aştı, 1440 sınırda, 720 şartı sağladı (Bölüm 6); hız demo bilgisayarında seçilir. 720'de dakikada ~1.500 işlem gelir: 2,5 dk için `--en-fazla 3800`, değişirse `--en-fazla` de süreye göre ayarlanır.

**Adım 4 — Cassandra sorgusu** (`ANLASMALAR.md` 5.3):
```
docker compose exec cassandra cqlsh -e "SELECT olay_zamani, transactionid, skor, alarm FROM dolandiricilik.islem_skorlari WHERE kart_id='<kart_id>' LIMIT 10;"
```
`kart_id` içinde `|` işaretleri vardır (ör. `9917|142|185|visa|138|debit|NA`); tırnakların içinde kaldığı sürece sorun olmaz. Yanıt 2–3 sn'de gelir.

## 4. Demodan sonra

- Terminal 1'de akışı Ctrl+C ile durdurun (günlükteki `py4j` uyarıları zararsızdır).
- Servisleri durdurun: `docker compose --profile canli stop`

## 5. Aksilik olursa

| Belirti | Ne yapılır |
|---|---|
| Gönderici "konu boş değil" der | Sıfırlama unutulmuş: Terminal 1'de akışı durdurun, `sifirla.py --evet`, akışı yeniden başlatın, göndericiyi yeniden çalıştırın (~30 sn kayıp). |
| Pano boş kalıyor | Sağ üstteki zaman aralığı "Last 15 minutes" mı? Terminal 1'de `parti ...` satırları akıyor mu? Akmıyorsa akış durmuş olabilir: yedeklere geçin. |
| Bir servis açılmıyor / bilgisayar donuyor | Canlı gösterimi bırakın, `altyapi/demo_yedek/` görüntülerini gösterin. |
| Panodaki "Eşik (model)" provadakinden farklı | Akış yanlış modeli yüklemiş olabilir (komutta `-e MODEL_KLASORU=...` unutulursa v0 yüklenir): akışı durdurun, `sifirla.py --evet`, akışı Bölüm 2 adım 3'teki komutla yeniden başlatın. |
| Cassandra sorgusu "0 rows" | `kart_id` eksik kopyalanmış olabilir (tamamı, dikey çizgi işaretleriyle); tablodan yeniden kopyalayın. |

Yasak: demo sırasında `test_altyapi.py` ya da `test_gonderici.py` çalıştırmak (sıfırlama yaparlar); panonun ayarlarını değiştirip kaydetmek.

## 6. Prova notları

| Tarih | Bilgisayar | Akış / model | Hız | Sonuç |
|---|---|---|---|---|
| 2026-12-11 | Windows (Ryzen 5 3600, Docker 10 GB) | B2'nin akışı hazır olmadığı için aynı girdi/çıktılı deneme akışı; deneme modeli | 2000, `--en-fazla 12000 --bekle 60` | Sorunsuz. 12.000 / 12.000 kayıt ES'de ve Cassandra'da; 529 alarm; gecikme medyan 2,5 sn, p95 3,7 sn (pano tarayıcıda açıldı; sekmenin ön planda kaldığı denetlenmedi). |
| 2026-12-14 | Windows (aynı) | B2'nin akışı (`akis/puanlama.py`); A2'nin asıl modeli v1 (panoda "Eşik (model)" 0.566) | 2000, `--en-fazla 6000 --bekle 20` | Sorunsuz. 6.000 / 6.000 kayıt ES'de ve Cassandra'da; 528 alarm; akış günlüğünde hata yok. Gecikme medyan 3,5 sn, **p95 5,8 sn**: asıl modelle hız 2000'de p95 ≤ 5 sn şartı sağlanmadı (deneme modeliyle 3,7 sn idi). Aynı gün ayrı ölçümde (3.000 işlem, iki koşu): 1440'ta p95 4,7 ve 7,2 sn (sınırda), 720'de 3,8 ve 4,1 sn (sağlandı) (`rapor_notlari/B1.md`); hız demo bilgisayarında seçilir (Görev B1-6). Yedek görüntüler bu koşudan (`altyapi/demo_yedek/`). Adım süreleri ölçülmedi. |

Adım süreleri (2026-12-11 provası):

| Adım | Süre |
|---|---|
| `up -d --wait` (servisler zaten açıktı) | 1 sn (kapalıyken ~75 sn, `KURULUM.md` Adım 6) |
| `hazirla.py` / `sifirla.py --evet` | 3 sn / 2 sn |
| Akışın açılması (`Akış başladı`) | 19 sn |
| Gönderici: ısınmanın gönderilmesi | 4 sn |
| Akışın ısınma partisini bitirmesi | ~30 sn (bu yüzden `--bekle 40` yeterli; provada 60 kullanıldı) |
| Göndericiyi başlatmaktan panodaki ilk kayda | 71 sn (`--bekle 60` ile; `--bekle 40` ile ~50 sn beklenir) |
| 12.000 test işlemi, hız 2000 | 3 dk 26 sn |
| Cassandra sorgusu | 2 sn |
| Akışın durdurulması | 4 sn |

Yapılacak: B2'nin akışı ve A2'nin asıl modeliyle, demo bilgisayarında, seçilen hızla yeniden prova; tablolara yeni satır (panodaki "Eşik (model)" değerini de yazın: demo günü doğru modelin yüklendiği buna bakılarak anlaşılır).
