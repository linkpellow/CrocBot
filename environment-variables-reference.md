# 🔑 Environment Variables Reference (with Official Docs)

## Python

- **PYTHONPATH**: [docs](https://docs.python.org/3/using/cmdline.html#envvar-PYTHONPATH)
- **PYTHONUNBUFFERED**: [docs](https://docs.python.org/3/using/cmdline.html#envvar-PYTHONUNBUFFERED)

---

## FastAPI / Uvicorn

- **UVICORN_HOST** / **UVICORN_PORT** / **UVICORN_RELOAD**: [docs](https://www.uvicorn.org/settings/)

---

## Celery

- **CELERY_BROKER_URL** / **CELERY_RESULT_BACKEND** / **CELERY_TIMEZONE** / **C_FORCE_ROOT**: [docs](https://docs.celeryq.dev/en/stable/userguide/configuration.html#configuration)

---

## Redis

- **REDIS_HOST** / **REDIS_PORT** / **REDIS_PASSWORD** / **REDIS_USERNAME** / **REDIS_TLS_URL**: [docs](https://redis.io/docs/latest/operate/oss_and_stack/management/config/)

---

## PostgreSQL

- **PGHOST** / **PGPORT** / **PGUSER** / **PGPASSWORD** / **PGDATABASE** / **PGSSLMODE**: [docs](https://www.postgresql.org/docs/current/libpq-envars.html)

---

## TimescaleDB

- _Inherits PostgreSQL vars_: [docs](https://docs.timescale.com/use-timescale/latest/configuration/)

---

## OpenSearch

- **OPENSEARCH_JAVA_OPTS** / **OPENSEARCH_HOME** / **OPENSEARCH_PATH_CONF** / **OPENSEARCH_PATH_DATA** / **OPENSEARCH_PATH_LOGS**: [docs](https://opensearch.org/docs/latest/install-and-configure/configuration/)

---

## Apache Kafka

- **KAFKA_HEAP_OPTS** / **KAFKA_LOG_DIRS** / **KAFKA_BROKER_ID** / **KAFKA_ZOOKEEPER_CONNECT** / **KAFKA_ADVERTISED_LISTENERS** / **KAFKA_LISTENERS**: [docs](https://kafka.apache.org/documentation/#brokerconfigs)

---

## Redpanda

- **REDPANDA_ENVIRONMENT** / **REDPANDA_BROKERS** / **REDPANDA_DATA_DIR** / **REDPANDA_LOG_LEVEL**: [docs](https://docs.redpanda.com/current/manage/environment-variables/)

---

## Pandas

- ❌ No environment variables required ([docs](https://pandas.pydata.org/docs/))

---

## PyTorch

- **CUDA_VISIBLE_DEVICES** / **OMP_NUM_THREADS** / **MKL_NUM_THREADS** / **TORCH_HOME**: [docs](https://pytorch.org/docs/stable/notes/cuda.html#environment-variables)

---

## HuggingFace

- **HF_HOME** / **HF_DATASETS_CACHE** / **HF_HUB_TOKEN** / **TRANSFORMERS_CACHE**: [docs](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables)

---

## ONNX

- ❌ No environment variables required ([docs](https://onnx.ai/))

---

## Docker

- **DOCKER_HOST** / **DOCKER_TLS_VERIFY** / **DOCKER_CERT_PATH**: [docs](https://docs.docker.com/engine/reference/commandline/cli/#environment-variables)

---

## Kubernetes

- **KUBECONFIG** / **KUBE_EDITOR** / **KUBECONTEXT**: [docs](https://kubernetes.io/docs/reference/kubectl/overview/#environment-variables)