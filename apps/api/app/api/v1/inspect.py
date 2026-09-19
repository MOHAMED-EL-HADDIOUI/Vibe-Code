"""Inspect endpoints: pages, components, repos + code viewer data (§21-23)."""

from __future__ import annotations

from fastapi import APIRouter

from ..deps import deps, error

router = APIRouter()

_LANGUAGE_BY_PATH = {
    ".tsx": "tsx",
    ".ts": "ts",
    ".jsx": "jsx",
    ".js": "js",
    ".vue": "vue",
    ".svelte": "svelte",
    ".css": "css",
    ".html": "html",
    ".py": "python",
}


@router.get("/inspect/{page_id}")
async def inspect_page(page_id: str):
    d = deps()
    page = d["store"].get_page(page_id)
    if not page:
        return error("NOT_FOUND", "Unknown page id", 404)
    return {
        "page": page,
        "components": d["store"].page_components(page_id),
        "tabs": ["preview", "code", "structure", "styles", "source"],
    }


@router.get("/component/{component_id}")
async def inspect_component(component_id: str):
    d = deps()
    comp = next((c for c in d["store"].components if c.get("id") == component_id), None)
    if not comp:
        return error("NOT_FOUND", "Unknown component id", 404)
    return {"component": comp, "page": d["store"].get_page(comp.get("page_id", ""))}


@router.get("/repo/{repo_id}")
async def inspect_repo(repo_id: str):
    d = deps()
    repo = next((r for r in d["store"].repos if r.get("id") == repo_id), None)
    if not repo:
        return error("NOT_FOUND", "Unknown repository id", 404)
    files = [
        f for p in d["store"].pages if p.get("repository_id") == repo_id for f in p.get("files", [])
    ]
    return {"repository": repo, "files": files}


@router.get("/code/{page_id}")
async def page_code(page_id: str, component: str | None = None):
    """Relevant component source for a page (§22): structural file matching."""
    d = deps()
    page = d["store"].get_page(page_id)
    if not page:
        return error("NOT_FOUND", "Unknown page id", 404)
    files = list(page.get("files", []))
    if component:
        needle = component.lower().replace("_", "")
        ranked = sorted(
            files,
            key=lambda f: 0 if needle in f.get("path", "").lower().replace("_", "") else 1,
        )
        files = ranked
    out = []
    for f in files[:10]:
        ext = "." + f.get("path", "").split(".")[-1] if "." in f.get("path", "") else ""
        out.append(
            {
                "path": f.get("path"),
                "language": _LANGUAGE_BY_PATH.get(ext, "tsx"),
                "framework": page.get("framework"),
                "code": f.get("code", ""),
                "dependencies": f.get("dependencies", []),
            }
        )
    return {"page_id": page_id, "files": out}
