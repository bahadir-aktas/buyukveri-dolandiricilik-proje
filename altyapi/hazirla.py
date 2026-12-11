# B1: Canlı akış için Kafka konusunu, Elasticsearch dizin şablonunu, Cassandra tablosunu ve Kibana panosunu kurar
# (ANLASMALAR.md Anlaşma 2, 5 ve 5.3). Servisler açıkken, altyapi/ klasöründe:
#   docker compose --profile canli run --rm spark python3 /proje/altyapi/hazirla.py
# Tekrar çalıştırmak güvenlidir: var olan konu ve tablo bozulmaz, şablon ve pano yeniden yazılır (panoda Kibana'da elle
# yapılan değişiklikler gider). Şablon yalnız YENİ açılan dizine uygulanır: 'islem-skorlari' dizini şablonsuz açılmışsa
# (B2 hazirla.py'den önce yazdıysa) betik durur → sifirla.py.
import json, os, sys, time
import urllib3
from confluent_kafka.admin import AdminClient, NewTopic
from elasticsearch import Elasticsearch
from cassandra.cluster import Cluster, ExecutionProfile, EXEC_PROFILE_DEFAULT
from cassandra.policies import DCAwareRoundRobinPolicy

KAFKA = os.environ.get("KAFKA_ADRESI", "kafka:29092")
ES = os.environ.get("ES_ADRESI", "http://elasticsearch:9200")
CASSANDRA = os.environ.get("CASSANDRA_ADRESI", "cassandra")
KONU, BOLUM = "islemler", 3
SABLON = "islem-skorlari-sablonu"
BURASI = os.path.dirname(os.path.abspath(__file__))
SABLON_DOSYASI = os.path.join(BURASI, "es", "islem-skorlari-sablonu.json")
CQL_DOSYASI = os.path.join(BURASI, "cassandra", "islem_skorlari.cql")
KIBANA = os.environ.get("KIBANA_ADRESI", "http://kibana:5601")
PANO_DOSYASI = os.path.join(BURASI, "kibana", "pano.ndjson")
PANO_ADRESI = "http://localhost:5601/app/dashboards#/view/dolandiricilik-pano"


def cassandra_kumesi():
    # Tek düğüm, varsayılan veri merkezi adı "datacenter1" (resmi imaj).
    return Cluster([CASSANDRA], execution_profiles={EXEC_PROFILE_DEFAULT: ExecutionProfile(
        load_balancing_policy=DCAwareRoundRobinPolicy(local_dc="datacenter1"))})


def bekle(ad, deneme, sure_sn=60):
    """Servis hazır olana kadar dener; olmazsa açık bir mesajla durur."""
    son_hata, bitis = None, time.monotonic() + sure_sn
    while time.monotonic() < bitis:
        try:
            return deneme()
        except Exception as e:
            son_hata = e
            time.sleep(2)
    sys.exit(f"HATA: {ad} {sure_sn} sn içinde yanıt vermedi ({son_hata}). "
             "Servisler açık mı? 'docker compose --profile canli up -d --wait'")


def konuyu_kur(admin):
    konular = admin.list_topics(timeout=10).topics
    if KONU in konular:
        bolum = len(konular[KONU].partitions)
        if bolum != BOLUM:
            sys.exit(f"HATA: '{KONU}' konusu {bolum} bölümlü, anlaşma {BOLUM} diyor. sifirla.py ile yeniden açın.")
        print(f"Kafka: '{KONU}' zaten var ({BOLUM} bölüm).")
        return
    admin.create_topics([NewTopic(KONU, num_partitions=BOLUM, replication_factor=1)])[KONU].result()
    print(f"Kafka: '{KONU}' açıldı ({BOLUM} bölüm).")


def sablonu_kur(es):
    with open(SABLON_DOSYASI, encoding="utf-8") as f:
        govde = json.load(f)
    es.indices.put_index_template(name=SABLON, body=govde)
    print(f"Elasticsearch: '{SABLON}' şablonu kuruldu (dizin: {govde['index_patterns'][0]}).")
    dizin = govde["index_patterns"][0]
    if es.indices.exists(index=dizin):
        esleme = es.indices.get_mapping(index=dizin)[dizin]["mappings"]
        if esleme.get("dynamic") != "strict":
            sys.exit(f"HATA: '{dizin}' dizini şablonsuz açılmış (alan türleri yanlış olabilir). "
                     "B2'yi durdurup sifirla.py --evet çalıştırın; dizin şablonla yeniden açılır.")


def tabloyu_kur(oturum):
    # Yorum satırları atılır (içlerinde ';' olabilir), kalan metin ';' ile komutlara bölünür.
    with open(CQL_DOSYASI, encoding="utf-8") as f:
        metin = "\n".join(s for s in f.read().splitlines() if not s.strip().startswith("--"))
    for komut in (k.strip() for k in metin.split(";")):
        if komut:
            oturum.execute(komut)
    print("Cassandra: 'dolandiricilik.islem_skorlari' tablosu hazır.")


def kibana_hazir(http):
    r = http.request("GET", f"{KIBANA}/api/status", timeout=5.0)
    if r.status != 200 or json.loads(r.data)["status"]["overall"]["level"] != "available":
        raise RuntimeError(f"Kibana durumu: {r.status}")


def panoyu_kur(http):
    # Kibana'nın kendi dışa aktarma dosyası (sürüm bilgili); aynı kimlikli nesnelerin üzerine yazılır.
    with open(PANO_DOSYASI, "rb") as f:
        r = http.request("POST", f"{KIBANA}/api/saved_objects/_import?overwrite=true",
                         fields={"file": ("pano.ndjson", f.read(), "application/ndjson")},
                         headers={"kbn-xsrf": "true"}, timeout=60.0)
    try:
        sonuc = json.loads(r.data)
    except ValueError:   # Kibana hazır değilken HTML/boş yanıt (örn. 502) dönebilir: aşağıdaki açık mesajla durulur.
        sonuc = {"yanit": r.data[:300].decode("utf-8", "replace")}
    if r.status != 200 or not sonuc.get("success"):
        sys.exit(f"HATA: Kibana panosu yüklenemedi (HTTP {r.status}): {json.dumps(sonuc, ensure_ascii=False)[:500]}")
    print(f"Kibana: pano yüklendi ({sonuc['successCount']} nesne): {PANO_ADRESI}")


if __name__ == "__main__":
    admin = AdminClient({"bootstrap.servers": KAFKA})
    bekle("Kafka", lambda: admin.list_topics(timeout=5))
    konuyu_kur(admin)
    es = Elasticsearch(ES)
    bekle("Elasticsearch", lambda: es.info())
    sablonu_kur(es)
    kume = cassandra_kumesi()
    tabloyu_kur(bekle("Cassandra", kume.connect, sure_sn=120))
    kume.shutdown()
    http = urllib3.PoolManager()
    bekle("Kibana", lambda: kibana_hazir(http), sure_sn=120)
    panoyu_kur(http)
    print("Hazır.")
