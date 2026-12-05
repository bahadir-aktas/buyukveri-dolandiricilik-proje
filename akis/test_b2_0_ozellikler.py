# ortak/ozellikler.py testi (Anlaşma 3). B2'nin geçici sürümü için de, A2'nin teslim ettiği sürüm için de çalışır. Servis gerekmez.
#   docker compose run --rm spark python3 /proje/akis/test_b2_0_ozellikler.py
import ast, inspect, json, math, sys, time, traceback
import numpy as np, pandas as pd

hatalar = []
def kontrol(ad, sart, ayrinti=""):
    print(("OK   " if sart else "HATA ") + ad + (f" ({ayrinti})" if ayrinti else ""), flush=True)
    if not sart: hatalar.append(ad)
def dene(ad, f):
    try: f()
    except Exception as e: kontrol(ad, False, f"{type(e).__name__}: {str(e)[:300]}"); traceback.print_exc()

try:
    import ortak.ozellikler as oz
except ImportError as e:
    kontrol("ortak/ozellikler.py içe aktarılabilir", False, str(e)); print("SONUÇ: 1 HATA"); sys.exit(1)

OZ = ["kart_islem_sayisi_1s", "kart_islem_sayisi_24s", "kart_tutar_ort_7g", "tutar_ort_orani", "son_islemden_gecen_sn"]
kontrol("OZELLIK_SURUMU = '1'", getattr(oz, "OZELLIK_SURUMU", None) == "1")
kontrol("OZELLIK_SUTUNLARI (sırayla)", list(getattr(oz, "OZELLIK_SUTUNLARI", [])) == OZ)
kontrol("pyspark import edilmez", not any(isinstance(n, (ast.Import, ast.ImportFrom)) and "pyspark" in ast.unparse(n)
                                         for n in ast.walk(ast.parse(inspect.getsource(oz)))))

GIRDI = pd.DataFrame({"TransactionID": [11, 10, 12, 13, 14, 15, 16, 17],
                      "TransactionDT": [1000, 1000, 4600, 4601, 90000, 694800, 694801, 1400000],
                      "TransactionAmt": [50.0, 100.0, 30.0, 20.0, 200.0, 10.0, 40.0, 60.0],
                      "kart_id": ["X"] * 8})
B = None
BEKLENEN = [  # TransactionID, 1s, 24s, ort, oran, son
    (10, 0, 0, B, B, B), (11, 1, 1, 100.0, 0.5, 0.0), (12, 2, 2, 75.0, 0.4, 3600.0), (13, 1, 3, 60.0, 1 / 3, 1.0),
    (14, 0, 2, 50.0, 4.0, 85399.0), (15, 0, 0, 200.0, 0.05, 604800.0), (16, 1, 1, 10.0, 4.0, 1.0), (17, 0, 0, B, B, B)]

def ayni(a, b):
    bos_a = a is None or (isinstance(a, float) and math.isnan(a)); bos_b = b is None or (isinstance(b, float) and math.isnan(b))
    return bos_a == bos_b and (bos_a or abs(float(a) - float(b)) < 1e-12)

def karsilastir(df):
    df = df.reset_index(drop=True)
    if list(df["TransactionID"]) != [r[0] for r in BEKLENEN]: return [("sıra", list(df["TransactionID"]))]
    return [(r[0], c, df.loc[i, c], v) for i, r in enumerate(BEKLENEN) for c, v in zip(OZ, r[1:]) if not ayni(df.loc[i, c], v)]

tek = {}
def t_elle():
    sonuc, durum = oz.ozellik_hesapla(oz.bos_durum(), GIRDI.copy())
    tek["sonuc"], tek["durum"] = sonuc, durum
    kontrol("elle örnek: 8 satır, beklenen değerler", not karsilastir(sonuc), str(karsilastir(sonuc)[:3]))
    kontrol("girdi sütunları korunur + 5 özellik", list(sonuc.columns) == list(GIRDI.columns) + OZ, str(list(sonuc.columns)))
    kontrol("sayımlar tamsayı, boş değil", all(str(sonuc[c].dtype).startswith("int") for c in OZ[:2]), str(sonuc.dtypes[OZ[:2]].to_dict()))
dene("elle örnek", t_elle)

def t_parca():
    d = oz.bos_durum(); parcalar = []
    sirali = GIRDI.sort_values(["TransactionDT", "TransactionID"])
    for bas, son in [(0, 3), (3, 6), (6, 8)]:
        s, d = oz.ozellik_hesapla(oz.json_durum(oz.durum_json(d)), sirali.iloc[bas:son].copy())
        parcalar.append(s)
    birlesik = pd.concat(parcalar)
    kontrol("parça parça (3+3+2, durum JSON'dan geçerek) = tek çağrı", not karsilastir(birlesik), str(karsilastir(birlesik)[:3]))
dene("parça parça", t_parca)

def t_json():
    d = tek.get("durum")
    m = oz.durum_json(d)
    kontrol("durum_json metin döndürür", isinstance(m, str))
    kontrol("JSON gidiş-dönüş eşit", oz.json_durum(m) == d)
    yeni = pd.DataFrame({"TransactionID": [18], "TransactionDT": [1400001], "TransactionAmt": [30.0], "kart_id": ["X"]})
    s, _ = oz.ozellik_hesapla(oz.json_durum(m), yeni)
    r = s.iloc[0]
    kontrol("son durum yalnız 7 günlük geçmişi taşır (sonraki işlem: 1, 1, 60.0, 0.5, 1.0)",
            all(ayni(r[c], v) for c, v in zip(OZ, [1, 1, 60.0, 0.5, 1.0])), str([r[c] for c in OZ]))
if "durum" in tek: dene("JSON", t_json)

def t_hiz():
    rng = np.random.default_rng(42)
    n = 9900
    df = pd.DataFrame({"TransactionID": np.arange(1, n + 1), "TransactionDT": np.sort(rng.integers(86400, 86400 + 182 * 86400, n)),
                       "TransactionAmt": rng.uniform(1, 500, n).round(2), "kart_id": ["Y"] * n})
    t = time.perf_counter(); oz.ozellik_hesapla(oz.bos_durum(), df); sure = time.perf_counter() - t
    kontrol("9.900 işlemlik kart < 10 sn", sure < 10, f"{sure:.2f} sn")
dene("hız", t_hiz)

print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA")
sys.exit(1 if hatalar else 0)
