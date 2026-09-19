"""Database models (§47-49). SQLAlchemy 2.0 declarative models with indexes;
demo mode persists to JSON via DemoStore instead — same field names."""

from __future__ import annotations

try:
    from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text, func
    from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

    class Base(DeclarativeBase):
        pass

    class UIPage(Base):
        __tablename__ = "ui_pages"
        id: Mapped[str] = mapped_column(String(64), primary_key=True)
        source: Mapped[str] = mapped_column(String(32), index=True)
        url: Mapped[str | None] = mapped_column(Text)
        title: Mapped[str] = mapped_column(String(256), index=True)
        description: Mapped[str | None] = mapped_column(Text)
        framework: Mapped[str | None] = mapped_column(String(32), index=True)
        css_framework: Mapped[str | None] = mapped_column(String(32), index=True)
        license: Mapped[str | None] = mapped_column(String(32))
        repository_id: Mapped[str | None] = mapped_column(String(64), index=True)
        screenshot_url: Mapped[str | None] = mapped_column(Text)
        mobile_screenshot_url: Mapped[str | None] = mapped_column(Text)
        dom_hash: Mapped[str | None] = mapped_column(String(64), index=True)
        visual_fingerprint: Mapped[str | None] = mapped_column(String(64), index=True)
        style_fingerprint: Mapped[dict | None] = mapped_column(JSON)
        layout_fingerprint: Mapped[str | None] = mapped_column(String(128), index=True)
        analysis: Mapped[dict | None] = mapped_column(JSON)
        created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())
        updated_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())

    class UIComponent(Base):
        __tablename__ = "ui_components"
        id: Mapped[str] = mapped_column(String(64), primary_key=True)
        page_id: Mapped[str] = mapped_column(ForeignKey("ui_pages.id"), index=True)
        component_type: Mapped[str] = mapped_column(String(64), index=True)
        bbox: Mapped[list | None] = mapped_column(JSON)
        screenshot_url: Mapped[str | None] = mapped_column(Text)
        dom_selector: Mapped[str | None] = mapped_column(Text)
        semantic_description: Mapped[str | None] = mapped_column(Text)
        style_tokens: Mapped[dict | None] = mapped_column(JSON)

    class Repository(Base):
        __tablename__ = "repositories"
        id: Mapped[str] = mapped_column(String(64), primary_key=True)
        owner: Mapped[str] = mapped_column(String(128), index=True)
        name: Mapped[str] = mapped_column(String(128), index=True)
        stars: Mapped[int] = mapped_column(Integer, default=0, index=True)
        forks: Mapped[int] = mapped_column(Integer, default=0)
        license: Mapped[str | None] = mapped_column(String(32))
        language: Mapped[str | None] = mapped_column(String(32))
        framework: Mapped[str | None] = mapped_column(String(32))
        url: Mapped[str] = mapped_column(Text)

    class SearchQuery(Base):
        __tablename__ = "search_queries"
        id: Mapped[str] = mapped_column(String(64), primary_key=True)
        mode: Mapped[str] = mapped_column(String(16), index=True)
        query_text: Mapped[str | None] = mapped_column(Text)
        image_hash: Mapped[str | None] = mapped_column(String(64), index=True)
        latency_ms: Mapped[float | None] = mapped_column(Float)

    class SearchFeedback(Base):
        __tablename__ = "search_feedback"
        id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
        query_id: Mapped[str] = mapped_column(String(64), index=True)
        candidate_id: Mapped[str] = mapped_column(String(64), index=True)
        clicked: Mapped[bool] = mapped_column(default=False)
        saved: Mapped[bool] = mapped_column(default=False)
        copied: Mapped[bool] = mapped_column(default=False)
        liked: Mapped[bool | None] = mapped_column(default=None)

    class Collection(Base):
        __tablename__ = "collections"
        id: Mapped[str] = mapped_column(String(64), primary_key=True)
        name: Mapped[str] = mapped_column(String(128))
        items: Mapped[list] = mapped_column(JSON, default=list)

except ImportError:  # SQLAlchemy not installed (minimal demo install)

    class Base:  # type: ignore
        pass

    class UIPage(Base):  # type: ignore
        pass

    class UIComponent(Base):  # type: ignore
        pass

    class Repository(Base):  # type: ignore
        pass

    class SearchQuery(Base):  # type: ignore
        pass

    class SearchFeedback(Base):  # type: ignore
        pass

    class Collection(Base):  # type: ignore
        pass
