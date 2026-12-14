from bisect import bisect_left
import json

import numpy as np
import pandas as pd


OZELLIK_SURUMU = "1"

OZELLIK_SUTUNLARI = [
    "kart_islem_sayisi_1s",
    "kart_islem_sayisi_24s",
    "kart_tutar_ort_7g",
    "tutar_ort_orani",
    "son_islemden_gecen_sn"
]


def bos_durum() -> dict:
    return {"gecmis": []}


def ozellik_hesapla(
    durum: dict,
    islemler: pd.DataFrame
) -> tuple[pd.DataFrame, dict]:

    sonuc = islemler.sort_values(
        ["TransactionDT", "TransactionID"]
    ).reset_index(drop=True).copy()

    gecmis = [kayit.copy() for kayit in durum["gecmis"]]

    zamanlar = [
        kayit["TransactionDT"] for kayit in gecmis
    ]

    sayim_1s = []
    sayim_24s = []
    ortalama_7g = []
    tutar_orani = []
    gecen_sure = []

    for islem_id, t, tutar in sonuc[
        ["TransactionID", "TransactionDT", "TransactionAmt"]
    ].itertuples(index=False, name=None):

        islem_id = int(islem_id)
        t = int(t)
        tutar = float(tutar)

        # 7 günden eski işlemleri geçmişten çıkar.
        baslangic = bisect_left(zamanlar, t - 604800)

        if baslangic > 0:
            del gecmis[:baslangic]
            del zamanlar[:baslangic]

        # Son 1 saat ve 24 saatteki önceki işlem sayıları.
        baslangic_1s = bisect_left(zamanlar, t - 3600)
        baslangic_24s = bisect_left(zamanlar, t - 86400)

        sayim_1s.append(len(gecmis) - baslangic_1s)
        sayim_24s.append(len(gecmis) - baslangic_24s)

        if gecmis:
            ortalama = sum(
                kayit["TransactionAmt"]
                for kayit in gecmis
            ) / len(gecmis)

            ortalama_7g.append(ortalama)

            tutar_orani.append(
                tutar / ortalama
                if ortalama != 0 else np.nan
            )

            gecen_sure.append(
                float(t - zamanlar[-1])
            )

        else:
            ortalama_7g.append(np.nan)
            tutar_orani.append(np.nan)
            gecen_sure.append(np.nan)

        # Mevcut işlem, hesaplamadan SONRA geçmişe eklenir.
        gecmis.append({
            "TransactionID": islem_id,
            "TransactionDT": t,
            "TransactionAmt": tutar
        })

        zamanlar.append(t)

    sonuc["kart_islem_sayisi_1s"] = np.array(
        sayim_1s, dtype=np.int32
    )

    sonuc["kart_islem_sayisi_24s"] = np.array(
        sayim_24s, dtype=np.int32
    )

    sonuc["kart_tutar_ort_7g"] = np.array(
        ortalama_7g, dtype=np.float64
    )

    sonuc["tutar_ort_orani"] = np.array(
        tutar_orani, dtype=np.float64
    )

    sonuc["son_islemden_gecen_sn"] = np.array(
        gecen_sure, dtype=np.float64
    )

    return sonuc, {"gecmis": gecmis}


def durum_json(durum: dict) -> str:
    return json.dumps(
        durum,
        ensure_ascii=False,
        allow_nan=False
    )


def json_durum(metin: str) -> dict:
    return json.loads(metin)
