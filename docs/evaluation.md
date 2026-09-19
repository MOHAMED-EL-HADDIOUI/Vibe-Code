# Evaluation

```bash
python scripts/eval.py
# {"recall@5": …, "recall@10": …, "mrr": …, "ndcg@10": …, "queries": 4}
```

Default smoke queries assert structure-aware ranking (dashboard → dashboard,
pricing → pricing). Add gold relevance sets in `data/eval/queries.json`:

```json
[{ "query_id": "q001", "text": "…", "relevant_ids": ["ui_0003", "ui_0017"] }]
```

Track feedback (`search_feedback`) and re-run eval after reranker changes.
Visual generation quality: `POST /api/v1/evaluate` (SSIM/pixel/CLIP → visual_score).
