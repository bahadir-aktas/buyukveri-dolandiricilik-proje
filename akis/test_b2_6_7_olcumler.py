# Görev B2-6 ve B2-7 testi: karsilastir (Anlaşma 4.4) ve gecikme_ozeti. Servis gerekmez.
#   docker compose run --rm spark python3 /proje/akis/test_b2_6_7_olcumler.py
import sys, traceback
import numpy as np, pandas as pd

hatalar = []
def kontrol(ad, sart, ayrinti=""):
    print(("OK   " if sart else "HATA ") + ad + (f" ({ayrinti})" if ayrinti else ""), flush=True)
    if not sart: hatalar.append(ad)
def dene(ad, f):
    try: f()
    except NotImplementedError as e: kontrol(ad, False, f"henüz yazılmadı: {e}")
    except Exception as e: kontrol(ad, False, f"{type(e).__name__}: {str(e)[:300]}"); traceback.print_exc()

from akis import olcumler as o
S = ["TransactionID"] + o.OZELLIKLER + ["skor"]
toplu = pd.DataFrame([[1, 0, 1, np.nan, np.nan, np.nan, 0.10],
                      [2, 2, 5, 12.5, 0.8, 30.0, 0.20],
                      [3, 1, 1, 100.0, 2.5, 4000.0, 0.30],
                      [4, 0, 0, np.nan, np.nan, np.nan, 0.40]], columns=S)
canli = pd.DataFrame([[1, 0, 1, np.nan, np.nan, np.nan, 0.10 + 1e-8],   # skor farkı tolerans içinde
                      [2, 3, 5, 12.5, 0.8, 30.0, 0.20],                   # sayım farkı
                      [3, 1, 1, 100.001, 2.5, 4000.0, 0.30],              # ondalık farkı
                      [4, 0, 0, 5.0, np.nan, np.nan, 0.40],               # yalnız biri boş
                      [9, 0, 0, np.nan, np.nan, np.nan, 0.99]], columns=S)  # toplu tarafta yok → karşılaştırılmaz

def t_karsilastir():
    r = o.karsilastir(toplu, canli)
    kontrol("sütunlar", list(r.columns) == o.TUTARLILIK_SUTUNLARI, str(list(r.columns)))
    kontrol("yalnız uyuşmayanlar, sıralı", [(int(a), b) for a, b in zip(r.TransactionID, r.sutun)] ==
            [(2, "kart_islem_sayisi_1s"), (3, "kart_tutar_ort_7g"), (4, "kart_tutar_ort_7g")], str(r.values.tolist()))
    f = r.set_index(["TransactionID", "sutun"])
    kontrol("fark değeri", abs(f.loc[(2, "kart_islem_sayisi_1s"), "fark"] - 1) < 1e-12 and abs(f.loc[(3, "kart_tutar_ort_7g"), "fark"] - 0.001) < 1e-9)
    kontrol("yalnız biri boşsa fark boş", pd.isna(f.loc[(4, "kart_tutar_ort_7g"), "fark"]))
    bos = o.karsilastir(toplu, toplu.copy())
    kontrol("uyuşmazlık yoksa boş tablo (aynı sütunlar)", len(bos) == 0 and list(bos.columns) == o.TUTARLILIK_SUTUNLARI)
dene("karsilastir", t_karsilastir)

def t_gecikme():
    g = o.gecikme_ozeti([100, 200, 300, 400], 1440)
    kontrol("anahtarlar", list(g) == o.GECIKME_SUTUNLARI, str(list(g)))
    beklenen = {"hiz_carpani": 1440, "islem_sayisi": 4, "gecikme_ms_medyan": 250.0, "gecikme_ms_p95": 385.0, "gecikme_ms_en_buyuk": 400}
    kontrol("değerler (ondalıklar ±1e-9)", all(abs(float(g[k]) - v) < 1e-9 for k, v in beklenen.items()), str(g))
    try: o.gecikme_ozeti([], 1440); kontrol("boş girdi → ValueError", False)
    except ValueError: kontrol("boş girdi → ValueError", True)
dene("gecikme_ozeti", t_gecikme)

print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA")
sys.exit(1 if hatalar else 0)
