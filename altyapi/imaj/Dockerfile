# Proje Spark imajı — Taslak 3 (2026-12-10). Derleme: altyapi/ klasöründe "docker compose build" (etiket buyukveri-spark:2).
# Taban: Apache'nin resmi Spark imajı (Ubuntu 22.04 "jammy" + Java 17 + Python 3.10; amd64 ve arm64).
# Sürümler 2026-12-05'te (Cassandra eklentileri 2026-12-10'da) Docker Hub, PyPI ve Maven Central'dan doğrulandı.
# Sürüm 2'nin farkı yalnız Cassandra (dosyanın sonu): sürüm 1'i derlemiş olan yeniden derlerken önceki katmanlar hazır gelir.
FROM apache/spark:3.5.10-scala2.12-java17-python3-ubuntu

USER root

# --- Python paketleri: sürümler SABİT. Spark 3.5 uyumu: numpy 1.x, pyarrow <13. ---
# Elasticsearch istemcisinin ana sürümü sunucuyla aynı olmalı: sunucu ve Kibana 8.19.26 → istemci 8.x.
RUN pip install --no-cache-dir \
        numpy==1.26.4 \
        pandas==2.3.3 \
        pyarrow==12.0.1 \
        matplotlib==3.10.9 \
        jupyterlab==4.6.7 \
        confluent-kafka==2.16.2 \
        elasticsearch==8.19.3 \
    && pip check

# --- Spark'ın Kafka eklentisi ve bağımlılıkları imajın içinde (çalışırken internetten indirme yasak). ---
# Sürümler spark-parent_2.12-3.5.10.pom'dan: kafka.version=3.4.1, commons-pool2.version=2.11.1.
ARG MAVEN=https://repo1.maven.org/maven2
RUN set -ex; cd /opt/spark/jars; \
    wget -nv "$MAVEN/org/apache/spark/spark-sql-kafka-0-10_2.12/3.5.10/spark-sql-kafka-0-10_2.12-3.5.10.jar"; \
    wget -nv "$MAVEN/org/apache/spark/spark-token-provider-kafka-0-10_2.12/3.5.10/spark-token-provider-kafka-0-10_2.12-3.5.10.jar"; \
    wget -nv "$MAVEN/org/apache/kafka/kafka-clients/3.4.1/kafka-clients-3.4.1.jar"; \
    wget -nv "$MAVEN/org/apache/commons/commons-pool2/2.11.1/commons-pool2-2.11.1.jar"
# (2026-12-05 derlemesinde dört JAR'ın SHA-1'i Maven Central ile aynı çıktı.)

# --- Spark varsayılan ayarları (ANLASMALAR.md "Ortak sabitler") ---
COPY spark-defaults.conf /opt/spark/conf/spark-defaults.conf

# --- Python yolu: PySpark imajda pip paketi değil; /proje ortak kod için eklenir. ---
# py4j zip adı derlemede doğrulandı (py4j-0.10.9.7-src.zip).
ENV PYTHONPATH=/opt/spark/python:/opt/spark/python/lib/py4j-0.10.9.7-src.zip:/proje \
    PYSPARK_PYTHON=python3 \
    TZ=UTC

# --- Çalışma kullanıcısı: uid 1000 (bağlanan proje klasörüne yazma izni sorununu azaltır; ---
# Windows diskindeki klasörle denendi).
# /proje/ara_kayit: canlı akışın ara kaydı (checkpoint) için adlandırılmış Docker biriminin bağlanma noktası.
# Boş birim ilk bağlanışta bu klasörün sahipliğini alır; yoksa root sahipli açılır ve Spark yazamaz. Compose'da "nocopy" kullanılmaz.
RUN useradd --create-home --uid 1000 --gid 185 proje && mkdir -p /proje/ara_kayit && chown proje /proje && chown proje:185 /proje/ara_kayit

# --- Sürüm 2: Cassandra (ANLASMALAR.md 5.3). Önceki katmanlar değişmesin diye en sonda. ---
# Spark bağlantısı (Spark 3.5 + Cassandra 5.0 resmi uyumlu; tek JAR, bağımlılıkları içinde) ve
# Python sürücüsü (yalnız B1'in hazirla/sifirla betikleri için; B2 Spark bağlantısıyla yazar).
RUN set -ex; cd /opt/spark/jars; \
    wget -nv "$MAVEN/com/datastax/spark/spark-cassandra-connector-assembly_2.12/3.5.1/spark-cassandra-connector-assembly_2.12-3.5.1.jar"; \
    echo "8e616a4e7582f520e02ec861225c778c3178c452  spark-cassandra-connector-assembly_2.12-3.5.1.jar" | sha1sum -c -; \
    pip install --no-cache-dir cassandra-driver==3.30.1 && pip check
USER proje
WORKDIR /proje

# --- JupyterLab: yalnızca bu bilgisayardan erişilir (compose'da 127.0.0.1:8888), parola/anahtar yok. ---
EXPOSE 8888
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", \
     "--ServerApp.root_dir=/proje", "--IdentityProvider.token=", "--ServerApp.password="]
