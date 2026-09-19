"""Deterministic mock providers (§54). No network, no keys — CI-safe.

- HashEmbeddingProvider: SHA256-seeded PRNG → L2-normalized vectors.
  Text uses token hashing so similar texts score similarly (symbolic, stable).
- MockVisionProvider: heuristics from image size/colors + filename/text hint
  keywords → full UIAnalysis JSON. Deterministic per image hash.
- DeterministicReranker: weighted blend (weights injected, never hard-coded).
"""

from __future__ import annotations

import hashlib
import io
import re
from typing import Any

import numpy as np

from .base import EmbeddingProvider, LLMProvider, RerankingProvider, VisionProvider

DIM = 384

# Keyword → component/style signals used by mock vision + text embeddings.
_KEYWORD_COMPONENTS: dict[str, list[tuple[str, float]]] = {
    "dashboard": [("sidebar", 0.95), ("navbar", 0.9), ("metric_cards", 0.92), ("chart", 0.88)],
    "analytics": [("chart", 0.93), ("metric_cards", 0.9), ("table", 0.8)],
    "sidebar": [("sidebar", 0.97)],
    "linear": [("sidebar", 0.9), ("command_palette", 0.85)],
    "landing": [("navbar", 0.9), ("hero", 0.93), ("feature_grid", 0.85), ("footer", 0.8)],
    "hero": [("hero", 0.94)],
    "pricing": [("pricing_card", 0.95)],
    "price": [("pricing_card", 0.9)],
    "glass": [("card", 0.85), ("feature_card", 0.8)],
    "glassmorphism": [("card", 0.88)],
    "docs": [("sidebar", 0.88), ("search", 0.85), ("breadcrumb", 0.8)],
    "documentation": [("sidebar", 0.86), ("search", 0.84)],
    "login": [("login", 0.95), ("form", 0.9)],
    "auth": [("login", 0.9), ("form", 0.88)],
    "table": [("table", 0.92), ("data_table", 0.88)],
    "chart": [("chart", 0.93)],
    "calendar": [("calendar", 0.92)],
    "profile": [("profile", 0.9), ("avatar", 0.85)],
    "settings": [("form", 0.85), ("tabs", 0.8)],
    "chat": [("input", 0.88), ("navigation", 0.8)],
    "command": [("command_palette", 0.92), ("search", 0.88)],
    "modal": [("modal", 0.9)],
    "form": [("form", 0.9), ("input", 0.87), ("button", 0.85)],
    "button": [("button", 0.9)],
    "card": [("card", 0.9)],
    "navbar": [("navbar", 0.92)],
    "footer": [("footer", 0.9)],
    "timeline": [("timeline", 0.88)],
    "kanban": [("card", 0.85), ("navigation", 0.8)],
    "editor": [("input", 0.85), ("tabs", 0.82)],
    "saas": [("navbar", 0.85), ("hero", 0.85), ("pricing_card", 0.8)],
    "fintech": [("chart", 0.88), ("metric_cards", 0.88), ("table", 0.84)],
    "mobile": [("card", 0.85), ("navigation", 0.85)],
}

_STYLE_KEYWORDS: dict[str, str] = {
    "dark": "dark",
    "light": "light",
    "glass": "glassmorphism",
    "glassmorphism": "glassmorphism",
    "brutalist": "brutalist",
    "brutal": "brutalist",
    "minimal": "minimal",
    "editorial": "editorial",
    "futuristic": "futuristic",
    "cyberpunk": "cyberpunk",
    "retro": "retro",
    "luxury": "luxury",
    "premium": "premium",
    "enterprise": "enterprise",
    "playful": "playful",
    "technical": "technical",
    "saas": "saas",
    "fintech": "fintech",
    "apple": "minimal",
}


def _seeded_vec(seed: str, dim: int = DIM) -> list[float]:
    digest = hashlib.sha256(seed.encode()).digest()
    rng = np.random.default_rng(int.from_bytes(digest[:8], "big"))
    vec = rng.normal(size=dim).astype(float)
    norm = float(np.linalg.norm(vec)) or 1.0
    return (vec / norm).tolist()


def text_to_vec(text: str, dim: int = DIM) -> list[float]:
    """Token-hash embedding: shared tokens → shared direction → similar texts
    are cosine-near. Stable and deterministic (demo-grade, not CLIP)."""
    tokens = re.findall(r"[a-z0-9]+", (text or "").lower())
    if not tokens:
        return _seeded_vec("__empty__", dim)
    acc = np.zeros(dim)
    for tok in tokens:
        acc += np.asarray(_seeded_vec(f"tok:{tok}", dim))
    norm = float(np.linalg.norm(acc)) or 1.0
    return (acc / norm).tolist()


