# VibeSearch — Search the web by interface.

**Google Images + GitHub Search + shadcn registry + Dribbble + reverse image search + AI code generation — for web interfaces.**

Upload a screenshot, describe a UI, or paste a URL. VibeSearch analyzes **how an interface looks and is constructed** — layout, components, style, code — and returns the closest existing implementations with source and code.

```
                     ┌───────────────────┐
                     │      Browser      │
                     └─────────┬─────────┘
                               │
                               ▼
                     ┌───────────────────┐
                     │    Next.js Web    │
                     └─────────┬─────────┘
                               │
                               ▼
                     ┌───────────────────┐
                     │      FastAPI      │
                     └──────┬────┬───────┘
                            │    │
               ┌────────────┘    └─────────────┐
               ▼                               ▼
        ┌──────────────┐               ┌──────────────┐
        │ Vision Layer │               │ Search Layer │
        └──────┬───────┘               └──────┬───────┘
               │                              │
               ▼                              ▼
        ┌──────────────┐               ┌──────────────┐
        │  Embeddings  │               │    Qdrant    │
        └──────────────┘               └──────────────┘
                                              │
                          ┌───────────────────┘
                          ▼
                   ┌──────────────┐
                   │  PostgreSQL  │
                   └──────────────┘

Crawler → Playwright → Extractor → Embeddings → Qdrant
```

## Quickstart (demo mode — no credentials, no Docker required)

```bash
git clone <this-repo> && cd Vibe-Code
cp .env.example .env            # DEMO_MODE=true, USE_MOCK_AI=true by default

# Backend (Python 3.12)
python -m pip install -r apps/api/requirements.txt
python scripts/seed.py          # builds 100+ page / 300+ component demo index
python -m uvicorn app.main:app --reload --port 8000 --app-dir apps/api

# Frontend (Node 20+, new terminal)
cd apps/web && npm install && npm run dev
# open http://localhost:3000  (API at http://localhost:8000)
```

End-to-end check: upload any screenshot on the homepage → analysis → top-20 results with scores, filters, inspect page, code viewer.

## Full stack with Docker

```bash
cp .env.example .env
docker compose up -d          # postgres, redis, qdrant, minio
docker compose up api worker web
pnpm seed && pnpm dev
```

## Commands

| Command | What it does |
|---|---|
| `pnpm dev` | web + api together |
| `pnpm build` / `pnpm lint` / `pnpm typecheck` | frontend checks |
| `pnpm test` / `pnpm test:e2e` | all tests / Playwright E2E |
| `pnpm seed` / `pnpm crawl` / `pnpm index` | `scripts/seed.py`, `crawl.py`, `index.py` |
| `uv run pytest` / `uv run ruff check .` / `uv run mypy .` | python checks (or `python -m pytest` etc.) |
| `vibesearch search screenshot.png` | CLI search (see `scripts/cli.py`) |

## How the search pipeline works

```
Upload screenshot → SHA256 → cache check → vision analysis (UIAnalysis JSON)
  → 7 embeddings (visual, semantic, layout, component, code, style, text)
  → Qdrant multi-vector search + keyword/metadata/structural filters
  → candidate merge → deterministic/VLM rerank (configurable weights)
  → top-20 results with score breakdown + match explanation
```

See `docs/` and `ARCHITECTURE.md` for the full design.

## Repository structure

```
apps/web            Next.js 14 + TS + Tailwind frontend
apps/api            FastAPI backend (api, core, models, services, providers)
apps/extension      MV3 browser extension (right-click → similar UI)
services/           pipeline stage docs (design notes; live code is in apps/api/app/services)
packages/           ui-schema, shared-types, config
infra/              docker, compose, k8s, terraform
scripts/            seed.py, crawl.py, index.py, eval.py, cli.py
docs/               getting-started, search-engine, crawler, vision, embeddings,
                    ranking, deployment, evaluation
data/demo           generated demo index (pages.json, components.json, repos.json)
```

## Environment variables

See `.env.example`. Key ones: `DEMO_MODE`, `USE_MOCK_AI`, `DATABASE_URL`, `REDIS_URL`,
`QDRANT_URL`, `S3_*`, `VISION_PROVIDER`, `EMBEDDING_PROVIDER`, `GITHUB_TOKEN`,
`NEXT_PUBLIC_API_URL`, `W_*` ranking weights.

## Test results

Backend: `python -m pytest apps/api/tests -q` (mock AI — no keys needed).
Frontend: `npm test -- --run` (vitest) + `npm run test:e2e` (Playwright, optional).

## Known limitations

- Demo embeddings are deterministic hash vectors, not CLIP/SigLIP — structure/style
  signals come from the symbolic fingerprint + reranker, so ranking is structural
  rather than truly visual until a real embedding provider is configured.
- URL crawl requires Playwright browsers (`npx playwright install` / crawler image).
- Generation produces template-based React+Tailwind reconstructions (no live VLM by
  default); visual-eval loop works with SSIM/pixel/CLIP-cosmetic scores.
- Single-region Docker Compose target; k8s/terraform files are starting points.

## Next steps

1. Plug in a real vision/embedding provider (`VISION_PROVIDER=openai-compatible|anthropic`, `EMBEDDING_PROVIDER=openai-compatible` + keys). Native SigLIP/CLIP weights still need GPU + model download.
2. Scale the crawler beyond the curated seed set; add license verification queue.
3. Collect feedback traffic, then score it (`python scripts/eval.py --feedback`) and tune `W_*` weights on NDCG/MRR.
4. Load `apps/extension/` unpacked to try right-click → similar UI (needs the local stack running).
