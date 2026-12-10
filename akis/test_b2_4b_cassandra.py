# Görev B2-4b testi: cassandra_satirlari (servis gerekmez) ve cassandra_yaz (Cassandra gerekir; Anlaşma 5.3).
#   docker compose --profile canli run --rm spark python3 /proje/akis/test_b2_4b_cassandra.py
# DİKKAT: sifirla.py'yi çalıştırır → Cassandra'daki islem_skorlari satırları, islem-skorlari dizini, Kafka'daki işlemler
# ve ara kayıt silinir.
import subprocess, sys, traceback
from datetime import datetime, timezone
import numpy as np, pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql.types import (BooleanType, DoubleType, IntegerType, LongType, StringType, StructField, StructType, TimestampType)

hatalar = []
def kontrol(ad, sart, ayrinti=""):
    print(("OK   " if sart else "HATA ") + ad + (f" ({ayrinti})" if ayrinti else ""), flush=True)
    if not sart: hatalar.append(ad)
def dene(ad, f):
    try: f()
    except NotImplementedError as e: kontrol(ad, False, f"henüz yazılmadı: {e}")
    except Exception as e: kontrol(ad, False, f"{type(e).__name__}: {str(e)[:300]}"); traceback.print_exc()

from akis import puanlama as p
SIFIRLA = "/proje/altyapi/sifirla.py"
spark = SparkSession.builder.appName("test_b2_4b").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# puanla çıktısına benzer parti (test_b2_4 ile aynı değerler; fazladan TransactionDT, C1, isinma, bozuk sütunları var)
sema = StructType([StructField(a, t) for a, t in [
    ("TransactionID", LongType()), ("TransactionDT", LongType()), ("olay_zamani", TimestampType()), ("gonderim_zamani", TimestampType()),
    ("kart_id", StringType()), ("TransactionAmt", DoubleType()), ("ProductCD", StringType()), ("card4", StringType()), ("card6", StringType()),
    ("C1", DoubleType()), ("isinma", BooleanType()), ("bozuk", BooleanType()),
    ("kart_islem_sayisi_1s", IntegerType()), ("kart_islem_sayisi_24s", IntegerType()), ("kart_tutar_ort_7g", DoubleType()),
    ("tutar_ort_orani", DoubleType()), ("son_islemden_gecen_sn", DoubleType()), ("skor", DoubleType()), ("esik", DoubleType()),
    ("alarm", BooleanType()), ("model_surumu", StringType()), ("gercek_etiket", IntegerType())]])
ts = lambda s: datetime.fromisoformat(s)                      # oturum saat dilimi UTC: saat dilimsiz değerler UTC'dir
satirlar = [
    (3459432, 12192900, ts("2018-04-20 02:55:00"), ts("2026-12-20 14:03:11.482"), "9300|103|185|visa|138|debit|NA", 33.261, "C", "visa", "debit",
     1.0, False, False, 0, 0, None, None, None, 0.91, 0.5, True, "v0", 1),
    (3459433, 12192901, ts("2018-04-20 02:55:01"), ts("2026-12-20 14:03:11.500"), "1|NA|NA|visa|NA|debit|NA", 10.0, "W", "visa", "debit",
     None, False, False, 2, 5, 12.5, 0.8, 30.0, 0.12, 0.5, False, "v0", 0),
    (3459434, 12192960, ts("2018-04-20 02:56:00"), ts("2026-12-20 14:03:12.000"), "2|NA|NA|mastercard|NA|credit|315", 250.5, None, "mastercard", "credit",
     3.0, False, False, 1, 1, 100.0, 2.505, 4000.0, 0.5, 0.5, True, "v0", 0)]
