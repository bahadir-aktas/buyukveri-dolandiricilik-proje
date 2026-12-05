# Görev B2-1 testi: sema_oku, json_semasi, mesajlari_coz (Anlaşma 2.2, 2.5). Servis gerekmez.
#   docker compose run --rm spark python3 /proje/akis/test_b2_1_okuma.py
import json, os, sys, tempfile, traceback
from datetime import datetime
from pyspark.sql import SparkSession
from pyspark.sql.types import (BooleanType, DoubleType, IntegerType, LongType, StringType, TimestampType)

hatalar = []
def kontrol(ad, sart, ayrinti=""):
    print(("OK   " if sart else "HATA ") + ad + (f" ({ayrinti})" if ayrinti else ""), flush=True)
    if not sart: hatalar.append(ad)
def dene(ad, f):
    try: f()
    except NotImplementedError as e: kontrol(ad, False, f"henüz yazılmadı: {e}")
    except Exception as e: kontrol(ad, False, f"{type(e).__name__}: {e}"); traceback.print_exc()

from akis import puanlama as p
spark = SparkSession.builder.appName("test_b2_1").getOrCreate()
SEMA = {"surum": "t", "sutunlar": [
    {"ad": "TransactionID", "tur": "long", "zorunlu": True}, {"ad": "TransactionDT", "tur": "long", "zorunlu": True},
    {"ad": "olay_zamani", "tur": "timestamp", "zorunlu": True}, {"ad": "isFraud", "tur": "int", "zorunlu": True},
    {"ad": "TransactionAmt", "tur": "double", "zorunlu": True}, {"ad": "ProductCD", "tur": "string", "zorunlu": True},
    {"ad": "kart_id", "tur": "string", "zorunlu": True}, {"ad": "C1", "tur": "double", "zorunlu": False},
    {"ad": "M4", "tur": "string", "zorunlu": False}]}
ADLAR = [s["ad"] for s in SEMA["sutunlar"]] + ["gonderim_zamani", "isinma"]
TURLER = [LongType(), LongType(), TimestampType(), IntegerType(), DoubleType(), StringType(), StringType(), DoubleType(), StringType(), TimestampType(), BooleanType()]

def t_sema_oku():
    d = tempfile.mkdtemp()
    json.dump(SEMA, open(f"{d}/sema.json", "w", encoding="utf-8"))
    kontrol("sema_oku: dosyadaki sözlük", p.sema_oku(d) == SEMA)
dene("sema_oku", t_sema_oku)

def t_json_semasi():
    s = p.json_semasi(SEMA)
    kontrol("json_semasi: alan adları ve sırası", [f.name for f in s.fields] == ADLAR, str([f.name for f in s.fields]))
    kontrol("json_semasi: alan türleri", [f.dataType for f in s.fields] == TURLER)
    try:
        p.json_semasi({"surum": "t", "sutunlar": [{"ad": "x", "tur": "float", "zorunlu": False}]}); kontrol("json_semasi: bilinmeyen tür → ValueError", False)
    except ValueError: kontrol("json_semasi: bilinmeyen tür → ValueError", True)
dene("json_semasi", t_json_semasi)

M1 = ('{"TransactionID": 3459432, "TransactionDT": 12192900, "olay_zamani": "2018-04-20T02:55:00.000Z", "isFraud": 1, '
      '"TransactionAmt": 33.261, "ProductCD": "C", "kart_id": "9300|103|185|visa|138|debit|NA", "C1": 1.0, "M4": null, '
      '"gonderim_zamani": "2026-12-20T14:03:11.482Z", "isinma": false}')
M2 = ('{"isinma": true, "TransactionID": 3000001, "TransactionDT": 11588100, "olay_zamani": "2018-04-13T03:55:00.000Z", "isFraud": 0, '
      '"TransactionAmt": 10.5, "ProductCD": "W", "kart_id": "1|NA|NA|visa|NA|debit|NA", "C1": null, '
      '"gonderim_zamani": "2026-12-20T14:03:00.001Z"}')
M3 = 'bu bir JSON değil'

def t_coz():
    df = spark.createDataFrame([(b"k1", bytearray(M1.encode()), 0), (b"k2", bytearray(M2.encode()), 1), (b"k3", bytearray(M3.encode()), 2)],
                               "key binary, value binary, partition int")
    cikti = p.mesajlari_coz(df, SEMA)
    kontrol("mesajlari_coz: sütunlar = json_semasi + bozuk", cikti.columns == ADLAR + ["bozuk"], str(cikti.columns))
    r = {x.TransactionID: x for x in cikti.collect()}
    kontrol("mesajlari_coz: satır silinmez", cikti.count() == 3)
    a = r.get(3459432)
    kontrol("normal mesaj okundu", a is not None)
    if a is None: return
    kontrol("olay_zamani doğru (UTC)", a.olay_zamani == datetime(2018, 4, 20, 2, 55, 0), str(a.olay_zamani))
    kontrol("gonderim_zamani milisaniyesi korunur", a.gonderim_zamani == datetime(2026, 12, 20, 14, 3, 11, 482000), str(a.gonderim_zamani))
    kontrol("sayı/metin/null değerler", (a.TransactionAmt, a.ProductCD, a.isFraud, a.M4, a.isinma, a.bozuk) == (33.261, "C", 1, None, False, False))
    b = r.get(3000001)
    kontrol("eksik alan ve null → None; isinma true", b is not None and b.C1 is None and b.M4 is None and b.isinma is True and b.bozuk is False)
    c = r.get(None)
    kontrol("bozuk JSON → bozuk = true, TransactionID boş", c is not None and c.bozuk is True)
    s = spark.createDataFrame([(M1,)], "value string")
    kontrol("value metin (string) de kabul edilir", p.mesajlari_coz(s, SEMA).first().TransactionID == 3459432)
dene("mesajlari_coz", t_coz)

print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA")
sys.exit(1 if hatalar else 0)
