"""Demo dataset generator (§72-73): ~120 pages, ~400 components, ~60 repos.

Deterministic (seeded RNG) so `pnpm seed` is reproducible. No external calls:
mock embeddings via token-hash vectors. Writes:
  data/demo/{pages,components,repos}.json + vectors_{visual,semantic,layout,
  component,code,style,text}.npy
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "apps", "api"))

from app.providers.mock import text_to_vec
from app.services.fingerprint import fingerprint_from_analysis

rng = random.Random(42)

PAGE_ARCHETYPES = [
    # (page_type, title_tpl, components, styles, framework, css)
    (
        "dashboard",
        "{} Analytics Dashboard",
        ["sidebar", "navbar", "metric_cards", "chart", "table"],
        ["minimal", "saas", "dark"],
        "Next.js",
        "Tailwind",
    ),
    (
        "dashboard",
        "{} Fintech Overview",
        ["sidebar", "navbar", "metric_cards", "chart"],
        ["fintech", "dark", "premium"],
        "React",
        "Tailwind",
    ),
    (
        "dashboard",
        "{} DevOps Console",
        ["sidebar", "navigation", "table", "stat", "tabs"],
        ["technical", "dark", "minimal"],
        "Next.js",
        "shadcn",
    ),
    (
        "landing_page",
        "{} AI Landing",
        ["navbar", "hero", "feature_grid", "pricing_card", "footer"],
        ["minimal", "premium", "saas"],
        "Next.js",
        "Tailwind",
    ),
    (
        "landing_page",
        "{} Futuristic SaaS Hero",
        ["navbar", "hero", "feature_card", "cta", "footer"],
        ["futuristic", "dark", "experimental"],
        "React",
        "Tailwind",
    ),
    (
        "landing_page",
        "{} Minimal Studio Site",
        ["navbar", "hero", "image", "footer"],
        ["minimal", "editorial", "light"],
        "HTML",
        "CSS",
    ),
    (
        "landing_page",
        "{} Cyberpunk Drop",
        ["navbar", "hero", "card", "footer"],
        ["cyberpunk", "dark", "maximalist"],
        "React",
        "CSS",
    ),
    (
        "pricing",
        "{} Pricing Table",
        ["navbar", "pricing_card", "feature_grid", "footer"],
        ["minimal", "saas", "light"],
        "Next.js",
        "Tailwind",
    ),
    (
        "docs",
        "{} Developer Docs",
        ["sidebar", "search", "breadcrumb", "tabs"],
        ["minimal", "technical", "light"],
        "Next.js",
        "shadcn",
    ),
    (
        "auth",
        "{} Login Flow",
        ["login", "form", "button"],
        ["minimal", "premium", "dark"],
        "React",
        "Tailwind",
    ),
    (
        "ecommerce",
        "{} Storefront Grid",
        ["navbar", "search", "card", "pagination", "footer"],
        ["consumer", "light", "modern"],
        "Vue",
        "Tailwind",
    ),
    (
        "admin",
        "{} Settings Console",
        ["sidebar", "form", "tabs", "button"],
        ["enterprise", "light", "minimal"],
        "React",
        "MUI",
    ),
    (
        "feed",
        "{} Timeline Feed",
        ["navbar", "timeline", "card", "avatar"],
        ["consumer", "light", "mobile-first"],
        "React",
        "Tailwind",
    ),
    (
        "profile",
        "{} Profile Page",
        ["navbar", "profile", "avatar", "tabs", "badge"],
        ["minimal", "light", "consumer"],
        "Svelte",
        "Tailwind",
    ),
]

BRANDS = [
    "Linear-like",
    "Arc-inspired",
    "Vercel-style",
    "Raycast-grade",
    "Notion-esque",
    "Stripe-grade",
    "Obsidian-dark",
    "Supabase-green",
    "Vite-fast",
    "Calm",
    "Nebula",
    "Pulseboard",
    "Craftkit",
    "Northwind",
    "Lumen",
    "Hexlab",
]

LICENSES = ["MIT", "Apache-2.0", "GPL-3.0", "BSD-3-Clause", "Unknown"]

CODE_TEMPLATES = {
    "pricing_card": (
        "components/PricingCard.tsx",
        'export function PricingCard() {\n  return (\n    <div className="rounded-2xl border p-6">\n      <h3 className="font-semibold">Pro</h3>\n      <p className="text-3xl font-bold mt-2">$24/mo</p>\n      <button className="mt-6 w-full rounded-lg bg-violet-600 py-2 text-white">Get started</button>\n    </div>\n  );\n}\n',
    ),
    "sidebar": (
        "components/Sidebar.tsx",
        "export function Sidebar() {\n  const items = ['Overview','Analytics','Components','Settings'];\n  return (\n    <aside className=\"w-60 border-r p-4 space-y-1\">\n      {items.map(i => <div key={i} className=\"rounded-md px-3 py-2 text-sm\">{i}</div>)}\n    </aside>\n  );\n}\n",
    ),
    "navbar": (
        "components/Navbar.tsx",
        'export function Navbar() {\n  return (\n    <nav className="flex h-14 items-center justify-between border-b px-6">\n      <span className="font-semibold">Acme</span>\n      <div className="flex gap-4 text-sm"><span>Docs</span><span>Pricing</span></div>\n    </nav>\n  );\n}\n',
    ),
    "chart": (
        "components/RevenueChart.tsx",
        'export function RevenueChart({ data }: { data: number[] }) {\n  return (\n    <div className="rounded-xl border p-4">\n      <div className="flex h-48 items-end gap-1">\n        {data.map((v, i) => <div key={i} className="flex-1 rounded bg-violet-500/70" style={{ height: `${v}%` }} />)}\n      </div>\n    </div>\n  );\n}\n',
    ),
}


def _hex(rng: random.Random) -> str:
    r, g, b = (rng.randrange(256), rng.randrange(256), rng.randrange(256))
    return f"#{r:02X}{g:02X}{b:02X}"


def build_dataset(n_pages: int = 120) -> tuple[list, list, list]:
    pages, components, repos = [], [], []
    for i in range(60):
        owner = BRANDS[i % len(BRANDS)].lower().replace(" ", "-")
        repos.append(
            {
                "id": f"repo_{i:03d}",
                "owner": owner,
                "name": f"ui-kit-{i:02d}",
                "stars": int(rng.paretovariate(1.6) * 120),
                "forks": rng.randrange(0, 300),
                "license": rng.choice(LICENSES[:3] + ["MIT"] * 3),
                "language": "TypeScript",
                "framework": rng.choice(["React", "Next.js", "Vue", "Svelte"]),
                "url": f"https://github.com/{owner}/ui-kit-{i:02d}",
            }
        )
    comp_counter = 0
    for i in range(n_pages):
        arch = PAGE_ARCHETYPES[i % len(PAGE_ARCHETYPES)]
        page_type, title_tpl, comp_types, styles, fw, css = arch
        brand = BRANDS[(i * 7) % len(BRANDS)]
        title = title_tpl.format(brand)
        theme = (
            "dark" if ("dark" in styles or (page_type == "dashboard" and i % 3 != 2)) else "light"
        )
        if page_type == "docs" and i % 2:
            theme = "light"
        analysis = {
            "page_type": page_type,
            "layout": {
                "structure": (
                    "sidebar + header + content"
                    if "sidebar" in comp_types
                    else "header + content + footer"
                ),
                "columns": 2 if "sidebar" in comp_types else 1,
                "sidebar": "sidebar" in comp_types,
                "header": True,
                "footer": "footer" in comp_types,
                "responsive": "unknown",
            },
            "components": [
                {"type": c, "confidence": round(rng.uniform(0.8, 0.99), 2)} for c in comp_types
            ],
            "style": {
                "theme": theme,
                "visual_style": styles,
                "border_radius": rng.choice(["small", "medium", "large"]),
                "shadow": "subtle",
                "glassmorphism": "glassmorphism" in styles or "glass" in styles,
            },
            "colors": [_hex(rng) for _ in range(4)],
            "typography": {
                "heading_weight": 700,
                "body_weight": 400,
                "density": rng.choice(["compact", "comfortable"]),
            },
            "spacing": {"density": rng.choice(["compact", "medium", "comfortable"])},
        }
        repo = repos[i % len(repos)]
        page_id = f"ui_{i:04d}"
        tags = list({page_type, theme, fw.lower().replace(".", ""), css.lower(), *styles})
        files = []
        for c in comp_types[:3]:
            if c in CODE_TEMPLATES:
                path, code = CODE_TEMPLATES[c]
                files.append({"path": path, "code": code, "dependencies": ["react", "tailwindcss"]})
        pages.append(
            {
                "id": page_id,
                "source": "github" if i % 4 else "demo",
                "url": f"https://example.com/{page_type}/{page_id}",
                "title": title,
                "description": f"{title} — {', '.join(styles)} {page_type} built with {fw} + {css}.",
                "framework": fw,
                "css_framework": css,
                "license": repo["license"],
                "repository_id": repo["id"],
                "repository_url": repo["url"],
                "stars": repo["stars"] + rng.randrange(0, 50),
                "screenshot_url": None,
                "mobile_screenshot_url": None,
                "dom_hash": hashlib.sha256(page_id.encode()).hexdigest(),
                "analysis": analysis,
                "fingerprint": fingerprint_from_analysis(analysis),
                "tags": tags,
                "files": files,
                "preview_url": None,
            }
        )
        for c in comp_types:
            comp_counter += 1
            components.append(
                {
                    "id": f"cmp_{comp_counter:05d}",
                    "page_id": page_id,
                    "component_type": c,
                    "bbox": [0, 0, 400, 200],
                    "screenshot_url": None,
                    "dom_selector": f"[data-cmp='{c}']",
                    "semantic_description": f"{c} from {title}",
                    "style_tokens": {"theme": theme, "styles": styles},
                }
            )
    return pages, components, repos


TEXT_CHANNELS = ["visual", "semantic", "layout", "component", "code", "style", "text"]


def _page_channel_text(page: dict, channel: str) -> str:
    a = page["analysis"]
    comps = " ".join(c["type"] for c in a["components"])
    styles = " ".join(a["style"]["visual_style"])
    base = f"{page['title']} {page['description']} {' '.join(page['tags'])}"
    return {
        "visual": f"visual {base} {a['style']['theme']}",
        "semantic": f"semantic {page['description']}",
        "layout": f"layout {a['layout']['structure']} {a['page_type']}",
        "component": f"components {comps}",
        "code": f"code {page['framework']} {page['css_framework']} {comps}",
        "style": f"style {styles} {a['style']['theme']}",
        "text": base,
    }[channel]


def build_vectors(pages: list) -> dict[str, np.ndarray]:
    mats: dict[str, np.ndarray] = {}
    for ch in TEXT_CHANNELS:
        mats[ch] = np.asarray([text_to_vec(_page_channel_text(p, ch)) for p in pages], dtype=float)
    return mats


def main() -> None:
    ap = argparse.ArgumentParser(description="Seed the VibeSearch demo index")
    ap.add_argument("--pages", type=int, default=120)
    ap.add_argument("--data-dir", default=os.path.join(ROOT, "data", "demo"))
    args = ap.parse_args()

    pages, components, repos = build_dataset(args.pages)
    os.makedirs(args.data_dir, exist_ok=True)
    for name, rows in (
        ("pages.json", pages),
        ("components.json", components),
        ("repos.json", repos),
    ):
        with open(os.path.join(args.data_dir, name), "w", encoding="utf-8") as fh:
            json.dump(rows, fh, indent=1)
    for ch, mat in build_vectors(pages).items():
        np.save(os.path.join(args.data_dir, f"vectors_{ch}.npy"), mat)
    print(
        f"seeded {len(pages)} pages, {len(components)} components, {len(repos)} repos → {args.data_dir}"
    )


if __name__ == "__main__":
    main()
