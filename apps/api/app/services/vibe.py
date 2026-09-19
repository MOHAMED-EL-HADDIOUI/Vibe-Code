"""Vibe query engine (§28-29): natural language → structured vibe + expansion."""

from __future__ import annotations

import re

VIBE_VOCABULARY: dict[str, list[str]] = {
    "aesthetic": [
        "minimal",
        "maximalist",
        "brutalist",
        "neo-brutalist",
        "glass",
        "glassmorphism",
        "editorial",
        "premium",
        "playful",
        "experimental",
    ],
    "typography": ["display", "grotesk", "serif", "mono", "condensed"],
    "density": ["compact", "comfortable", "spacious"],
    "motion": ["static", "subtle", "expressive"],
    "color": ["dark", "light", "duotone", "neon", "pastel", "monochrome"],
    "shape": ["sharp", "rounded", "pill", "organic"],
    "layout": ["sidebar", "topnav", "grid", "asymmetric", "single-column"],
    "personality": ["technical", "friendly", "luxury", "corporate", "rebellious"],
    "industry": ["fintech", "developer-tool", "saas", "ecommerce", "portfolio", "docs"],
    "era": ["retro", "y2k", "modern", "futuristic", "cyberpunk"],
}

_FLAT: dict[str, str] = {w: cat for cat, words in VIBE_VOCABULARY.items() for w in words}
_FLAT.update(
    {
        "glassmorphic": "aesthetic",
        "dark": "color",
        "light": "color",
        "saas": "industry",
        "dashboard": "industry",
        "linear": "industry",
        "arc": "industry",
        "apple-like": "personality",
        "apple": "personality",
    }
)

_KNOWN_REFS = [
    "linear",
    "arc",
    "vercel",
    "raycast",
    "github",
    "stripe",
    "notion",
    "figma",
    "dribbble",
    "shadcn",
    "apple",
]


def parse_vibe(text: str) -> dict:
    lowered = (text or "").lower()
    tokens = re.findall(r"[a-z0-9][a-z0-9\-]*", lowered)
    hits: dict[str, list[str]] = {}
    for tok in tokens:
        cat = _FLAT.get(tok)
        if cat:
            hits.setdefault(cat, []).append(tok)
    references = [r for r in _KNOWN_REFS if r in lowered]
    styles: list[str] = []
    for cat in ("aesthetic", "color", "era"):
        styles.extend(hits.get(cat, []))
    return {
        "references": references,
        "style": sorted(set(styles)),
        "density": (hits.get("density") or ["compact"])[0],
        "personality": (hits.get("personality") or ["technical"])[0],
        "corporate": "corporate" in tokens
        and "less corporate" not in lowered
        and "non-corporate" not in lowered,
        "categories": {k: sorted(set(v)) for k, v in hits.items()},
    }


def expand_query_text(text: str) -> str:
    """Append vibe synonyms so literal keyword search also matches taxonomy."""
    vibe = parse_vibe(text)
    extra = list(vibe["style"]) + vibe["references"]
    return f"{text} {' '.join(extra)}".strip()
