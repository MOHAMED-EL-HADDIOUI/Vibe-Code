# Embeddings

One 384-d vector per channel (visual, semantic, layout, component, code,
style, text). Demo: deterministic token/image-hash vectors (reproducible,
offline). Production: set `EMBEDDING_PROVIDER` to a SigLIP/CLIP or
OpenAI-compatible model — the `EmbeddingProvider` interface keeps the index
contract stable. Qdrant collections: `ui_pages, ui_components,
ui_repositories, ui_code, ui_screenshots` (§16).
