# Search engine

Seven vectors per UI (visual, semantic, layout, component, code, style, text).
Pipeline: candidate generation (vector + keyword + metadata + structural) →
merge → weighted rerank → top-K. Weights from `W_*` env vars (§18).

Results carry per-channel scores + `why` explanations (§61). Filters:
framework, CSS, component, style, license, stars, source, min similarity.
Feedback (`POST /api/v1/feedback`) feeds future rerank training (§51); benchmark
with `python scripts/eval.py` (Recall@5/10, MRR, NDCG — §52).
