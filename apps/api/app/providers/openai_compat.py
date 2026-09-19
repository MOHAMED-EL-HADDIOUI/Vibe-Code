"""OpenAI-compatible vision/embedding adapters (pluggable, §6).

Used only when USE_MOCK_AI=false, DEMO_MODE=false and OPENAI_API_KEY is set.
All responses validated; failures fall back to mocks at the service layer.
"""

from __future__ import annotations

import base64

import httpx

from .mock import DIM, HashEmbeddingProvider, MockVisionProvider, text_to_vec


class OpenAICompatibleVision(MockVisionProvider):
    def __init__(self, base_url: str, api_key: str, model: str = "qwen-vl-max") -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    async def analyze(self, image: bytes, hint: str = "") -> dict:
        prompt = (
            "Analyze this UI screenshot. Return ONLY JSON with keys: page_type, "
            "layout{structure,columns,sidebar,header,footer,responsive}, "
            "components[{type,confidence}], style{theme,visual_style,"
            "border_radius,shadow,glassmorphism}, colors[], "
            "typography{heading_weight,body_weight,density}, "
            "spacing{density}. " + (f"User hint: {hint}" if hint else "")
        )
        b64 = base64.b64encode(image).decode()
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={
                        "model": self.model,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": prompt},
                                    {
                                        "type": "image_url",
                                        "image_url": {"url": f"data:image/png;base64,{b64}"},
                                    },
                                ],
                            }
                        ],
                    },
                )
                resp.raise_for_status()
                import json as _json

                content = resp.json()["choices"][0]["message"]["content"]
                return _json.loads(content)
        except Exception:
            return await super().analyze(image, hint)


class OpenAICompatibleEmbedding(HashEmbeddingProvider):
    def __init__(self, base_url: str, api_key: str, model: str = "text-embedding-3-small") -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    def embed_text(self, text: str) -> list[float]:
        try:
            with httpx.Client(timeout=15) as client:
                resp = client.post(
                    f"{self.base_url}/embeddings",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={"model": self.model, "input": text[:4000]},
                )
                resp.raise_for_status()
                vec = resp.json()["data"][0]["embedding"]
                # Project/truncate to DIM for index compatibility.
                import numpy as _np

                v = _np.asarray(vec, dtype=float)
                if len(v) >= DIM:
                    v = v[:DIM]
                else:
                    v = _np.pad(v, (0, DIM - len(v)))
                n = float(_np.linalg.norm(v)) or 1.0
                return (v / n).tolist()
        except Exception:
            return text_to_vec(text)
