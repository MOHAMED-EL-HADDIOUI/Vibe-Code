"""Central application configuration. All tunable weights/thresholds live here
(env-overridable) — never hard-code them in business logic (spec §18)."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    env: str = "development"
    log_level: str = "info"
    demo_mode: bool = True
    use_mock_ai: bool = True

    api_host: str = "0.0.0.0"
    api_port: int = 8000

    database_url: str = ""
    redis_url: str = "redis://localhost:6379/0"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""

    s3_endpoint: str = ""
    s3_bucket: str = "vibesearch"
    s3_access_key: str = ""
    s3_secret_key: str = ""
    s3_region: str = "us-east-1"

    vision_provider: str = "mock"
    embedding_provider: str = "mock"
    embedding_model: str = "mock-hash-v1"
    reranker_provider: str = "deterministic"
    llm_provider: str = "mock"
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"

    github_token: str = ""

    # Weighted similarity (§18). Must sum to ~1.0; validated at startup.
    w_visual: float = 0.35
    w_layout: float = 0.20
    w_component: float = 0.15
    w_semantic: float = 0.10
    w_style: float = 0.08
    w_code: float = 0.07
    w_metadata: float = 0.05

    generation_max_iterations: int = 3
    visual_score_threshold: float = 0.85

    max_upload_mb: int = 10
    rate_limit_anon_per_min: int = 60
    rate_limit_auth_per_min: int = 600

    data_dir: str = "data"


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    total = (
        s.w_visual + s.w_layout + s.w_component + s.w_semantic + s.w_style + s.w_code + s.w_metadata
    )
    if not 0.99 <= total <= 1.01:
        raise ValueError(f"Search weights must sum to 1.0, got {total:.3f}")
    return s
