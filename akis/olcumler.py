# B2: Tutarlılık (Anlaşma 4.4) ve gecikme ölçümü (Anlaşma 6, akis/sonuclar/).
# İSKELET: Adlar ve imzalar SABİT; içleri B2 doldurur (Görev B2-6, B2-7). Testler: akis/test_b2_6_7_olcumler.py
#
# Çalıştırma (akış bitince; servisler açık; altyapi/ klasöründe):
#   docker compose --profile canli run --rm spark python3 /proje/akis/olcumler.py tutarlilik
#   docker compose --profile canli run --rm spark python3 /proje/akis/olcumler.py gecikme --hiz-carpani 1440
import os
import sys

import pandas as pd

from akis.puanlama import DIZIN, ES_ADRESI, MODEL_KLASORU  # aynı adresler ve klasörler

OZELLIKLER = ["kart_islem_sayisi_1s", "kart_islem_sayisi_24s", "kart_tutar_ort_7g", "tutar_ort_orani", "son_islemden_gecen_sn"]
SAYIMLAR = ["kart_islem_sayisi_1s", "kart_islem_sayisi_24s"]
TOLERANS = 1e-6
SONUC_KLASORU = os.environ.get("SONUC_KLASORU", "/proje/akis/sonuclar")
TUTARLILIK_SUTUNLARI = ["TransactionID", "sutun", "toplu_deger", "canli_deger", "fark"]
GECIKME_SUTUNLARI = ["hiz_carpani", "islem_sayisi", "gecikme_ms_medyan", "gecikme_ms_p95", "gecikme_ms_en_buyuk"]


def karsilastir(toplu: pd.DataFrame, canli: pd.DataFrame) -> pd.DataFrame:
    """Görev B2-6. toplu = modeller/vN/kontrol_ornekleri.csv; canli = aynı işlemlerin ES'deki kayıtları.
    İkisinde de TransactionID, OZELLIKLER, skor sütunları var.

    Yalnız iki tarafta da bulunan TransactionID'ler karşılaştırılır. Her (TransactionID, sütun) için:
    - sayımlar birebir aynı olmalı; diğerleri ve skor |fark| < TOLERANS;
    - iki taraf da boşsa uyuşur; yalnız biri boşsa uyuşmaz (fark boş).
    - fark = canli_deger − toplu_deger (işaretli; ikisinden biri boşsa boş).
    Döndürür: yalnız UYUŞMAYAN satırlar, sütunlar TUTARLILIK_SUTUNLARI; TransactionID ve sütuna göre sıralı.
    Uyuşmazlık yoksa aynı sütunlarla boş tablo.
    """
    raise NotImplementedError("B2: Görev B2-6")


def gecikme_ozeti(gecikmeler_ms, hiz_carpani: float) -> dict:
    """Görev B2-7. gecikmeler_ms: ES'deki gecikme_ms değerleri (liste/Series).
    Döndürür: GECIKME_SUTUNLARI anahtarlı sözlük; medyan ve p95 pandas quantile (doğrusal) ile, en büyük max;
    islem_sayisi int. Boş girdi → ValueError."""
    raise NotImplementedError("B2: Görev B2-7")


def main(argv) -> None:
    """argv: sys.argv[1:] (örn. ["tutarlilik"] ya da ["gecikme", "--hiz-carpani", "1440"]).
    ES'den kayıtlar Elasticsearch(ES_ADRESI) ile DIZIN'den alınır; arama varsayılan olarak yalnız 10 kayıt döndürür:
    bütün kayıtlar için elasticsearch.helpers.scan kullanılır.
    'tutarlilik': kontrol_ornekleri.csv (MODEL_KLASORU) ile ES'deki kayıtları karşılaştırır → SONUC_KLASORU/tutarlilik.csv,
    uyuşmayan satır sayısını yazar. 'gecikme --hiz-carpani X': ES'deki bütün gecikme_ms → SONUC_KLASORU/gecikme.csv'ye
    bir satır EKLER (dosya yoksa başlıkla oluşturur)."""
    raise NotImplementedError("B2: Görev B2-6 / B2-7")


if __name__ == "__main__":
    main(sys.argv[1:])
