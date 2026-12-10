# B1: Canlı akışı sıfırdan başlatmak için temizlik (ANLASMALAR.md Anlaşma 2.3.1, adım 2 ve 3).
#   (1) Önce B2'nin canlı akışı DURDURULUR (bu betik akışı durduramaz; açıkken çalıştırmayın).
#   (2) 'islemler' konusu silinip yeniden açılır (içindeki bütün işlemler gider).
#   (3) B2'nin ara kaydı (/proje/ara_kayit/puanlama) ve 'islem-skorlari' dizini silinir; Cassandra'daki
#       'dolandiricilik.islem_skorlari' tablosu boşaltılır (tablo kalır).
#   Sonra: (4) B2 başlatılır, (5) gönderici başlatılır (önce ısınma).
# Kullanım (servisler açıkken, altyapi/ klasöründe):
#   docker compose --profile canli run --rm spark python3 /proje/altyapi/sifirla.py --evet
# Dizin şablonu silinmez; Elasticsearch'teki başka dizinlere, Kafka'daki başka konulara ve Cassandra'daki başka tablolara dokunulmaz.
import os, shutil, sys, time
from confluent_kafka.admin import AdminClient, NewTopic
from elasticsearch import Elasticsearch
from hazirla import cassandra_kumesi

KAFKA = os.environ.get("KAFKA_ADRESI", "kafka:29092")
ES = os.environ.get("ES_ADRESI", "http://elasticsearch:9200")
KONU, BOLUM = "islemler", 3
DIZIN = "islem-skorlari"
KEYSPACE, TABLO = "dolandiricilik", "islem_skorlari"
ARA_KAYIT = "/proje/ara_kayit/puanlama"


def konuyu_yeniden_ac(admin, sure_sn=60):
    if KONU in admin.list_topics(timeout=10).topics:
        admin.delete_topics([KONU])[KONU].result()
        # Silme arka planda biter: konu listeden kalkana kadar bekle.
        for _ in range(sure_sn):
            if KONU not in admin.list_topics(timeout=10).topics:
                break
            time.sleep(1)
        else:
            sys.exit(f"HATA: '{KONU}' {sure_sn} sn içinde silinmedi.")
    # Hemen yeniden açmak "silinmek üzere işaretli" hatası verebilir: kısa aralıklarla yeniden dene.
    son_hata = None
    for _ in range(sure_sn):
        try:
            admin.create_topics([NewTopic(KONU, num_partitions=BOLUM, replication_factor=1)])[KONU].result()
            print(f"Kafka: '{KONU}' silindi ve yeniden açıldı ({BOLUM} bölüm, boş).")
            return
        except Exception as e:
            son_hata = e
            # Önceki deneme sunucuda başarılı olup yanıtı kaybolduysa konu zaten vardır: bölüm sayısı doğruysa tamam.
            if "already exists" in str(e) or "TOPIC_ALREADY_EXISTS" in str(e):
                konu = admin.list_topics(timeout=10).topics.get(KONU)
                if konu is not None and len(konu.partitions) == BOLUM:
                    print(f"Kafka: '{KONU}' silindi ve yeniden açıldı ({BOLUM} bölüm, boş).")
                    return
            time.sleep(1)
    sys.exit(f"HATA: '{KONU}' yeniden açılamadı ({son_hata}).")


if __name__ == "__main__":
    if "--evet" not in sys.argv:
        print("Bu betik Kafka'daki bütün işlemleri, 'islem-skorlari' dizinini, Cassandra'daki islem_skorlari satırlarını\n"
              "ve canlı akışın ara kaydını siler.\n"
              "Önce B2'nin canlı akışını durdurun, sonra şöyle çalıştırın:\n"
              "  docker compose --profile canli run --rm spark python3 /proje/altyapi/sifirla.py --evet")
        sys.exit(2)
    # Önce üç servis de yoklanır: biri kapalıysa hiçbir şey silinmez (yarım sıfırlama olmaz).
    admin = AdminClient({"bootstrap.servers": KAFKA})
    es = Elasticsearch(ES)
    kume = cassandra_kumesi()
    try:
        admin.list_topics(timeout=10)
        es.info()
        cs = kume.connect()
    except Exception as e:
        sys.exit(f"HATA: Kafka, Elasticsearch ya da Cassandra yanıt vermiyor, hiçbir şey silinmedi ({e}). "
                 "Servisler açık mı? 'docker compose --profile canli up -d --wait'")
    konuyu_yeniden_ac(admin)
    tablo_var = cs.execute("SELECT table_name FROM system_schema.tables WHERE keyspace_name=%s AND table_name=%s",
                           [KEYSPACE, TABLO]).one() is not None
    if tablo_var:
        cs.execute(f"TRUNCATE {KEYSPACE}.{TABLO}")
        print(f"Cassandra: '{KEYSPACE}.{TABLO}' boşaltıldı.")
    else:
        print(f"Cassandra: '{KEYSPACE}.{TABLO}' tablosu yok (hazirla.py çalıştırılınca açılır).")
    kume.shutdown()
    if es.indices.exists(index=DIZIN):
        es.indices.delete(index=DIZIN)
        print(f"Elasticsearch: '{DIZIN}' dizini silindi.")
    else:
        print(f"Elasticsearch: '{DIZIN}' dizini zaten yok.")
    if os.path.exists(ARA_KAYIT):
        shutil.rmtree(ARA_KAYIT)
        print(f"Ara kayıt: {ARA_KAYIT} silindi.")
    else:
        print(f"Ara kayıt: {ARA_KAYIT} zaten yok.")
    print("Sıfırlandı. Sıradaki: B2'yi başlatın, sonra göndericiyi (önce ısınma).")
