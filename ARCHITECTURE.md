# Architecture

## Principles

- **Hybrid retrieval, never one embedding.** Every UI has 7 vectors: visual,
  semantic, layout, component, code, style, text. Weights live in config
  (`W_*` env vars), never hard-coded in business logic.
- **Provider interfaces.** Vision, embedding, rerank, LLM, object storage,
  search index, and job queue are abstract classes. Business logic depends on
  the interface; vendor SDKs live in adapters (`apps/api/app/providers/`).
- **Async by default.** Crawl/embed/index/generate/evaluate run as jobs behind
  a `JobQueue` interface (in-process asyncio in demo, Redis-backed in prod).
- **Hostile inputs.** The crawler and preview renderer treat all external
  content as untrusted: SSRF allow/block lists, sandbox flags, timeouts,
  MIME/size validation.

## Request flows

### MVP search (spec §91)

```
screenshot → SHA256 → cache → vision analysis → embeddings
  → Qdrant × 7 collections (or 1 in-memory demo index)
  → metadata filter → merge → rerank → top-20 → result grid
```

### URL index (§12)

```
POST /api/v1/crawl {url} → validate (SSRF) → job crawl_page
  → Playwright: desktop/tablet/mobile screenshots + DOM + computed styles
  → normalize (semantic DOM, design tokens) → fingerprint → embed → index
```

### Reconstruction (§24)

```
screenshot → VLM → React files → sandboxed render (Playwright)
  → screenshot → visual diff (SSIM/pixel/CLIP-cos) → iterate ≤ N
```

## Data

- **PostgreSQL**: users, projects, queries, results, pages, components, repos,
  files, screenshots, analyses, jobs, collections, feedback. Migrations in
  `apps/api/app/models/migrations/`. Demo mode uses `data/demo/*.json`.
- **Qdrant**: `ui_pages, ui_components, ui_repositories, ui_code, ui_screenshots`.
  Demo mode uses an in-memory NumPy cosine index with the same interface.
- **Redis**: cache (image hash → analysis/embeddings/results), queues, rate
  limits, job state. Demo mode uses process memory with TTL.
- **Object storage**: screenshots, crops, previews, crawl artifacts. S3 API in
  prod, local `data/artifacts/` in demo.

## Cost control (§70)

`hash → cache → cheap model → expensive model`. Embeddings do first-pass
retrieval; VLM only for deep analysis/rerank/generation. Cost + tokens + latency
per stage are recorded on the query and exposed in the debug panel.
