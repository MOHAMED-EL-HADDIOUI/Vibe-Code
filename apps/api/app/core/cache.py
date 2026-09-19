"""Cache abstraction: Redis in prod, TTL in-memory dict in demo (§59).

Keys: image hash → analysis/embeddings/results, URL → crawl artifacts.
"""

from __future__ import annotations

import hashlib
import json
import time
from typing import Any


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Cache:
    def __init__(self, redis_url: str = "") -> None:
        self._mem: dict[str, tuple[float, str]] = {}
        self._redis: Any = None
        if redis_url:
            try:
                import redis  # type: ignore

                client = redis.Redis.from_url(redis_url, socket_timeout=2)
                client.ping()
                self._redis = client
            except Exception:
                self._redis = None

    # -- generic ------------------------------------------------------
    def get_json(self, key: str) -> Any | None:
        if self._redis is not None:
            try:
                raw = self._redis.get(key)
                return json.loads(raw) if raw else None
            except Exception:
                pass
        item = self._mem.get(key)
        if not item:
            return None
        expires, raw = item
        if expires < time.time():
            self._mem.pop(key, None)
            return None
        return json.loads(raw)

    def set_json(self, key: str, value: Any, ttl_s: int = 3600) -> None:
        raw = json.dumps(value, default=str)
        if self._redis is not None:
            try:
                self._redis.setex(key, ttl_s, raw)
                return
            except Exception:
                pass
        self._mem[key] = (time.time() + ttl_s, raw)

    # -- typed helpers -------------------------------------------------
    def get_analysis(self, image_hash: str) -> dict | None:
        return self.get_json(f"analysis:{image_hash}")

    def set_analysis(self, image_hash: str, analysis: dict) -> None:
        self.set_json(f"analysis:{image_hash}", analysis, ttl_s=86400)

    def get_results(self, key: str) -> dict | None:
        return self.get_json(f"results:{key}")

    def set_results(self, key: str, results: dict) -> None:
        self.set_json(f"results:{key}", results, ttl_s=600)
