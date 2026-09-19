# Deployment

## Docker Compose (recommended)

```bash
cp .env.example .env
docker compose up -d            # infra
docker compose up api worker web
```

## Kubernetes / Terraform

Starting points in `infra/k8s/app.yaml` (web + api deployments/services) and
`infra/terraform/main.tf` (artifacts bucket; add RDS/ElastiCache/Managed
Qdrant per environment). Crawler runs as a Job with the crawler image.

## Production checklist

- `DEMO_MODE=false`, real `DATABASE_URL/REDIS_URL/QDRANT_URL/S3_*`
- `USE_MOCK_AI=false` + `OPENAI_API_KEY` (or self-hosted VLM endpoint)
- Run DB migrations before `api` starts; seed with `python scripts/seed.py`
- Put the API behind TLS; keep the SSRF blocklist on; sandbox the renderer
