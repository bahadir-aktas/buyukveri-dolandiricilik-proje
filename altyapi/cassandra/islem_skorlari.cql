-- B1: Puanlanmış işlemlerin kalıcı kaydı (ANLASMALAR.md 5.3). hazirla.py çalıştırır; tekrar çalıştırmak güvenlidir.
-- Sütunlar Elasticsearch alanlarıyla aynıdır ama KÜÇÜK HARF (Cassandra tırnaksız adları küçültür;
-- Spark bağlantısı büyük harfli DataFrame sütunlarını bu sütunlara eşleyemez → B2 yazmadan önce adları küçültür).
-- Anahtar: kart başına bölüm (bir kartın geçmişi tek sorguyla gelir), içinde en yeni işlem üstte.
-- Aynı anahtarla yeniden yazılan satır eskisinin üzerine yazılır → akış yeniden başlatılsa da kopya olmaz.

CREATE KEYSPACE IF NOT EXISTS dolandiricilik
  WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};

CREATE TABLE IF NOT EXISTS dolandiricilik.islem_skorlari (
  kart_id text,
  olay_zamani timestamp,
  transactionid bigint,
  gonderim_zamani timestamp,
  islenme_zamani timestamp,
  gecikme_ms bigint,
  transactionamt double,
  productcd text,
  card4 text,
  card6 text,
  p_emaildomain text,
  kart_islem_sayisi_1s int,
  kart_islem_sayisi_24s int,
  kart_tutar_ort_7g double,
  tutar_ort_orani double,
  son_islemden_gecen_sn double,
  skor double,
  esik double,
  alarm boolean,
  model_surumu text,
  gercek_etiket int,
  PRIMARY KEY ((kart_id), olay_zamani, transactionid)
) WITH CLUSTERING ORDER BY (olay_zamani DESC, transactionid DESC);
