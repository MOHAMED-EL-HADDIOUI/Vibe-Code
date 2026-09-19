"""Retrieval evaluation (§52): Recall@k / MRR / NDCG over a query set.

Queries: data/eval/queries.json [{query_id, text, relevant_ids[]}].
Relevance defaults to same-page_type pages when no file exists (smoke mode).
Feedback mode (--feedback): relevance comes from recorded SearchFeedback —
candidates the user clicked/saved/copied/liked are relevant for that query's
text (joined via the persisted query log). Needs real traffic first; falls
back to smoke mode when the logs are empty.
  python scripts/eval.py [--queries data/eval/queries.json]
  python scripts/eval.py --feedback
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "apps", "api"))

from app.providers.mock import MockEmbeddingProvider
from app.services.retrieval import build_query_vectors, retrieve
from app.services.store import DemoStore
from app.services.vibe import expand_query_text


def recall_at(ranked: list[str], relevant: set[str], k: int) -> float:
    if not relevant:
        return 0.0
    return len(set(ranked[:k]) & relevant) / len(relevant)


def mrr(ranked: list[str], relevant: set[str]) -> float:
    for i, pid in enumerate(ranked, 1):
        if pid in relevant:
            return 1.0 / i
    return 0.0


def ndcg(ranked: list[str], relevant: set[str], k: int) -> float:
    dcg = sum(1.0 / math.log2(i + 2) for i, pid in enumerate(ranked[:k]) if pid in relevant)
    ideal = sum(1.0 / math.log2(i + 2) for i in range(min(len(relevant), k)))
    return dcg / ideal if ideal else 0.0


DEFAULT_QUERIES = [
    {
        "query_id": "q_dark_dash",
        "text": "dark analytics dashboard with sidebar",
        "page_type": "dashboard",
    },
    {
        "query_id": "q_landing",
        "text": "minimal AI landing page with large typography",
        "page_type": "landing_page",
    },
    {"query_id": "q_pricing", "text": "glassmorphism pricing table", "page_type": "pricing"},
    {"query_id": "q_docs", "text": "modern developer documentation", "page_type": "docs"},
]


def _positive(entry: dict) -> bool:
    return bool(entry.get("clicked") or entry.get("saved") or entry.get("copied") or entry.get("liked"))


def feedback_queries(feedback_path: str, query_log_path: str) -> list[dict]:
    """Build eval queries from recorded feedback: [{query_id, text, relevant_ids}]."""
    if not (os.path.exists(feedback_path) and os.path.exists(query_log_path)):
        return []
    with open(feedback_path, encoding="utf-8") as fh:
        feedback = json.load(fh)
    with open(query_log_path, encoding="utf-8") as fh:
        logged = json.load(fh)
    texts = {q.get("query_id"): q.get("text", "") for q in logged if q.get("query_id")}
    by_query: dict[str, set[str]] = {}
    for entry in feedback:
        if _positive(entry) and entry.get("query_id") in texts and entry.get("candidate_id"):
            by_query.setdefault(entry["query_id"], set()).add(entry["candidate_id"])
    return [
        {"query_id": qid, "text": texts[qid], "relevant_ids": sorted(ids)}
        for qid, ids in by_query.items()
        if texts[qid]
    ]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", default=os.path.join(ROOT, "data", "eval", "queries.json"))
    ap.add_argument("--data-dir", default=os.path.join(ROOT, "data", "demo"))
    ap.add_argument(
        "--feedback",
        action="store_true",
        help="score recorded SearchFeedback instead of the static query set",
    )
    ap.add_argument("--feedback-path", default=os.path.join(ROOT, "data", "demo", "feedback.json"))
    ap.add_argument("--query-log", default=os.path.join(ROOT, "data", "demo", "queries.json"))
    args = ap.parse_args()

    store = DemoStore(args.data_dir)
    embed = MockEmbeddingProvider()
    weights = {
        "visual": 0.35,
        "layout": 0.20,
        "component": 0.15,
        "semantic": 0.10,
        "style": 0.08,
        "code": 0.07,
        "metadata": 0.05,
    }
    if os.path.exists(args.queries):
        with open(args.queries, encoding="utf-8") as fh:
            queries = json.load(fh)
        mode = "static"
    else:
        queries = DEFAULT_QUERIES
        mode = "smoke"
    if args.feedback:
        fb_queries = feedback_queries(args.feedback_path, args.query_log)
        if fb_queries:
            queries, mode = fb_queries, "feedback"
        else:
            mode = "smoke-empty-feedback"

    agg: dict[str, list[float]] = {"recall@5": [], "recall@10": [], "mrr": [], "ndcg@10": []}
    for q in queries:
        text = expand_query_text(q["text"])
        vecs = build_query_vectors(embed, text=text)
        cands, _ = retrieve(
            store,
            embed,
            query_vecs=vecs,
            query_text=text,
            query_fp={"components": [], "visual_style": []},
            weights=weights,
            top_k=20,
        )
        ranked = [c["id"] for c in cands]
        if "relevant_ids" in q:
            relevant = set(q["relevant_ids"])
        else:
            relevant = {
                p["id"]
                for p in store.pages
                if (p.get("analysis") or {}).get("page_type") == q.get("page_type")
            }
        agg["recall@5"].append(recall_at(ranked, relevant, 5))
        agg["recall@10"].append(recall_at(ranked, relevant, 10))
        agg["mrr"].append(mrr(ranked, relevant))
        agg["ndcg@10"].append(ndcg(ranked, relevant, 10))
    summary = {k: round(sum(v) / max(len(v), 1), 4) for k, v in agg.items()}
    summary["queries"] = len(queries)
    summary["mode"] = mode
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
