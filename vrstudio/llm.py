"""Minimal client for the Mistral chat completions API (stdlib only)."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

API_URL = "https://api.mistral.ai/v1/chat/completions"
DEFAULT_MODEL = "mistral-large-latest"


class LLMError(RuntimeError):
    pass


class MistralClient:
    def __init__(self, api_key: str | None = None, model: str = DEFAULT_MODEL):
        self.api_key = api_key or os.environ.get("MISTRAL_API_KEY", "")
        self.model = model
        if not self.api_key:
            raise LLMError(
                "MISTRAL_API_KEY is not set. Export it or pass --api-key. "
                "Get a key at https://console.mistral.ai"
            )

    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        body = json.dumps(
            {
                "model": self.model,
                "temperature": 0.4,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "response_format": {"type": "json_object"},
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            API_URL,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise LLMError(f"Mistral API returned HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise LLMError(f"Could not reach the Mistral API: {exc.reason}") from exc
        try:
            content = payload["choices"][0]["message"]["content"]
            return json.loads(content)
        except (KeyError, IndexError, json.JSONDecodeError) as exc:
            raise LLMError(f"Unexpected Mistral API response shape: {exc}") from exc
