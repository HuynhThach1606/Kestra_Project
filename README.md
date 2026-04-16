# Kestra Production-Minded Demo (JDBC + MinIO)

Demo nay trien khai Kestra theo huong production:
- Tach role: webserver, scheduler, executor, worker
- PostgreSQL cho JDBC repository + queue
- MinIO (S3-compatible) cho internal storage
- Worker dung Docker Task Runner qua docker.sock
- Data plane cua flow di qua Kestra file artifacts (inputFiles/outputFiles)

## 1. Kien truc

Services:
- postgres
- minio
- minio-init
- kestra-webserver
- kestra-scheduler
- kestra-executor
- kestra-worker

Nguyen ly:
- Repository metadata + queue messages luu trong PostgreSQL.
- Inputs/outputs/artifacts luu trong MinIO bucket `kestra`.
- Worker la thanh phan thuc thi task runtime va tuong tac Docker daemon.

## 2. Secret management

Project su dung bien moi truong de tranh hardcode secrets:
- `.env` cho local development
- `.env.example` de tham chieu
- `.gitignore` da bo qua `.env`

Cac secret/chinh sach quan trong:
- PostgreSQL credentials
- MinIO access/secret key
- Basic auth credentials cho Kestra webserver

## 3. File can chinh

- `docker-compose.yml`
  - Them MinIO + minio-init (tao bucket)
  - Truyen env vars cho tat ca service Kestra
  - Giu worker mount `/var/run/docker.sock`
- `kestra/kestra.yml`
  - `repository.type: postgres`
  - `queue.type: postgres`
  - `storage.type: s3`
  - `s3.endpoint: ${MINIO_ENDPOINT}`
  - `force-path-style: true`
  - Khong hardcode credentials
- `kestra/flows/customer_segmentation_etl.yml`
  - Input dau vao doi sang `FILE`
  - Extract task nhan file qua `inputFiles`
  - Cac stage truyen du lieu qua `outputFiles`
  - Loai bo `publish-dir` khoi data plane chinh
- `etl-image/Dockerfile`
  - Khong copy code/data vao image
  - Image chi chua runtime + dependencies Python

## 4. Flow data plane

Flow `de.demo.customer_segmentation_etl` da chuyen sang file-based handoff:

1. Flow input: `source_file` (type FILE)
2. Task `extract_data` lay file qua `inputFiles`
3. Moi stage xuat `outputFiles`
4. Task downstream doc artifact URI tu output upstream

He qua:
- File data khong can di qua host path string
- Internal storage (MinIO) tro thanh noi luu tru trung tam cho artifacts

## 5. Build va run

### 5.1 Tao file env local

Neu chua co, copy tu mau:

```bash
cp .env.example .env
```

### 5.2 Build ETL runtime image

```bash
docker build -t kestra-etl:latest -f etl-image/Dockerfile .
```

### 5.3 Start stack

```bash
docker compose up -d
docker compose ps
```

## 6. Deploy flow

Create flow:

```bash
curl -u "$KESTRA_BASIC_AUTH_USERNAME:$KESTRA_BASIC_AUTH_PASSWORD" -sS -X POST \
  -H "Content-Type: application/x-yaml" \
  --data-binary @kestra/flows/customer_segmentation_etl.yml \
  http://localhost:8080/api/v1/flows
```

Update flow:

```bash
curl -u "$KESTRA_BASIC_AUTH_USERNAME:$KESTRA_BASIC_AUTH_PASSWORD" -sS -X PUT \
  -H "Content-Type: application/x-yaml" \
  --data-binary @kestra/flows/customer_segmentation_etl.yml \
  http://localhost:8080/api/v1/flows/de.demo/customer_segmentation_etl
```

## 7. Chay execution voi FILE input

Khi run trong UI:
- Upload file `Data/Input/customer_segmentation_data.csv` cho input `source_file`

Hoac run qua API (multipart):

```bash
curl -u "$KESTRA_BASIC_AUTH_USERNAME:$KESTRA_BASIC_AUTH_PASSWORD" -sS -X POST \
  -F "source_file=@Data/Input/customer_segmentation_data.csv" \
  http://localhost:8080/api/v1/executions/de.demo/customer_segmentation_etl
```

## 8. Verify nhanh

Kiem tra service:

```bash
docker compose ps
docker compose logs --tail=120 kestra-webserver kestra-scheduler kestra-executor kestra-worker
```

Kiem tra bucket MinIO:

```bash
docker compose logs --tail=60 minio-init
```

Kiem tra JDBC repository/queue:

```bash
docker exec kestra-postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename;"
docker exec kestra-postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT type, count(*) FROM queues GROUP BY type ORDER BY count(*) DESC;"
```

## 9. Luu y production

- Khong dung root credential cua MinIO cho production; tao app user/policy rieng.
- Khong luu `.env` that trong git.
- Rotate secrets dinh ky.
- Co the thay `.env` bang secret manager (Vault/K8s Secret/AWS Secrets Manager).

## 10. Stop

```bash
docker compose down
```

Reset ca volume:

```bash
docker compose down -v
```
