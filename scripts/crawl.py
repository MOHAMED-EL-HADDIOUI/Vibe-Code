"""Playwright website crawler (§12-14): screenshots × viewports + DOM + CSS.

Respects robots.txt, rate limits, and the SSRF blocklist. Run:
  python scripts/crawl.py --url https://example.com --out data/crawled
Requires: pip install playwright && playwright install chromium
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from urllib import robotparser
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "apps", "api"))

from app.core.security import validate_external_url

VIEWPORTS = {"desktop": (1440, 900), "tablet": (834, 1110), "mobile": (390, 844)}

FRAMEWORK_SIGNALS = {
    "Next.js": ["_next/static", "__NEXT_DATA__"],
    "Nuxt": ["_nuxt", "__NUXT__"],
    "Gatsby": ["gatsby", "___gatsby"],
    "Remix": ["@remix-run"],
    "Angular": ["ng-version", "angular"],
    "Svelte": ["svelte", "__svelte"],
    "Vue": ["__vue__", "vue.runtime"],
    "React": ["react", "__REACT", "react-dom"],
}
CSS_SIGNALS = {
    "Tailwind": ["tailwind", "tw-"],
    "Bootstrap": ["bootstrap"],
    "MUI": ["MuiBox", "mui-"],
    "Chakra": ["chakra-"],
    "shadcn": ["radix-", "shadcn"],
}

DOM_JS = """() => {
  const pick = (el) => {
    const tag = el.tagName.toLowerCase();
    const role = el.getAttribute('role');
    const cls = (el.className && el.className.baseVal !== undefined) ? '' : String(el.className || '');
    const txt = (el.innerText || '').slice(0, 80);
    return { tag, role, cls: cls.slice(0, 120), txt };
  };
  const els = Array.from(document.querySelectorAll('header,nav,main,aside,footer,section,button,a,input,form,table,h1,h2,img')).slice(0, 400);
  const styles = {};
  for (const el of els.slice(0, 60)) {
    const cs = getComputedStyle(el);
    styles[el.tagName] = { display: cs.display, fontSize: cs.fontSize, color: cs.color, background: cs.backgroundColor, borderRadius: cs.borderRadius };
    if (Object.keys(styles).length > 20) break;
  }
  const html = document.documentElement.outerHTML.slice(0, 200000);
  return {
    title: document.title,
    text: document.body ? document.body.innerText.slice(0, 8000) : '',
    nodes: els.map(pick),
    styles,
    html_len: html.length,
    links: Array.from(document.querySelectorAll('a[href]')).map(a => a.href).slice(0, 100),
  };
}"""


def robots_allowed(url: str, user_agent: str = "VibeSearchBot") -> bool:
    try:
        parsed = urlparse(url)
        rp = robotparser.RobotFileParser()
        rp.set_url(f"{parsed.scheme}://{parsed.netloc}/robots.txt")
        rp.read()
        return rp.can_fetch(user_agent, url)
    except Exception:
        return True  # fail-open on robots fetch errors (still rate-limited)


def detect(html: str, signals: dict[str, list[str]]) -> str:
    for name, markers in signals.items():
        if any(m in html for m in markers):
            return name
    return "Unknown"


def semanticize(nodes: list[dict]) -> dict:
    """Collapse raw nodes into a semantic UI tree (§13)."""
    tag_map = {
        "header": "navbar",
        "nav": "navigation",
        "aside": "sidebar",
        "footer": "footer",
        "form": "form",
        "table": "data_table",
        "button": "button",
        "input": "input",
        "h1": "heading",
        "h2": "heading",
    }
    children: dict[str, int] = {}
    for n in nodes:
        key = tag_map.get(n.get("tag", ""), n.get("tag", "unknown"))
        if n.get("role") in ("button", "dialog", "tab", "navigation"):
            key = {"button": "button", "dialog": "modal", "tab": "tabs"}.get(n["role"], key)
        children[key] = children.get(key, 0) + 1
    return {"node": "page", "children": [{"node": k, "count": v} for k, v in children.items()]}


def crawl_url(url: str, out_dir: str, delay_s: float = 1.0) -> dict:
    from playwright.sync_api import sync_playwright

    validate_external_url(url)
    if not robots_allowed(url):
        return {"url": url, "status": "blocked_by_robots"}
    os.makedirs(out_dir, exist_ok=True)
    slug = hashlib.sha256(url.encode()).hexdigest()[:12]
    page_dir = os.path.join(out_dir, slug)
    os.makedirs(page_dir, exist_ok=True)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage"])
        ctx = browser.new_context(ignore_https_errors=False)
        page = ctx.new_page()
        page.set_default_timeout(30000)
        page.goto(url, wait_until="networkidle")
        time.sleep(delay_s)
        shots: dict[str, str] = {}
        for name, (w, h) in VIEWPORTS.items():
            page.set_viewport_size({"width": w, "height": h})
            time.sleep(0.4)
            path = os.path.join(page_dir, f"{name}.png")
            page.screenshot(path=path, full_page=False)
            shots[name] = path
        dom = page.evaluate(DOM_JS)
        html = page.content()
        browser.close()

    result = {
        "url": url,
        "title": dom.get("title", ""),
        "framework": detect(html, FRAMEWORK_SIGNALS),
        "css_framework": detect(html, CSS_SIGNALS),
        "screenshots": shots,
        "dom_snapshot": semanticize(dom.get("nodes", [])),
        "visible_text": dom.get("text", "")[:4000],
        "components": [c["node"] for c in semanticize(dom.get("nodes", [])).get("children", [])],
        "links": dom.get("links", []),
    }
    with open(os.path.join(page_dir, "page.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
    return {
        "url": url,
        "status": "ok",
        "dir": page_dir,
        "framework": result["framework"],
        "title": result["title"],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Crawl pages into data/crawled")
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "crawled"))
    ap.add_argument("--seeds", default="", help="File with one URL per line")
    args = ap.parse_args()

    urls = [args.url]
    if args.seeds:
        with open(args.seeds, encoding="utf-8") as fh:
            urls += [line.strip() for line in fh if line.strip().startswith("http")]
    for u in urls:
        try:
            print(json.dumps(crawl_url(u, args.out)))
        except Exception as exc:
            print(json.dumps({"url": u, "status": "failed", "error": str(exc)[:300]}))


if __name__ == "__main__":
    main()