def cosine(a: list[float] | np.ndarray, b: list[float] | np.ndarray) -> float:
    va = np.asarray(a, dtype=float)
    vb = np.asarray(b, dtype=float)
    denom = (float(np.linalg.norm(va)) * float(np.linalg.norm(vb))) or 1.0
    return float(np.dot(va, vb) / denom)


class HashEmbeddingProvider(EmbeddingProvider):
    dim = DIM

    def embed_text(self, text: str) -> list[float]:
        return text_to_vec(text or "")

    def embed_image(self, image: bytes) -> list[float]:
        h = hashlib.sha256(image).hexdigest()
        return _seeded_vec(f"img:{h}")


class MockVisionProvider(VisionProvider):
    """Heuristic UI analysis: image stats + hint keywords → UIAnalysis JSON."""

    async def analyze(self, image: bytes, hint: str = "") -> dict:
        from PIL import Image, ImageStat

        width, height = 1280, 800
        brightness = 0.25
        palette = ["#0B0B0F", "#17171D", "#FFFFFF", "#8B5CF6"]
        try:
            with Image.open(io.BytesIO(image)) as im:
                width, height = im.size
                small = im.convert("RGB").resize((64, 64))
                stat = ImageStat.Stat(small)
                brightness = sum(stat.mean[:3]) / (3 * 255)
                colors = small.getcolors(64 * 64) or []
                top: list = sorted(colors, reverse=True)[:4]
                palette = [f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}" for _, rgb in top] or palette
        except Exception:
            pass

        text = (hint or "").lower()
        comp_scores: dict[str, float] = {}
        for kw, comps in _KEYWORD_COMPONENTS.items():
            if kw in text:
                for ctype, conf in comps:
                    comp_scores[ctype] = max(comp_scores.get(ctype, 0.0), conf)
        if not comp_scores:
            # Default: generic page from aspect ratio + brightness.
            wide = width >= height
            comp_scores = {
                ("sidebar" if wide else "navbar"): 0.82,
                "hero": 0.78,
                "card": 0.75,
                "button": 0.8,
            }

        theme = "dark" if brightness < 0.45 else "light"
        if "dark" in text:
            theme = "dark"
        elif "light" in text:
            theme = "light"

        styles = [s for kw, s in _STYLE_KEYWORDS.items() if kw in text]
        styles = list(dict.fromkeys(styles)) or (["minimal", "modern", "saas"])

        components = [
            {"type": t, "confidence": round(c, 2)}
            for t, c in sorted(comp_scores.items(), key=lambda kv: -kv[1])
        ]
        has_sidebar = any(c["type"] == "sidebar" for c in components)
        structure_parts = []
        if has_sidebar:
            structure_parts.append("sidebar")
        # Header is part of the canonical structure (analysis defaults header=True).
        structure_parts.append("header")
        structure_parts.append("content")
        if any(c["type"] == "footer" for c in components):
            structure_parts.append("footer")

        page_type = "dashboard" if has_sidebar else "landing_page"
        for pt in ("dashboard", "landing", "pricing", "docs", "login", "blog"):
            if pt in text:
                page_type = pt if pt != "landing" else "landing_page"
                break

        return {
            "page_type": page_type,
            "layout": {
                "structure": " + ".join(structure_parts),
                "columns": 2 if has_sidebar else 1,
                "sidebar": has_sidebar,
                "header": True,
                "footer": any(c["type"] == "footer" for c in components),
                "responsive": "unknown",
            },
            "components": components,
            "style": {
                "theme": theme,
                "visual_style": styles[:4],
                "border_radius": "medium",
                "shadow": "subtle",
                "glassmorphism": "glassmorphism" in styles,
            },
            "colors": palette[:4],
            "typography": {"heading_weight": 700, "body_weight": 400, "density": "compact"},
            "spacing": {"density": "medium"},
        }

    async def embed(self, image: bytes) -> list[float]:
        return HashEmbeddingProvider().embed_image(image)


class MockEmbeddingProvider(HashEmbeddingProvider):
    pass


