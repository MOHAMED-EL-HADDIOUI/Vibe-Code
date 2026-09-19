# service: reranking

Implementation: `apps/api/app/providers/mock.py` (`MockReranker`).

`Reranker.rerank(query, candidates)` abstraction (spec §19). Deterministic
weighted blend today; cross-encoder / VLM / LLM rerankers plug in behind the
same interface.
