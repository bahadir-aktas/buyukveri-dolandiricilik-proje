# B2: Canlı puanlama — Kafka'dan işlemleri okur, kart davranış özelliklerini (ortak/ozellikler.py) durumlu
# olarak hesaplar, modelle puanlar; Elasticsearch'e ve Cassandra'ya yazar (ANLASMALAR.md Anlaşma 2, 3.4, 4, 5, 5.3).
#
# İSKELET: Adlar, imzalar ve açıklamalar SABİT; içleri B2 doldurur (paketler/B2-canli-puanlama.md görevleri).
# Her fonksiyonun testi: akis/test_b2_*.py. Bir görev, o görevin testi "SONUÇ: BAŞARILI" verince biter.
#
# Çalıştırma (servisler açık, sifirla.py yapılmış; altyapi/ klasöründe):
#   docker compose --profile canli run --rm spark python3 /proje/akis/puanlama.py
import json
import os
from datetime import datetime, timezone
from typing import Callable, Iterator

import pandas as pd
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.streaming import StreamingQuery
from pyspark.sql.types import (
    BooleanType, DoubleType, IntegerType, LongType, StringType, StructType, TimestampType,
)

# --- Sabitler (ANLASMALAR.md; ortam değişkeniyle yalnız testler değiştirir) ---
KAFKA_ADRESI = os.environ.get("KAFKA_ADRESI", "kafka:29092")
KONU = "islemler"
ES_ADRESI = os.environ.get("ES_ADRESI", "http://elasticsearch:9200")
DIZIN = "islem-skorlari"
KEYSPACE, TABLO = "dolandiricilik", "islem_skorlari"   # Cassandra (Anlaşma 5.3); adres imajdaki Spark ayarında
VERI_KLASORU = os.environ.get("VERI_KLASORU", "/proje/veri/temiz")
MODEL_KLASORU = os.environ.get("MODEL_KLASORU", "/proje/modeller/v0")
ARA_KAYIT = os.environ.get("ARA_KAYIT", "/proje/ara_kayit/puanlama")
TETIK = "2 seconds"
ZAMAN_BICIMI = "yyyy-MM-dd'T'HH:mm:ss.SSSXXX"  # Anlaşma 2.5

# Elasticsearch belgesinin alanları (Anlaşma 5.2, bu sırayla). P_emaildomain yalnız sema.json'da varsa yazılır.
ES_ALANLARI = [
    "TransactionID", "kart_id", "olay_zamani", "gonderim_zamani", "islenme_zamani", "gecikme_ms",
    "TransactionAmt", "ProductCD", "card4", "card6", "P_emaildomain",
    "kart_islem_sayisi_1s", "kart_islem_sayisi_24s", "kart_tutar_ort_7g", "tutar_ort_orani", "son_islemden_gecen_sn",
    "skor", "esik", "alarm", "model_surumu", "gercek_etiket",
]


# ============ Görev B2-1: Kafka mesajını çözme (Anlaşma 2.2, 2.5) ============

def sema_oku(klasor: str = VERI_KLASORU) -> dict:
    """<klasor>/sema.json'ı okur ve sözlük olarak döndürür."""
    with open(os.path.join(klasor, "sema.json"), encoding="utf-8") as dosya:
        return json.load(dosya)


def json_semasi(sema: dict) -> StructType:
    """sema.json → from_json için StructType.

    Alanlar: sema["sutunlar"] sırasıyla (tur eşlemesi: long→LongType, int→IntegerType, double→DoubleType,
    string→StringType, timestamp→TimestampType), sonra gonderim_zamani (TimestampType) ve isinma (BooleanType).
    Bilinmeyen bir tur → ValueError.
    """
    turler = {
        "long": LongType(), "int": IntegerType(), "double": DoubleType(),
        "string": StringType(), "timestamp": TimestampType(),
    }
    sonuc = StructType()
    for sutun in sema["sutunlar"]:
        tur = sutun["tur"]
        if tur not in turler:
            raise ValueError(f"Bilinmeyen sütun türü: {tur}")
        sonuc.add(sutun["ad"], turler[tur])
    sonuc.add("gonderim_zamani", TimestampType())
    sonuc.add("isinma", BooleanType())
    return sonuc


