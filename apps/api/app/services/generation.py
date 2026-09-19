"""Code reconstruction (§24, §26-27): analysis → React/Next.js + Tailwind files.

Template-based offline generator (no VLM required). Produces real multi-file
output {files, dependencies} and improves iteratively when visual-eval reports
a low score. A VLM-backed generator can replace `generate_files` behind the
same contract.
"""

from __future__ import annotations

from typing import Any

TAILWIND_DEPS = {"next": "^14.2.0", "react": "^18.3.0", "tailwindcss": "^3.4.0"}


def _component_block(ctype: str, theme: str) -> str:
    dark = theme == "dark"
    card = "bg-zinc-900 border-zinc-800" if dark else "bg-white border-zinc-200"
    mapping = {
        "navbar": f'<nav className="flex items-center justify-between px-6 h-14 border-b {card}">\n      <span className="font-semibold">Logo</span>\n      <div className="flex gap-4 text-sm opacity-80"><span>Docs</span><span>Pricing</span><span>GitHub</span></div>\n    </nav>',
        "sidebar": f"<aside className=\"w-60 border-r p-4 space-y-2 {card}\">\n      {{['Overview','Analytics','Components','Settings'].map(i => <div key={{i}} className=\"rounded-md px-3 py-2 text-sm hover:bg-black/5 dark:hover:bg-white/5\">{{i}}</div>)}}\n    </aside>",
        "hero": '<section className="px-6 py-20 text-center">\n      <h1 className="text-5xl font-bold tracking-tight">Find the interface you&apos;re looking for</h1>\n      <p className="mt-4 opacity-70">Search the web by screenshot, vibe, component, or code.</p>\n      <div className="mt-8 flex justify-center gap-3">\n        <button className="rounded-lg bg-violet-600 px-5 py-2.5 text-white">Upload screenshot</button>\n        <button className="rounded-lg border px-5 py-2.5">Paste URL</button>\n      </div>\n    </section>',
        "metric_cards": f"<div className=\"grid grid-cols-4 gap-4\">{{['MRR','Active users','Churn','NPS'].map(m => <div key={{m}} className=\"rounded-xl border p-4 {card}\"><div className=\"text-xs opacity-60\">{{m}}</div><div className=\"text-2xl font-semibold\">—</div></div>)}}</div>",
        "chart": f'<div className="rounded-xl border p-4 h-64 {card}"><div className="text-xs opacity-60 mb-2">Revenue</div><div className="h-48 flex items-end gap-1">{{[40,65,52,80,72,95,88].map((v,i) => <div key={{i}} className="flex-1 rounded bg-violet-500/70" style={{{{height:`${{v}}%`}}}} />)}}</div></div>',
        "pricing_card": f'<div className="rounded-2xl border p-6 {card}"><h3 className="font-semibold">Pro</h3><p className="text-3xl font-bold mt-2">$24<span className="text-sm font-normal opacity-60">/mo</span></p><ul className="mt-4 space-y-2 text-sm opacity-80"><li>Unlimited searches</li><li>Private collections</li><li>API access</li></ul><button className="mt-6 w-full rounded-lg bg-violet-600 py-2 text-white">Get started</button></div>',
        "table": '<table className="w-full text-sm"><thead><tr className="text-left opacity-60"><th className="p-2">Name</th><th className="p-2">Status</th><th className="p-2">Updated</th></tr></thead><tbody>{[\'Alpha\',\'Beta\',\'Gamma\'].map(r => <tr key={r} className="border-t border-black/5 dark:border-white/10"><td className="p-2">{r}</td><td className="p-2">Active</td><td className="p-2">2h ago</td></tr>)}</tbody></table>',
        "login": f'<form className="mx-auto max-w-sm rounded-2xl border p-6 space-y-3 {card}"><h2 className="text-xl font-semibold">Sign in</h2><input placeholder="Email" className="w-full rounded-lg border bg-transparent px-3 py-2" /><input type="password" placeholder="Password" className="w-full rounded-lg border bg-transparent px-3 py-2" /><button className="w-full rounded-lg bg-violet-600 py-2 text-white">Continue</button></form>',
    }
    return mapping.get(
        ctype,
        f'<div className="rounded-xl border p-4 {card}"><span className="text-sm opacity-70">{ctype}</span></div>',
    )


def generate_files(analysis: dict, framework: str = "nextjs") -> dict[str, Any]:
    comps = [c.get("type", "card") for c in (analysis.get("components") or [])][:8] or [
        "hero",
        "card",
        "button",
    ]
    theme = (analysis.get("style") or {}).get("theme", "dark")
    blocks = "\n    ".join(_component_block(c, theme) for c in comps)
    has_sidebar = (analysis.get("layout") or {}).get("sidebar", False)
    shell = (
        f'<div className="min-h-screen {"bg-zinc-950 text-zinc-100" if theme == "dark" else "bg-zinc-50 text-zinc-900"}">\n'
        f"    {blocks}\n  </div>"
    )
    if has_sidebar:
        shell = (
            f'<div className="min-h-screen flex {"bg-zinc-950 text-zinc-100" if theme == "dark" else "bg-zinc-50 text-zinc-900"}">\n'
            f"    {_component_block('sidebar', theme)}\n"
            f'    <main className="flex-1 p-6 space-y-6">\n    {blocks}\n    </main>\n  </div>'
        )
    page = f"export default function ReconstructedPage() {{\n  return (\n{shell}\n  );\n}}\n"
    if framework == "react":
        files = [{"path": "src/ReconstructedPage.tsx", "language": "tsx", "code": page}]
    else:
        files = [{"path": "app/reconstructed/page.tsx", "language": "tsx", "code": page}]
    files.append(
        {
            "path": "tokens.json",
            "language": "json",
            "code": __import__("json").dumps(
                {
                    "colors": analysis.get("colors", []),
                    "radius": (analysis.get("style") or {}).get("border_radius"),
                    "density": (analysis.get("spacing") or {}).get("density"),
                },
                indent=2,
            ),
        }
    )
    deps = dict(TAILWIND_DEPS)
    if framework == "nextjs":
        deps["next"] = "^14.2.0"
    return {
        "files": files,
        "dependencies": deps,
        "notice": "Generated reconstruction based on visual analysis. Verify source licenses before reusing third-party implementations.",
    }
