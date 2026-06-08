"""
Minimal example — create an agent with built-in tools and run a task.

Usage:
    export OPENAI_API_KEY=sk-...
    python examples/simple_agent.py
"""

import asyncio
import sys
sys.path.insert(0, "..")

from agentforge import Agent, tool


# --- Register a custom tool ---
@tool
def greet(name: str) -> str:
    """Say hello to someone."""
    return f"你好, {name}! 欢迎使用 AgentForge。"


async def main():
    agent = Agent(
        system_prompt="你是一个友好的助手，可以使用工具帮助用户。请用中文回答。",
    )
    result = await agent.run("请帮我计算 (3 + 5) * 12 的结果，然后对结果开平方")
    print("=" * 50)
    print("Final answer:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
