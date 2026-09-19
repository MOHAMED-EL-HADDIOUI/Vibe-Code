"""UI fingerprinting (§15): deterministic symbolic summary used for structural
similarity, dedup clustering, and cache keys."""

from __future__ import annotations

import hashlib
import json


def fingerprint_from_analysis(analysis: dict) -> dict:
    layout = analysis.get("layout", {})
    style = analysis.get("style", {})
    comps = sorted({c.get("type", "") for c in analysis.get("components", []) if c.get("type")})
    return {
        "page_type": analysis.get("page_type", "unknown"),
        "layout": layout.get("structure", ""),
        "density": analysis.get("spacing", {}).get("density", "medium"),
        "theme": style.get("theme", "unknown"),
        "radius": style.get("border_radius", "medium"),
        "typography": "display"
        if (analysis.get("typography", {}).get("heading_weight", 400) or 400) >= 700
        else "sans",
        "visual_style": sorted(style.get("visual_style", [])),
        "components": comps,
    }


def fingerprint_hash(fp: dict) -> str:
    return hashlib.sha256(json.dumps(fp, sort_keys=True).encode()).hexdigest()[:16]


def fingerprint_similarity(a: dict, b: dict) -> dict[str, float]:
    """Symbolic channel scores in [0,1]: layout / component / style."""

    def jaccard(x: list, y: list) -> float:
        sx, sy = set(x), set(y)
        if not sx and not sy:
            return 1.0
        return len(sx & sy) / max(len(sx | sy), 1)

    layout_score = 0.0
    if a.get("layout") and a.get("layout") == b.get("layout"):
        layout_score = 1.0
    else:
        a_l, b_l = (a.get("layout") or "").split("+"), (b.get("layout") or "").split("+")
        a_l = [p.strip() for p in a_l if p.strip()]
        b_l = [p.strip() for p in b_l if p.strip()]
        layout_score = 0.6 * jaccard(a_l, b_l)
        if a.get("page_type") == b.get("page_type"):
            layout_score += 0.4

    component_score = jaccard(a.get("components", []), b.get("components", []))
    style_score = 0.0
    if a.get("theme") == b.get("theme"):
        style_score += 0.5
    style_score += 0.5 * jaccard(a.get("visual_style", []), b.get("visual_style", []))
    return {
        "layout": round(min(max(layout_score, 0.0), 1.0), 4),
        "component": round(component_score, 4),
        "style": round(min(max(style_score, 0.0), 1.0), 4),
    }
