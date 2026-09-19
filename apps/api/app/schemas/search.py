"""Search request/response contracts (§39)."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from .ui import UIAnalysis


class SearchFilters(BaseModel):
    framework: str | None = None
    css: str | None = None
    component: str | None = None
    style: str | None = None
    license: str | None = None
    minStars: int | None = Field(default=None, ge=0)
    source: str | None = None
    minSimilarity: float | None = Field(default=None, ge=0.0, le=1.0)


class TextSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=20, ge=1, le=100)
    filters: SearchFilters = Field(default_factory=SearchFilters)


class UrlSearchRequest(BaseModel):
    url: str = Field(min_length=8, max_length=2048)
    top_k: int = Field(default=20, ge=1, le=100)
    filters: SearchFilters = Field(default_factory=SearchFilters)


class HybridSearchRequest(BaseModel):
    text: str = Field(default="", max_length=2000)
    top_k: int = Field(default=20, ge=1, le=100)
    filters: SearchFilters = Field(default_factory=SearchFilters)


class ScoreBreakdown(BaseModel):
    match_score: float
    visual_score: float = 0.0
    layout_score: float = 0.0
    component_score: float = 0.0
    semantic_score: float = 0.0
    style_score: float = 0.0
    code_score: float = 0.0
    why: list[str] = Field(default_factory=list)


class SearchResultItem(ScoreBreakdown):
    id: str
    title: str
    source: str = "demo"
    framework: str = "React"
    css: str = "Tailwind"
    preview_url: str | None = None
    repository_url: str | None = None
    license: str = "MIT"
    stars: int = 0


class SearchResponse(BaseModel):
    query_id: str
    mode: Literal["image", "text", "url", "hybrid"]
    analysis: UIAnalysis | dict[str, Any] | None = None
    debug: dict[str, Any] | None = None
    results: list[SearchResultItem]


class FeedbackRequest(BaseModel):
    query_id: str
    candidate_id: str
    clicked: bool = False
    saved: bool = False
    copied: bool = False
    liked: bool | None = None


class CrawlRequest(BaseModel):
    url: str


class GenerateRequest(BaseModel):
    analysis: dict[str, Any] | None = None
    image_hash: str | None = None
    framework: Literal["react", "nextjs"] = "nextjs"
    css: Literal["tailwind"] = "tailwind"


class EvaluateRequest(BaseModel):
    target_hash: str
    candidate_hash: str | None = None
    candidate_url: str | None = None
