# B1: Gönderici — test dönemindeki işlemleri Kafka'ya canlı akış gibi gönderir (ANLASMALAR.md Anlaşma 2).
# Önce ısınma (eğitimin son 7 günü, en yüksek hızda, isinma=true), sonra test satırları (ayarlı hızda, isinma=false).
# Kullanım (servisler açık, sıfırlama yapılmış, B2 başlatılmış olmalı; altyapi/ klasöründe):
#   docker compose --profile canli run --rm spark python3 /proje/gonderici/gonderici.py [--hiz-carpani 1440] [--en-fazla N] [--bekle SN]
#   Seçenekler: --hiz-carpani 1440 (varsayılan; verinin 1 günü = 1 dakika), --en-fazla N (yalnız ilk N test satırı)
# Konu boş değilse çalışmaz: yarıda kalan gönderim kaldığı yerden devam ettirilmez, önce sifirla.py çalıştırılır.
import argparse, json, math, os, sys, time
from datetime import datetime, timezone
import pyarrow.compute as pc, pyarrow.parquet as pq
from confluent_kafka import Consumer, Producer, TopicPartition

KAFKA = os.environ.get("KAFKA_ADRESI", "kafka:29092")
VERI = os.environ.get("VERI_KLASORU", "/proje/veri/temiz")
KONU = "islemler"
ISINMA_SN = 7 * 86400
SIRA = [("TransactionDT", "ascending"), ("TransactionID", "ascending")]


def zaman_metni(d):
    """datetime → ISO-8601 UTC, milisaniyeli: 2018-04-20T02:55:00.000Z"""
    if d.tzinfo is not None:
        d = d.astimezone(timezone.utc)
    return d.strftime("%Y-%m-%dT%H:%M:%S.") + f"{d.microsecond // 1000:03d}Z"


def oku(ad, sutunlar, filtre=None):
    yol = os.path.join(VERI, f"{ad}.parquet")
    if not os.path.isdir(yol):
        sys.exit(f"HATA: {yol} yok (A1'in çıktısı).")
    tablo = pq.read_table(yol, columns=sutunlar, filters=filtre)
    return tablo.sort_by(SIRA)


def konu_bos_mu():
    c = Consumer({"bootstrap.servers": KAFKA, "group.id": "gonderici-denetim", "enable.auto.commit": False})
    try:
        # Sıfırlamadan hemen sonra yeni konunun bilgisi bir an gecikebilir: birkaç kez sor.
        for _ in range(10):
            bilgi = c.list_topics(KONU, timeout=10).topics.get(KONU)
            if bilgi is not None and bilgi.error is None and bilgi.partitions:
                break
            time.sleep(1)
        else:
            sys.exit(f"HATA: '{KONU}' konusu yok. Önce: python3 /proje/altyapi/hazirla.py")
        return all(c.get_watermark_offsets(TopicPartition(KONU, b), timeout=10)[1] == 0 for b in bilgi.partitions)
    finally:
        c.close()


def mesaj(satir, zaman_sutunlari, isinma):
    for ad in zaman_sutunlari:
        if satir[ad] is not None:
            satir[ad] = zaman_metni(satir[ad])
    for ad, deger in satir.items():
        if isinstance(deger, float) and (math.isnan(deger) or math.isinf(deger)):
            satir[ad] = None
    satir["gonderim_zamani"] = zaman_metni(datetime.now(timezone.utc))
    satir["isinma"] = isinma
    return json.dumps(satir, ensure_ascii=False, allow_nan=False).encode("utf-8")


