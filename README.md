<div align="center">

<img src="./assets/logo.svg" alt="VibeSearch logo" width="120" />

# VibeSearch

**Search the web by interface.**

Upload a screenshot, describe a UI, or paste a URL — VibeSearch finds the
closest real interfaces, with sources, scores, and code.

[![License: MIT](https://img.shields.io/badge/License-MIT-violet.svg)](./LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](./apps/api)
[![Node 20+](https://img.shields.io/badge/Node-20+-339933?logo=node.js&logoColor=white)](./apps/web)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black?logo=next.js)](./apps/web)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](./apps/api)
[![Demo: fully offline](https://img.shields.io/badge/Demo-fully%20offline-22c55e)](./docs/getting-started.md)

[Quickstart](#-quickstart-demo-mode--no-keys-no-docker) ·
[How it works](#-how-it-works) ·
[Features](#-features) ·
[Extension](#-browser-extension) ·
[Docs](./docs/getting-started.md)

</div>

---

## ✨ Features

| | |
|---|---|
| 🖼️ **Screenshot search** | Drop in any UI screenshot — get back the 20 closest interfaces with a score breakdown and a plain-English *why* for every match. |
| 💬 **Describe it in words** | *"dark analytics dashboard with glass cards"* — vibe parsing expands your words into layout, component, and style signals. |
| 🔗 **URL search** | Paste a link: the crawler captures it (desktop / tablet / mobile) while the index returns structural lookalikes instantly. |
| 🧬 **7-vector hybrid retrieval** | Every UI is indexed as visual, semantic, layout, component, code, style, and text vectors — blended with symbolic fingerprint matching, never one embedding. |
| 🧩 **Inspect anything** | Component breakdown, design tokens, fingerprint, and the source repo with license — so you know what you can actually reuse. |
| ⚡ **Generate from a screenshot** | Template-based React + Tailwind reconstruction with a visual-diff loop (SSIM / pixel / CLIP-cosmetic) that iterates until it looks right. |
| 🧲 **Browser extension** | Right-click any image → *Search similar UI*. Or capture a single element. Results open straight in the app. |
| 🖥️ **CLI** | `vibesearch search screenshot.png` — the whole engine from your terminal. |

## 🚀 Quickstart (demo mode — no keys, no Docker)

```bash
git clone https://github.com/MOHAMED-EL-HADDIOUI/Vibe-Code.git && cd Vibe-Code
cp .env.example .env

# Backend (Python 3.12) — builds a 100+ page demo index, runs fully offline
python -m pip install -r apps/api/requirements.txt
python scripts/seed.py
python -m uvicorn app.main:app --reload --port 8000 --app-dir apps/api

# Frontend (Node 20+, new terminal)
cd apps/web && npm install && npm run dev
```

Open **http://localhost:3000**, upload any screenshot, and explore:
top-20 results → filters → inspect page → code viewer. 🎉

> Need the real stack (Postgres, Redis, Qdrant, MinIO)? See the
> [deployment guide](./docs/deployment.md) — `docker compose up -d` and go.

## 🔍 How it works

```
screenshot ──► SHA256 cache ──► vision analysis (UIAnalysis JSON)
      ──► 7 embeddings ──► vector + keyword + metadata + structural search
      ──► candidate merge ──► weighted rerank ──► top-20 + explanations
```

- **Weights live in config, never in code** — tune `W_VISUAL…W_METADATA` in `.env`.
- **Providers are pluggable** — mock (offline default), OpenAI-compatible, or Anthropic. Business logic only ever touches interfaces.
- **Everything degrades gracefully** — no Redis? process memory. No Qdrant? in-memory index. No VLM key? deterministic mock.

Dive deeper: [`ARCHITECTURE.md`](./ARCHITECTURE.md) · [`docs/`](./docs/getting-started.md)

## 🧭 Repository tour

```
apps/web          Next.js 14 + Tailwind frontend (search, inspect, generate, dashboard)
apps/api          FastAPI backend (routes, retrieval pipeline, providers)
apps/extension    MV3 browser extension — right-click → similar UI, no build step
packages/         Shared TS types, UI schema, config
services/         Pipeline stage design notes (live code is in apps/api/app/services)
scripts/          seed · crawl · index · eval · CLI
infra/            Docker · Kubernetes · Terraform
data/demo         Seeded demo index (pages, components, repos, vectors)
```

## 🛠️ Commands

| Command | What it does |
|---|---|
| `pnpm dev` | Run web + API together |
| `pnpm lint` / `pnpm typecheck` / `pnpm test` | Lint, typecheck, full test suite ✅ |
| `pnpm test:e2e` | Playwright E2E (boots its own servers) |
| `pnpm seed` / `pnpm crawl` / `pnpm index` | Build / grow the search index |
| `pnpm eval` / `python scripts/eval.py --feedback` | Score retrieval (Recall / MRR / NDCG) |
| `python scripts/cli.py search screenshot.png` | Search from the terminal |

## 🧲 Browser extension

1. Start the stack (`pnpm dev`).
2. Open `chrome://extensions` → Developer mode → **Load unpacked** → `apps/extension/`.
3. Right-click any image → **Search similar UI**, or **Capture element…** and click a component.

## 📊 Quality, verified

- Backend **34 tests**, frontend **12 tests**, E2E **3 tests** — `pnpm lint → typecheck → test` all green.
- `scripts/eval.py` reports Recall@k / MRR / NDCG on smoke queries or your own recorded feedback.

## 🗺️ Roadmap

- [x] Offline demo (mock vision + hash vectors)
- [x] OpenAI-compatible + Anthropic provider adapters
- [x] Browser extension (right-click search)
- [ ] Native CLIP/SigLIP embeddings (needs GPU)
- [ ] Crawler scale-up + license verification queue
- [ ] Weight tuning on collected feedback

## 🤝 Contributing

Small grouped commits, one feature = one branch + tests.
See [`CONTRIBUTING.md`](./CONTRIBUTING.md), and run
`pnpm lint`, `pnpm typecheck`, `pnpm test` before pushing.

## 📄 License

MIT — see [`LICENSE`](./LICENSE).

---

<div align="center">

Built for developers who think in interfaces. 💜

</div>
