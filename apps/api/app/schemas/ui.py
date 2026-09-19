"""Pydantic contracts — single source of truth for the REST API (§38-39, §43).
The OpenAPI schema is generated from these; the TS client mirrors them."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


# -- UI analysis (§7) -------------------------------------------------
class LayoutInfo(BaseModel):
    structure: str = "header + content"
    columns: int = 1
    sidebar: bool = False
    header: bool = True
    footer: bool = False
    responsive: str = "unknown"


class ComponentDetection(BaseModel):
    type: str
    confidence: float = Field(ge=0.0, le=1.0, default=0.8)
    count: int | None = None
    bbox: list[float] | None = None


class StyleInfo(BaseModel):
    theme: Literal["dark", "light", "unknown"] = "unknown"
    visual_style: list[str] = Field(default_factory=list)
    border_radius: str = "medium"
    shadow: str = "subtle"
    glassmorphism: bool = False


class TypographyInfo(BaseModel):
    heading_weight: int = 700
    body_weight: int = 400
    density: str = "compact"


class SpacingInfo(BaseModel):
    density: str = "medium"


class UIAnalysis(BaseModel):
    page_type: str = "unknown"
    layout: LayoutInfo = Field(default_factory=LayoutInfo)
    components: list[ComponentDetection] = Field(default_factory=list)
    style: StyleInfo = Field(default_factory=StyleInfo)
    colors: list[str] = Field(default_factory=list)
    typography: TypographyInfo = Field(default_factory=TypographyInfo)
    spacing: SpacingInfo = Field(default_factory=SpacingInfo)


class Fingerprint(BaseModel):
    page_type: str = "unknown"
    layout: str = ""
    density: str = "medium"
    theme: str = "unknown"
    radius: str = "medium"
    typography: str = "sans"
    visual_style: list[str] = Field(default_factory=list)
    components: list[str] = Field(default_factory=list)
