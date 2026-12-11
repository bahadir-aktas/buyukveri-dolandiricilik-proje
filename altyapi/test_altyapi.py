# B1 altyapı testi: hazirla.py (Kafka, Elasticsearch, Cassandra, Kibana panosu) ve sifirla.py'nin ANLASMALAR.md'ye
# uygun çalıştığını sınar.
# Servisler açıkken (docker compose --profile canli up -d --wait), altyapi/ klasöründe:
#   docker compose --profile canli run --rm spark python3 /proje/altyapi/test_altyapi.py
# DİKKAT: Test sifirla.py'yi çalıştırır → Kafka'daki işlemler, islem-skorlari dizini, Cassandra'daki islem_skorlari
# tablosunun satırları ve canlı akışın ara kaydı silinir.
import json, os, subprocess, sys, time
from datetime import datetime, timezone
import urllib3
from confluent_kafka import Consumer, Producer, TopicPartition
from confluent_kafka.admin import AdminClient
from elasticsearch import Elasticsearch, BadRequestError
from cassandra.cluster import Cluster, ExecutionProfile, EXEC_PROFILE_DEFAULT
from cassandra.policies import DCAwareRoundRobinPolicy

KAFKA, ES = "kafka:29092", "http://elasticsearch:9200"
CASSANDRA, KEYSPACE, TABLO = "cassandra", "dolandiricilik", "islem_skorlari"
# ANLASMALAR.md 5.3: ES alanlarıyla aynı, küçük harf.
CASS_SUTUNLAR = {
    "kart_id": "text", "olay_zamani": "timestamp", "transactionid": "bigint", "gonderim_zamani": "timestamp",
    "islenme_zamani": "timestamp", "gecikme_ms": "bigint", "transactionamt": "double", "productcd": "text",
    "card4": "text", "card6": "text", "p_emaildomain": "text", "kart_islem_sayisi_1s": "int",
    "kart_islem_sayisi_24s": "int", "kart_tutar_ort_7g": "double", "tutar_ort_orani": "double",
    "son_islemden_gecen_sn": "double", "skor": "double", "esik": "double", "alarm": "boolean",
    "model_surumu": "text", "gercek_etiket": "int"}
KONU, DIZIN, SABLON = "islemler", "islem-skorlari", "islem-skorlari-sablonu"
KIBANA = os.environ.get("KIBANA_ADRESI", "http://kibana:5601")   # hazirla.py ile aynı adres
PANO, VERI_GORUNUMU = "dolandiricilik-pano", "islem-skorlari"
http = urllib3.PoolManager()
ARA_KAYIT = "/proje/ara_kayit/puanlama"
BURASI = os.path.dirname(os.path.abspath(__file__))
hatalar = []

def kontrol(ad, sart, ayrinti=""):
    print(("OK   " if sart else "HATA ") + ad + (f" ({ayrinti})" if ayrinti else ""), flush=True)
    if not sart: hatalar.append(ad)

def calistir(betik, *arg, beklenen=0):
    r = subprocess.run([sys.executable, os.path.join(BURASI, betik), *arg], capture_output=True, text=True)
    sart = r.returncode == 0 if beklenen == 0 else r.returncode != 0
    kontrol(f"{betik} {' '.join(arg)} çıkış kodu {'0' if beklenen == 0 else '≠ 0'}", sart, (r.stdout + r.stderr).strip()[-300:])

def konu_bolum_sayisi():
    # Yeni açılan konunun bilgisi bir an gecikebilir: birkaç kez sor.
    for _ in range(10):
        k = AdminClient({"bootstrap.servers": KAFKA}).list_topics(timeout=10).topics.get(KONU)
        if k is not None and k.partitions:
            return len(k.partitions)
        time.sleep(1)
    return 0

def mesaj_sayisi():
    c = Consumer({"bootstrap.servers": KAFKA, "group.id": "test-altyapi"})
    bolumler = AdminClient({"bootstrap.servers": KAFKA}).list_topics(timeout=10).topics[KONU].partitions
    toplam = 0
    for b in bolumler:
        alt, ust = c.get_watermark_offsets(TopicPartition(KONU, b), timeout=10)
        toplam += ust - alt
    c.close(); return toplam