def mesajlari_coz(kafka_df: DataFrame, sema: dict) -> DataFrame:
    """Kafka satırlarını (en az bir 'value' sütunu; binary ya da string) işlem satırlarına çevirir.

    - from_json, json_semasi(sema) ve timestampFormat=ZAMAN_BICIMI ile.
    - Çıktı sütunları: json_semasi(sema)'daki bütün alanlar (aynı sırayla) + 'bozuk' (boolean).
    - bozuk = TransactionID boş (Anlaşma 2.5: bozuk JSON Spark'ta hata vermez, alanları boş satır üretir).
    - Satır silinmez; bozuk satırlar sonraki aşamalarda işlenmez ve sayılır.
    """
    mesaj = F.from_json(
        F.col("value").cast("string"), json_semasi(sema), {"timestampFormat": ZAMAN_BICIMI}
    )
    satirlar = kafka_df.select(mesaj.alias("m")).select("m.*")
    return satirlar.withColumn("bozuk", F.col("TransactionID").isNull())


# ============ Görev B2-2: Canlı davranış özellikleri (Anlaşma 3.4) ============

def durum_fonksiyonu(anahtar: tuple, parcalar: Iterator[pd.DataFrame], durum) -> Iterator[pd.DataFrame]:
    """applyInPandasWithState fonksiyonu (anahtar = (kart_id,)).

    - Bir kartın bu mikro-partideki parçaları BİRLEŞTİRİLİR, tek ozellik_hesapla çağrısı yapılır (Anlaşma 3.4).
    - Eski durum: durum.exists ise json_durum(durum.get[0]), değilse bos_durum(). Yeni durum: durum.update((durum_json(yeni),)).
    - bozuk satırlar (bozuk = true; grup içinde bu sütunla ayrılır, kart_id'leri dolu da olabilir) durumu değiştirmez;
      özellikleri boş olarak, olduğu gibi döndürülür.
    - isinma satırları da işlenir (durumu doldururlar); puanlanmamaları sonraki aşamanın işidir.
    - Çıktı: girdi sütunları (aynı sırayla) + OZELLIK_SUTUNLARI.
    """
    from ortak.ozellikler import (
        OZELLIK_SUTUNLARI, bos_durum, durum_json, json_durum, ozellik_hesapla,
    )

    birlesik = pd.concat(list(parcalar), ignore_index=True)
    bozuk = birlesik[birlesik["bozuk"]].copy()
    gecerli = birlesik[~birlesik["bozuk"]]
    if not gecerli.empty:
        eski = json_durum(durum.get[0]) if durum.exists else bos_durum()
        sonuc, yeni = ozellik_hesapla(eski, gecerli)
        durum.update((durum_json(yeni),))
        yield sonuc
    if not bozuk.empty:
        for sutun in OZELLIK_SUTUNLARI:
            bozuk[sutun] = None
        yield bozuk


def ozellik_ekle(df: DataFrame) -> DataFrame:
    """mesajlari_coz çıktısına (akış DataFrame'i) 5 özelliği ekler.

    groupBy("kart_id").applyInPandasWithState(durum_fonksiyonu, outputStructType=<girdi şeması + 5 özellik
    (sayımlar IntegerType, diğerleri DoubleType)>, stateStructType="durum_json STRING",
    outputMode="append", timeoutConf=GroupStateTimeout.NoTimeout).
    """
    from ortak.ozellikler import OZELLIK_SUTUNLARI
    from pyspark.sql.streaming.state import GroupStateTimeout

    cikti = StructType(list(df.schema.fields))
    for sutun, tur in zip(
        OZELLIK_SUTUNLARI,
        [IntegerType(), IntegerType(), DoubleType(), DoubleType(), DoubleType()],
    ):
        cikti.add(sutun, tur)
    return df.groupBy("kart_id").applyInPandasWithState(
        durum_fonksiyonu,
        outputStructType=cikti,
        stateStructType="durum_json STRING",
        outputMode="append",
        timeoutConf=GroupStateTimeout.NoTimeout,
    )


# ============ Görev B2-3: Model ve puan (Anlaşma 4) ============

def model_yukle(klasor: str = MODEL_KLASORU):
    """(PipelineModel.load(<klasor>/model), <klasor>/model_bilgisi.json sözlüğü) döndürür."""
    from pyspark.ml import PipelineModel

    with open(os.path.join(klasor, "model_bilgisi.json"), encoding="utf-8") as dosya:
        bilgi = json.load(dosya)
    return PipelineModel.load(os.path.join(klasor, "model")), bilgi