def main():
    ap = argparse.ArgumentParser(description="İşlemleri Kafka'ya canlı akış gibi gönderir (Anlaşma 2).")
    ap.add_argument("--hiz-carpani", type=float, default=1440, help="1440 → verinin 1 günü gerçekte 1 dakika (varsayılan)")
    ap.add_argument("--en-fazla", type=int, default=None, help="yalnız ilk N test satırı (deneme için)")
    ap.add_argument("--bekle", type=float, default=0, help="ısınmadan sonra, test satırlarından önce beklenecek saniye "
                    "(B2 ısınma partisini bitirsin; gecikme ölçümü ve demo için; varsayılan 0)")
    a = ap.parse_args()
    if a.hiz_carpani <= 0:
        sys.exit("HATA: --hiz-carpani pozitif olmalı.")
    if a.bekle < 0:
        sys.exit("HATA: --bekle eksi olamaz.")

    with open(os.path.join(VERI, "sema.json"), encoding="utf-8") as f:
        sema = json.load(f)
    sutunlar = [s["ad"] for s in sema["sutunlar"]]
    zaman_sutunlari = [s["ad"] for s in sema["sutunlar"] if s["tur"] == "timestamp"]
    son_dt = int(sema["sinir"]["son_egitim_TransactionDT"])

    isinma = oku("egitim", sutunlar, [("TransactionDT", ">=", son_dt - ISINMA_SN)])
    test = oku("test", sutunlar)
    for ad, t in (("egitim", isinma), ("test", test)):
        if t.column_names != sutunlar:
            sys.exit(f"HATA: {ad}.parquet sütunları sema.json ile aynı değil.")
    if a.en_fazla is not None:
        test = test.slice(0, a.en_fazla)
    if not konu_bos_mu():
        sys.exit(f"HATA: '{KONU}' konusu boş değil. Yarıda kalan gönderim devam ettirilmez: "
                 "önce B2'yi durdurun, sifirla.py --evet çalıştırın, B2'yi başlatın, sonra göndericiyi.")

    hatalar = []
    p = Producer({"bootstrap.servers": KAFKA, "acks": "all", "enable.idempotence": True,
                  "max.in.flight.requests.per.connection": 5, "linger.ms": 5})

    def teslim(hata, _m):
        if hata is not None:
            hatalar.append(hata)

    def gonder(tablo, isinma_mi, hizli):
        n = 0
        dt0 = t0 = None
        for parca in tablo.to_batches(max_chunksize=2000):
            for satir in parca.to_pylist():
                if not hizli:
                    if dt0 is None:
                        dt0, t0 = satir["TransactionDT"], time.monotonic()
                    bekle = t0 + (satir["TransactionDT"] - dt0) / a.hiz_carpani - time.monotonic()
                    if bekle > 0:
                        p.poll(0)
                        time.sleep(bekle)
                deger = mesaj(satir, zaman_sutunlari, isinma_mi)
                while True:
                    try:
                        p.produce(KONU, key=satir["kart_id"].encode("utf-8"), value=deger, on_delivery=teslim)
                        break
                    except BufferError:
                        p.poll(0.1)
                p.poll(0)
                n += 1
                if hatalar:
                    sys.exit(f"HATA: Kafka teslim edemedi ({hatalar[0]}). Sıfırlayıp yeniden başlatın.")
                if n % 10000 == 0:
                    print(f"  {n} / {tablo.num_rows}", flush=True)
        return n

    try:
        print(f"Isınma: {isinma.num_rows} satır (eğitimin son 7 günü), en yüksek hızda...", flush=True)
        gonder(isinma, True, hizli=True)
        if p.flush(60) != 0:
            sys.exit("HATA: ısınma mesajları 60 sn içinde teslim edilemedi.")
        if a.bekle:
            print(f"Isınma gönderildi; test satırlarından önce {a.bekle:g} sn bekleniyor...", flush=True)
            time.sleep(a.bekle)
        sure = (pc.max(test["TransactionDT"]).as_py() - pc.min(test["TransactionDT"]).as_py()) / a.hiz_carpani if test.num_rows else 0
        print(f"Test: {test.num_rows} satır, hız çarpanı {a.hiz_carpani:g} (tahmini {sure / 60:.1f} dk)...", flush=True)
        gonder(test, False, hizli=False)
        kalan = p.flush(60)
    except KeyboardInterrupt:
        p.flush(10)
        sys.exit("Durduruldu. Gönderim yarıda kaldı: devam ettirilmez, sifirla.py ile baştan başlayın.")
    if kalan != 0 or hatalar:
        sys.exit(f"HATA: {kalan} mesaj teslim edilemedi ({hatalar[:1]}).")
    print(f"Bitti: {isinma.num_rows} ısınma + {test.num_rows} test mesajı teslim edildi.")


if __name__ == "__main__":
    main()
