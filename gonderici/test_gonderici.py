# B1: gonderici.py testi (ANLASMALAR.md Anlaşma 2). A1'in dosyaları yerine anlaşmadaki biçimde küçük sahte veri üretir.
# Servisler açıkken, altyapi/ klasöründe:
#   docker compose --profile canli run --rm spark python3 /proje/gonderici/test_gonderici.py
# DİKKAT: Test sifirla.py'yi çalıştırır → Kafka'daki işlemler, islem-skorlari dizini ve ara kayıt silinir.
import json, os, re, subprocess, sys, tempfile, time
from datetime import datetime, timedelta, timezone
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from confluent_kafka import Consumer, TopicPartition
from confluent_kafka.admin import AdminClient

KAFKA, KONU = "kafka:29092", "islemler"
BURASI = os.path.dirname(os.path.abspath(__file__))
GONDERICI = os.path.join(BURASI, "gonderici.py")
SIFIRLA = os.path.join(BURASI, "..", "altyapi", "sifirla.py")
ISO_MS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$")
hatalar = []

def kontrol(ad, sart, ayrinti=""):
    print(("OK   " if sart else "HATA ") + ad + (f" ({ayrinti})" if ayrinti else ""), flush=True)
    if not sart: hatalar.append(ad)

def calistir(*arg, ortam=None):
    return subprocess.run([sys.executable, *arg], capture_output=True, text=True, env={**os.environ, **(ortam or {})})

# --- Sahte veri: anlaşmadaki sütunlar ve türler ---
def tablo(id0, dt):
    n = len(dt)
    card2 = np.where(np.arange(n) % 4 == 0, np.nan, 103.0)            # boşluk → null olmalı
    df = pd.DataFrame({
        "TransactionID": np.arange(id0, id0 + n, dtype="int64"),
        "TransactionDT": np.asarray(dt, dtype="int64"),
        "isFraud": (np.arange(n) % 7 == 0).astype("int32"),
        "TransactionAmt": np.round(np.linspace(5, 500, n), 3),
        "ProductCD": ["W", "C", None][0:1] * n,
        "card1": np.where(np.arange(n) % 2 == 0, 9300.0, 13926.0), "card2": card2,
        "card4": ["visa"] * n, "card6": ["debit"] * n, "addr1": np.nan,
        "C1": np.where(np.arange(n) % 5 == 0, np.nan, 1.0),
    })
    df["olay_zamani"] = pd.Timestamp("2017-12-01", tz="UTC") + pd.to_timedelta(df["TransactionDT"] - 86400, unit="s")
    df["kart_id"] = [f"{int(a)}|{'NA' if np.isnan(b) else int(b)}|NA|visa|NA|debit|NA" for a, b in zip(df.card1, df.card2)]
    return df

tur = {"TransactionID": "long", "TransactionDT": "long", "isFraud": "int", "TransactionAmt": "double", "ProductCD": "string",
       "card1": "double", "card2": "double", "card4": "string", "card6": "string", "addr1": "double", "C1": "double",
       "olay_zamani": "timestamp", "kart_id": "string"}