def surum_kontrol(model_bilgisi: dict, sema: dict, ozellik_surumu: str) -> None:
    """model_bilgisi['sema_surumu'] == sema['surum'] ve model_bilgisi['ozellik_surumu'] == ozellik_surumu olmalı.
    Değilse ValueError (mesajda iki değer de yazılır). Akış başlamadan çağrılır (Anlaşma 3.4)."""
    for alan, beklenen in [
        ("sema_surumu", sema["surum"]),
        ("ozellik_surumu", ozellik_surumu),
    ]:
        bulunan = model_bilgisi[alan]
        if bulunan != beklenen:
            raise ValueError(f"{alan} uyuşmazlığı: model={bulunan!r}, beklenen={beklenen!r}")


def puanla(parti_df: DataFrame, model, model_bilgisi: dict) -> DataFrame:
    """Normal (akış olmayan) parti DataFrame'ini puanlar.

    - Yalnız isinma = false ve bozuk = false satırlar (diğerleri çıktıda yok).
    - isFraud model girdisi değildir; transform'dan önce 'gercek_etiket' adıyla ayrı tutulur.
    - skor = vector_to_array("olasilik")[1] (double); esik = model_bilgisi["esik"];
      alarm = skor >= esik; model_surumu = model_bilgisi["surum"].
    - Çıktıda ES_ALANLARI için gereken bütün sütunlar bulunur (islenme_zamani ve gecikme_ms hariç).
    """
    from pyspark.ml.functions import vector_to_array

    girdi = (
        parti_df.filter((F.col("isinma") == False) & (F.col("bozuk") == False))
        .withColumn("gercek_etiket", F.col("isFraud").cast("int"))
        .drop("isFraud")
    )
    return (
        model.transform(girdi)
        .withColumn("skor", vector_to_array("olasilik")[1])
        .withColumn("esik", F.lit(float(model_bilgisi["esik"])))
        .withColumn("alarm", F.col("skor") >= F.col("esik"))
        .withColumn("model_surumu", F.lit(model_bilgisi["surum"]))
    )


# ============ Görev B2-4: Elasticsearch'e yazma (Anlaşma 5) ============

def es_belgeleri(pdf: pd.DataFrame, islenme_zamani: datetime) -> list:
    """puanla çıktısının pandas hali → bulk için belge listesi.

    Her belge: {"_index": DIZIN, "_id": str(TransactionID), "_source": {...}}.
    _source: ES_ALANLARI (P_emaildomain pdf'te yoksa hariç), başka alan yok.
    - islenme_zamani: verilen an (UTC). gecikme_ms = int((islenme_zamani − gonderim_zamani) milisaniye).
    - Tarihler ISO-8601 UTC, milisaniyeli: "2018-04-20T02:55:00.000Z".
    - Değerler Python türü (int/float/bool/str/None); NaN/NaT → None; sayımlar int; alarm bool; gercek_etiket int.
    """
    an = _utc_saf(islenme_zamani)
    alanlar = [a for a in ES_ALANLARI if a in pdf.columns or a in ("islenme_zamani", "gecikme_ms")]
    belgeler = []
    for satir in pdf.to_dict("records"):
        gonderim = satir["gonderim_zamani"]
        kaynak = {}
        for alan in alanlar:
            if alan == "islenme_zamani":
                kaynak[alan] = _iso_zaman(an)
            elif alan == "gecikme_ms":
                kaynak[alan] = None if pd.isna(gonderim) else _gecikme_ms(an, gonderim)
            elif alan in _ZAMAN_ALANLARI:
                kaynak[alan] = _iso_zaman(satir[alan])
            else:
                kaynak[alan] = _python_degeri(alan, satir[alan])
        belgeler.append({"_index": DIZIN, "_id": str(int(satir["TransactionID"])), "_source": kaynak})
    return belgeler


def es_yaz(es, belgeler: list) -> int:
    """elasticsearch.helpers.bulk ile yazar; yazılan belge sayısını döndürür.
    Bir belge bile hata verirse istisna yükselir (hatalar sessizce geçilmez; Anlaşma 5.1)."""
    from elasticsearch import helpers

    # raise_on_error=True (varsayılan, açıkça yazıldı): bir belge hata verirse BulkIndexError yükselir.
    yazilan, _ = helpers.bulk(es, belgeler, raise_on_error=True)
    return yazilan


