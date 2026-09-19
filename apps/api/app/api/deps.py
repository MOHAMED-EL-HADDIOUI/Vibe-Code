"""Shared route dependencies: settings, store, providers, cache, storage."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from ..core.cache import Cache
from ..core.config import get_settings
from ..providers.mock import get_providers
from ..services.jobs import job_queue
from ..services.storage import get_storage
from ..services.store import DemoStore


@lru_cache
def _store() -> DemoStore:
    return DemoStore(get_settings().data_dir + "/demo")


@lru_cache
def _cache() -> Cache:
    s = get_settings()
    try:
        return Cache("" if s.demo_mode else s.redis_url)
    except Exception:
        return Cache("")


@lru_cache
def _providers() -> dict:
    return get_providers(get_settings())


def deps() -> dict:
    s = get_settings()
    return {
        "settings": s,
        "store": _store(),
        "cache": _cache(),
        "storage": get_storage(s),
        "jobs": job_queue,
        **_providers(),
    }


def error(code: str, message: str, status: int = 400) -> Any:
    from fastapi.responses import JSONResponse

    return JSONResponse(
        status_code=status,
        content={"error": {"code": code, "message": message}},
    )
