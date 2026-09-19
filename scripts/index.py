"""Index pipeline: crawled pages + github repos → demo store vectors.

  python scripts/index.py --crawled data/crawled --github data/github
Merges new documents into data/demo (dedup by URL + dom_hash, §60).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "apps", "api"))

from app.services.fingerprint import fingerprint_from_analysis
from app.services.store import DemoStore

sys.path.insert(0, os.path.join(ROOT, "scripts"))
from seed import build_vectors


def _load_json_dir(d: str) -> list[dict]:
    out = []
    if not os.path.isdir(d):
        return out
    for root, _, files in os.walk(d):
        for f in files:
            if f.endswith(".json"):
                try:
                    with open(os.path.join(root, f), encoding="utf-8") as fh:
                        out.append(json.load(fh))
                except Exception:
                    continue
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--crawled", default=os.path.join(ROOT, "data", "crawled"))
    ap.add_argument("--github", default=os.path.join(ROOT, "data", "github"))
    ap.add_argument("--data-dir", default=os.path.join(ROOT, "data", "demo"))
    args = ap.parse_args()

    store = DemoStore(args.data_dir)
    seen_urls = {p.get("url") for p in store.pages}
    seen_dom = {p.get("dom_hash") for p in store.pages}
    added = 0
    for doc in _load_json_dir(args.crawled):
        url = doc.get("url", "")
        dom_hash = hashlib.sha256(
            json.dumps(doc.get("dom_snapshot", {}), sort_keys=True).encode()
        ).hexdigest()
        if url in seen_urls or dom_hash in seen_dom:  # §60 dedup
            continue
        analysis = {
            "page_type": "unknown",
            "layout": {
                "structure": "header + content",
                "columns": 1,
                "sidebar": "sidebar" in doc.get("components", []),
                "header": True,
                "footer": "footer" in doc.get("components", []),
                "responsive": "unknown",
            },
            "components": [{"type": c, "confidence": 0.8} for c in doc.get("components", [])[:10]],
            "style": {
                "theme": "unknown",
                "visual_style": [],
                "border_radius": "medium",
                "shadow": "subtle",
                "glassmorphism": False,
            },
            "colors": [],
            "typography": {"heading_weight": 700, "body_weight": 400, "density": "compact"},
            "spacing": {"density": "medium"},
        }
        page_id = f"ui_crawl_{hashlib.sha256(url.encode()).hexdigest()[:8]}"
        store.pages.append(
            {
                "id": page_id,
                "source": "website",
                "url": url,
                "title": doc.get("title") or url,
                "description": (doc.get("visible_text") or "")[:300],
                "framework": doc.get("framework", "Unknown"),
                "css_framework": doc.get("css_framework", "Unknown"),
                "license": "Unknown",
                "screenshot_url": None,
                "dom_hash": dom_hash,
                "analysis": analysis,
                "fingerprint": fingerprint_from_analysis(analysis),
                "tags": [],
                "files": [],
                "stars": 0,
            }
        )
        seen_urls.add(url)
        seen_dom.add(dom_hash)
        added += 1
    if added:
        mats = build_vectors(store.pages)
        store._visual, store._semantic, store._layout = (
            mats["visual"],
            mats["semantic"],
            mats["layout"],
        )
        store._component, store._code, store._style, store._text = (
            mats["component"],
            mats["code"],
            mats["style"],
            mats["text"],
        )
        store.save()
    print(json.dumps({"status": "ok", "added": added, "total": len(store.pages)}))


if __name__ == "__main__":
    main()
