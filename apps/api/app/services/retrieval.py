"""Hybrid retrieval pipeline (§17-19, §91): candidate generation (vector +
keyword + metadata + structural) → merge → weighted rerank → top-K.

Weights are injected from settings — never hard-coded here.
"""

from __future__ import annotations

import re
import uuid
from typing import Any

from .fingerprint import fingerprint_from_analysis, fingerprint_similarity
from .store import DemoStore
from .vibe import expand_query_text


def _keyword_score(query: str, page: dict) -> float:
    tokens = [t for t in re.findall(r"[a-z0-9]+", query.lower()) if len(t) > 2]
    if not tokens:
        return 0.0
    hay = " ".join(
        [
            page.get("title", ""),
            page.get("description", ""),
            page.get("framework", ""),
            page.get("css_framework", ""),
            " ".join(page.get("tags", [])),
            " ".join(c.get("type", "") for c in page.get("components", [])),
            " ".join(((page.get("analysis") or {}).get("style") or {}).get("visual_style", [])),
        ]
    ).lower()
    hits = sum(1 for t in set(tokens) if t in hay)
    return hits / max(len(set(tokens)), 1)


def build_query_vectors(
    embed,
    *,
    text: str = "",
    image: bytes | None = None,
    analysis: dict | None = None,
    code_hint: str = "",
) -> dict[str, list[float]]:
    """Seven representations per indexed UI (§5). Image+text fused (§4 mode 4)."""
    vecs: dict[str, list[float]] = {}
    base_text = expand_query_text(text or "")
    if analysis:
        comps = " ".join(c.get("type", "") for c in analysis.get("components", []))
        styles = " ".join((analysis.get("style") or {}).get("visual_style", []))
        base_text = f"{base_text} {analysis.get('page_type', '')} {comps} {styles}".strip()
    if image is not None:
        vecs["visual"] = embed.embed_image(image)
    else:
        vecs["visual"] = embed.embed_text(f"visual {base_text}")
    vecs["semantic"] = embed.embed_text(f"semantic {base_text}")
    vecs["layout"] = embed.embed_text(
        f"layout {(analysis or {}).get('layout', {}).get('structure', base_text)}"
    )
    vecs["component"] = embed.embed_text(
        f"components {comps}" if analysis else f"components {base_text}"
    )
    vecs["style"] = embed.embed_text(f"style {styles}" if analysis else f"style {base_text}")
    vecs["text"] = embed.embed_text(base_text or "ui")
    vecs["code"] = embed.embed_code(code_hint or base_text)
    return vecs


def explain_match(query_fp: dict, page: dict, channels: dict) -> list[str]:
    why: list[str] = []
    pf = page.get("fingerprint") or {}
    if channels.get("layout", 0) > 0.7:
        why.append(f"Same structure ({pf.get('layout', 'similar layout')})")
    if channels.get("component", 0) > 0.5:
        shared = sorted(set(query_fp.get("components", [])) & set(pf.get("components", [])))
        why.append(
            f"Shared components: {', '.join(shared[:4])}" if shared else "Similar component mix"
        )
    if (page.get("analysis") or {}).get("style", {}).get("theme") == query_fp.get("theme"):
        why.append(f"Matching {query_fp.get('theme')} palette")
    else:
        why.append("Similar visual character")
    if channels.get("style", 0) > 0.6:
        styles = (page.get("analysis") or {}).get("style", {}).get("visual_style", [])
        if styles:
            why.append(f"Style: {', '.join(styles[:3])}")
    if page.get("framework"):
        why.append(
            f"Built with {page['framework']}"
            + (f" + {page.get('css_framework')}" if page.get("css_framework") else "")
        )
    return why[:6]


def retrieve(
    store: DemoStore,
    embed,
    *,
    query_vecs: dict[str, list[float]],
    query_text: str,
    query_fp: dict,
    weights: dict[str, float],
    filters: dict | None = None,
    top_k: int = 20,
) -> tuple[list[dict], dict]:
    """Returns (ranked candidates with scores, timings/cost debug dict)."""
    import time

    t0 = time.perf_counter()
    cands = store.search_channels(query_vecs, top_k=max(top_k * 3, 60), filters=filters)
    t_search = (time.perf_counter() - t0) * 1000

    t1 = time.perf_counter()
    for cand in cands:
        page = cand["page"]
        pf = page.get("fingerprint") or fingerprint_from_analysis(page.get("analysis", {}))
        symb = fingerprint_similarity(query_fp, pf)
        ch = cand["channels"]
        # Blend vector channels with symbolic structure signals.
        visual = float(ch.get("visual", ch.get("text", 0.0)))
        layout = 0.6 * float(ch.get("layout", 0.0)) + 0.4 * symb["layout"]
        component = 0.6 * float(ch.get("component", 0.0)) + 0.4 * symb["component"]
        semantic = float(ch.get("semantic", ch.get("text", 0.0)))
        style = 0.6 * float(ch.get("style", 0.0)) + 0.4 * symb["style"]
        code = float(ch.get("code", 0.0))
        metadata_kw = _keyword_score(query_text, page)
        blended = {
            "visual": visual,
            "layout": layout,
            "component": component,
            "semantic": semantic,
            "style": style,
            "code": code,
            "metadata": metadata_kw,
        }
        score = sum(weights.get(k, 0.0) * v for k, v in blended.items())
        cand["channels"] = {k: round(min(max(v, 0.0), 1.0), 4) for k, v in blended.items()}
        cand["match_score"] = round(min(max(score, 0.0), 1.0), 4)
        cand["why"] = explain_match(query_fp, page, cand["channels"])
    cands.sort(key=lambda c: c["match_score"], reverse=True)
    # minSimilarity is applied post-score (it's a score filter, not metadata).
    if filters and filters.get("minSimilarity"):
        cands = [c for c in cands if c["match_score"] >= float(filters["minSimilarity"])]
    t_rerank = (time.perf_counter() - t1) * 1000
    debug = {
        "candidates": len(cands),
        "search_latency_ms": round(t_search, 1),
        "rerank_latency_ms": round(t_rerank, 1),
        "weights": weights,
        "query_id": f"q_{uuid.uuid4().hex[:12]}",
    }
    return cands[:top_k], debug


def candidate_to_result(cand: dict) -> dict[str, Any]:
    page = cand["page"]
    ch = cand["channels"]
    return {
        "id": page["id"],
        "score": cand["match_score"],
        "match_score": cand["match_score"],
        "visual_score": ch.get("visual", 0.0),
        "layout_score": ch.get("layout", 0.0),
        "component_score": ch.get("component", 0.0),
        "semantic_score": ch.get("semantic", 0.0),
        "style_score": ch.get("style", 0.0),
        "code_score": ch.get("code", 0.0),
        "why": cand.get("why", []),
        "title": page.get("title", page["id"]),
        "source": page.get("source", "demo"),
        "framework": page.get("framework", "React"),
        "css": page.get("css_framework", "Tailwind"),
        "preview_url": page.get("preview_url"),
        "repository_url": page.get("repository_url"),
        "license": page.get("license", "MIT"),
        "stars": page.get("stars", 0),
    }
