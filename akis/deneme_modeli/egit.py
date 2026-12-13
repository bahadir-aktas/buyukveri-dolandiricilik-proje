# B2 deneme modeli (Görev B2-3 adım 4): A2'nin v0'ı gelene kadar uçtan uca akışı (Görev B2-5) denemek için.
# Başarısı önemsiz; yalnız akışın çalıştığını göstermek içindir. Bu betik depoda; eğittiği model (model/) ve model_bilgisi.json .gitignore'da (depoya gitmez).
#
# Çalıştırma (servisler KAPALI: docker compose --profile canli stop; altyapi/ klasöründe):
#   docker compose run --rm spark python3 /proje/akis/deneme_modeli/egit.py
# Çıktı: akis/deneme_modeli/model/ ve akis/deneme_modeli/model_bilgisi.json
import json
import os
import shutil
from datetime import datetime, timezone

import pandas as pd
import pyspark
from pyspark.ml import Pipeline
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.feature import Imputer, OneHotEncoder, StringIndexer, VectorAssembler
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, IntegerType, StructField, StructType

from ortak.ozellikler import OZELLIK_SURUMU, OZELLIK_SUTUNLARI, bos_durum, ozellik_hesapla

VERI = os.environ.get("VERI_KLASORU", "/proje/veri/temiz")
CIKTI = "/proje/akis/deneme_modeli"
SATIR = 50_000                                   # eğitim döneminin son ~50 bin satırı (Anlaşma 4.1 v0 önerisi)
KATEGORIK = ["ProductCD", "card4", "card6"]
SAYISAL = ["TransactionAmt", "C1", "C13", "D1"]
ESIK = 0.1


def kart_ozellikleri(pdf: pd.DataFrame) -> pd.DataFrame:
    """Bir kartın bütün eğitim işlemleri → aynı satırlar + 5 özellik (geçici ozellikler.py, tek çağrı)."""
    sonuc, _ = ozellik_hesapla(bos_durum(), pdf)
    for sutun in OZELLIK_SUTUNLARI[:2]:
        sonuc[sutun] = sonuc[sutun].astype("int32")
    return sonuc


def main() -> None:
    spark = SparkSession.builder.appName("b2_deneme_modeli").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    sema = json.load(open(os.path.join(VERI, "sema.json"), encoding="utf-8"))
    mevcut = {s["ad"] for s in sema["sutunlar"]}
    kategorik = [c for c in KATEGORIK if c in mevcut]
    sayisal = [c for c in SAYISAL if c in mevcut]
    atlanan = [c for c in KATEGORIK + SAYISAL if c not in mevcut]

    gerekli = ["TransactionID", "TransactionDT", "kart_id", "isFraud"] + kategorik + sayisal
    df = spark.read.parquet(os.path.join(VERI, "egitim.parquet")).select(*gerekli)

    # Özellikler bütün eğitim dönemi üzerinde hesaplanır (son satırlarda da kart geçmişi olsun), sonra son SATIR alınır.
    cikti_semasi = StructType(list(df.schema.fields) + [
        StructField(c, IntegerType() if i < 2 else DoubleType()) for i, c in enumerate(OZELLIK_SUTUNLARI)])
    ozellikli = df.groupBy("kart_id").applyInPandas(
        lambda pdf: kart_ozellikleri(pdf)[[f.name for f in cikti_semasi.fields]], schema=cikti_semasi)
    sinir = (ozellikli.select("TransactionDT").orderBy(F.col("TransactionDT").desc())
             .limit(SATIR).agg(F.min("TransactionDT")).first()[0])
    egitim = (ozellikli.where(F.col("TransactionDT") >= sinir)
              .withColumn("etiket", F.col("isFraud").cast("double")))
    # Eğitimden önce sabitlenir: yoksa LogisticRegression her turda özellikleri baştan hesaplar (paket, Tuzaklar).
    yol = "/tmp/b2_deneme_ozellikli.parquet"
    egitim.write.mode("overwrite").parquet(yol)
    egitim = spark.read.parquet(yol).cache()
    satir = egitim.count()

    sayisal_hepsi = sayisal + OZELLIK_SUTUNLARI
    doldurulmus = [c + "_d" for c in sayisal_hepsi]
    asamalar = [
        StringIndexer(inputCols=kategorik, outputCols=[c + "_i" for c in kategorik], handleInvalid="keep"),
        OneHotEncoder(inputCols=[c + "_i" for c in kategorik], outputCols=[c + "_v" for c in kategorik], handleInvalid="keep"),
        Imputer(inputCols=sayisal_hepsi, outputCols=doldurulmus, strategy="median"),
        VectorAssembler(inputCols=[c + "_v" for c in kategorik] + doldurulmus, outputCol="ozellik_vektoru"),
        LogisticRegression(featuresCol="ozellik_vektoru", labelCol="etiket", probabilityCol="olasilik",
                           predictionCol="tahmin", maxIter=50),
    ]
    model = Pipeline(stages=asamalar).fit(egitim)

    model_yolu = os.path.join(CIKTI, "model")
    if os.path.exists(model_yolu):
        shutil.rmtree(model_yolu)
    model.write().save(model_yolu)
    oran = egitim.agg(F.avg("etiket")).first()[0]
    bilgi = {
        "surum": "v0-deneme",
        "olusturma_zamani": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "spark_surumu": pyspark.__version__,
        "model_turu": "LogisticRegression",
        "ozellik_surumu": OZELLIK_SURUMU,
        "sema_surumu": sema["surum"],
        "girdi_sutunlari": kategorik + sayisal_hepsi,
        "esik": ESIK,
        "esik_secim_yontemi": "Seçilmedi: deneme modeli, sabit 0.1 (yalnız akış denemesi için)",
        "metrikler_test": {"pr_auc": None, "roc_auc": None,
                           "esikte": {"kesinlik": None, "duyarlilik": None, "f1": None, "alarm_orani": None}},
        "egitim": {"satir": satir, "dolandiricilik_orani": round(oran, 4)},
        "test": {"satir": sema.get("test_satir"), "dolandiricilik_orani": None},
        "notlar": (f"B2 deneme modeli (A2'nin v0'ı yerine; başarısı önemsiz). Eğitim döneminin son {SATIR} satırı "
                   f"(TransactionDT >= {sinir}); özellikler bütün eğitim dönemiyle geçici ozellikler.py'den. "
                   f"Atlanan (sema.json'da yok): {atlanan or 'yok'}."),
    }
    with open(os.path.join(CIKTI, "model_bilgisi.json"), "w", encoding="utf-8") as f:
        json.dump(bilgi, f, ensure_ascii=False, indent=2)
    print(f"Deneme modeli kaydedildi: {model_yolu} ({satir} satır, dolandırıcılık oranı {oran:.4f}, eşik {ESIK})")
    spark.stop()


if __name__ == "__main__":
    main()