ornek = {"TransactionID": 1, "kart_id": "1|2|3|visa|5|debit|7", "olay_zamani": "2017-12-01T00:00:00Z",
         "gonderim_zamani": "2026-12-05T10:00:00Z", "islenme_zamani": "2026-12-05T10:00:01Z", "gecikme_ms": 1000,
         "TransactionAmt": 10.5, "ProductCD": "W", "card4": "visa", "card6": "debit", "P_emaildomain": None,
         "kart_islem_sayisi_1s": 0, "kart_islem_sayisi_24s": 0, "kart_tutar_ort_7g": None, "tutar_ort_orani": None,
         "son_islemden_gecen_sn": None, "skor": 0.1, "esik": 0.5, "alarm": False, "model_surumu": "v0", "gercek_etiket": 0}

# --- hazirla.py (iki kez: tekrar çalıştırılınca da hata vermemeli) ---
calistir("hazirla.py"); calistir("hazirla.py")
konular = AdminClient({"bootstrap.servers": KAFKA}).list_topics(timeout=10).topics
kontrol("konu 'islemler' var", KONU in konular)
if KONU in konular: kontrol("konu 3 bölümlü", len(konular[KONU].partitions) == 3, str(len(konular[KONU].partitions)))
es = Elasticsearch(ES)
kontrol("ES şablonu var", es.indices.exists_index_template(name=SABLON).body)
if es.indices.exists(index=DIZIN): es.indices.delete(index=DIZIN)
try:
    es.index(index=DIZIN, id="999", document={**ornek, "yanlis_alan": 1}); kontrol("listede olmayan alan reddedilir", False)
except BadRequestError as e:
    kontrol("listede olmayan alan reddedilir", "strict" in str(e))
es.index(index=DIZIN, id="1", document=ornek, refresh=True)
kontrol("doğru belge yazılır", es.count(index=DIZIN)["count"] == 1)
eslesme = es.indices.get_mapping(index=DIZIN)[DIZIN]["mappings"]["properties"]
sablon_alanlari = json.load(open(os.path.join(BURASI, "es", "islem-skorlari-sablonu.json"), encoding="utf-8"))["template"]["mappings"]["properties"]
kontrol("alan türleri şablondan (bütün alanlar)", {a: v["type"] for a, v in eslesme.items()} == {a: v["type"] for a, v in sablon_alanlari.items()},
        f"{len(eslesme)} / {len(sablon_alanlari)} alan")
try:
    durum = es.cluster.health(index=DIZIN, wait_for_status="green", timeout="10s")["status"]
except Exception as e:
    durum = str(e)[:120]
kontrol("dizin yeşil (tek düğümde replika 0)", durum == "green", durum)

# --- Kibana: pano ve veri görünümü hazirla.py ile yüklenmiş olmalı ---
def kibana_nesnesi(tur, kimlik):
    r = http.request("GET", f"{KIBANA}/api/saved_objects/{tur}/{kimlik}")
    return json.loads(r.data) if r.status == 200 else None

pano_satirlari = [json.loads(s) for s in open(os.path.join(BURASI, "kibana", "pano.ndjson"), encoding="utf-8") if s.strip()]
# Kibana'nın dışa aktarma dosyasının son satırı bir özettir (exportedCount vb.; nesne değil): dosyada kalmamalı.
ozet = [n for n in pano_satirlari if "type" not in n]
kontrol("pano.ndjson'da yalnız nesne satırları var (dışa aktarma özeti yok)", not ozet,
        f"{len(ozet)} özet satırı; Görev B1-4 bakım kuralı adım 2" if ozet else "")
pano_dosyasi = [n for n in pano_satirlari if "type" in n]
eksik = [f"{n['type']}/{n['id']}" for n in pano_dosyasi if kibana_nesnesi(n["type"], n["id"]) is None]
kontrol("Kibana: pano dosyasındaki bütün nesneler yüklü", not eksik and len(pano_dosyasi) > 0,
        f"{len(pano_dosyasi) - len(eksik)} / {len(pano_dosyasi)}" + (f"; eksik: {eksik[:3]}" if eksik else ""))
