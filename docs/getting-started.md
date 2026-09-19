# Getting started

## Demo mode (2 minutes, no Docker, no keys)

```bash
cp .env.example .env
python -m pip install -r apps/api/requirements.txt
python scripts/seed.py
python -m uvicorn app.main:app --reload --port 8000 --app-dir apps/api
# new terminal:
cd apps/web && npm install && npm run dev
```

Open http://localhost:3000, upload a screenshot, search.

## Full stack

```bash
docker compose up -d          # postgres redis qdrant minio
docker compose up api worker web
```

Set `DEMO_MODE=false` in `.env` to use Postgres/Qdrant/Redis/S3.
