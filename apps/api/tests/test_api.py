import io
import os
import sys

from fastapi.testclient import TestClient

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "apps", "api"))

os.environ.setdefault("DEMO_MODE", "true")
os.environ.setdefault("USE_MOCK_AI", "true")

# Run from repo root so data/demo resolves.
os.chdir(REPO)

from app.main import create_app

client = TestClient(create_app())


def _png(color=(20, 20, 30), size=(800, 600)) -> bytes:
    from PIL import Image

    img = Image.new("RGB", size, color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_healthz():
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["pages"] >= 100


def test_text_search_returns_ranked_results():
    r = client.post(
        "/api/v1/search/text", json={"query": "dark analytics dashboard with sidebar", "top_k": 10}
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["mode"] == "text"
    assert len(body["results"]) == 10
    scores = [x["match_score"] for x in body["results"]]
    assert scores == sorted(scores, reverse=True)
    first = body["results"][0]
    assert first["why"], "results must explain the match (§61)"


def test_image_search_end_to_end():
    r = client.post(
        "/api/v1/search/image",
        files={"file": ("shot.png", _png(), "image/png")},
        data={"text": "dark analytics dashboard with glass cards", "top_k": "5"},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["analysis"]["page_type"]
    assert len(body["results"]) == 5


def test_invalid_image_rejected():
    r = client.post(
        "/api/v1/search/image",
        files={"file": ("evil.svg", b"<svg/>", "image/svg+xml")},
        data={"top_k": "5"},
    )
    assert r.status_code == 422


def test_url_search_validates_ssrf():
    for bad in ["http://localhost:8000/admin", "http://169.254.169.254/", "ftp://x.com"]:
        r = client.post("/api/v1/search/url", json={"url": bad})
        assert r.status_code == 422, bad


def test_filters_work():
    r = client.post(
        "/api/v1/search/text",
        json={"query": "dashboard", "filters": {"framework": "Next.js"}, "top_k": 20},
    )
    assert r.status_code == 200
    assert all(x["framework"] == "Next.js" for x in r.json()["results"])


def test_inspect_and_code():
    pid = client.post("/api/v1/search/text", json={"query": "pricing", "top_k": 1}).json()[
        "results"
    ][0]["id"]
    assert client.get(f"/api/v1/inspect/{pid}").status_code == 200
    code = client.get(f"/api/v1/code/{pid}").json()
    assert "files" in code
    assert client.get("/api/v1/inspect/nope").status_code == 404


def test_analyze_feedback_generate():
    r = client.post(
        "/api/v1/analyze/image",
        files={"file": ("s.png", _png((240, 240, 245)), "image/png")},
        data={"hint": "minimal AI landing page"},
    )
    assert r.status_code == 200
    body = r.json()
    assert "fingerprint" in body and "regions" in body
    qid = client.post("/api/v1/search/text", json={"query": "landing", "top_k": 1}).json()[
        "query_id"
    ]
    fb = client.post(
        "/api/v1/feedback", json={"query_id": qid, "candidate_id": "ui_0001", "clicked": True}
    )
    assert fb.json()["ok"] is True
    gen = client.post(
        "/api/v1/generate", json={"analysis": body["analysis"], "framework": "nextjs"}
    )
    assert gen.status_code == 200
    assert any(f["path"].endswith(".tsx") for f in gen.json()["files"])


def test_admin_stats():
    r = client.get("/api/v1/admin/stats")
    assert r.json()["indexed_pages"] >= 100
    assert r.json()["indexed_components"] >= 300
