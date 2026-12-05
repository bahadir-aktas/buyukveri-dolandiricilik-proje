# B1: Canlı akış için Kafka konusunu ve Elasticsearch dizin şablonunu kurar (ANLASMALAR.md Anlaşma 2 ve 5).
# Servisler açıkken, altyapi/ klasöründe:
#   docker compose --profile canli run --rm spark python3 /proje/altyapi/hazirla.py
# Tekrar çalıştırmak güvenlidir: var olan konu bozulmaz, şablon yeniden yazılır. Şablon yalnız YENİ açılan dizine
# uygulanır: 'islem-skorlari' dizini şablonsuz açılmışsa (B2 hazirla.py'den önce yazdıysa) betik durur → sifirla.py.
import json, os, sys, time
from confluent_kafka.admin import AdminClient, NewTopic
from elasticsearch import Elasticsearch

KAFKA = os.environ.get("KAFKA_ADRESI", "kafka:29092")
ES = os.environ.get("ES_ADRESI", "http://elasticsearch:9200")
KONU, BOLUM = "islemler", 3
SABLON = "islem-skorlari-sablonu"
SABLON_DOSYASI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "es", "islem-skorlari-sablonu.json")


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


if __name__ == "__main__":
    admin = AdminClient({"bootstrap.servers": KAFKA})
    bekle("Kafka", lambda: admin.list_topics(timeout=5))
    konuyu_kur(admin)
    es = Elasticsearch(ES)
    bekle("Elasticsearch", lambda: es.info())
    sablonu_kur(es)
    print("Hazır.")
