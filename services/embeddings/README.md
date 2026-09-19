# service: embeddings

Implementation: `apps/api/app/providers/mock.py` (`HashEmbeddingProvider`) +
`openai_compat.py`.

Seven vectors per UI (visual, semantic, layout, component, code, style, text).
Demo uses deterministic hash vectors; configure `EMBEDDING_PROVIDER=siglip`
(or OpenAI-compatible) for production CLIP-grade embeddings.
