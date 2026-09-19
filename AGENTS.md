# AGENTS.md — VibeSearch

Polyglot monorepo: Next.js 14 frontend (`apps/web`) + FastAPI backend (`apps/api`)
+ MV3 browser extension (`apps/extension`, no build step).
`packages/*` are shared TS packages. `services/` holds pipeline stage
**docs only** — live code is in `apps/api/app/services/`. No CI configured —
run checks locally.

## Setup (demo mode, default — fully offline)

```bash
cp .env.example .env   # DEMO_MODE=true, USE_MOCK_AI=true
python -m pip install -r apps/api/requirements.txt
python scripts/seed.py # REQUIRED: builds data/demo index (100+ pages); search is empty without it
python -m uvicorn app.main:app --reload --port 8000 --app-dir apps/api
# new terminal: cd apps/web && npm install && npm run dev  (http://localhost:3000)
```

- Node >= 20, pnpm 9 (`packageManager`), Python 3.12.
- `--app-dir apps/api` is required — `app.main` only resolves from there.
  Docker uses `--app-dir /code/apps/api` instead; don't copy that path locally.
- Frontend talks to `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`).
  API CORS only allows `localhost:3000` / `127.0.0.1:3000` — serving web on
  another host/port gets blocked.
- Full stack (only when `DEMO_MODE=false` work is needed):
  `docker compose up -d` (postgres, redis, qdrant, minio), then api/worker/web.
  Compose overrides `DATABASE_URL`/`REDIS_URL`/`QDRANT_URL`/`S3_ENDPOINT` to
  service names — localhost values in `.env` won't work from inside containers.

## Commands (repo root, pnpm)

| Task | Command |
|---|---|
| Dev both | `pnpm dev` (concurrently: web + api) |
| Frontend only | `pnpm dev:web` / `pnpm build` |
| Lint | `pnpm lint` (web `next lint` + `ruff check apps/api services scripts`) |
| Typecheck | `pnpm typecheck` (web `tsc --noEmit` + `mypy apps/api/app`) |
| All tests | `pnpm test` (vitest + pytest) |
| E2E | `pnpm test:e2e` (self-contained: Playwright starts API + web itself) |
| Seed / crawl / index / eval | `pnpm seed` `pnpm crawl` `pnpm index` `pnpm eval` (= `python scripts/*.py`) |
| Feedback eval | `python scripts/eval.py --feedback` (needs traffic in `data/demo/feedback.json` + `queries.json`) |
| CLI search | `python scripts/cli.py search screenshot.png` (alt: `vibesearch search …` only if installed) |

Focused runs:

```bash
python -m pytest apps/api/tests/test_<name>.py -q   # single backend test file
pnpm --filter @vibesearch/web test -- <path>      # single frontend test (path filter)
python -m ruff check <dir> && python -m mypy apps/api/app
```

Pre-push order (per CONTRIBUTING.md): `lint` → `typecheck` → `test` (+ pytest).

## Architecture rules (verified in code, not just docs)

- **Weights live in env, never in logic.** `W_VISUAL…W_METADATA` in
  `apps/api/app/core/config.py` must sum to ~1.0 — startup raises `ValueError`
  otherwise. Same for `GENERATION_MAX_ITERATIONS`, `VISUAL_SCORE_THRESHOLD`.
- **Depend on provider interfaces** in `apps/api/app/providers/base.py`;
  vendor SDKs go in adapters (`openai_compat.py`). Real providers activate via
  `VISION_PROVIDER`/`EMBEDDING_PROVIDER`/`LLM_PROVIDER` + keys; empty keys =
  mocks. `Mock*` providers and `data/demo` seed are the ONLY places fake data
  is allowed (CONTRIBUTING rule 4).
- **Graceful degradation is intentional.** `deps()` (`apps/api/app/api/deps.py`)
  falls back Redis→process memory, Qdrant→in-memory NumPy index, VLM→mock.
  Ruff ignores `BLE001/S110/S112` and mypy sets `ignore_missing_imports` for
  this reason — don't "fix" those.
- **Demo store is file-backed JSON** (`DemoStore(data_dir + "/demo")`,
  default `data/demo/*.json`). Search queries + feedback are appended to
  `queries.json`/`feedback.json` at runtime (powers `eval --feedback`).
  Those three runtime logs + `collections.json` are gitignored — seed output
  (`pages/components/repos/vectors`) is committed. `data/uploads/` and
  `data/artifacts/` are gitignored runtime output — never commit them.
- **Extension deep link:** `/search?queryId=<id>` loads cached results via
  `GET /api/v1/results/{id}` — same-process memory cache, so it only works
  against the API process that ran the search.
- **Settings are `lru_cache`d** (`get_settings`). Env changes need an API restart.
- **Validate at boundaries:** Pydantic on API routes, zod on client.
  New features need tests: backend `apps/api/tests/test_*.py`, frontend
  `apps/web/**/*.test.ts(x)`. One feature = one branch + tests.
- **Hostile-input handling:** crawler/preview treat external content as
  untrusted (SSRF allow/block, timeouts, MIME/size checks) — preserve these
  when touching `services/crawler` or crawl routes.
- Python style: ruff `line-length = 100`, `target-version = py312`
  (root `pyproject.toml` and `apps/api/pyproject.toml` duplicate this —
  keep in sync). `testpaths` differ: root uses `apps/api/tests`, api-local
  uses `tests`.

## Gotchas

- Empty search results after fresh clone almost always means `scripts/seed.py`
  wasn't run.
- Demo embeddings are deterministic hash vectors (`mock-hash-v1`), not
  CLIP/SigLIP — ranking is structural until a real `EMBEDDING_PROVIDER` is set.
- URL crawl needs Playwright browsers installed; generation is template-based
  React+Tailwind without a live VLM.
- `.env` is gitignored; `.env.example` is the canonical var list.
