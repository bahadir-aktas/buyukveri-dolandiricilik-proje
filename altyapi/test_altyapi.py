# B1 altyapı testi: hazirla.py ve sifirla.py'nin ANLASMALAR.md'ye uygun çalıştığını sınar.
# Servisler açıkken (docker compose --profile canli up -d --wait), altyapi/ klasöründe:
#   docker compose --profile canli run --rm spark python3 /proje/altyapi/test_altyapi.py
# DİKKAT: Test sifirla.py'yi çalıştırır → Kafka'daki işlemler, islem-skorlari dizini ve canlı akışın ara kaydı silinir.
import json, os, subprocess, sys, time
from confluent_kafka import Consumer, Producer, TopicPartition
from confluent_kafka.admin import AdminClient
from elasticsearch import Elasticsearch, BadRequestError

KAFKA, ES = "kafka:29092", "http://elasticsearch:9200"
KONU, DIZIN, SABLON = "islemler", "islem-skorlari", "islem-skorlari-sablonu"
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

# --- sifirla.py: onaysız çalışmamalı, onayla her şeyi temizlemeli ---
p = Producer({"bootstrap.servers": KAFKA})
for i in range(10): p.produce(KONU, key=str(i), value=json.dumps({"i": i}))
p.flush()
os.makedirs(ARA_KAYIT + "/offsets", exist_ok=True); open(ARA_KAYIT + "/offsets/0", "w").write("x")
kontrol("sıfırlama öncesi Kafka'da mesaj var", mesaj_sayisi() == 10, str(mesaj_sayisi()))

r = subprocess.run([sys.executable, os.path.join(BURASI, "sifirla.py")], capture_output=True, text=True)
kontrol("sifirla.py onaysız çalışmaz (çıkış kodu ≠ 0)", r.returncode != 0)
kontrol("onaysız çalışınca hiçbir şey silinmez", mesaj_sayisi() == 10 and os.path.exists(ARA_KAYIT) and es.indices.exists(index=DIZIN).body)

calistir("sifirla.py", "--evet")
kontrol("sıfırlama sonrası konu var ve 3 bölümlü", konu_bolum_sayisi() == 3)
kontrol("sıfırlama sonrası Kafka boş", mesaj_sayisi() == 0, str(mesaj_sayisi()))
kontrol("sıfırlama sonrası islem-skorlari yok", not es.indices.exists(index=DIZIN).body)
kontrol("sıfırlama sonrası şablon duruyor", es.indices.exists_index_template(name=SABLON).body)
kontrol("sıfırlama sonrası ara kayıt yok", not os.path.exists(ARA_KAYIT))

# --- Şablonsuz açılmış dizin: hazirla.py fark edip durmalı; sifirla.py düzeltmeli ---
es.indices.delete_index_template(name=SABLON)
es.index(index=DIZIN, document={"kart_id": "x"}, refresh=True)          # B2 hazirla.py'den önce yazmış gibi
calistir("hazirla.py", beklenen=1)
kontrol("şablonsuz dizinde hazirla.py şablonu yine kurar", es.indices.exists_index_template(name=SABLON).body)
calistir("sifirla.py", "--evet"); calistir("hazirla.py")
es.index(index=DIZIN, id="1", document=ornek, refresh=True)
kontrol("sıfırlama sonrası dizin şablonla açılır (strict)", es.indices.get_mapping(index=DIZIN)[DIZIN]["mappings"].get("dynamic") == "strict")
calistir("sifirla.py", "--evet")

print("SONUÇ:", "BAŞARILI" if not hatalar else f"{len(hatalar)} HATA")
sys.exit(1 if hatalar else 0)
