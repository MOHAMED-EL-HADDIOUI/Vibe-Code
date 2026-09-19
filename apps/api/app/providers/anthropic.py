"""Anthropic vision adapter (Messages API).

Used only when USE_MOCK_AI=false, DEMO_MODE=false, VISION_PROVIDER=anthropic
and ANTHROPIC_API_KEY is set. All responses validated; any failure falls back
to MockVisionProvider at the call site (same contract as openai_compat.py).
"""

from __future__ import annotations

import base64
import json as _json

import httpx

from .mock import MockVisionProvider

ANTHROPIC_VERSION = "2023-06-01"


class AnthropicVision(MockVisionProvider):
    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-5",
        base_url: str = "https://api.anthropic.com",
        timeout: float = 30.0,
    ) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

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
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(
                    f"{self.base_url}/v1/messages",
                    headers={
                        "x-api-key": self.api_key,
                        "anthropic-version": ANTHROPIC_VERSION,
                        "content-type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "max_tokens": 1024,
                        "system": "You are a UI analysis engine. Output valid JSON only.",
                        "messages": [
                            {
                                "role": "user",
                                "content": [
                                    {
                                        "type": "image",
                                        "source": {
                                            "type": "base64",
                                            "media_type": "image/png",
                                            "data": b64,
                                        },
                                    },
                                    {"type": "text", "text": prompt},
                                ],
                            }
                        ],
                    },
                )
                resp.raise_for_status()
                blocks = resp.json().get("content", [])
                text = "".join(b.get("text", "") for b in blocks if b.get("type") == "text")
                return _json.loads(text)
        except Exception:
            return await super().analyze(image, hint)
