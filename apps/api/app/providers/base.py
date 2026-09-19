"""Provider interfaces (§83-84). Business logic depends on these ABCs only —
vendor SDKs live in adapters, never in services."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class VisionProvider(ABC):
    """Image → structured UI analysis (+ optional raw embedding)."""

    @abstractmethod
    async def analyze(self, image: bytes, hint: str = "") -> dict:
        """Return a UIAnalysis dict (see schemas/ui.py)."""

    async def embed(self, image: bytes) -> list[float]:  # optional override
        raise NotImplementedError


class EmbeddingProvider(ABC):
    dim: int = 384

    @abstractmethod
    def embed_text(self, text: str) -> list[float]: ...

    @abstractmethod
    def embed_image(self, image: bytes) -> list[float]: ...

    def embed_code(self, code: str) -> list[float]:
        return self.embed_text(code)


class RerankingProvider(ABC):
    @abstractmethod
    async def rerank(self, query: dict, candidates: list[dict]) -> list[dict]:
        """Return candidates sorted desc, each with score/breakdown fields."""


class LLMProvider(ABC):
    @abstractmethod
    async def complete_json(self, system: str, user: str) -> dict: ...

    @abstractmethod
    async def complete_code(self, system: str, user: str) -> dict:
        """Return {files: [{path, language, code}], dependencies: [...]}."""


class ObjectStorage(ABC):
    @abstractmethod
    def put(self, key: str, data: bytes, content_type: str) -> str:
        """Store bytes, return a retrievable URL/path."""

    @abstractmethod
    def get(self, key: str) -> bytes: ...


class SearchIndex(ABC):
    @abstractmethod
    def upsert_page(self, page: dict[str, Any], vectors: dict[str, list[float]]) -> None: ...

    @abstractmethod
    def search(
        self,
        vectors: dict[str, list[float]],
        top_k: int,
        filters: dict[str, Any] | None = None,
    ) -> list[tuple[str, float, dict[str, float]]]:
        """Return [(page_id, blended_score, channel_scores)]."""


class JobQueue(ABC):
    @abstractmethod
    async def enqueue(self, name: str, payload: dict[str, Any]) -> str:
        """Return job id."""

    @abstractmethod
    def get(self, job_id: str) -> dict[str, Any] | None: ...
