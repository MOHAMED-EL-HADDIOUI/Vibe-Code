#!/usr/bin/env python3
"""VibeSearch CLI (§67): search / inspect / generate from the terminal.

vibesearch search screenshot.png [--text "…but with tailwind"]
vibesearch search "dark futuristic dashboard"
vibesearch inspect https://example.com
vibesearch generate screenshot.png --framework nextjs
"""

from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "apps", "api"))

from app.providers.mock import MockEmbeddingProvider, MockVisionProvider
from app.services.fingerprint import fingerprint_from_analysis
from app.services.generation import generate_files
from app.services.retrieval import (
    build_query_vectors,
    candidate_to_result,
    retrieve,
)
from app.services.store import DemoStore

WEIGHTS = {
    "visual": 0.35,
    "layout": 0.20,
    "component": 0.15,
    "semantic": 0.10,
    "style": 0.08,
    "code": 0.07,
    "metadata": 0.05,
}


def _print_results(cands: list[dict], top: int = 10) -> None:
    for i, c in enumerate(cands[:top], 1):
        r = candidate_to_result(c)
        print(
            f"{i:2d}. [{r['match_score']:.2f}] {r['title']} — "
            f"{r['framework']} · {r['css']} · {r['license']} · ⭐{r['stars']} ({r['id']})"
        )


def cmd_search(args: argparse.Namespace) -> None:
    import asyncio

    store = DemoStore(os.path.join(ROOT, "data", "demo"))
    embed, vision = MockEmbeddingProvider(), MockVisionProvider()
    target = args.target
    if os.path.isfile(target):
        with open(target, "rb") as fh:
            raw = fh.read()
        analysis = asyncio.run(vision.analyze(raw, hint=args.text or ""))
        vecs = build_query_vectors(embed, text=args.text or "", image=raw, analysis=analysis)
        text = args.text or target
    else:
        analysis = asyncio.run(vision.analyze(b"", hint=target))
        vecs = build_query_vectors(embed, text=target, analysis=analysis)
        text = target
    cands, _ = retrieve(
        store,
        embed,
        query_vecs=vecs,
        query_text=text,
        query_fp=fingerprint_from_analysis(analysis),
        weights=WEIGHTS,
        top_k=args.top,
    )
    _print_results(cands, args.top)


def cmd_inspect(args: argparse.Namespace) -> None:
    from app.core.security import validate_external_url

    try:
        url = validate_external_url(args.target)
    except ValueError as exc:
        print(f"invalid URL: {exc}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps({"url": url, "hint": "run scripts/crawl.py to capture + index this page"}))


def cmd_generate(args: argparse.Namespace) -> None:
    import asyncio

    with open(args.target, "rb") as fh:
        raw = fh.read()
    analysis = asyncio.run(MockVisionProvider().analyze(raw))
    result = generate_files(analysis, args.framework)
    out = os.path.join(ROOT, "data", "artifacts", "generated")
    os.makedirs(out, exist_ok=True)
    for f in result["files"]:
        path = os.path.join(out, f["path"].replace("/", "_"))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(f["code"])
        print(f"wrote {path}")


def main() -> None:
    ap = argparse.ArgumentParser(prog="vibesearch", description="Search the web by interface")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("target", help="screenshot path or text query")
    s.add_argument("--text", default="", help="vibe refinement for image search")
    s.add_argument("--top", type=int, default=10)
    s.set_defaults(fn=cmd_search)
    i = sub.add_parser("inspect")
    i.add_argument("target")
    i.set_defaults(fn=cmd_inspect)
    g = sub.add_parser("generate")
    g.add_argument("target", help="screenshot path")
    g.add_argument("--framework", default="nextjs", choices=["nextjs", "react"])
    g.set_defaults(fn=cmd_generate)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
