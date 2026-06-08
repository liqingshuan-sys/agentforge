"""
Tool system for AgentForge.

Usage:
    @tool
    def my_tool(param1: str, param2: int) -> str:
        \"\"\"Description of what this tool does.\"\"\"
        return result

    spec = ToolSpec.from_fn(my_tool)
    # spec.name, spec.description, spec.parameters (JSON schema)
"""

from __future__ import annotations

import inspect
import typing
from dataclasses import dataclass, field
from typing import Any, Callable, get_type_hints

# ---------------------------------------------------------------------------
# ToolSpec — describes a tool to the LLM
# ---------------------------------------------------------------------------

@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: dict  # JSON Schema for function parameters
    fn: Callable[..., Any] | None = None

    def to_openai_tool(self) -> dict:
        """Convert to OpenAI tool format."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }

    def call(self, **kwargs: Any) -> Any:
        """Execute the underlying function, if any."""
        if self.fn is None:
            raise RuntimeError(f"Tool '{self.name}' has no callable")
        return self.fn(**kwargs)


# ---------------------------------------------------------------------------
# Tool registry
# ---------------------------------------------------------------------------

_TOOL_REGISTRY: dict[str, ToolSpec] = {}


def register(spec: ToolSpec) -> None:
    """Register a ToolSpec so an Agent can discover it."""
    _TOOL_REGISTRY[spec.name] = spec


def registered() -> list[ToolSpec]:
    return list(_TOOL_REGISTRY.values())


# ---------------------------------------------------------------------------
# @tool decorator
# ---------------------------------------------------------------------------

def tool(fn: Callable[..., Any] | None = None, *, name: str | None = None) -> Any:
    """
    Decorator that registers a function as an agent tool.

    The function's signature + docstring are introspected to build the JSON schema
    automatically. Supported parameter types: str, int, float, bool, list, dict.

    Examples:
        @tool
        def add(a: int, b: int) -> int:
            \"\"\"Add two numbers.\"\"\"
            return a + b

        @tool(name="multiply")
        def mul(a: int, b: int) -> int: ...
    """

    def _decorator(f: Callable[..., Any]) -> ToolSpec:
        hints = get_type_hints(f)
        sig = inspect.signature(f)
        properties: dict[str, dict] = {}
        required: list[str] = []

        for pname, param in sig.parameters.items():
            if pname == "return":
                continue
            typ = hints.get(pname, str)
            js_type = _pytype_to_jsonschema(typ)
            properties[pname] = {"type": js_type, "description": ""}
            if param.default is inspect.Parameter.empty:
                required.append(pname)

        spec = ToolSpec(
            name=name or f.__name__,
            description=(f.__doc__ or "").strip(),
            parameters={
                "type": "object",
                "properties": properties,
                "required": required,
            },
            fn=f,
        )
        register(spec)
        return spec

    if fn is not None:
        return _decorator(fn)
    return _decorator


def _pytype_to_jsonschema(typ: type) -> str:
    if typ in (str,):
        return "string"
    if typ in (int, float):
        return "number"
    if typ is bool:
        return "boolean"
    if typ is list:
        return "array"
    if typ is dict:
        return "object"
    return "string"  # fallback
