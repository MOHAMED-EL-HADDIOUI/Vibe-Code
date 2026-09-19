"""Route coverage: crawl/jobs, collections, feedback validation, evaluate,
metrics, admin debug. Uses the shared demo index (read-only except the
collections test, which restores state)."""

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
COLLECTIONS_PATH = os.path.join(REPO, "data", "demo", "collections.json")


def test_crawl_enqueues_and_job_visible():
    r = client.post("/api/v1/crawl", json={"url": "https://example.com/page"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] == "queued" and body["job_id"].startswith("job_")
    job = client.get(f"/api/v1/jobs/{body['job_id']}")
    assert job.status_code == 200
    assert job.json()["name"] == "crawl_page"


def test_crawl_rejects_ssrf_url():
    r = client.post("/api/v1/crawl", json={"url": "http://localhost:3000/"})
    assert r.status_code == 422


def test_index_github_validates_owner_repo():
    ok = client.post("/api/v1/index/github?owner=octo&repo=hello-world")
    assert ok.status_code == 200
    assert ok.json()["status"] == "queued"
    bad = client.post("/api/v1/index/github?owner=a%20b&repo=x")
    assert bad.status_code == 422


def test_unknown_job_returns_404():
    r = client.get("/api/v1/jobs/job_doesnotexist")
    assert r.status_code == 404


def test_feedback_requires_ids():
    r = client.post("/api/v1/feedback", json={"clicked": True})
    assert r.status_code == 422


def test_evaluate_missing_artifacts_returns_404():
    r = client.post(
        "/api/v1/evaluate",
        json={"target_hash": "nope", "candidate_hash": "alsono"},
    )
    assert r.status_code == 404


def test_metrics_endpoint():
    r = client.get("/metrics")
    assert r.status_code == 200
    assert "vibesearch_pages" in r.text


def test_admin_debug_unknown_query_404_then_found():
    assert client.get("/api/v1/admin/debug/q_missing").status_code == 404
    qid = client.post(
        "/api/v1/search/text", json={"query": "dashboard", "top_k": 3}
    ).json()["query_id"]
    dbg = client.get(f"/api/v1/admin/debug/{qid}")
    assert dbg.status_code == 200
    body = dbg.json()
    assert body["top_candidates"], "debug panel must list scored candidates"
    assert body["top_candidates"][0]["match_score"] >= 0


def test_collections_roundtrip_restores_state():
    existed = os.path.exists(COLLECTIONS_PATH)
    before = None
    if existed:
        with open(COLLECTIONS_PATH, encoding="utf-8") as fh:
            before = fh.read()
    try:
        listed = client.get("/api/v1/collections")
        assert listed.status_code == 200
        assert isinstance(listed.json()["collections"], list)
        created = client.post(
            "/api/v1/collections", json={"name": "tmp-test-col", "items": []}
        )
        assert created.status_code == 200
        assert created.json()["name"] == "tmp-test-col"
        assert created.json()["id"].startswith("col_")
        names = [c["name"] for c in client.get("/api/v1/collections").json()["collections"]]
        assert "tmp-test-col" in names
    finally:
        if existed:
            with open(COLLECTIONS_PATH, "w", encoding="utf-8") as fh:
                fh.write(before or "[]")
        elif os.path.exists(COLLECTIONS_PATH):
            os.remove(COLLECTIONS_PATH)
        # collections.json must never be committed as a test leftover
        assert not os.path.exists(COLLECTIONS_PATH) or existed
