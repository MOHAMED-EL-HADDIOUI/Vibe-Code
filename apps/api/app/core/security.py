"""Security boundaries: SSRF-safe URL validation, upload validation, security
headers, and rate limiting (§44, §71). All untrusted inputs pass through here."""

from __future__ import annotations

import ipaddress
import time
from collections import defaultdict, deque
from urllib.parse import urlparse

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

ALLOWED_IMAGE_MIMES = {"image/png", "image/jpeg", "image/webp"}
MAX_IMAGE_DIM = 8192

# RFC1918 + loopback + link-local + cloud metadata. Always blocked (§44).
_BLOCKED_NETS = [
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("fe80::/10"),
    ipaddress.ip_network("fc00::/7"),
]
_BLOCKED_HOSTS = {
    "localhost",
    "metadata.google.internal",
    "instance-data",
    "169.254.169.254",
}

# Literal private IPs/names blocked without DNS (fail-closed, no network needed).
_BLOCKED_LITERAL_PREFIXES = (
    "127.",
    "10.",
    "192.168.",
    "169.254.",
    "0.0.0.0",
    "::1",
    "[::1]",
    "localhost",
)


def validate_external_url(raw: str, max_len: int = 2048) -> str:
    """Validate a user-supplied URL for crawling/fetching. Raises ValueError."""
    raw = (raw or "").strip()
    if not raw or len(raw) > max_len:
        raise ValueError("URL is empty or too long")
    try:
        parsed = urlparse(raw)
    except Exception as exc:
        raise ValueError(f"Malformed URL: {exc}") from exc
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only http(s) URLs are allowed")
    host = (parsed.hostname or "").lower().rstrip(".")
    if not host:
        raise ValueError("URL must include a host")
    if host in _BLOCKED_HOSTS:
        raise ValueError("URL target is not allowed")
    lowered = raw.lower()
    for prefix in (
        "http://127.",
        "https://127.",
        "http://10.",
        "https://10.",
        "http://192.168.",
        "https://192.168.",
        "http://169.254.",
        "https://169.254.",
        "http://localhost",
        "https://localhost",
        "http://0.0.0.0",
        "http://[::1]",
    ):
        if lowered.startswith(prefix):
            raise ValueError("URL target is not allowed")
    # Resolve literals only (never trust DNS here without pinning; the crawler
    # re-validates resolved IPs before connecting).
    try:
        ip = ipaddress.ip_address(host.strip("[]"))
    except ValueError:
        return raw  # hostname: crawler resolves + re-checks before fetch
    if any(ip in net for net in _BLOCKED_NETS):
        raise ValueError("URL resolves to a private/internal address")
    return raw


def validate_image_upload(content_type: str | None, size_bytes: int, max_mb: int) -> None:
    if content_type not in ALLOWED_IMAGE_MIMES:
        raise ValueError(f"Unsupported image type {content_type!r}. Use PNG, JPG, or WEBP.")
    if size_bytes > max_mb * 1024 * 1024:
        raise ValueError(f"Image too large (max {max_mb} MB)")


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data: blob:; "
            "script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "connect-src 'self'; object-src 'none'",
        )
        if request.url.scheme == "https":
            response.headers.setdefault(
                "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
            )
        return response


class InMemoryRateLimiter:
    """Token-bucket-ish sliding window limiter (Redis-backed in prod wiring)."""

    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, limit: int, window_s: int = 60) -> tuple[bool, int]:
        now = time.monotonic()
        bucket = self._hits[key]
        while bucket and bucket[0] <= now - window_s:
            bucket.popleft()
        if len(bucket) >= limit:
            retry_after = int(bucket[0] + window_s - now) + 1
            return False, retry_after
        bucket.append(now)
        return True, 0


rate_limiter = InMemoryRateLimiter()
