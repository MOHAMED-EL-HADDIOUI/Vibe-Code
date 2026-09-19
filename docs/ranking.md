# Ranking

`final = 0.35·visual + 0.20·layout + 0.15·component + 0.10·semantic +
0.08·style + 0.07·code + 0.05·metadata` — defaults only; live values come from
`W_*` env vars and are validated to sum to 1.0 at startup.

Vector channels blend with symbolic fingerprint similarity (layout/component/
style Jaccard + structure match) so a dark dashboard query preserves sidebar +
metric cards + chart regions (§93), not just colors. `Reranker` is pluggable
(deterministic → cross-encoder → VLM). Debug panel: `GET /api/v1/admin/debug/{query_id}`.
