"""VibeSearch API — FastAPI application factory (§37-38).

Demo mode runs fully offline: JSON store + in-memory vectors/cache/jobs.
"""

from __future__ import annotations

import time
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api.deps import deps
from .api.v1 import analyze, crawl, generate, inspect, misc, search
from .core.config import get_settings
from .core.logging import configure_logging, get_logger, new_request_id, request_id_ctx
from .core.security import SecurityHeadersMiddleware

log = get_logger("vibesearch")


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(
        title="VibeSearch API",
        description="Search the web by interface.",
        version="0.1.0",
    )
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def _request_id(request: Request, call_next):
        rid = request.headers.get("X-Request-ID", f"req_{uuid.uuid4().hex[:12]}")
        request_id_ctx.set(rid)
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            log.exception("unhandled error", extra={"route": request.url.path})
            return JSONResponse(
                status_code=500,
                content={"error": {"code": "INTERNAL", "message": "Something went wrong"}},
            )
        response.headers["X-Request-ID"] = rid
        log.info(
            "request",
            extra={
                "route": request.url.path,
                "latency_ms": round((time.perf_counter() - start) * 1000, 1),
            },
        )
        return response

    @app.get("/healthz")
    async def healthz():
        d = deps()
        return {
            "ok": True,
            "demo_mode": settings.demo_mode,
            "pages": len(d["store"].pages),
            "version": "0.1.0",
            "request_id": new_request_id(),
        }

    @app.get("/metrics")
    async def metrics():
        """Prometheus-text metrics (§58)."""
        d = deps()
        lines = [
            f"vibesearch_pages {len(d['store'].pages)}",
            f"vibesearch_components {len(d['store'].components)}",
            f"vibesearch_queries {len(d['store'].queries)}",
        ]
        for status, count in d["jobs"].counts().items():
            lines.append(f'vibesearch_jobs{{status="{status}"}} {count}')
        return JSONResponse(content="\n".join(lines) + "\n", media_type="text/plain; version=0.0.4")

    for route in (
        search.router,
        analyze.router,
        generate.router,
        crawl.router,
        inspect.router,
        misc.router,
    ):
        app.include_router(route, prefix="/api/v1", tags=["v1"])
    return app


app = create_app()
