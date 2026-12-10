# Görev B2-5 testi: uçtan uca canlı puanlama (Anlaşma 2.3.1, 2.4, 3.4, 5).
# Gerekir: servisler açık (--profile canli), hazirla.py yapılmış, veri/temiz/ (A1'in ya da B1'in deneme verisi),
#          model (varsayılan /proje/modeller/v0; başka klasör için MODEL_KLASORU ortam değişkeni).
#   docker compose --profile canli run --rm spark python3 /proje/akis/test_b2_5_akis.py
# DİKKAT: sifirla.py'yi çalıştırır (Kafka'daki işlemler, ara kayıt, islem-skorlari ve Cassandra'daki islem_skorlari satırları silinir).
# Süre: birkaç dakika. Aynı anda başka Spark oturumu (defter) açık olmamalı.
import json, os, signal, subprocess, sys, tempfile, time
import pandas as pd

hatalar = []
def kontrol(ad, sart, ayrinti=""):
    print(("OK   " if sart else "HATA ") + ad + (f" ({ayrinti})" if ayrinti else ""), flush=True)
    if not sart: hatalar.append(ad)
def bitir():
    print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA"); sys.exit(1 if hatalar else 0)

N = int(os.environ.get("TEST_ISLEM", "300"))
VERI = os.environ.get("VERI_KLASORU", "/proje/veri/temiz")
MODEL = os.environ.get("MODEL_KLASORU", "/proje/modeller/v0")
ES_ADRESI = os.environ.get("ES_ADRESI", "http://elasticsearch:9200")
DIZIN = "islem-skorlari"
SIFIRLA = ["python3", "/proje/altyapi/sifirla.py", "--evet"]
GONDERICI = ["python3", "/proje/gonderici/gonderici.py", "--en-fazla", str(N), "--hiz-carpani", "1000000"]
AKIS = ["python3", "-c", "from akis import puanlama; puanlama.main()"]   # çalışma klasöründeki akis/puanlama.py
GUNLUK = tempfile.mktemp(suffix="_akis.log")

if not os.path.exists(os.path.join(MODEL, "model_bilgisi.json")):
    kontrol("model var", False, f"{MODEL} boş. A2'nin v0'ı gelmediyse kendi deneme modelinizi kurup MODEL_KLASORU ile verin (Görev B2-3 adım 4)"); bitir()
bilgi = json.load(open(os.path.join(MODEL, "model_bilgisi.json"), encoding="utf-8"))
sema = json.load(open(os.path.join(VERI, "sema.json"), encoding="utf-8"))
from elasticsearch import Elasticsearch
es = Elasticsearch(ES_ADRESI)
from cassandra.cluster import Cluster, ExecutionProfile, EXEC_PROFILE_DEFAULT
from cassandra.policies import DCAwareRoundRobinPolicy
kume = Cluster([os.environ.get("CASSANDRA_ADRESI", "cassandra")], execution_profiles={EXEC_PROFILE_DEFAULT: ExecutionProfile(
    load_balancing_policy=DCAwareRoundRobinPolicy(local_dc="datacenter1"))})
cs = kume.connect()
CASS_TABLO = "dolandiricilik.islem_skorlari"

def sayi():
    try:
        es.indices.refresh(index=DIZIN); return es.count(index=DIZIN)["count"]
    except Exception:
        return 0

def cass_sayi():
    return cs.execute(f"SELECT COUNT(*) FROM {CASS_TABLO}").one()[0]

def akis_baslat():
    g = open(GUNLUK, "a")
    p = subprocess.Popen(AKIS, stdout=g, stderr=subprocess.STDOUT, env={**os.environ, "MODEL_KLASORU": MODEL})
    for _ in range(180):
        if "Akış başladı" in open(GUNLUK).read(): return p
        if p.poll() is not None: break
        time.sleep(1)
    print(open(GUNLUK).read()[-3000:]); kontrol("akış başladı", False, "günlüğün sonu yukarıda"); p.kill(); bitir()

calisma, son = [], [0]                              # durdurma öncesi günlük (Ctrl+C kapanış gürültüsü hariç)
def akis_durdur(p):
    metin = open(GUNLUK).read(); calisma.append(metin[son[0]:])
    p.send_signal(signal.SIGINT)
    try: p.wait(60)
    except subprocess.TimeoutExpired: p.kill(); p.wait()
    time.sleep(5)                                   # Spark'ın JVM'i kapansın
    son[0] = len(open(GUNLUK).read())

# 1) Sıfırla → akış → gönderici
r = subprocess.run(SIFIRLA, capture_output=True, text=True)
kontrol("sıfırlama", r.returncode == 0, r.stdout[-300:] + r.stderr[-300:])
if r.returncode: bitir()
akis = akis_baslat(); kontrol("akış başladı", True)
basla = time.time()
r = subprocess.run(GONDERICI, capture_output=True, text=True)
kontrol("gönderici bitti", r.returncode == 0, (r.stdout + r.stderr)[-300:])

