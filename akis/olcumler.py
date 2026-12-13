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
    sutunlar = OZELLIKLER + ["skor"]
    birlesik = toplu[["TransactionID"] + sutunlar].merge(
        canli[["TransactionID"] + sutunlar], on="TransactionID", suffixes=("_toplu", "_canli"))
    satirlar = []
    for kayit in birlesik.to_dict("records"):
        for sutun in sutunlar:
            t, c = kayit[f"{sutun}_toplu"], kayit[f"{sutun}_canli"]
            t_bos, c_bos = pd.isna(t), pd.isna(c)
            if t_bos and c_bos:
                continue                                    # iki taraf da boş → uyuşur
            if t_bos or c_bos:
                satirlar.append((kayit["TransactionID"], sutun, t, c, float("nan")))
                continue
            fark = float(c) - float(t)
            uyusmaz = (fark != 0) if sutun in SAYIMLAR else (abs(fark) >= TOLERANS)
            if uyusmaz:
                satirlar.append((kayit["TransactionID"], sutun, t, c, fark))
    sonuc = pd.DataFrame(satirlar, columns=TUTARLILIK_SUTUNLARI)
    return sonuc.sort_values(["TransactionID", "sutun"]).reset_index(drop=True)


def gecikme_ozeti(gecikmeler_ms, hiz_carpani: float) -> dict:
    """Görev B2-7. gecikmeler_ms: ES'deki gecikme_ms değerleri (liste/Series).
    Döndürür: GECIKME_SUTUNLARI anahtarlı sözlük; medyan ve p95 pandas quantile (doğrusal) ile, en büyük max;
    islem_sayisi int. Boş girdi → ValueError."""
    seri = pd.Series(list(gecikmeler_ms), dtype="float64").dropna()
    if seri.empty:
        raise ValueError("gecikme ölçümü için kayıt yok (ES'de gecikme_ms boş)")
    return {
        "hiz_carpani": hiz_carpani,
        "islem_sayisi": int(len(seri)),
        "gecikme_ms_medyan": float(seri.quantile(0.5)),
        "gecikme_ms_p95": float(seri.quantile(0.95)),
        "gecikme_ms_en_buyuk": float(seri.max()),
    }


def main(argv) -> None:
    """argv: sys.argv[1:] (örn. ["tutarlilik"] ya da ["gecikme", "--hiz-carpani", "1440"]).
    ES'den kayıtlar Elasticsearch(ES_ADRESI) ile DIZIN'den alınır; arama varsayılan olarak yalnız 10 kayıt döndürür:
    bütün kayıtlar için elasticsearch.helpers.scan kullanılır.
    'tutarlilik': kontrol_ornekleri.csv (MODEL_KLASORU) ile ES'deki kayıtları karşılaştırır → SONUC_KLASORU/tutarlilik.csv,
    uyuşmayan satır sayısını yazar. 'gecikme --hiz-carpani X': ES'deki bütün gecikme_ms → SONUC_KLASORU/gecikme.csv'ye
    bir satır EKLER (dosya yoksa başlıkla oluşturur)."""
    if not argv or argv[0] not in ("tutarlilik", "gecikme"):
        raise SystemExit("Kullanım: olcumler.py tutarlilik | olcumler.py gecikme --hiz-carpani X")
    os.makedirs(SONUC_KLASORU, exist_ok=True)

    if argv[0] == "tutarlilik":
        toplu = pd.read_csv(os.path.join(MODEL_KLASORU, "kontrol_ornekleri.csv"))
        canli = pd.DataFrame(_es_kayitlari(["TransactionID"] + OZELLIKLER + ["skor"]))
        sonuc = karsilastir(toplu, canli)
        yol = os.path.join(SONUC_KLASORU, "tutarlilik.csv")
        sonuc.to_csv(yol, index=False)
        ortak = len(set(toplu["TransactionID"]) & set(canli["TransactionID"])) if len(canli) else 0
        print(f"Tutarlılık: {ortak} ortak işlem × {len(OZELLIKLER) + 1} sütun karşılaştırıldı; "
              f"uyuşmayan satır: {len(sonuc)} → {yol}", flush=True)
        return

    if len(argv) != 3 or argv[1] != "--hiz-carpani":
        raise SystemExit("Kullanım: olcumler.py gecikme --hiz-carpani X")
    hiz = float(argv[2])
    hiz = int(hiz) if hiz.is_integer() else hiz
    ozet = gecikme_ozeti([k["gecikme_ms"] for k in _es_kayitlari(["gecikme_ms"])], hiz)
    yol = os.path.join(SONUC_KLASORU, "gecikme.csv")
    pd.DataFrame([ozet], columns=GECIKME_SUTUNLARI).to_csv(yol, mode="a", index=False, header=not os.path.exists(yol))
    print(f"Gecikme (hız ×{hiz}): {ozet['islem_sayisi']} işlem, medyan {ozet['gecikme_ms_medyan']:.0f} ms, "
          f"p95 {ozet['gecikme_ms_p95']:.0f} ms, en büyük {ozet['gecikme_ms_en_buyuk']:.0f} ms → {yol}", flush=True)


def _es_kayitlari(alanlar: list) -> list:
    """DIZIN'deki bütün belgelerin istenen alanları (helpers.scan: varsayılan arama yalnız 10 kayıt döndürür)."""
    from elasticsearch import Elasticsearch, helpers

    es = Elasticsearch(ES_ADRESI)
    return [{a: h["_source"].get(a) for a in alanlar}
            for h in helpers.scan(es, index=DIZIN, query={"query": {"match_all": {}}}, _source=alanlar)]


if __name__ == "__main__":
    main(sys.argv[1:])
