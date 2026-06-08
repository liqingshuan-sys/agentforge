"""
Agent — the core reasoning loop.

The Agent:
  1. Receives a user task
  2. Calls the LLM (with tool definitions)
  3. If the LLM returns tool calls → executes them → feeds results back → loop
  4. If the LLM returns a final answer → returns it
  5. Bounded by max_steps to prevent infinite loops
"""

from __future__ import annotations

import json
import logging
from typing import Any

from .llm import LLM, LLMMessage, LLMResponse
from .memory import Conversation
from .tool import registered, ToolSpec

logger = logging.getLogger(__name__)


class Agent:
    """ReAct-style agent with tool calling and memory."""

    def __init__(
        self,
        system_prompt: str | None = None,
        llm: LLM | None = None,
        tools: list[ToolSpec] | None = None,
        max_steps: int = 10,
    ) -> None:
        self.llm = llm or LLM()
        self.tools: dict[str, ToolSpec] = {
            t.name: t for t in (tools or registered())
        }
        self.max_steps = max_steps
        self.conversation = Conversation(
            system_prompt=system_prompt
            or "你是一个智能助手，可以使用工具来帮助用户解决问题。请用中文回答。",
        )

    async def run(self, task: str) -> str:
        """Execute a task and return the final answer."""
        self.conversation.add(LLMMessage(role="user", content=task))

        tool_defs = [t.to_openai_tool() for t in self.tools.values()]

        for step in range(self.max_steps):
            logger.info("Agent step %d/%d", step + 1, self.max_steps)

            # --- Build message list ---
            msgs = [
                LLMMessage(role="system", content=self.conversation.system_prompt),
                *self.conversation.context_window(),
            ]

            resp = await self.llm.chat(msgs, tools=tool_defs or None)

            if resp.tool_calls:
                # --- Execute tools ---
                self.conversation.add(LLMMessage(
                    role="assistant",
                    content=None,
                    tool_calls=resp.tool_calls,
                ))

                for tc in resp.tool_calls:
                    name = tc["function"]["name"]
                    try:
                        args = json.loads(tc["function"]["arguments"])
                    except json.JSONDecodeError:
                        args = {}

                    tool = self.tools.get(name)
                    if tool is None:
                        result = f"Error: tool '{name}' not found"
                    else:
                        try:
                            result = tool.call(**args)
                            if not isinstance(result, str):
                                result = json.dumps(result, ensure_ascii=False)
                        except Exception as e:
                            result = f"Error: {e}"

                    self.conversation.add(LLMMessage(
                        role="tool",
                        content=str(result)[:2000],
                        tool_call_id=tc["id"],
                        name=name,
                    ))

                continue  # loop to LLM with tool results

            # --- Final answer ---
            answer = resp.content or ""
            self.conversation.add(LLMMessage(role="assistant", content=answer))
            return answer

        # Max steps reached
        fallback = "已达最大推理步数，请简化问题后重试。"
        self.conversation.add(LLMMessage(role="assistant", content=fallback))
        return fallback

    def add_tool(self, tool: ToolSpec) -> None:
        self.tools[tool.name] = tool

    async def reset(self) -> None:
        self.conversation = Conversation(
            system_prompt=self.conversation.system_prompt,
        )