parti = spark.createDataFrame(satirlar, sema)
AN = datetime(2026, 12, 20, 14, 3, 12, tzinfo=timezone.utc)
BEKLENEN_TUR = {"transactionid": "bigint", "kart_id": "string", "olay_zamani": "timestamp", "gonderim_zamani": "timestamp",
                "islenme_zamani": "timestamp", "gecikme_ms": "bigint", "transactionamt": "double", "productcd": "string",
                "card4": "string", "card6": "string", "kart_islem_sayisi_1s": "int", "kart_islem_sayisi_24s": "int",
                "kart_tutar_ort_7g": "double", "tutar_ort_orani": "double", "son_islemden_gecen_sn": "double", "skor": "double",
                "esik": "double", "alarm": "boolean", "model_surumu": "string", "gercek_etiket": "int"}
hazir = []

def t_satirlar():
    c = p.cassandra_satirlari(parti, AN)
    kontrol("sütunlar = ES_ALANLARI küçük harf (P_emaildomain yok, fazlası yok)", set(c.columns) == set(BEKLENEN_TUR),
            str(sorted(set(c.columns) ^ set(BEKLENEN_TUR))))
    turler = dict(c.dtypes)
    kontrol("sütun türleri", turler == BEKLENEN_TUR, str({k: v for k, v in turler.items() if BEKLENEN_TUR.get(k) != v}))
    r = {x["transactionid"]: x for x in c.collect()}
    kontrol("satır sayısı", len(r) == 3)
    kontrol("islenme_zamani = verilen an (UTC)", all(x["islenme_zamani"] == AN.replace(tzinfo=None) for x in r.values()),
            str(r.get(3459432, {}) and r[3459432]["islenme_zamani"]))
    kontrol("gecikme_ms = islenme − gonderim (es_belgeleri ile aynı)", r[3459432]["gecikme_ms"] == 518 and r[3459433]["gecikme_ms"] == 500
            and r[3459434]["gecikme_ms"] == 0, str([r[k]["gecikme_ms"] for k in sorted(r)]))
    kontrol("boş değerler boş kalır", r[3459432]["kart_tutar_ort_7g"] is None and r[3459434]["productcd"] is None)
    e = p.cassandra_satirlari(parti.withColumn("P_emaildomain", parti["ProductCD"]), AN)
    kontrol("P_emaildomain varsa p_emaildomain olarak yazılır", "p_emaildomain" in e.columns)
    hazir.append(c)
dene("cassandra_satirlari", t_satirlar)

def sayi():
    return (spark.read.format("org.apache.spark.sql.cassandra").options(keyspace=p.KEYSPACE, table=p.TABLO).load().count())

def t_yaz():
    if subprocess.run([sys.executable, SIFIRLA, "--evet"], capture_output=True).returncode != 0:
        kontrol("sıfırlama (servisler açık mı? hazirla.py yapıldı mı?)", False); return
    c = hazir[0]
    p.cassandra_yaz(c)
    kontrol("tabloda 3 satır", sayi() == 3, str(sayi()))
    p.cassandra_yaz(c)
    kontrol("aynı satırlar yeniden yazılınca kopya yok (anahtar)", sayi() == 3, str(sayi()))
    kart = (spark.read.format("org.apache.spark.sql.cassandra").options(keyspace=p.KEYSPACE, table=p.TABLO).load()
            .where("kart_id = '9300|103|185|visa|138|debit|NA'").collect())
    kontrol("okunan değerler yazılanla aynı", len(kart) == 1 and kart[0]["skor"] == 0.91 and kart[0]["alarm"] is True and kart[0]["gecikme_ms"] == 518)
    spark.sparkContext.setLogLevel("OFF")                        # beklenen hatanın uzun Java çıktısı ekrana basılmasın
    try: p.cassandra_yaz(c.withColumn("fazla_alan", c["skor"])); kontrol("tabloda olmayan sütun → istisna (sessiz geçmez)", False)
    except NotImplementedError: raise
    except Exception: kontrol("tabloda olmayan sütun → istisna (sessiz geçmez)", True)
    finally: spark.sparkContext.setLogLevel("ERROR")
    subprocess.run([sys.executable, SIFIRLA, "--evet"], capture_output=True)
if hazir: dene("cassandra_yaz", t_yaz)
else: kontrol("cassandra_yaz (önce cassandra_satirlari)", False, "atlandı")

spark.stop()
print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA")
sys.exit(1 if hatalar else 0)
