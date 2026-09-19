"""Unit tests: fingerprint, vibe, embeddings, retrieval, security, visual-eval."""

import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "apps", "api"))

from app.core.security import validate_external_url
from app.providers.mock import (
    HashEmbeddingProvider,
    cosine,
    text_to_vec,
)
from app.services.fingerprint import (
    fingerprint_from_analysis,
    fingerprint_similarity,
)
from app.services.vibe import expand_query_text, parse_vibe


def test_text_embedding_similarity_is_structural():
    a = text_to_vec("dark analytics dashboard with sidebar")
    b = text_to_vec("dark analytics dashboard with sidebar charts")
    c = text_to_vec("light minimal wedding invitation serif")
    assert cosine(a, b) > cosine(a, c)


def test_embedding_norm():
    e = HashEmbeddingProvider()
    v = e.embed_text("hello")
    assert len(v) == 384
    assert abs(sum(x * x for x in v) ** 0.5 - 1.0) < 1e-6


def test_fingerprint_similarity():
    fa = fingerprint_from_analysis(
        {
            "page_type": "dashboard",
            "layout": {"structure": "sidebar + header + content"},
            "spacing": {"density": "medium"},
            "style": {
                "theme": "dark",
                "visual_style": ["minimal", "saas"],
                "border_radius": "medium",
            },
            "components": [{"type": "sidebar"}, {"type": "chart"}],
            "typography": {"heading_weight": 700},
        }
    )
    fb = dict(fa)
    sim = fingerprint_similarity(fa, fb)
    assert sim == {"layout": 1.0, "component": 1.0, "style": 1.0}
    fb["components"] = ["footer"]
    assert fingerprint_similarity(fa, fb)["component"] < 0.5


def test_vibe_parsing():
    vibe = parse_vibe("Make it feel like Linear meets Arc, but more futuristic and less corporate.")
    assert "linear" in vibe["references"] and "arc" in vibe["references"]
    assert "futuristic" in vibe["style"]
    assert expand_query_text("dark dashboard") != "dark dashboard"


def test_ssrf_blocklist():
    import pytest

    for bad in [
        "http://localhost/",
        "http://127.0.0.1:8000/",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.5/",
        "http://192.168.1.1/",
        "file:///etc/passwd",
        "javascript:alert(1)",
    ]:
        with pytest.raises(ValueError):
            validate_external_url(bad)
    assert validate_external_url("https://example.com/page") == "https://example.com/page"


def test_visual_eval_identical_scores_one():
    import io

    from PIL import Image

    from app.services.visual_eval import evaluate_pair

    buf = io.BytesIO()
    Image.new("RGB", (64, 64), (30, 30, 40)).save(buf, format="PNG")
    scores = evaluate_pair(buf.getvalue(), buf.getvalue())
    assert scores["visual_score"] == 1.0