gun = 86400
egitim = tablo(1000, sorted(np.random.default_rng(42).integers(86400, 86400 + 10 * gun, 60)))   # 10 günlük eğitim
son = egitim.iloc[-1]
test = tablo(5000, [int(son.TransactionDT) + 60 + 20 * i for i in range(30)])                    # 30 test satırı, 20 sn arayla
klasor = tempfile.mkdtemp(prefix="gonderici_test_")
for ad, df in (("egitim", egitim), ("test", test)):
    os.makedirs(f"{klasor}/{ad}.parquet")
    # Spark gibi birden çok parça dosyası, karışık sırayla (gönderici sıralamalı)
    df = df[list(tur)]
    pq.write_table(pa.Table.from_pandas(df.iloc[len(df) // 2:], preserve_index=False), f"{klasor}/{ad}.parquet/part-00000.parquet")
    pq.write_table(pa.Table.from_pandas(df.iloc[:len(df) // 2], preserve_index=False), f"{klasor}/{ad}.parquet/part-00001.parquet")
    open(f"{klasor}/{ad}.parquet/_SUCCESS", "w").close()
sema = {"surum": "1", "egitim_satir": len(egitim), "test_satir": len(test),
        "sinir": {"son_egitim_TransactionDT": int(son.TransactionDT), "son_egitim_TransactionID": int(son.TransactionID)},
        "sutunlar": [{"ad": a, "tur": t, "zorunlu": True} for a, t in tur.items()]}
json.dump(sema, open(f"{klasor}/sema.json", "w"))
isinma_beklenen = int((egitim.TransactionDT >= son.TransactionDT - 7 * gun).sum())
ortam = {"VERI_KLASORU": klasor}

def mesajlar():
    c = Consumer({"bootstrap.servers": KAFKA, "group.id": f"test-gonderici-{time.time()}", "auto.offset.reset": "earliest",
                  "enable.auto.commit": False})
    c.subscribe([KONU]); m_ = []; bos = 0
    while bos < 5:
        m = c.poll(1.0)
        if m is None: bos += 1; continue
        if m.error(): continue
        bos = 0; m_.append((m.partition(), m.offset(), m.key().decode(), json.loads(m.value())))
    c.close(); return m_

# --- 1. Hızlı tam gönderim ---
kontrol("sıfırlama", calistir(SIFIRLA, "--evet").returncode == 0)
t0 = time.time()
r = calistir(GONDERICI, "--hiz-carpani", "200", ortam=ortam)                # 30 test satırı × 20 sn veri → ~2,9 sn gerçek
sure = time.time() - t0
kontrol("gonderici çıkış kodu 0", r.returncode == 0, (r.stdout + r.stderr).strip()[-300:])
m = mesajlar()
kontrol("mesaj sayısı = ısınma + test", len(m) == isinma_beklenen + len(test), f"{len(m)} / {isinma_beklenen}+{len(test)}")
isinma = [x for x in m if x[3].get("isinma") is True]
kontrol("ısınma sayısı = eğitimin son 7 günü", len(isinma) == isinma_beklenen, f"{len(isinma)} / {isinma_beklenen}")
kontrol("anahtar = kart_id", all(k == v["kart_id"] for _, _, k, v in m))
beklenen_alanlar = set(tur) | {"gonderim_zamani", "isinma"}
kontrol("alanlar = sema.json + gonderim_zamani + isinma", all(set(v) == beklenen_alanlar for *_, v in m))
for b in {p for p, *_ in m}:
    bm = sorted([x for x in m if x[0] == b], key=lambda x: x[1])
    sira = [(v["TransactionDT"], v["TransactionID"]) for *_, v in bm]
    kontrol(f"bölüm {b}: (TransactionDT, TransactionID) sırası", sira == sorted(sira))
    bayrak = [v["isinma"] for *_, v in bm]
    kontrol(f"bölüm {b}: önce ısınma sonra test", bayrak == sorted(bayrak, reverse=True))
v0 = next(v for *_, v in m if v["TransactionID"] == 5000)
kontrol("tamsayı alanlar JSON tamsayı", isinstance(v0["TransactionID"], int) and isinstance(v0["isFraud"], int))
kontrol("ondalık alan JSON sayı", isinstance(v0["TransactionAmt"], float))
kontrol("NaN → null", v0["card2"] is None and v0["addr1"] is None and v0["C1"] is None)
kontrol("olay_zamani ISO-8601 UTC milisaniyeli", all(ISO_MS.match(v["olay_zamani"]) for *_, v in m), v0["olay_zamani"])
dogru_zaman = (datetime(2017, 12, 1, tzinfo=timezone.utc) + timedelta(seconds=int(v0["TransactionDT"]) - 86400)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
kontrol("olay_zamani değeri doğru", v0["olay_zamani"] == dogru_zaman, f"{v0['olay_zamani']} / {dogru_zaman}")
kontrol("gonderim_zamani ISO-8601 UTC milisaniyeli", all(ISO_MS.match(v["gonderim_zamani"]) for *_, v in m))
kontrol("hız çarpanına uyuldu (≥ 2,5 sn)", sure >= 2.5, f"{sure:.1f} sn")
kontrol("test gönderim zamanları veriyle orantılı",
        (lambda ts: (ts[-1] - ts[0]).total_seconds() >= 2.5)(sorted(datetime.strptime(v["gonderim_zamani"], "%Y-%m-%dT%H:%M:%S.%fZ")
                                                               for *_, v in m if not v["isinma"])))

# --- 2. Konu boş değilse çalışmamalı (yarıda kalan gönderim kaldığı yerden devam ettirilmez) ---
r = calistir(GONDERICI, "--hiz-carpani", "100000", ortam=ortam)
kontrol("konu doluyken çalışmaz (çıkış kodu ≠ 0)", r.returncode != 0)
kontrol("konu doluyken mesaj eklenmez", len(mesajlar()) == len(m))

# --- 3. --en-fazla: test satırlarını sınırlar (ısınma tam gider) ---
calistir(SIFIRLA, "--evet")
r = calistir(GONDERICI, "--hiz-carpani", "100000", "--en-fazla", "5", ortam=ortam)
m3 = mesajlar()
kontrol("--en-fazla 5 → ısınma + 5 test", r.returncode == 0 and len(m3) == isinma_beklenen + 5, f"{len(m3)}")

# --- 4. --bekle: ısınmadan sonra test satırlarından önce bekler (B2'nin ısınma partisini işlemesi için) ---
calistir(SIFIRLA, "--evet")
r = calistir(GONDERICI, "--hiz-carpani", "100000", "--en-fazla", "3", "--bekle", "4", ortam=ortam)
m4 = mesajlar()
zaman = lambda v: datetime.strptime(v["gonderim_zamani"], "%Y-%m-%dT%H:%M:%S.%fZ")
son_isinma = max(zaman(v) for *_, v in m4 if v["isinma"]) if m4 else None
ilk_test = min((zaman(v) for *_, v in m4 if not v["isinma"]), default=None)
kontrol("--bekle 4 → ısınma ile ilk test mesajı arasında ≥ 4 sn", r.returncode == 0 and son_isinma and ilk_test and (ilk_test - son_isinma).total_seconds() >= 4,
        f"{(ilk_test - son_isinma).total_seconds():.1f} sn" if son_isinma and ilk_test else (r.stdout + r.stderr)[-200:])
kontrol("--bekle eksi değer → hata", calistir(GONDERICI, "--bekle", "-1", ortam=ortam).returncode != 0)

calistir(SIFIRLA, "--evet")
print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA")
sys.exit(1 if hatalar else 0)
