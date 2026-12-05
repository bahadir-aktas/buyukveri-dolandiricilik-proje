# Görev B2-3 testi: model_yukle, surum_kontrol, puanla (Anlaşma 4). Servis gerekmez.
# Kendi küçük modelini eğitir (Anlaşma 4.2 kurallarıyla); A2'nin modeline ihtiyaç duymaz.
#   docker compose run --rm spark python3 /proje/akis/test_b2_3_puanlama.py
import json, os, sys, tempfile, traceback
from datetime import datetime
import numpy as np
from pyspark.ml import Pipeline
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.feature import Imputer, OneHotEncoder, StringIndexer, VectorAssembler
from pyspark.ml.functions import vector_to_array
from pyspark.sql import SparkSession, functions as F

hatalar = []
def kontrol(ad, sart, ayrinti=""):
    print(("OK   " if sart else "HATA ") + ad + (f" ({ayrinti})" if ayrinti else ""), flush=True)
    if not sart: hatalar.append(ad)
def dene(ad, f):
    try: f()
    except NotImplementedError as e: kontrol(ad, False, f"henüz yazılmadı: {e}")
    except Exception as e: kontrol(ad, False, f"{type(e).__name__}: {str(e)[:300]}"); traceback.print_exc()

from akis import puanlama as p
spark = SparkSession.builder.appName("test_b2_3").getOrCreate()
OZ = ["kart_islem_sayisi_1s", "kart_islem_sayisi_24s", "kart_tutar_ort_7g", "tutar_ort_orani", "son_islemden_gecen_sn"]
rng = np.random.default_rng(42)

def satir(i, isinma=False, bozuk=False):
    f = int(rng.random() < 0.3)
    return (None if bozuk else 5000 + i, 12192900 + i, datetime(2018, 4, 20, 2, 55, i % 60), None if bozuk else f, float(rng.uniform(1, 300) * (3 if f else 1)),
            ["W", "C", "R", None][i % 4], None if bozuk else f"{i % 5}|NA", "visa", "debit", float(rng.integers(0, 3)) if i % 3 else None,
            datetime(2026, 12, 20, 14, 0, 0), isinma, bozuk, int(rng.integers(0, 3)), int(rng.integers(0, 9)),
            float(rng.uniform(10, 200)) if i % 4 else None, float(rng.uniform(0.1, 3)) if i % 4 else None, float(rng.uniform(1, 9999)) if i % 4 else None)
SUTUNLAR = ("TransactionID long, TransactionDT long, olay_zamani timestamp, isFraud int, TransactionAmt double, ProductCD string, kart_id string, "
            "card4 string, card6 string, C1 double, gonderim_zamani timestamp, isinma boolean, bozuk boolean, kart_islem_sayisi_1s int, "
            "kart_islem_sayisi_24s int, kart_tutar_ort_7g double, tutar_ort_orani double, son_islemden_gecen_sn double")
egitim = spark.createDataFrame([satir(i) for i in range(400)], SUTUNLAR).withColumn("etiket", F.col("isFraud").cast("double"))
sayisal = ["TransactionAmt", "C1"] + OZ
boru = Pipeline(stages=[StringIndexer(inputCol="ProductCD", outputCol="ProductCD_i", handleInvalid="keep"),
                        OneHotEncoder(inputCol="ProductCD_i", outputCol="ProductCD_v"),
                        Imputer(inputCols=sayisal, outputCols=[c + "_d" for c in sayisal]),
                        VectorAssembler(inputCols=["ProductCD_v"] + [c + "_d" for c in sayisal], outputCol="ozellikler"),
                        LogisticRegression(featuresCol="ozellikler", labelCol="etiket", probabilityCol="olasilik", predictionCol="tahmin")])
model = boru.fit(egitim)
klasor = tempfile.mkdtemp()
model.write().overwrite().save(f"{klasor}/model")
parti = spark.createDataFrame([satir(1000 + i) for i in range(10)] + [satir(2000 + i, isinma=True) for i in range(3)] + [satir(3000, bozuk=True)], SUTUNLAR)
normal = parti.filter("isinma = false AND bozuk = false")
skorlar = {r.TransactionID: r.s for r in model.transform(normal.drop("isFraud")).select("TransactionID", vector_to_array("olasilik")[1].alias("s")).collect()}
esik = float(np.median(list(skorlar.values())))
bilgi = {"surum": "vtest", "esik": esik, "sema_surumu": "t", "ozellik_surumu": "1", "model_turu": "LogisticRegression"}
json.dump(bilgi, open(f"{klasor}/model_bilgisi.json", "w"))

def t_yukle():
    m, b = p.model_yukle(klasor)
    kontrol("model_yukle: model_bilgisi okundu", b == bilgi)
    kontrol("model_yukle: PipelineModel açıldı", type(m).__name__ == "PipelineModel")
dene("model_yukle", t_yukle)

def t_surum():
    p.surum_kontrol(bilgi, {"surum": "t"}, "1"); kontrol("surum_kontrol: uyumlu → hata yok", True)
    for ad, args in [("sema", ({"surum": "2"}, "1")), ("ozellik", ({"surum": "t"}, "2"))]:
        try: p.surum_kontrol(bilgi, *args); kontrol(f"surum_kontrol: {ad} uyuşmazsa ValueError", False)
        except ValueError: kontrol(f"surum_kontrol: {ad} uyuşmazsa ValueError", True)
dene("surum_kontrol", t_surum)

def t_puanla():
    out = p.puanla(parti, model, bilgi)
    rows = out.collect()
    kontrol("yalnız isinma=false ve bozuk=false puanlanır", sorted(r.TransactionID for r in rows) == sorted(skorlar), str(len(rows)))
    gerekli = set(p.ES_ALANLARI) - {"islenme_zamani", "gecikme_ms", "P_emaildomain"}
    kontrol("ES için gereken sütunlar var", gerekli <= set(out.columns), str(sorted(gerekli - set(out.columns))))
    kontrol("skor = olasilik[1]", all(abs(r.skor - skorlar[r.TransactionID]) < 1e-12 for r in rows))
    kontrol("alarm = skor >= esik (ikisi de görülüyor)", all(r.alarm == (r.skor >= esik) for r in rows) and len({r.alarm for r in rows}) == 2)
    kontrol("esik ve model_surumu model_bilgisi'nden", all(r.esik == esik and r.model_surumu == "vtest" for r in rows))
    ham = {r.TransactionID: r.isFraud for r in normal.collect()}
    kontrol("gercek_etiket = isFraud", all(r.gercek_etiket == ham[r.TransactionID] for r in rows))
dene("puanla", t_puanla)

print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA")
sys.exit(1 if hatalar else 0)
