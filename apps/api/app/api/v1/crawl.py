"""Crawl + index triggers (§12, §38). Enqueue only — never blocks (§68)."""

from __future__ import annotations

from fastapi import APIRouter

from ...core.security import validate_external_url
from ...schemas.search import CrawlRequest
from ..deps import deps, error

router = APIRouter()


@router.post("/crawl")
async def crawl(body: CrawlRequest):
    d = deps()
    try:
        url = validate_external_url(body.url)
    except ValueError as exc:
        return error("INVALID_URL", str(exc), 422)
    job_id = await d["jobs"].enqueue("crawl_page", {"url": url})
    return {"job_id": job_id, "url": url, "status": "queued"}


@router.post("/index/github")
async def index_github(owner: str, repo: str):
    d = deps()
    if (
        not owner.replace("-", "").replace("_", "").isalnum()
        or not repo.replace("-", "").replace("_", "").replace(".", "").isalnum()
    ):
        return error("INVALID_REPO", "Invalid owner/repo", 422)
    job_id = await d["jobs"].enqueue("index_github", {"owner": owner, "repo": repo})
    return {"job_id": job_id, "status": "queued"}
