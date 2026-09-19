"""GitHub indexer (§11): repos → component files + license + framework signals.

Uses the public GitHub API (GITHUB_TOKEN raises the rate limit). Only public
repos; records SPDX license; never stores more than 200 KB per file.
  python scripts/index_github.py --repo owner/name
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.github.com"

COMPONENT_EXTS = (".tsx", ".jsx", ".vue", ".svelte")
MAX_FILE_BYTES = 200_000


def _get(path: str, token: str) -> dict | list:
    req = urllib.request.Request(
        API + path,
        headers={
            "Accept": "application/vnd.github+json",
            **({"Authorization": f"Bearer {token}"} if token else {}),
            "User-Agent": "VibeSearchIndexer/0.1",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def index_repo(slug: str, token: str) -> dict:
    owner, name = slug.split("/", 1)
    meta = _get(f"/repos/{owner}/{name}", token)
    assert isinstance(meta, dict)
    tree = _get(f"/repos/{owner}/{name}/git/trees/HEAD?recursive=1", token)
    paths = [
        t["path"]
        for t in tree.get("tree", [])  # type: ignore[union-attr]
        if t.get("type") == "blob" and t.get("path", "").endswith(COMPONENT_EXTS)
    ]
    # Prioritize real UI implementation dirs (§11).
    prio = [p for p in paths if p.startswith(("components/", "src/components/", "app/", "pages/"))]
    chosen = (prio + [p for p in paths if p not in prio])[:25]
    files = []
    for path in chosen:
        try:
            blob = _get(f"/repos/{owner}/{name}/contents/{path}", token)
            assert isinstance(blob, dict)
            code = base64.b64decode(blob.get("content", "")).decode("utf-8", "ignore")
            files.append({"path": path, "code": code[:MAX_FILE_BYTES]})
        except Exception as exc:
            files.append({"path": path, "error": str(exc)[:200]})
    license_id = (meta.get("license") or {}).get("spdx_id") or "Unknown"
    return {
        "id": f"gh_{owner}_{name}".lower().replace("-", "_"),
        "owner": owner,
        "name": name,
        "stars": meta.get("stargazers_count", 0),
        "forks": meta.get("forks_count", 0),
        "license": license_id,
        "language": meta.get("language"),
        "url": meta.get("html_url"),
        "framework": "Next.js" if any(p.startswith("app/") for p in paths) else "React",
        "files": files,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="owner/name")
    ap.add_argument("--token", default=os.environ.get("GITHUB_TOKEN", ""))
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "github"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    result = index_repo(args.repo, args.token)
    out = os.path.join(args.out, result["id"] + ".json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
    print(json.dumps({"status": "ok", "out": out, "files": len(result["files"])}))


if __name__ == "__main__":
    main()
