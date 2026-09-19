"""Feedback (§50-51), collections (§63), admin dashboard (§75)."""

from __future__ import annotations

import time
import uuid

from fastapi import APIRouter
from pydantic import BaseModel

from ...schemas.search import FeedbackRequest
from ..deps import deps, error

router = APIRouter()


@router.post("/feedback")
async def feedback(body: FeedbackRequest):
    d = deps()
    entry = {
        "query_id": body.query_id,
        "candidate_id": body.candidate_id,
        "clicked": body.clicked,
        "saved": body.saved,
        "copied": body.copied,
        "liked": body.liked,
        "ts": time.time(),
    }
    d["store"].record_feedback(entry)
    return {"ok": True}


class CollectionIn(BaseModel):
    name: str
    items: list[dict] | None = None


@router.get("/collections")
async def list_collections():
    d = deps()
    path = d["settings"].data_dir + "/demo/collections.json"
    import json
    import os

    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return {"collections": json.load(fh)}
    return {"collections": []}


@router.post("/collections")
async def create_collection(body: CollectionIn):
    import json
    import os

    d = deps()
    path = d["settings"].data_dir + "/demo/collections.json"
    cols: list[dict] = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            cols = json.load(fh)
    col = {
        "id": f"col_{uuid.uuid4().hex[:8]}",
        "name": body.name,
        "items": body.items or [],
        "createdAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    cols.append(col)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cols, fh, indent=1)
    return col


@router.get("/admin/stats")
async def admin_stats():
    d = deps()
    store = d["store"]
    return {
        "indexed_pages": len(store.pages),
        "indexed_components": len(store.components),
        "repositories": len(store.repos),
        "crawler_jobs": d["jobs"].counts(),
        "failed_jobs": d["jobs"].counts().get("failed", 0),
        "embedding_count": len(store.pages) * 7,
        "search_volume": len(store.queries),
        "feedback_events": len(store.feedback),
    }


@router.get("/admin/debug/{query_id}")
async def admin_debug(query_id: str):
    """Search debug panel (§86): stages, scores, latency, cost estimate."""
    d = deps()
    cached = d["cache"].get_results(query_id)
    if not cached:
        return error("NOT_FOUND", "Unknown query id", 404)
    debug = dict(cached.get("debug", {}))
    debug["top_candidates"] = [
        {
            "id": r["id"],
            "match_score": r["match_score"],
            "visual": r["visual_score"],
            "layout": r["layout_score"],
            "component": r["component_score"],
            "style": r["style_score"],
        }
        for r in cached.get("results", [])[:50]
    ]
    debug["estimated_cost_usd"] = 0.0 if d["settings"].use_mock_ai else None
    return debug
