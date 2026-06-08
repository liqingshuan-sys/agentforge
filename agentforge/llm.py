"""
LLM adapter — unified interface for OpenAI-compatible chat APIs.
Supports local models via any OpenAI-compatible endpoint (Ollama, vLLM, etc.).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any

import openai


@dataclass
class LLMMessage:
    role: str  # "system" | "user" | "assistant" | "tool"
    content: str | None = None
    tool_calls: list[dict] | None = None
    tool_call_id: str | None = None
    name: str | None = None


@dataclass
class LLMResponse:
    content: str | None
    tool_calls: list[dict] = field(default_factory=list)
    finish_reason: str = ""


class LLM:
    """Thin wrapper around OpenAI client with tool-calling support."""

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
        temperature: float = 0.7,
    ) -> None:
        self.model = model or os.getenv("LLM_MODEL", "gpt-4o-mini")
        self.temperature = temperature
        self.client = openai.AsyncOpenAI(
            api_key=api_key or os.getenv("OPENAI_API_KEY", "sk-placeholder"),
            base_url=base_url or os.getenv("LLM_BASE_URL", ""),
        )

    async def chat(
        self,
        messages: list[LLMMessage],
        tools: list[dict] | None = None,
    ) -> LLMResponse:
        raw = [
            {
                "role": m.role,
                **(m.content and {"content": m.content} or {}),
                **(m.tool_calls and {"tool_calls": m.tool_calls} or {}),
                **(m.tool_call_id and {"tool_call_id": m.tool_call_id} or {}),
                **(m.name and {"name": m.name} or {}),
            }
            for m in messages
        ]

        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": raw,
            "temperature": self.temperature,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        resp = await self.client.chat.completions.create(**kwargs)

        choice = resp.choices[0]
        delta = choice.message

        calls = []
        if delta.tool_calls:
            for tc in delta.tool_calls:
                calls.append({
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                })

        return LLMResponse(
            content=delta.content,
            tool_calls=calls,
            finish_reason=choice.finish_reason or "",
        )
