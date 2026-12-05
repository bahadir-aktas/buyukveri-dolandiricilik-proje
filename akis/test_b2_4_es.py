# Görev B2-4 testi: es_belgeleri (servis gerekmez) ve es_yaz (Elasticsearch gerekir; Anlaşma 5).
#   docker compose --profile canli run --rm spark python3 /proje/akis/test_b2_4_es.py
# DİKKAT: sifirla.py'yi çalıştırır → islem-skorlari dizini, Kafka'daki işlemler ve ara kayıt silinir.
import json, os, re, subprocess, sys, traceback
from datetime import datetime, timezone
import numpy as np, pandas as pd

hatalar = []
def kontrol(ad, sart, ayrinti=""):
    print(("OK   " if sart else "HATA ") + ad + (f" ({ayrinti})" if ayrinti else ""), flush=True)
    if not sart: hatalar.append(ad)
def dene(ad, f):
    try: f()
    except NotImplementedError as e: kontrol(ad, False, f"henüz yazılmadı: {e}")
    except Exception as e: kontrol(ad, False, f"{type(e).__name__}: {str(e)[:300]}"); traceback.print_exc()

from akis import puanlama as p
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$")
SIFIRLA = "/proje/altyapi/sifirla.py"
pdf = pd.DataFrame({
    "TransactionID": np.array([3459432, 3459433, 3459434], dtype="int64"), "TransactionDT": np.array([12192900, 12192901, 12192960], dtype="int64"),
    "olay_zamani": pd.to_datetime(["2018-04-20 02:55:00", "2018-04-20 02:55:01", "2018-04-20 02:56:00"]),
    "gonderim_zamani": pd.to_datetime(["2026-12-20 14:03:11.482", "2026-12-20 14:03:11.500", "2026-12-20 14:03:12.000"]),
    "kart_id": ["9300|103|185|visa|138|debit|NA", "1|NA|NA|visa|NA|debit|NA", "2|NA|NA|mastercard|NA|credit|315"],
    "TransactionAmt": [33.261, 10.0, 250.5], "ProductCD": ["C", "W", None], "card4": ["visa", "visa", "mastercard"], "card6": ["debit", "debit", "credit"],
    "C1": [1.0, np.nan, 3.0], "isinma": [False] * 3, "bozuk": [False] * 3,
    "kart_islem_sayisi_1s": np.array([0, 2, 1], dtype="int32"), "kart_islem_sayisi_24s": np.array([0, 5, 1], dtype="int32"),
    "kart_tutar_ort_7g": [np.nan, 12.5, 100.0], "tutar_ort_orani": [np.nan, 0.8, 2.505], "son_islemden_gecen_sn": [np.nan, 30.0, 4000.0],
    "skor": [0.91, 0.12, 0.5], "esik": [0.5] * 3, "alarm": np.array([True, False, True]), "model_surumu": ["v0"] * 3,
    "gercek_etiket": np.array([1, 0, 0], dtype="int32")})
AN = datetime(2026, 12, 20, 14, 3, 12, tzinfo=timezone.utc)
belgeler = []

def t_belgeler():
    global belgeler
    belgeler = p.es_belgeleri(pdf, AN)
    kontrol("belge sayısı", len(belgeler) == 3)
    b = {x["_id"]: x for x in belgeler}
    kontrol("_index ve _id (metin TransactionID)", set(b) == {"3459432", "3459433", "3459434"} and all(x["_index"] == p.DIZIN for x in belgeler))
    beklenen = set(p.ES_ALANLARI) - {"P_emaildomain"}
    kontrol("_source alanları = ES_ALANLARI (P_emaildomain yok, fazlası yok)", all(set(x["_source"]) == beklenen for x in belgeler),
            str(sorted(set(belgeler[0]["_source"]) ^ beklenen)))
    s = b["3459432"]["_source"]
    kontrol("tarihler ISO-8601 UTC milisaniyeli", all(ISO.match(x["_source"][k]) for x in belgeler for k in ("olay_zamani", "gonderim_zamani", "islenme_zamani")))
    kontrol("olay_zamani / islenme_zamani değeri", (s["olay_zamani"], s["islenme_zamani"]) == ("2018-04-20T02:55:00.000Z", "2026-12-20T14:03:12.000Z"))
    kontrol("gecikme_ms = islenme − gonderim", s["gecikme_ms"] == 518 and b["3459434"]["_source"]["gecikme_ms"] == 0, str(s["gecikme_ms"]))
    kontrol("NaN → None", s["kart_tutar_ort_7g"] is None and s["tutar_ort_orani"] is None and b["3459434"]["_source"]["ProductCD"] is None)
    tipler = all(type(x["_source"][k]) is int for x in belgeler for k in ("TransactionID", "gecikme_ms", "kart_islem_sayisi_1s", "kart_islem_sayisi_24s", "gercek_etiket"))
    kontrol("tamsayılar Python int", tipler)
    kontrol("alarm Python bool, skor Python float", all(type(x["_source"]["alarm"]) is bool and type(x["_source"]["skor"]) is float for x in belgeler))
    json.dumps([x["_source"] for x in belgeler], allow_nan=False); kontrol("JSON'a NaN'sız yazılabilir", True)
    b2 = p.es_belgeleri(pdf.assign(P_emaildomain=["gmail.com", None, np.nan]), AN)
    kontrol("P_emaildomain varsa yazılır (boşsa None)", [x["_source"].get("P_emaildomain", "YOK") for x in b2] == ["gmail.com", None, None])
dene("es_belgeleri", t_belgeler)

def t_yaz():
    from elasticsearch import Elasticsearch
    es = Elasticsearch(p.ES_ADRESI)
    if subprocess.run([sys.executable, SIFIRLA, "--evet"], capture_output=True).returncode != 0:
        kontrol("sıfırlama (servisler açık mı?)", False); return
    kontrol("es_yaz: yazılan sayı", p.es_yaz(es, belgeler) == 3)
    es.indices.refresh(index=p.DIZIN)
    kontrol("dizinde 3 belge", es.count(index=p.DIZIN)["count"] == 3)
    p.es_yaz(es, belgeler); es.indices.refresh(index=p.DIZIN)
    kontrol("aynı belgeler yeniden yazılınca kopya yok (_id)", es.count(index=p.DIZIN)["count"] == 3)
    kotu = [{"_index": p.DIZIN, "_id": "1", "_source": {**belgeler[0]["_source"], "fazla_alan": 1}}]
    try: p.es_yaz(es, kotu); kontrol("şablonda olmayan alan → istisna (sessiz geçmez)", False)
    except NotImplementedError: raise
    except Exception: kontrol("şablonda olmayan alan → istisna (sessiz geçmez)", True)
    subprocess.run([sys.executable, SIFIRLA, "--evet"], capture_output=True)
if belgeler: dene("es_yaz", t_yaz)
else: kontrol("es_yaz (önce es_belgeleri)", False, "atlandı")

print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA")
sys.exit(1 if hatalar else 0)
