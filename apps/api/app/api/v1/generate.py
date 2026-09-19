"""Generation + visual evaluation (§24-25): async jobs with polling."""

from __future__ import annotations

from fastapi import APIRouter

from ...schemas.search import EvaluateRequest, GenerateRequest
from ...services.generation import generate_files
from ...services.visual_eval import evaluate_pair
from ..deps import deps

router = APIRouter()


@router.post("/generate")
async def generate(body: GenerateRequest):
    d = deps()
    analysis = body.analysis or {}
    job_id = await d["jobs"].enqueue(
        "generate_code", {"analysis": analysis, "framework": body.framework}
    )
    # Demo: run inline too so the response is immediate.
    result = generate_files(analysis, body.framework)
    job = d["jobs"].get(job_id)
    if job is not None:
        job["status"] = "done"
        job["result"] = {"files": [f["path"] for f in result["files"]]}
    return {"job_id": job_id, **result}


@router.post("/evaluate")
async def evaluate(body: EvaluateRequest):
    d = deps()

    async def _load(h: str | None) -> bytes | None:
        if not h:
            return None
        try:
            return d["storage"].get(f"uploads/{h}.png")
        except Exception:
            return None

    cand_bytes: bytes | None
    if body.candidate_url:
        import httpx

        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.get(body.candidate_url)
            resp.raise_for_status()
            cand_bytes = resp.content
    else:
        cand_bytes = await _load(body.candidate_hash)
    target = await _load(body.target_hash)
    if target is None or cand_bytes is None:
        from ..deps import error

        return error("NOT_FOUND", "Target or candidate artifact not found", 404)
    scores = evaluate_pair(target, cand_bytes)
    return {
        "target_hash": body.target_hash,
        **scores,
        "threshold": d["settings"].visual_score_threshold,
        "passed": scores["visual_score"] >= d["settings"].visual_score_threshold,
    }


@router.get("/jobs/{job_id}")
async def job_status(job_id: str):
    d = deps()
    job = d["jobs"].get(job_id)
    if not job:
        from ..deps import error

        return error("NOT_FOUND", "Unknown job id", 404)
    return job
