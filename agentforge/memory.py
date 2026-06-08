"""
Simple conversation memory for AgentForge.
Stores messages and can summarize when context gets long.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .llm import LLM, LLMMessage


@dataclass
class Conversation:
    system_prompt: str = ""
    messages: list[LLMMessage] = field(default_factory=list)
    max_tokens: int = 4096  # rough estimate, triggers summarization
    _llm: LLM | None = None

    def add(self, msg: LLMMessage) -> None:
        self.messages.append(msg)

    def to_list(self) -> list[LLMMessage]:
        return self.messages

    def context_window(self) -> list[LLMMessage]:
        """Return messages, optionally summarized if too long."""
        if len(self.messages) > 20:  # heuristic
            # In production: call LLM to summarize older messages
            # For now, keep last 10
            return self.messages[-10:]
        return self.messages

    async def summarize(self, llm: LLM) -> None:
        """Summarize older messages to keep context manageable."""
        if len(self.messages) < 5:
            return

        to_summarize = self.messages[:-3]  # keep last 3
        rest = self.messages[-3:]

        text = "\n".join(
            f"{m.role}: {m.content or ''}" for m in to_summarize if m.content
        )
        resp = await llm.chat(
            [LLMMessage(
                role="system",
                content="Summarize the following conversation concisely in Chinese.",
            ), LLMMessage(role="user", content=text)],
        )

        self.messages = [
            LLMMessage(role="system", content=f"Earlier conversation summary: {resp.content}"),
            *rest,
        ]