_ZAMAN_ALANLARI = ("olay_zamani", "gonderim_zamani")
_TAMSAYI_ALANLARI = ("TransactionID", "kart_islem_sayisi_1s", "kart_islem_sayisi_24s", "gercek_etiket")


def _utc_saf(an: datetime) -> pd.Timestamp:
    """Verilen anı saat dilimsiz UTC pandas zamanına çevirir (Spark'tan gelen zamanlar saat dilimsiz UTC'dir)."""
    an = pd.Timestamp(an)
    return an.tz_convert("UTC").tz_localize(None) if an.tzinfo is not None else an


def _iso_zaman(deger):
    """Zaman → "2018-04-20T02:55:00.000Z" (ISO-8601 UTC, milisaniyeli); boşsa None."""
    if deger is None or pd.isna(deger):
        return None
    z = _utc_saf(deger)
    return z.strftime("%Y-%m-%dT%H:%M:%S.") + f"{z.microsecond // 1000:03d}Z"


def _gecikme_ms(an: pd.Timestamp, gonderim) -> int:
    """islenme − gonderim, aşağı yuvarlanmış milisaniye (cassandra_satirlari'yla aynı hesap)."""
    return int((an - _utc_saf(gonderim)) // pd.Timedelta(milliseconds=1))


def _python_degeri(alan: str, deger):
    """numpy/pandas değerini JSON'a uygun Python türüne çevirir; NaN → None."""
    if deger is None or (not isinstance(deger, str) and pd.isna(deger)):
        return None
    if alan in _TAMSAYI_ALANLARI:
        return int(deger)
    if alan == "alarm":
        return bool(deger)
    if hasattr(deger, "item"):          # numpy sayı türleri (numpy.float64, numpy.bool_ …)
        return deger.item()
    return deger


# ============ Görev B2-4b: Cassandra'ya yazma (Anlaşma 5.3) ============

def cassandra_satirlari(puanli_df: DataFrame, islenme_zamani: datetime) -> DataFrame:
    """puanla çıktısı (Spark DataFrame) → Cassandra'ya yazılacak DataFrame.

    - Sütunlar: ES_ALANLARI (P_emaildomain puanli_df'te yoksa hariç), başka sütun yok; adlar KÜÇÜK HARF
      (TransactionID → transactionid; Cassandra sütunları küçük harftir, Spark bağlantısı büyük harfli adı eşleyemez).
    - islenme_zamani: verilen an (timestamp). gecikme_ms = islenme_zamani − gonderim_zamani, aşağı yuvarlanmış
      milisaniye (long); es_belgeleri'yle aynı değer. Aynı parti için es_belgeleri'ye verilen AYNI an kullanılır.
    - Türler: transactionid ve gecikme_ms long; sayımlar ve gercek_etiket int; tarihler timestamp; alarm boolean.
    """
    # An saat dilimli (UTC) verilir: saat dilimsiz Python zamanı, Python sürecinin yerel saatiyle yorumlanırdı.
    an = F.lit(_utc_saf(islenme_zamani).tz_localize("UTC").to_pydatetime()).cast(TimestampType())
    df = puanli_df.withColumn("islenme_zamani", an).withColumn(
        "gecikme_ms",
        F.floor((F.unix_micros("islenme_zamani") - F.unix_micros("gonderim_zamani")) / 1000).cast(LongType()),
    )
    secilen = [a for a in ES_ALANLARI if a in df.columns]
    return df.select(*[F.col(a).alias(a.lower()) for a in secilen])


def cassandra_yaz(df: DataFrame) -> None:
    """df.write.format("org.apache.spark.sql.cassandra"), keyspace=KEYSPACE, table=TABLO, mode("append").
    Aynı anahtar (kart_id, olay_zamani, transactionid) üzerine yazar → kopya olmaz. Hata yutulmaz (Anlaşma 5.1 gibi)."""
    (df.write.format("org.apache.spark.sql.cassandra")
       .options(keyspace=KEYSPACE, table=TABLO)
       .mode("append")
       .save())


# ============ Görev B2-5: Akış (Anlaşma 2.3.1, 2.5, 3.4, 5.1, 5.3) ============

def parti_isleyici(model, model_bilgisi: dict, es) -> Callable[[DataFrame, int], None]:
    """foreachBatch için fonksiyon döndürür: (parti_df, parti_no) → None.

    Parti başına: persist; bozuk satırları say ve yaz (print); puanla → sonucu da persist (iki kez kullanılır);
    an = şimdi (UTC); toPandas (parti küçüktür) → es_belgeleri(pdf, an) → es_yaz;
    cassandra_satirlari(puanli, an) → cassandra_yaz; unpersist (ikisi de); kısa özet yaz (parti_no, işlem, alarm, bozuk).
    """
    def isle(parti_df: DataFrame, parti_no: int) -> None:
        parti = parti_df.persist()          # parti birden çok kez kullanılır; yoksa durumlu aşama yeniden çalışabilir
        try:
            bozuk = parti.where(F.col("bozuk")).count()
            # Yalnız yazılacak alanlar seçilir: 124 veri sütunu ve modelin ara vektörleri toPandas'ı ve önbelleği
            # büyütüyordu (ölçüm 2026-12-13: hız 1440'ta p95 4,7 sn, 19 "falling behind"). ES ve Cassandra için iki kez kullanılır.
            hesaplanan = ("islenme_zamani", "gecikme_ms")
            puanli = puanla(parti, model, model_bilgisi)
            puanli = puanli.select(*[a for a in ES_ALANLARI if a in puanli.columns and a not in hesaplanan]).persist()
            try:
                an = datetime.now(timezone.utc)                     # partide BİR KEZ: iki depoda aynı islenme_zamani
                pdf = puanli.toPandas()
                if len(pdf):                                        # yalnız ısınmadan oluşan partide yazılacak kayıt yok
                    es_yaz(es, es_belgeleri(pdf, an))
                    cassandra_yaz(cassandra_satirlari(puanli, an))
                alarm = int(pdf["alarm"].sum()) if len(pdf) else 0
                print(f"parti {parti_no}: {len(pdf)} işlem, {alarm} alarm, {bozuk} bozuk", flush=True)
            finally:
                puanli.unpersist()
        finally:
            parti.unpersist()

    return isle


def akisi_baslat(spark: SparkSession) -> StreamingQuery:
    """Akışı kurar ve başlatır:
    Kafka (KAFKA_ADRESI, KONU, startingOffsets="earliest") → mesajlari_coz → ozellik_ekle →
    writeStream.foreachBatch(parti_isleyici(...)).option("checkpointLocation", ARA_KAYIT).trigger(processingTime=TETIK).
    Başlamadan önce: sema_oku, model_yukle, surum_kontrol (uyuşmazsa başlamaz).
    """
    from elasticsearch import Elasticsearch
    from ortak.ozellikler import OZELLIK_SURUMU

    sema = sema_oku()
    model, model_bilgisi = model_yukle(MODEL_KLASORU)
    surum_kontrol(model_bilgisi, sema, OZELLIK_SURUMU)
    es = Elasticsearch(ES_ADRESI)                       # istemci bir kez oluşturulur, her partide kullanılır

    kafka = (spark.readStream.format("kafka")
             .option("kafka.bootstrap.servers", KAFKA_ADRESI)
             .option("subscribe", KONU)
             .option("startingOffsets", "earliest")
             .load())
    akis = ozellik_ekle(mesajlari_coz(kafka, sema))
    return (akis.writeStream
            .foreachBatch(parti_isleyici(model, model_bilgisi, es))
            .option("checkpointLocation", ARA_KAYIT)
            .trigger(processingTime=TETIK)
            .start())


def main() -> None:
    spark = SparkSession.builder.appName("b2_canli_puanlama").getOrCreate()
    sorgu = akisi_baslat(spark)
    print(f"Akış başladı: {KONU} → {DIZIN} (ara kayıt: {ARA_KAYIT}). Durdurmak: Ctrl+C", flush=True)
    try:
        sorgu.awaitTermination()
    except KeyboardInterrupt:          # Ctrl+C: ara kayıt tutarlı kalır; kapanışta Spark'ın bastığı py4j uyarıları zararsızdır
        print("Durduruluyor…", flush=True)
        sorgu.stop()


if __name__ == "__main__":
    main()
