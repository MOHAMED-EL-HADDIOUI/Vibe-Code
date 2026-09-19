"""Search endpoints (§38): image / text / url / hybrid + results/:id."""

from __future__ import annotations

import time
import uuid

from fastapi import APIRouter, File, Form, Request, UploadFile

from ...core.security import rate_limiter, validate_external_url, validate_image_upload
from ...schemas.search import (
    SearchResponse,
    TextSearchRequest,
    UrlSearchRequest,
)
from ...services.fingerprint import fingerprint_from_analysis
from ...services.imageproc import load_and_normalize, make_thumbnail
from ...services.retrieval import build_query_vectors, candidate_to_result, retrieve
from ..deps import deps, error

router = APIRouter()


def _check_rate(request: Request, limit: int):
    ident = request.client.host if request.client else "anon"
    ok, retry = rate_limiter.check(f"search:{ident}", limit)
    if not ok:
        return error("RATE_LIMITED", f"Too many requests. Retry in {retry}s.", 429)
    return None


def _finalize(store, cache, mode: str, analysis: dict, cands, debug, top_k: int, query_text: str = ""):
    query_id = debug.get("query_id", f"q_{uuid.uuid4().hex[:12]}")
    store.record_query(
        query_id, {"mode": mode, "text": query_text, "analysis": analysis, "debug": debug}
    )
    results = [candidate_to_result(c) for c in cands[:top_k]]
    payload = {
        "query_id": query_id,
        "mode": mode,
        "analysis": analysis,
        "debug": debug,
        "results": results,
    }
    cache.set_results(query_id, payload)
    return {
        "query_id": query_id,
        "mode": mode,
        "analysis": analysis,
        "debug": debug,
        "results": results,
    }


@router.post("/search/image", response_model=SearchResponse)
async def search_image(
    request: Request, file: UploadFile = File(...), text: str = Form(""), top_k: int = Form(20)
):
    d = deps()
    s = d["settings"]
    hit = _check_rate(request, s.rate_limit_anon_per_min)
    if hit is not None:
        return hit
    raw = await file.read()
    try:
        validate_image_upload(file.content_type, len(raw), s.max_upload_mb)
        img, _meta = load_and_normalize(raw, file.content_type or "image/png")
    except ValueError as exc:
        return error("INVALID_IMAGE", str(exc), 422)
    from ...core.cache import sha256_bytes

    h = sha256_bytes(raw)
    top_k = max(1, min(int(top_k or 20), 100))
    # hash → cache → analysis (§70)
    analysis = d["cache"].get_analysis(h)
    if analysis is None:
        analysis = await d["vision"].analyze(raw, hint=text or file.filename or "")
        d["cache"].set_analysis(h, analysis)
    try:
        d["storage"].put(f"uploads/{h}.png", make_thumbnail(img), "image/png")
    except Exception:
        pass
    fp = fingerprint_from_analysis(analysis)
    vecs = build_query_vectors(d["embedding"], text=text or "", image=raw, analysis=analysis)
    t0 = time.perf_counter()
    cands, debug = retrieve(
        d["store"],
        d["embedding"],
        query_vecs=vecs,
        query_text=text or "",
        query_fp=fp,
        weights=d["weights"],
        filters={},
        top_k=top_k,
    )
    debug["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    debug["image_hash"] = h
    return _finalize(d["store"], d["cache"], "image", analysis, cands, debug, top_k, text or "")


@router.post("/search/text", response_model=SearchResponse)
async def search_text(request: Request, body: TextSearchRequest):
    d = deps()
    hit = _check_rate(request, d["settings"].rate_limit_anon_per_min)
    if hit is not None:
        return hit
    analysis = await d["vision"].analyze(b"", hint=body.query)
    fp = fingerprint_from_analysis(analysis)
    vecs = build_query_vectors(d["embedding"], text=body.query, analysis=analysis)
    t0 = time.perf_counter()
    cands, debug = retrieve(
        d["store"],
        d["embedding"],
        query_vecs=vecs,
        query_text=body.query,
        query_fp=fp,
        weights=d["weights"],
        filters=body.filters.model_dump(),
        top_k=body.top_k,
    )
    debug["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    return _finalize(d["store"], d["cache"], "text", analysis, cands, debug, body.top_k, body.query)


@router.post("/search/url", response_model=SearchResponse)
async def search_url(request: Request, body: UrlSearchRequest):
    d = deps()
    hit = _check_rate(request, d["settings"].rate_limit_anon_per_min)
    if hit is not None:
        return hit
    try:
        url = validate_external_url(body.url)
    except ValueError as exc:
        return error("INVALID_URL", str(exc), 422)
    # URL search: enqueue crawl (async, never blocks search — §68) and search
    # the index for structurally similar pages meanwhile.
    await d["jobs"].enqueue("crawl_page", {"url": url})
    hint = url.replace("https://", "").replace("http://", "").split("/")[0]
    analysis = await d["vision"].analyze(b"", hint=hint)
    fp = fingerprint_from_analysis(analysis)
    vecs = build_query_vectors(d["embedding"], text=hint, analysis=analysis)
    cands, debug = retrieve(
        d["store"],
        d["embedding"],
        query_vecs=vecs,
        query_text=hint,
        query_fp=fp,
        weights=d["weights"],
        filters=body.filters.model_dump(),
        top_k=body.top_k,
    )
    debug["crawl_enqueued"] = True
    return _finalize(d["store"], d["cache"], "url", analysis, cands, debug, body.top_k, hint)


@router.post("/search/hybrid", response_model=SearchResponse)
async def search_hybrid(
    request: Request,
    file: UploadFile | None = File(default=None),
    text: str = Form(""),
    top_k: int = Form(20),
):
    d = deps()
    raw: bytes | None = None
    if file is not None:
        raw = await file.read()
        try:
            validate_image_upload(file.content_type, len(raw), d["settings"].max_upload_mb)
        except ValueError as exc:
            return error("INVALID_IMAGE", str(exc), 422)
    analysis = await d["vision"].analyze(raw or b"", hint=text)
    fp = fingerprint_from_analysis(analysis)
    vecs = build_query_vectors(d["embedding"], text=text, image=raw, analysis=analysis)
    cands, debug = retrieve(
        d["store"],
        d["embedding"],
        query_vecs=vecs,
        query_text=text,
        query_fp=fp,
        weights=d["weights"],
        filters={},
        top_k=max(1, min(int(top_k or 20), 100)),
    )
    return _finalize(
        d["store"], d["cache"], "hybrid", analysis, cands, debug, max(1, min(int(top_k or 20), 100)), text
    )


@router.get("/results/{query_id}")
async def get_results(query_id: str):
    d = deps()
    cached = d["cache"].get_results(query_id)
    if cached:
        return cached
    q = d["store"].queries.get(query_id)
    if q:
        return {"query_id": query_id, **q, "results": []}
    return error("NOT_FOUND", "Unknown query id", 404)