# 2) ES'de N işlem bekle
while time.time() - basla < 300 and sayi() < N and akis.poll() is None:
    time.sleep(3)
time.sleep(6)                                       # fazladan kayıt geliyor mu
n1 = sayi()
kontrol(f"ES'de tam {N} işlem (ısınma yazılmadı)", n1 == N, f"{n1} belge, {time.time() - basla:.0f} sn")

# 3) İçerik
belgeler = [h["_source"] for h in es.search(index=DIZIN, size=max(N, 1), query={"match_all": {}})["hits"]["hits"]]
test = pd.read_parquet(os.path.join(VERI, "test.parquet"), columns=["TransactionID", "TransactionDT"]).sort_values(["TransactionDT", "TransactionID"])
beklenen_id = set(test["TransactionID"].head(N).astype(int))
kontrol("yazılanlar test döneminin ilk N işlemi", {int(b["TransactionID"]) for b in belgeler} == beklenen_id)
alanlar = {"TransactionID", "kart_id", "olay_zamani", "gonderim_zamani", "islenme_zamani", "gecikme_ms", "TransactionAmt", "ProductCD", "card4", "card6",
           "kart_islem_sayisi_1s", "kart_islem_sayisi_24s", "kart_tutar_ort_7g", "tutar_ort_orani", "son_islemden_gecen_sn",
           "skor", "esik", "alarm", "model_surumu", "gercek_etiket"} | ({"P_emaildomain"} if any(s["ad"] == "P_emaildomain" for s in sema["sutunlar"]) else set())
kontrol("her belgede bütün alanlar", all(set(b) == alanlar for b in belgeler), str(sorted(set(belgeler[0]) ^ alanlar)) if belgeler else "belge yok")
kontrol("skor 0–1 arası, alarm = skor ≥ eşik", all(0 <= b["skor"] <= 1 and b["alarm"] == (b["skor"] >= bilgi["esik"]) for b in belgeler))
kontrol("eşik ve model sürümü model_bilgisi'nden", all(b["esik"] == bilgi["esik"] and b["model_surumu"] == bilgi["surum"] for b in belgeler))
kontrol("ısınma geçmişi kullanıldı (ilk işlemlerde de kart geçmişi var)", any(b["kart_islem_sayisi_24s"] > 0 for b in belgeler))
gec = pd.Series([b["gecikme_ms"] for b in belgeler])
kontrol("gecikme_ms ≥ 0", (gec >= 0).all(), f"medyan {gec.median():.0f} ms, en büyük {gec.max():.0f} ms" if len(gec) else "")

# 3b) Cassandra: ES ile aynı işlemler, aynı değerler (Anlaşma 5.3)
kontrol(f"Cassandra'da tam {N} satır", cass_sayi() == N, str(cass_sayi()))
cass = {r.transactionid: r for r in cs.execute(f"SELECT transactionid, skor, alarm, gecikme_ms, islenme_zamani FROM {CASS_TABLO}")}
es_b = {int(b["TransactionID"]): b for b in belgeler}
kontrol("Cassandra ve ES'de aynı TransactionID'ler", set(cass) == set(es_b))
ayni = all(abs(cass[i].skor - es_b[i]["skor"]) < 1e-12 and cass[i].alarm == es_b[i]["alarm"] and cass[i].gecikme_ms == es_b[i]["gecikme_ms"]
           and cass[i].islenme_zamani.strftime("%Y-%m-%dT%H:%M:%S.") + f"{cass[i].islenme_zamani.microsecond // 1000:03d}Z" == es_b[i]["islenme_zamani"]
           for i in set(cass) & set(es_b))
kontrol("Cassandra ve ES'de skor, alarm, gecikme_ms, islenme_zamani aynı", ayni)

# 4) Durdur, aynı ara kayıttan yeniden başlat: kopya yok, akış hata vermiyor
akis_durdur(akis)
akis = akis_baslat(); time.sleep(20)
kontrol("yeniden başlatmada kopya yok", sayi() == N, str(sayi()))
kontrol("yeniden başlatmada Cassandra'da kopya yok", cass_sayi() == N, str(cass_sayi()))
akis_durdur(akis)
gunluk = "".join(calisma).splitlines()
kotu = [i for i, x in enumerate(gunluk) if "Traceback" in x or "Exception" in x or x.startswith("ERROR") or " ERROR " in x]
kontrol("akış günlüğünde hata yok", not kotu, f"{len(kotu)} satır")
for i in kotu[:3]:
    print("\n".join(gunluk[max(0, i - 2):i + 8])[:1500], "\n---")
subprocess.run(SIFIRLA, capture_output=True)
kume.shutdown()
bitir()