vg = kibana_nesnesi("index-pattern", VERI_GORUNUMU)
kontrol("Kibana: veri görünümü islem-skorlari, zaman alanı islenme_zamani",
        vg is not None and vg["attributes"].get("title") == DIZIN and vg["attributes"].get("timeFieldName") == "islenme_zamani")
pano = kibana_nesnesi("dashboard", PANO)
pano_ref = {(r["type"], r["id"]) for r in pano["references"]} if pano else set()
kontrol("Kibana: panonun bütün parçaları var", bool(pano_ref) and all(kibana_nesnesi(t, i) for t, i in pano_ref),
        f"{len(pano_ref)} parça")
# Pano silinmiş olsa bile hazirla.py geri yükler.
http.request("DELETE", f"{KIBANA}/api/saved_objects/dashboard/{PANO}", headers={"kbn-xsrf": "true"})
kontrol("Kibana: pano silindi (geri yükleme sınanabilir)", kibana_nesnesi("dashboard", PANO) is None)
calistir("hazirla.py")
kontrol("Kibana: silinen pano hazirla.py ile geri gelir", kibana_nesnesi("dashboard", PANO) is not None)

# hazirla.py: Kibana JSON olmayan bir yanıt verirse (örn. 502, HTML) hata yığını değil, açık mesajla durmalı.
import importlib.util
sys.dont_write_bytecode = True   # proje klasöründe __pycache__ oluşmasın
_spec = importlib.util.spec_from_file_location("hazirla", os.path.join(BURASI, "hazirla.py"))
hazirla = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(hazirla)
class _SahteYanit: status, data = 502, b"<html>Bad Gateway</html>"
class _SahteHttp:
    def request(self, *a, **k): return _SahteYanit()
try:
    hazirla.panoyu_kur(_SahteHttp()); mesaj = "durmadı"
except SystemExit as e:
    mesaj = str(e.code)
except Exception as e:
    mesaj = f"{type(e).__name__}: {e}"
kontrol("hazirla.py: Kibana JSON olmayan yanıt verirse açık mesajla durur", "Kibana panosu yüklenemedi (HTTP 502)" in mesaj, mesaj[:150])

# --- Cassandra: keyspace, tablo, anahtar, sıralama, üzerine yazma ---
kume = Cluster([CASSANDRA], execution_profiles={EXEC_PROFILE_DEFAULT: ExecutionProfile(
    load_balancing_policy=DCAwareRoundRobinPolicy(local_dc="datacenter1"))})
cs = kume.connect()
ks = cs.execute("SELECT replication FROM system_schema.keyspaces WHERE keyspace_name=%s", [KEYSPACE]).one()
kontrol("Cassandra keyspace var (SimpleStrategy, 1 kopya)", ks is not None and ks.replication.get("replication_factor") == "1"
        and ks.replication.get("class", "").endswith("SimpleStrategy"), str(ks and ks.replication))
satirlar = list(cs.execute("SELECT column_name, type, kind, position, clustering_order FROM system_schema.columns "
                           "WHERE keyspace_name=%s AND table_name=%s", [KEYSPACE, TABLO]))
kontrol("Cassandra sütunları ve türleri", {r.column_name: r.type for r in satirlar} == CASS_SUTUNLAR, f"{len(satirlar)} / {len(CASS_SUTUNLAR)} sütun")
anahtar = sorted((r.kind, r.position, r.column_name, r.clustering_order) for r in satirlar if r.kind != "regular")
kontrol("Cassandra anahtarı ((kart_id), olay_zamani DESC, transactionid DESC)", anahtar == [
    ("clustering", 0, "olay_zamani", "desc"), ("clustering", 1, "transactionid", "desc"), ("partition_key", 0, "kart_id", "none")], str(anahtar))