class MockReranker(RerankingProvider):
    def __init__(self, weights: dict[str, float] | None = None) -> None:
        self.weights = weights or {
            "visual": 0.35,
            "layout": 0.20,
            "component": 0.15,
            "semantic": 0.10,
            "style": 0.08,
            "code": 0.07,
            "metadata": 0.05,
        }

    async def rerank(self, query: dict, candidates: list[dict]) -> list[dict]:
        w = self.weights
        ranked = []
        for cand in candidates:
            ch = cand.get("channels", {})
            score = sum(w.get(k, 0.0) * float(ch.get(k, 0.0)) for k in w)
            # Structure bonus: shared components between query + candidate.
            q_comps = set(query.get("components", []))
            c_comps = set(cand.get("components", []))
            if q_comps and c_comps:
                overlap = len(q_comps & c_comps) / max(len(q_comps | c_comps), 1)
                score = 0.85 * score + 0.15 * overlap
            ranked.append({**cand, "match_score": round(min(max(score, 0.0), 1.0), 4)})
        ranked.sort(key=lambda c: c["match_score"], reverse=True)
        return ranked

    # sync helper for services
    def rerank_sync(self, query: dict, candidates: list[dict]) -> list[dict]:
        import asyncio

        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self.rerank(query, candidates))
        # Called from async ctx: compute inline (pure function).
        w = self.weights
        out = []
        for cand in candidates:
            ch = cand.get("channels", {})
            score = sum(w.get(k, 0.0) * float(ch.get(k, 0.0)) for k in w)
            out.append({**cand, "match_score": round(min(max(score, 0.0), 1.0), 4)})
        out.sort(key=lambda c: c["match_score"], reverse=True)
        return out


class MockLLMProvider(LLMProvider):
    async def complete_json(self, system: str, user: str) -> dict:
        return {"ok": True, "echo": user[:500]}

    async def complete_code(self, system: str, user: str) -> dict:
        return {"files": [], "dependencies": []}


def _vision_provider_name(settings: Any) -> str:
    return str(getattr(settings, "vision_provider", "mock") or "mock").lower()


def _embedding_provider_name(settings: Any) -> str:
    return str(getattr(settings, "embedding_provider", "mock") or "mock").lower()


def get_providers(settings: Any) -> dict[str, Any]:
    """Factory: real adapters when keys are set, mocks otherwise (§54).

    A real adapter activates only when all three hold: ``use_mock_ai`` and
    ``demo_mode`` are false, the provider name is not ``"mock"``, and the
    matching API key is set. Anything else (including any adapter failure
    at call time) falls back to deterministic mocks.
    """
    from .anthropic import AnthropicVision
    from .openai_compat import OpenAICompatibleEmbedding, OpenAICompatibleVision

    use_mock = bool(getattr(settings, "use_mock_ai", True)) or bool(
        getattr(settings, "demo_mode", True)
    )
    vision: VisionProvider = MockVisionProvider()
    embedding: EmbeddingProvider = MockEmbeddingProvider()
    if not use_mock:
        vname = _vision_provider_name(settings)
        if vname == "anthropic" and bool(getattr(settings, "anthropic_api_key", "")):
            try:
                vision = AnthropicVision(settings.anthropic_api_key)
            except Exception:
                pass
        elif vname in ("openai-compatible", "openai") and bool(
            getattr(settings, "openai_api_key", "")
        ):
            try:
                vision = OpenAICompatibleVision(
                    settings.openai_base_url, settings.openai_api_key
                )
                if _embedding_provider_name(settings) in (
                    "openai-compatible",
                    "openai",
                    "siglip",
                ):
                    embedding = OpenAICompatibleEmbedding(
                        settings.openai_base_url,
                        settings.openai_api_key,
                        getattr(settings, "embedding_model", "text-embedding-3-small"),
                    )
            except Exception:
                pass
    weights = {
        "visual": settings.w_visual,
        "layout": settings.w_layout,
        "component": settings.w_component,
        "semantic": settings.w_semantic,
        "style": settings.w_style,
        "code": settings.w_code,
        "metadata": settings.w_metadata,
    }
    return {
        "vision": vision,
        "embedding": embedding,
        "reranker": MockReranker(weights),
        "llm": MockLLMProvider(),
        "weights": weights,
    }


__all__ = [
    "DIM",
    "HashEmbeddingProvider",
    "MockEmbeddingProvider",
    "MockLLMProvider",
    "MockReranker",
    "MockVisionProvider",
    "cosine",
    "get_providers",
    "text_to_vec",
]
