# Contributing

1. Inspect the repo before changing anything; preserve working behavior.
2. Small, grouped commits. One feature = one branch + tests.
3. Every feature needs tests: backend `apps/api/tests/test_*.py`,
   frontend `apps/web/**/*.test.ts(x)`.
4. No placeholder implementations in production paths; no fake results outside
   `data/demo` seed + `Mock*` providers gated by `USE_MOCK_AI`/`DEMO_MODE`.
5. Validate all external inputs (Pydantic at API boundary, zod on client).
6. Keep providers replaceable — depend on interfaces in `app/providers/`.
7. Run before pushing: `pnpm lint`, `pnpm typecheck`, `pnpm test`,
   `python -m pytest apps/api/tests -q`, `ruff check`, `mypy`.
8. Document decisions in `docs/` or code comments (concise).
