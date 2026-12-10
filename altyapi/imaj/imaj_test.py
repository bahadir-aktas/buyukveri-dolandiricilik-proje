# Proje imajı doğrulama testi (2026-12-05). Kullanım (altyapi/ klasöründe):
#   docker compose run --rm spark python3 /proje/altyapi/imaj/imaj_test.py
# Her satır OK olmalı; HATA ya da Traceback varsa imaj kullanılmaz. JAR SHA-1 kontrolü için internet gerekir.
import os, sys, glob, hashlib, subprocess, urllib.request, platform

def ok(ad, deger): print(f"OK   {ad}: {deger}")
HATALAR = []
def hata(ad, deger): print(f"HATA {ad}: {deger}"); HATALAR.append(ad)
def esit(ad, deger, beklenen): (ok if deger == beklenen else hata)(ad, deger if deger == beklenen else f"{deger} (beklenen {beklenen})")

esit("python", ".".join(sys.version.split()[0].split(".")[:2]), "3.10")
ok("java", subprocess.run(["java", "-version"], capture_output=True, text=True).stderr.splitlines()[0])
ok("uid", os.getuid())
for p in os.environ["PYTHONPATH"].split(":"):
    (ok if os.path.exists(p) else hata)("PYTHONPATH yolu", p)
open("/proje/_yazma_testi", "w").write("x"); os.remove("/proje/_yazma_testi"); ok("/proje yazma", "tamam")

# JAR SHA-1 (Maven Central)
M = "https://repo1.maven.org/maven2/"
jars = {
 "spark-sql-kafka-0-10_2.12-3.5.10.jar": "org/apache/spark/spark-sql-kafka-0-10_2.12/3.5.10/",
 "spark-token-provider-kafka-0-10_2.12-3.5.10.jar": "org/apache/spark/spark-token-provider-kafka-0-10_2.12/3.5.10/",
 "kafka-clients-3.4.1.jar": "org/apache/kafka/kafka-clients/3.4.1/",
 "commons-pool2-2.11.1.jar": "org/apache/commons/commons-pool2/2.11.1/",
 "spark-cassandra-connector-assembly_2.12-3.5.1.jar": "com/datastax/spark/spark-cassandra-connector-assembly_2.12/3.5.1/",
}
KAFKA_JARS = [j for j in jars if "cassandra" not in j]
for j, yol in jars.items():
    yerel = hashlib.sha1(open("/opt/spark/jars/" + j, "rb").read()).hexdigest()
    uzak = urllib.request.urlopen(M + yol + j + ".sha1").read().decode().split()[0]
    (ok if yerel == uzak else hata)("SHA-1 " + j, yerel)
# imajda başka kafka-clients ya da commons-pool2 var mı (çakışma)
esit("jars kafka/pool", sorted(os.path.basename(x) for x in glob.glob("/opt/spark/jars/*") if "kafka" in x or "pool" in x),
     sorted([*KAFKA_JARS, "commons-pool-1.5.4.jar"]))  # commons-pool 1.x Spark'ın kendi kütüphanesi; pool2'den ayrı paket, çakışmaz
esit("jars cassandra", sorted(os.path.basename(x) for x in glob.glob("/opt/spark/jars/*cassandra*")),
     ["spark-cassandra-connector-assembly_2.12-3.5.1.jar"])

import numpy, pandas, pyarrow, matplotlib, confluent_kafka, elasticsearch, pyspark, cassandra
esit("cassandra-driver", cassandra.__version__, "3.30.1")
# Sabit sürümler (ANLASMALAR.md "Ortak sabitler"; Dockerfile ile aynı)
for m, beklenen in ((numpy, "1.26.4"), (pandas, "2.3.3"), (pyarrow, "12.0.1"), (matplotlib, "3.10.9"), (elasticsearch, "8.19.3"), (pyspark, "3.5.10")):
    surum = m.__version__ if isinstance(m.__version__, str) else ".".join(map(str, m.__version__))  # elasticsearch: demet
    esit(m.__name__, surum, beklenen)
esit("confluent_kafka", confluent_kafka.version(), "2.16.2")
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.plot([1, 2]); plt.savefig("/tmp/t.png"); ok("matplotlib png", os.path.getsize("/tmp/t.png"))

from pyspark.sql import SparkSession, functions as F
spark = SparkSession.builder.appName("imaj-test").getOrCreate()
c = spark.sparkContext.getConf()
for k, beklenen in (("spark.master", "local[*]"), ("spark.driver.memory", "4g"), ("spark.sql.shuffle.partitions", "8"),
                   ("spark.sql.session.timeZone", "UTC"), ("spark.sql.parquet.outputTimestampType", "TIMESTAMP_MICROS"),
                   ("spark.cassandra.connection.host", "cassandra")):
    esit(k, spark.conf.get(k, c.get(k, "YOK")), beklenen)
esit("spark sürümü", spark.version, "3.5.10")

spark.conf.set("spark.sql.execution.arrow.pyspark.enabled", "true")
spark.conf.set("spark.sql.execution.arrow.pyspark.fallback.enabled", "false")
pdf = pandas.DataFrame({"a": numpy.arange(1000, dtype="float64"), "y": numpy.arange(1000) % 2,
                        "t": pandas.date_range("2026-01-01", periods=1000, freq="min")})
df = spark.createDataFrame(pdf)
geri = df.withColumn("b", F.col("a") * 2).toPandas()
ok("Arrow pandas->spark->pandas", f"{len(geri)} satır, t tipi {geri['t'].dtype}")

from pyspark.sql.functions import pandas_udf
@pandas_udf("double")
def kat(s: pandas.Series) -> pandas.Series: return s * 3
ok("pandas_udf", df.select(kat("a").alias("k")).agg(F.sum("k")).first()[0])

df.write.mode("overwrite").parquet("/tmp/pq"); ok("parquet yaz/oku", spark.read.parquet("/tmp/pq").count())

from pyspark.ml.feature import VectorAssembler
from pyspark.ml.classification import GBTClassifier, LogisticRegression
from pyspark.ml import Pipeline, PipelineModel
egitim = VectorAssembler(inputCols=["a"], outputCol="f").transform(df.withColumnRenamed("y", "label"))
m = GBTClassifier(featuresCol="f", maxIter=5).fit(egitim)
ok("MLlib GBT", m.transform(egitim).select("probability").first()[0])
lr = Pipeline(stages=[VectorAssembler(inputCols=["a"], outputCol="f"), LogisticRegression(featuresCol="f")]).fit(df.withColumnRenamed("y", "label"))
lr.write().overwrite().save("/tmp/model"); ok("model kaydet/yükle", type(PipelineModel.load("/tmp/model")).__name__)

s = spark.readStream.format("kafka").option("kafka.bootstrap.servers", "localhost:9092").option("subscribe", "deneme").load()
ok("Kafka akış kaynağı", s.isStreaming)
# Cassandra bağlantısı Spark'ın sınıf yolunda mı (sunucu gerekmez; yazma denemesi test_altyapi/B2 testlerinde)
try:
    spark._jvm.java.lang.Class.forName("org.apache.spark.sql.cassandra.DefaultSource"); ok("Cassandra Spark bağlantısı", "sınıf yüklendi")
except Exception as e:
    hata("Cassandra Spark bağlantısı", str(e)[:150])
spark.stop()
print("SONUÇ:", "BAŞARILI" if not HATALAR else f"{len(HATALAR)} HATA")
sys.exit(1 if HATALAR else 0)
