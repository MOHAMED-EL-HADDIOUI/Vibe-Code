"""Provider selection + adapter fallback tests (no network, no keys)."""

import asyncio
import io
import os
import sys
from types import SimpleNamespace

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "apps", "api"))

os.chdir(REPO)

from app.providers.anthropic import AnthropicVision
from app.providers.mock import (
    MockEmbeddingProvider,
    MockLLMProvider,
    MockReranker,
    MockVisionProvider,
    get_providers,
)
from app.providers.openai_compat import (
    OpenAICompatibleEmbedding,
    OpenAICompatibleVision,
)


def _settings(**over) -> SimpleNamespace:
    base = {
        "use_mock_ai": True,
        "demo_mode": True,
        "vision_provider": "mock",
        "embedding_provider": "mock",
        "embedding_model": "text-embedding-3-small",
        "openai_api_key": "",
        "openai_base_url": "https://api.openai.com/v1",
        "anthropic_api_key": "",
        "w_visual": 0.35,
        "w_layout": 0.20,
        "w_component": 0.15,
        "w_semantic": 0.10,
        "w_style": 0.08,
        "w_code": 0.07,
        "w_metadata": 0.05,
    }
    base.update(over)
    return SimpleNamespace(**base)


def _png() -> bytes:
    from PIL import Image

    img = Image.new("RGB", (64, 64), (20, 20, 30))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_defaults_are_all_mocks():
    p = get_providers(_settings())
    assert isinstance(p["vision"], MockVisionProvider)
    assert isinstance(p["embedding"], MockEmbeddingProvider)
    assert isinstance(p["reranker"], MockReranker)
    assert isinstance(p["llm"], MockLLMProvider)


def test_explicit_mock_wins_over_keys():
    p = get_providers(
        _settings(
            use_mock_ai=False,
            demo_mode=False,
            vision_provider="mock",
            openai_api_key="sk-test",
            anthropic_api_key="sk-ant-test",
        )
    )
    assert isinstance(p["vision"], MockVisionProvider)
    assert isinstance(p["embedding"], MockEmbeddingProvider)


def test_openai_adapters_activate_by_name_plus_key():
    p = get_providers(
        _settings(
            use_mock_ai=False,
            demo_mode=False,
            vision_provider="openai-compatible",
            embedding_provider="openai-compatible",
            openai_api_key="sk-test",
        )
    )
    assert isinstance(p["vision"], OpenAICompatibleVision)
    assert isinstance(p["embedding"], OpenAICompatibleEmbedding)


def test_openai_vision_without_embedding_keeps_mock_embedding():
    p = get_providers(
        _settings(
            use_mock_ai=False,
            demo_mode=False,
            vision_provider="openai",
            embedding_provider="mock",
            openai_api_key="sk-test",
        )
    )
    assert isinstance(p["vision"], OpenAICompatibleVision)
    assert isinstance(p["embedding"], MockEmbeddingProvider)


def test_anthropic_vision_activates_by_name_plus_key():
    p = get_providers(
        _settings(
            use_mock_ai=False,
            demo_mode=False,
            vision_provider="anthropic",
            anthropic_api_key="sk-ant-test",
        )
    )
    assert isinstance(p["vision"], AnthropicVision)
    assert isinstance(p["embedding"], MockEmbeddingProvider)


def test_anthropic_name_without_key_stays_mock():
    p = get_providers(
        _settings(use_mock_ai=False, demo_mode=False, vision_provider="anthropic")
    )
    assert isinstance(p["vision"], MockVisionProvider)


def test_settings_weights_flow_into_reranker():
    p = get_providers(_settings(w_visual=0.5, w_layout=0.5 - 0.35 + 0.20))
    assert p["weights"]["visual"] == 0.5
    assert p["reranker"].weights["visual"] == 0.5


def test_anthropic_adapter_falls_back_to_mock_offline():
    v = AnthropicVision(
        api_key="sk-ant-test", base_url="http://127.0.0.1:9", timeout=2.0
    )
    out = asyncio.run(v.analyze(_png(), hint="dark analytics dashboard"))
    assert out["page_type"] == "dashboard"
    assert any(c["type"] == "sidebar" for c in out["components"])


def test_openai_vision_adapter_falls_back_to_mock_offline():
    v = OpenAICompatibleVision(base_url="http://127.0.0.1:9", api_key="sk-test")
    out = asyncio.run(v.analyze(_png(), hint="pricing"))
    assert out["page_type"] == "pricing"


def test_reranker_orders_by_weighted_score():
    r = MockReranker(
        {"visual": 1.0, "layout": 0.0, "component": 0.0, "semantic": 0.0,
         "style": 0.0, "code": 0.0, "metadata": 0.0}
    )
    cands = [
        {"id": "a", "channels": {"visual": 0.1}},
        {"id": "b", "channels": {"visual": 0.9}},
    ]
    ranked = asyncio.run(r.rerank({}, cands))
    assert [c["id"] for c in ranked] == ["b", "a"]
    assert ranked[0]["match_score"] == 0.9
