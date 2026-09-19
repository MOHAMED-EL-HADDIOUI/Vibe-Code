# service: generation

Implementation: `apps/api/app/services/generation.py` + `POST /api/v1/generate`.

Screenshot → structured prompt (analysis, components, tokens, framework) →
multi-file React/Next.js + Tailwind output (spec §24, §26-27). Iterative
visual loop via the visual-eval service.
