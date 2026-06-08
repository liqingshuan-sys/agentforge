"""
Research agent — reads files, calculates, and synthesizes information.

Usage:
    export OPENAI_API_KEY=sk-...
    python examples/research_agent.py
"""

import asyncio
import sys
sys.path.insert(0, "..")

from agentforge import Agent


async def main():
    agent = Agent(
        system_prompt="你是一个研究助手，可以读写文件、进行计算来回答问题。请用中文回答。",
    )
    result = await agent.run(
        "请创建一个名为 'report.md' 的文件，"
        "内容包括：计算 2024 年每个月的天数总和，并写一段说明。"
    )
    print("=" * 50)
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
