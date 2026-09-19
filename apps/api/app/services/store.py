"""Demo store: JSON-backed page/component/repo index with in-memory vectors.

Production wiring (Postgres + Qdrant, §40) plugs in behind the same class
methods; DEMO_MODE=true never touches the network. Seed via scripts/seed.py.
"""

from __future__ import annotations

import json
import os
from typing import Any

import numpy as np


def _cosine_matrix(q: np.ndarray, m: np.ndarray) -> np.ndarray:
    qn = q / (np.linalg.norm(q) or 1.0)
    mn = m / (np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9))
    return (mn @ qn).astype(float)


class DemoStore:
    def __init__(self, data_dir: str = "data/demo") -> None:
        self.data_dir = data_dir
        self.pages: list[dict[str, Any]] = []
        self.components: list[dict[str, Any]] = []
        self.repos: list[dict[str, Any]] = []
        self._visual: np.ndarray | None = None
        self._semantic: np.ndarray | None = None
        self._layout: np.ndarray | None = None
        self._component: np.ndarray | None = None
        self._code: np.ndarray | None = None
        self._style: np.ndarray | None = None
        self._text: np.ndarray | None = None
        self.feedback: list[dict[str, Any]] = []
        self.queries: dict[str, dict[str, Any]] = {}
        self.load()

    # -- persistence --------------------------------------------------
    @property
    def _pages_path(self) -> str:
        return os.path.join(self.data_dir, "pages.json")

    def load(self) -> None:
        def _read(name: str) -> list[dict]:
            path = os.path.join(self.data_dir, name)
            if not os.path.exists(path):
                return []
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, list) else []

        self.pages = _read("pages.json")
        self.components = _read("components.json")
        self.repos = _read("repos.json")
        self.feedback = _read("feedback.json")
        queries = _read("queries.json")
        self.queries = {q["query_id"]: q for q in queries if q.get("query_id")}
        self._load_vectors()

    def _load_vectors(self) -> None:
        def _mat(name: str) -> np.ndarray | None:
            path = os.path.join(self.data_dir, f"vectors_{name}.npy")
            if os.path.exists(path):
                try:
                    return np.load(path).astype(float)
                except Exception:
                    return None
            return None

        self._visual = _mat("visual")
        self._semantic = _mat("semantic")
        self._layout = _mat("layout")
        self._component = _mat("component")
        self._code = _mat("code")
        self._style = _mat("style")
        self._text = _mat("text")

    def save(self) -> None:
        os.makedirs(self.data_dir, exist_ok=True)
        # Query log is capped so a long-running demo never grows it unbounded.
        query_rows = [
            {"query_id": qid, **payload} for qid, payload in list(self.queries.items())[-1000:]
        ]
        for name, rows in (
            ("pages.json", self.pages),
            ("components.json", self.components),
            ("repos.json", self.repos),
            ("feedback.json", self.feedback),
            ("queries.json", query_rows),
        ):
            with open(os.path.join(self.data_dir, name), "w", encoding="utf-8") as fh:
                json.dump(rows, fh, indent=1)
        mats = {
            "visual": self._visual,
            "semantic": self._semantic,
            "layout": self._layout,
            "component": self._component,
            "code": self._code,
            "style": self._style,
            "text": self._text,
        }
        for name, mat in mats.items():
            if mat is not None:
                np.save(os.path.join(self.data_dir, f"vectors_{name}.npy"), mat)

    # -- lookups ------------------------------------------------------
    def get_page(self, page_id: str) -> dict | None:
        return next((p for p in self.pages if p.get("id") == page_id), None)

    def page_components(self, page_id: str) -> list[dict]:
        return [c for c in self.components if c.get("page_id") == page_id]

    def record_feedback(self, entry: dict) -> None:
        self.feedback.append(entry)
        self._persist_rows("feedback.json", self.feedback, cap=5000)

    def record_query(self, query_id: str, payload: dict) -> None:
        self.queries[query_id] = payload
        rows = [{"query_id": qid, **p} for qid, p in list(self.queries.items())[-1000:]]
        self._persist_rows("queries.json", rows, cap=1000)

    def _persist_rows(self, filename: str, rows: list[dict], cap: int) -> None:
        """Best-effort disk persistence for the in-memory query/feedback logs.

        The demo store otherwise only writes to disk from scripts/index.py, so
        without this, API feedback would vanish on restart and
        scripts/eval.py could never score real SearchFeedback (§52).
        """
        try:
            os.makedirs(self.data_dir, exist_ok=True)
            with open(os.path.join(self.data_dir, filename), "w", encoding="utf-8") as fh:
                json.dump(rows[-cap:], fh, indent=1)
        except Exception:
            pass

    # -- vector search -------------------------------------------------
    def _channel(self, name: str) -> np.ndarray | None:
        return {
            "visual": self._visual,
            "semantic": self._semantic,
            "layout": self._layout,
            "component": self._component,
            "code": self._code,
            "style": self._style,
            "text": self._text,
        }[name]

    def search_channels(
        self,
        query_vecs: dict[str, list[float]],
        top_k: int = 60,
        filters: dict[str, Any] | None = None,
    ) -> list[dict]:
        """Per-channel cosine → union of top candidates with channel scores."""
        filters = filters or {}
        n = len(self.pages)
        if n == 0:
            return []
        per_channel: dict[str, np.ndarray] = {}
        for ch, qv in query_vecs.items():
            mat = self._channel(ch)
            if mat is None or len(mat) != n or qv is None:
                continue
            try:
                per_channel[ch] = _cosine_matrix(np.asarray(qv, dtype=float), mat)
            except Exception:
                continue
        if not per_channel:
            # No vectors (empty index): fall back to filter-only listing.
            cands = [
                self._passes(p, filters) and {"id": p["id"], "channels": {}} or None
                for p in self.pages
            ]
            return [c for c in cands if c][:top_k]

        # Candidate pool: union of per-channel top 2*top_k.
        pool: set[int] = set()
        width = min(max(top_k * 2, 10), n)
        for scores in per_channel.values():
            pool.update(int(i) for i in np.argsort(scores)[::-1][:width])
        out: list[dict] = []
        for i in sorted(pool):
            page = self.pages[i]
            if not self._passes(page, filters):
                continue
            channels = {ch: round(float(scores[i]), 4) for ch, scores in per_channel.items()}
            out.append({"id": page["id"], "channels": channels, "page": page})
        return out

    @staticmethod
    def _passes(page: dict, filters: dict[str, Any]) -> bool:
        if not filters:
            return True
        mapping = {
            "framework": "framework",
            "css": "css_framework",
            "source": "source",
            "license": "license",
            "style": None,
            "component": None,
            "minStars": None,
            "minSimilarity": None,
        }
        for key, val in filters.items():
            if val is None or val == "":
                continue
            if key == "minStars" and (page.get("stars") or 0) < int(val):
                return False
            if key == "component":
                comps = [c.get("type") for c in page.get("components", [])]
                if str(val) not in comps:
                    return False
            if key == "style":
                styles = ((page.get("analysis") or {}).get("style") or {}).get("visual_style", [])
                if str(val) not in styles:
                    return False
            elif mapping.get(key):
                if str(page.get(mapping[key], "")).lower() != str(val).lower():
                    return False
        return True
