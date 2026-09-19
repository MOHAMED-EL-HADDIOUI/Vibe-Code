# service: retrieval

Implementation: `apps/api/app/services/retrieval.py` + `store.py`.

Hybrid pipeline (spec §17): vector search + keyword + metadata + structural →
candidate merge → weighted rerank → top-K. Weights from env (`W_*`), symbolic
fingerprint blending, match explanations (spec §61).