EKLE = f"INSERT INTO {KEYSPACE}.{TABLO} (kart_id, olay_zamani, transactionid, skor) VALUES (%s, %s, %s, %s)"
if satirlar: cs.execute(f"TRUNCATE {KEYSPACE}.{TABLO}")
t1, t2 = datetime(2017, 12, 1, tzinfo=timezone.utc), datetime(2017, 12, 2, tzinfo=timezone.utc)
cs.execute(EKLE, ["test|kart", t1, 1, 0.1]); cs.execute(EKLE, ["test|kart", t1, 1, 0.2]); cs.execute(EKLE, ["test|kart", t2, 2, 0.3])
kart = list(cs.execute(f"SELECT transactionid, skor FROM {KEYSPACE}.{TABLO} WHERE kart_id=%s", ["test|kart"]))
kontrol("aynı anahtar üzerine yazar (kopya yok)", len(kart) == 2 and kart[1].skor == 0.2, str(kart))
kontrol("bir kartın işlemleri en yeni üstte", [r.transactionid for r in kart] == [2, 1], str(kart))
def cass_satir_sayisi(): return cs.execute(f"SELECT COUNT(*) FROM {KEYSPACE}.{TABLO}").one()[0]

# --- sifirla.py: onaysız çalışmamalı, onayla her şeyi temizlemeli ---
# Konu önceki denemeden dolu kalmış olabilir: beklenen sayı, yazmadan önceki sayı + 10.
onceki = mesaj_sayisi()
p = Producer({"bootstrap.servers": KAFKA})
for i in range(10): p.produce(KONU, key=str(i), value=json.dumps({"i": i}))
p.flush()
beklenen_mesaj = onceki + 10
os.makedirs(ARA_KAYIT + "/offsets", exist_ok=True); open(ARA_KAYIT + "/offsets/0", "w").write("x")
kontrol("sıfırlama öncesi Kafka'da mesaj var", mesaj_sayisi() == beklenen_mesaj, f"{mesaj_sayisi()} / {beklenen_mesaj}")

r = subprocess.run([sys.executable, os.path.join(BURASI, "sifirla.py")], capture_output=True, text=True)
kontrol("sifirla.py onaysız çalışmaz (çıkış kodu ≠ 0)", r.returncode != 0)
kontrol("onaysız çalışınca hiçbir şey silinmez", mesaj_sayisi() == beklenen_mesaj and os.path.exists(ARA_KAYIT) and es.indices.exists(index=DIZIN).body
        and cass_satir_sayisi() == 2)

calistir("sifirla.py", "--evet")
kontrol("sıfırlama sonrası konu var ve 3 bölümlü", konu_bolum_sayisi() == 3)
kontrol("sıfırlama sonrası Kafka boş", mesaj_sayisi() == 0, str(mesaj_sayisi()))
kontrol("sıfırlama sonrası islem-skorlari yok", not es.indices.exists(index=DIZIN).body)
kontrol("sıfırlama sonrası şablon duruyor", es.indices.exists_index_template(name=SABLON).body)
kontrol("sıfırlama sonrası ara kayıt yok", not os.path.exists(ARA_KAYIT))
kontrol("sıfırlama sonrası Cassandra tablosu var ve boş", cass_satir_sayisi() == 0)
kontrol("sıfırlama sonrası Kibana panosu duruyor", kibana_nesnesi("dashboard", PANO) is not None)

# --- Şablonsuz açılmış dizin: hazirla.py fark edip durmalı; sifirla.py düzeltmeli ---
es.indices.delete_index_template(name=SABLON)
es.index(index=DIZIN, document={"kart_id": "x"}, refresh=True)          # B2 hazirla.py'den önce yazmış gibi
calistir("hazirla.py", beklenen=1)
kontrol("şablonsuz dizinde hazirla.py şablonu yine kurar", es.indices.exists_index_template(name=SABLON).body)
calistir("sifirla.py", "--evet"); calistir("hazirla.py")
es.index(index=DIZIN, id="1", document=ornek, refresh=True)
kontrol("sıfırlama sonrası dizin şablonla açılır (strict)", es.indices.get_mapping(index=DIZIN)[DIZIN]["mappings"].get("dynamic") == "strict")
calistir("sifirla.py", "--evet")
kume.shutdown()

print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA")
sys.exit(1 if hatalar else 0)
