"""Job queue behind a JobQueue interface (§41): in-process asyncio in demo,
Redis-backed when REDIS_URL is reachable. Jobs: crawl_page, analyze_ui,
generate_embedding, index_document, generate_code, visual_evaluation."""

from __future__ import annotations

import asyncio
import time
import uuid
from collections.abc import Callable, Coroutine
from typing import Any


class InProcessJobQueue:
    def __init__(self) -> None:
        self.jobs: dict[str, dict[str, Any]] = {}
        self._handlers: dict[str, Callable[[dict], Coroutine]] = {}

    def handler(self, name: str):
        def deco(fn: Callable[[dict], Coroutine]):
            self._handlers[name] = fn
            return fn

        return deco

    async def enqueue(self, name: str, payload: dict[str, Any]) -> str:
        job_id = f"job_{uuid.uuid4().hex[:10]}"
        self.jobs[job_id] = {
            "id": job_id,
            "name": name,
            "status": "queued",
            "payload": payload,
            "created_at": time.time(),
        }
        handler = self._handlers.get(name)
        if handler is None:
            self.jobs[job_id]["status"] = "failed"
            self.jobs[job_id]["error"] = f"No handler for {name}"
            return job_id

        async def _run() -> None:
            self.jobs[job_id]["status"] = "running"
            try:
                result = await handler(payload)
                self.jobs[job_id]["status"] = "done"
                self.jobs[job_id]["result"] = result
            except Exception as exc:  # never leak tracebacks to clients
                self.jobs[job_id]["status"] = "failed"
                self.jobs[job_id]["error"] = str(exc)[:500]

        asyncio.create_task(_run())
        return job_id

    def get(self, job_id: str) -> dict[str, Any] | None:
        return self.jobs.get(job_id)

    def counts(self) -> dict[str, int]:
        agg: dict[str, int] = {}
        for job in self.jobs.values():
            agg[job["status"]] = agg.get(job["status"], 0) + 1
        return agg


job_queue = InProcessJobQueue()
