# Görev B2-2 testi: durumlu canlı özellikler (ozellik_ekle) = toplu hesap (Anlaşma 3.3 tutarlılık şartı). Servis gerekmez.
# Dosya akış kaynağıyla birden çok mikro-parti çalıştırır; akışı durdurup aynı ara kayıttan yeniden başlatır.
# Gerekir: ortak/ozellikler.py (A2'ninki ya da B2'nin geçici sürümü).
#   docker compose run --rm spark python3 /proje/akis/test_b2_2_ozellik.py
import json, math, os, sys, tempfile, time, traceback
import numpy as np, pandas as pd
from pyspark.sql import SparkSession

hatalar = []
def kontrol(ad, sart, ayrinti=""):
    print(("OK   " if sart else "HATA ") + ad + (f" ({ayrinti})" if ayrinti else ""), flush=True)
    if not sart: hatalar.append(ad)

try:
    from ortak.ozellikler import OZELLIK_SUTUNLARI, bos_durum, ozellik_hesapla
except ImportError as e:
    kontrol("ortak/ozellikler.py içe aktarılabilir", False, f"{e} — A2'nin dosyası ya da B2'nin geçici sürümü gerekli"); print("SONUÇ: 1 HATA"); sys.exit(1)
from akis import puanlama as p

spark = SparkSession.builder.appName("test_b2_2").getOrCreate()
SEMA = {"surum": "t", "sutunlar": [
    {"ad": "TransactionID", "tur": "long", "zorunlu": True}, {"ad": "TransactionDT", "tur": "long", "zorunlu": True},
    {"ad": "olay_zamani", "tur": "timestamp", "zorunlu": True}, {"ad": "isFraud", "tur": "int", "zorunlu": True},
    {"ad": "TransactionAmt", "tur": "double", "zorunlu": True}, {"ad": "kart_id", "tur": "string", "zorunlu": True}]}

# --- Sahte işlemler: 4 kart, 10 gün, aynı saniyede işlemler var ---
rng = np.random.default_rng(42)
satirlar = []; tid = 1000
for kart in ["A|1", "B|2", "C|3", "D|4"]:
    dts = np.sort(rng.integers(86400, 86400 + 10 * 86400, 45))
    dts[5] = dts[4]; dts[20] = dts[19]            # aynı saniye
    for dt in dts:
        tid += 1
        satirlar.append({"TransactionID": tid, "TransactionDT": int(dt), "isFraud": 0, "TransactionAmt": float(round(rng.uniform(1, 500), 2)), "kart_id": kart})
df = pd.DataFrame(satirlar).sort_values(["TransactionDT", "TransactionID"]).reset_index(drop=True)
def iso(dt): return (pd.Timestamp("2017-12-01", tz="UTC") + pd.Timedelta(seconds=int(dt) - 86400)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
def jsonl(parca, isinma):
    return "\n".join(json.dumps({**r, "olay_zamani": iso(r["TransactionDT"]), "gonderim_zamani": "2026-12-20T14:00:00.000Z", "isinma": isinma})
                     for r in parca.to_dict("records")) + "\n"
parcalar = np.array_split(df, 6)                  # 5 parça ilk akışta, 6. parça yeniden başlatmada
kaynak = tempfile.mkdtemp(); ara = tempfile.mkdtemp()
def yaz(i, metin):
    yol = f"{kaynak}/parca_{i:02d}.json"; open(yol, "w").write(metin); os.utime(yol, (1_000_000 + i, 1_000_000 + i))
for i in range(5):
    metin = jsonl(parcalar[i], isinma=(i == 0))
    if i == 2: metin += "bozuk satır\n"
    yaz(i, metin)

turler = {}
def calistir(ad):
    # foreachBatch: gerçek akıştaki gibi (bellek çıkışı ara kayıttan devam etmeyi desteklemez)
    toplanan = []
    def topla(parti, parti_no):
        turler.update({f.name: f.dataType.simpleString() for f in parti.schema.fields})
        toplanan.append(parti.toPandas())
    akis = spark.readStream.schema("value string").option("maxFilesPerTrigger", 1).text(kaynak)
    q = (p.ozellik_ekle(p.mesajlari_coz(akis, SEMA)).writeStream.foreachBatch(topla)
         .option("checkpointLocation", ara).trigger(availableNow=True).start())
    q.awaitTermination()
    return q, (pd.concat(toplanan, ignore_index=True) if toplanan else pd.DataFrame())

try:
    q1, c1 = calistir("ozl1")
    yaz(5, jsonl(parcalar[5], isinma=False))
    q2, c2 = calistir("ozl2")                     # aynı ara kayıttan devam
except NotImplementedError as e:
    kontrol("ozellik_ekle çalışır", False, f"henüz yazılmadı: {e}"); print("SONUÇ: 1 HATA"); sys.exit(1)
except Exception as e:
    traceback.print_exc(); kontrol("ozellik_ekle çalışır", False, f"{type(e).__name__}: {str(e)[:300]}"); print("SONUÇ: 1 HATA"); sys.exit(1)

partiler = sum(1 for x in q1.recentProgress if x["numInputRows"] > 0)
kontrol("ilk akış birden çok mikro-partide çalıştı", partiler >= 5, f"{partiler} parti")
beklenen_sutunlar = [f.name for f in p.json_semasi(SEMA).fields] + ["bozuk"] + list(OZELLIK_SUTUNLARI)
kontrol("çıktı sütunları = girdi + 5 özellik", list(c1.columns) == beklenen_sutunlar, str(list(c1.columns)))
kontrol("ilk akış satır sayısı (bozuk dahil)", len(c1) == sum(len(x) for x in parcalar[:5]) + 1, str(len(c1)))
bozuk = c1[c1["bozuk"] == True]
kontrol("bozuk satır geçer, özellikleri boş", len(bozuk) == 1 and bozuk[list(OZELLIK_SUTUNLARI)].isna().all(axis=None))
kontrol("yeniden başlatmada yalnız yeni parça işlendi", len(c2) == len(parcalar[5]), str(len(c2)))

# --- Beklenen: her kart için tek çağrı (toplu hesap) ---
beklenen = pd.concat([ozellik_hesapla(bos_durum(), g[["TransactionID", "TransactionDT", "TransactionAmt"]])[0] for _, g in df.groupby("kart_id")])
beklenen = beklenen.set_index("TransactionID")
canli = pd.concat([c1[c1["bozuk"] == False], c2]).set_index("TransactionID")
kontrol("her işlem bir kez", canli.index.is_unique and set(canli.index) == set(beklenen.index), f"{len(canli)} / {len(beklenen)}")
uyusmaz = []
for tid_, b in beklenen.iterrows():
    if tid_ not in canli.index: continue
    c = canli.loc[tid_]
    for s in OZELLIK_SUTUNLARI:
        x, y = b[s], c[s]
        bos_x = x is None or (isinstance(x, float) and math.isnan(x)); bos_y = y is None or (isinstance(y, float) and math.isnan(y))
        if bos_x and bos_y: continue
        if bos_x != bos_y or abs(float(x) - float(y)) > 1e-9: uyusmaz.append((tid_, s, x, y))
kontrol("canlı özellikler = toplu hesap (parti ve yeniden başlatma boyunca)", not uyusmaz, str(uyusmaz[:3]))

kontrol("özellik türleri: sayımlar int, diğerleri double", [turler.get(s) for s in OZELLIK_SUTUNLARI] == ["int", "int", "double", "double", "double"], str([turler.get(s) for s in OZELLIK_SUTUNLARI]))

print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA")
sys.exit(1 if hatalar else 0)
