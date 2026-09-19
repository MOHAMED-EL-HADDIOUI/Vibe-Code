"""Background worker entrypoint (Docker `worker` service). Registers job
handlers then idles; in-process queue executes handlers on the API loop in
demo. Here it keeps the container alive and reports queue depth."""

from __future__ import annotations

import asyncio
import logging

from ..services.jobs import job_queue

log = logging.getLogger("vibesearch.worker")


@job_queue.handler("crawl_page")
async def _crawl_page(payload: dict) -> dict:
    url = payload.get("url", "")
    log.info("crawl_page %s (demo: recorded, full Playwright run via scripts/crawl.py)", url)
    return {"url": url, "status": "recorded"}


@job_queue.handler("index_github")
async def _index_github(payload: dict) -> dict:
    log.info("index_github %s/%s (demo: recorded)", payload.get("owner"), payload.get("repo"))
    return {"status": "recorded"}


@job_queue.handler("generate_code")
async def _generate_code(payload: dict) -> dict:
    from ..services.generation import generate_files

    result = generate_files(payload.get("analysis", {}), payload.get("framework", "nextjs"))
    return {"files": [f["path"] for f in result["files"]]}


async def _main() -> None:
    log.info("worker online (in-process queue)")
    while True:
        await asyncio.sleep(60)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(_main())
