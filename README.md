# 🧠 AgentForge — 轻量 AI Agent 框架

一个可扩展的 Python AI Agent 框架，支持**工具调用（Tool Calling）、对话记忆（Memory）、多步推理（Multi-step Reasoning）**。

## 架构

```
用户输入
  ↓
Agent.run(task)
  ├── LLM 判断是否需要调用工具
  │   ├── 是 → 执行工具 → 结果反馈给 LLM → 继续推理
  │   └── 否 → 返回最终答案
  └── 循环，直到 max_steps 或得出答案
```

## 核心组件

| 模块        | 文件               | 说明                            |
|-------------|--------------------|---------------------------------|
| Agent       | `agent.py`         | 主推理循环，ReAct 风格          |
| Tool        | `tool.py`          | `@tool` 装饰器 + ToolSpec 注册  |
| LLM         | `llm.py`           | OpenAI 兼容接口，支持工具调用   |
| Memory      | `memory.py`        | 对话记忆 + 自动摘要             |
| Calculator  | `tools/calculator.py` | 安全表达式求算工具            |
| File Ops    | `tools/file_ops.py`   | 读写文件工具（沙箱化）        |

## 快速开始

```bash
pip install -e .
export OPENAI_API_KEY=sk-...

# 运行示例
python examples/simple_agent.py
```

## 自定义工具

```python
from agentforge import tool, Agent

@tool
def fetch_url(url: str) -> str:
    """获取网页内容"""
    import httpx
    return httpx.get(url).text[:2000]

agent = Agent()
result = await agent.run("请访问 https://example.com 并总结内容")
```

## 支持的 LLM 后端

默认使用 OpenAI，可通过环境变量切换：

```bash
# Ollama（本地）
export LLM_MODEL=llama3.2
export LLM_BASE_URL=http://localhost:11434/v1
export OPENAI_API_KEY=ollama  # 占位

# vLLM / 任意 OpenAI 兼容 API
export LLM_MODEL=my-model
export LLM_BASE_URL=https://your-endpoint/v1
export OPENAI_API_KEY=sk-...
```

## 项目结构

```
agentforge/
├── agentforge/         # 核心库
│   ├── agent.py        # Agent 主循环
│   ├── tool.py         # 工具系统
│   ├── llm.py          # LLM 适配器
│   ├── memory.py       # 记忆管理
│   └── tools/          # 内置工具
├── examples/           # 示例脚本
│   ├── simple_agent.py
│   └── research_agent.py
├── pyproject.toml
└── README.md
```
